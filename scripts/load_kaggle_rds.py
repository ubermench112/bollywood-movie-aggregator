import kaggle
import pandas as pd
from sqlalchemy import create_engine
import os
import zipfile
import sys

# Get connection details from command line
if len(sys.argv) != 3:
    print("Usage: python scripts/load_kaggle_rds.py <RDS_ENDPOINT> <PASSWORD>")
    print("Example: python scripts/load_kaggle_rds.py bollywood-mysql.czg00e0s6wr8.ap-south-1.rds.amazonaws.com eVEqYav7pRS9XETS")
    sys.exit(1)

endpoint = sys.argv[1]
password = sys.argv[2]
user = "dbadmin"
database = "bollywood"
port = "3306"

print(f"Connecting to MySQL at {endpoint}...")

# Download dataset from Kaggle
print("Downloading dataset from Kaggle...")
dataset_name = 'riturajprofile/indian-hindi-movies-data-1945-2025'
kaggle.api.authenticate()
kaggle.api.dataset_download_files(dataset_name, path='./data', unzip=True)

# Find the CSV file
csv_files = [f for f in os.listdir('./data') if f.endswith('.csv')]
if not csv_files:
    zip_files = [f for f in os.listdir('./data') if f.endswith('.zip')]
    if zip_files:
        with zipfile.ZipFile(f'./data/{zip_files[0]}', 'r') as zip_ref:
            zip_ref.extractall('./data')
        csv_files = [f for f in os.listdir('./data') if f.endswith('.csv')]
if not csv_files:
    raise Exception("No CSV found.")
csv_path = os.path.join('./data', csv_files[0])
print(f"Found CSV: {csv_path}")

# Load and clean
df = pd.read_csv(csv_path)
print(f"Original rows: {len(df)}")

# Map columns to our schema
df['name'] = df['title']
df['year'] = pd.to_numeric(df['year'], errors='coerce').fillna(0).astype(int)
df['rating'] = pd.to_numeric(df['rating'], errors='coerce').fillna(0).astype(float)
df['director'] = df['director'].fillna('Unknown')
df['collection_cr'] = 0

df = df[['name', 'year', 'collection_cr', 'rating', 'director']]
print(f"Cleaned rows: {len(df)}")

# Connect to MySQL and load
connection_string = f"mysql+pymysql://{user}:{password}@{endpoint}:{port}/{database}"
engine = create_engine(connection_string)

print("Loading data into RDS MySQL...")
df.to_sql('movies', con=engine, if_exists='replace', index=False, chunksize=1000)
print(f"Successfully loaded {len(df)} movies into RDS!")
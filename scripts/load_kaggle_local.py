import kaggle
import pandas as pd
from sqlalchemy import create_engine
import os
import zipfile

# Local MySQL connection (adjust port if needed)
endpoint = "localhost:3307"   # because we'll map container to 3307
user = "dbadmin"
password = "dbpass"
database = "bollywood"

print("Downloading dataset from Kaggle...")
kaggle.api.authenticate()
kaggle.api.dataset_download_files(
    'riturajprofile/indian-hindi-movies-data-1945-2025',
    path='./data',
    unzip=True
)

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
df['collection_cr'] = 0   # placeholder

df = df[['name', 'year', 'collection_cr', 'rating', 'director']]
print(f"Cleaned rows: {len(df)}")

# Connect to MySQL and load
engine = create_engine(f"mysql+pymysql://{user}:{password}@{endpoint}/{database}")
df.to_sql('movies', con=engine, if_exists='replace', index=False, chunksize=1000)
print("Data loaded successfully.")
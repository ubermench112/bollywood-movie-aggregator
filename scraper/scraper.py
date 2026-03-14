import time
import mysql.connector
import os
import random
from datetime import datetime

db_host = os.environ.get('DB_HOST', 'localhost')
db_port = os.environ.get('DB_PORT', '3306')
db_user = os.environ.get('DB_USER', 'dbadmin')
db_password = os.environ.get('DB_PASSWORD', '')
db_name = os.environ.get('DB_NAME', 'bollywood')

def get_db_connection():
    return mysql.connector.connect(
        host=db_host,
        port=db_port,
        user=db_user,
        password=db_password,
        database=db_name
    )

def update_random_movie():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, collection_cr FROM movies ORDER BY RAND() LIMIT 1")
        movie = cursor.fetchone()
        if movie:
            movie_id, name, collection = movie
            increase = random.randint(5, 50)
            new_collection = collection + increase
            cursor.execute("UPDATE movies SET collection_cr = %s WHERE id = %s", (new_collection, movie_id))
            conn.commit()
            print(f"[{datetime.now()}] Updated '{name}' by ₹{increase} Cr (now ₹{new_collection} Cr)")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Scraper error: {e}")

if __name__ == "__main__":
    while True:
        update_random_movie()
        time.sleep(60)
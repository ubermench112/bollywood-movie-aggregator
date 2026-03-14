from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector
import os

app = Flask(__name__)
CORS(app)  # Enable CORS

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

@app.route('/movies', methods=['GET'])
def get_movies():
    """Get all movies (with optional search)"""
    try:
        # Get search query from URL parameter
        search = request.args.get('search', '')
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        if search:
            # Search for movies matching the query
            query = """
                SELECT name, year, collection_cr, rating, director 
                FROM movies 
                WHERE name LIKE %s 
                ORDER BY collection_cr DESC 
                LIMIT 50
            """
            cursor.execute(query, (f'%{search}%',))
        else:
            # Return only top 50 movies if no search (to avoid browser hang)
            query = """
                SELECT name, year, collection_cr, rating, director 
                FROM movies 
                ORDER BY collection_cr DESC 
                LIMIT 50
            """
            cursor.execute(query)
            
        movies = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(movies)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/movies/search/<query>', methods=['GET'])
def search_movies(query):
    """Dedicated search endpoint"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT name, year, collection_cr, rating, director 
            FROM movies 
            WHERE name LIKE %s 
            ORDER BY collection_cr DESC 
            LIMIT 50
        """, (f'%{query}%',))
        movies = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(movies)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
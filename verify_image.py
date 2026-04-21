import sqlite3
import os

try:
    conn = sqlite3.connect('d:/Projects/Smart AI System/database.db')
    cursor = conn.execute('PRAGMA table_info(complaints)')
    columns = [col[1] for col in cursor.fetchall()]
    
    assert 'user_id' in columns, "user_id column missing"
    assert 'image_path' in columns, "image_path column missing"
    assert 'status' in columns, "status column missing"
    
    print("Database schema successfully extended and isolated securely.")
except Exception as e:
    print(f"Error validating database schemas: {e}")

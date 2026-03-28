import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance', 'blog.db')

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if author_id column exists
    cursor.execute("PRAGMA table_info(posts)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'author_id' not in columns:
        print("Adding author_id column to posts table...")
        cursor.execute("ALTER TABLE posts ADD COLUMN author_id INTEGER")
        conn.commit()
        print("Migration completed!")
    else:
        print("author_id column already exists.")
    
    conn.close()
else:
    print("Database not found. It will be created automatically when the app starts.")

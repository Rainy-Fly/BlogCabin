import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance', 'blog.db')

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if avatar column exists in users table
    cursor.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'avatar' not in columns:
        print("Adding avatar column to users table...")
        cursor.execute("ALTER TABLE users ADD COLUMN avatar TEXT")
    else:
        print("avatar column already exists.")
    
    if 'signature' not in columns:
        print("Adding signature column to users table...")
        cursor.execute("ALTER TABLE users ADD COLUMN signature TEXT DEFAULT '这个人很懒，还没有设置签名~'")
    else:
        print("signature column already exists.")
    
    # Check if todos table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='todos'")
    if not cursor.fetchone():
        print("Creating todos table...")
        cursor.execute('''
            CREATE TABLE todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                is_completed BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                sort_order INTEGER DEFAULT 0,
                user_id INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
    else:
        print("todos table already exists.")
    
    conn.commit()
    conn.close()
    print("Migration completed!")
else:
    print("Database not found. It will be created automatically when the app starts.")

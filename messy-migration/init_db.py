import sqlite3
import hashlib

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

conn = sqlite3.connect('users.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
)
''')

# Insert sample users with hashed passwords
cursor.execute("INSERT OR IGNORE INTO users (name, email, password) VALUES (?, ?, ?)", 
              ('John Doe', 'john@example.com', hash_password('password123')))
cursor.execute("INSERT OR IGNORE INTO users (name, email, password) VALUES (?, ?, ?)", 
              ('Jane Smith', 'jane@example.com', hash_password('secret456')))
cursor.execute("INSERT OR IGNORE INTO users (name, email, password) VALUES (?, ?, ?)", 
              ('Bob Johnson', 'bob@example.com', hash_password('qwerty789')))

conn.commit()
conn.close()

print("Database initialized with sample data")
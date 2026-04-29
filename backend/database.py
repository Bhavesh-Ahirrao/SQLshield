import sqlite3
import os
import bcrypt

DB_PATH = os.path.join(os.path.dirname(__file__), "sqlshield.db")

def init_db():
    # Force recreate database for this demonstration
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except PermissionError:
            pass # Ignore if it's currently open
            
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Products Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        price REAL,
        category TEXT,
        description TEXT,
        is_hidden INTEGER DEFAULT 0
    )
    ''')
    
    # Users Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE,
        password_hash TEXT
    )
    ''')
    
    # Security Logs Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS security_logs (
        id INTEGER PRIMARY KEY,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        endpoint TEXT,
        payload TEXT,
        ip_address TEXT,
        severity TEXT DEFAULT 'Low'
    )
    ''')
    
    # Insert Products
    products = [
        ("Laptop", 999.99, "Electronics", "High performance laptop for everyday use", 0),
        ("Phone", 699.99, "Electronics", "Latest smartphone with great camera", 0),
        ("Headphones", 149.99, "Audio", "Noise-cancelling over-ear headphones", 0),
        ("Keyboard", 89.99, "Accessories", "Mechanical keyboard with RGB lighting", 0),
        ("Mouse", 49.99, "Accessories", "Ergonomic wireless mouse", 0),
        ("Monitor", 299.99, "Electronics", "27-inch 4K UHD monitor", 0),
        ("Webcam", 79.99, "Accessories", "1080p HD webcam with built-in microphone", 0),
        ("CLASSIFIED_ITEM_A", 9999.99, "Classified", "This product should never be visible to customers", 1),
        ("CLASSIFIED_ITEM_B", 8888.88, "Classified", "This product should never be visible to customers", 1),
        ("CLASSIFIED_ITEM_C", 7777.77, "Classified", "This product should never be visible to customers", 1)
    ]
    
    cursor.executemany('''
    INSERT INTO products (name, price, category, description, is_hidden)
    VALUES (?, ?, ?, ?, ?)
    ''', products)
    
    # Insert Admin User with Bcrypt
    admin_password = b"super_secret_admin_password_123"
    hashed = bcrypt.hashpw(admin_password, bcrypt.gensalt()).decode('utf-8')
    cursor.execute('''
    INSERT INTO users (username, password_hash)
    VALUES (?, ?)
    ''', ("admin", hashed))
    
    conn.commit()
    conn.close()
    print("Database initialized successfully with users and products.")

if __name__ == "__main__":
    init_db()

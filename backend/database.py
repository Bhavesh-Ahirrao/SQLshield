import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "sqlshield.db")

def init_db():
    # Only run if database doesn't exist
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT,
            price REAL,
            category TEXT,
            description TEXT,
            is_hidden INTEGER DEFAULT 0
        )
        ''')
        
        # Insert 10 products: 7 normal, 3 hidden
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
        
        conn.commit()
        conn.close()
        print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()

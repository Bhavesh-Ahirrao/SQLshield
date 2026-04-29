import sqlite3
import traceback

conn = sqlite3.connect('backend/sqlshield.db')
q = "' OR 1=1 --"
query = f"SELECT * FROM products WHERE is_hidden = 0 AND name LIKE '%{q}%'"
print(f"Executing: {query}")
try:
    rows = conn.execute(query).fetchall()
    print(f"Success! {len(rows)} rows.")
except Exception as e:
    print(f"Exception: {e}")
    traceback.print_exc()

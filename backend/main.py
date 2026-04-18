from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
from database import init_db, DB_PATH
import os

app = FastAPI(title="SQLShield Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/search/vulnerable")
def search_vulnerable(q: str = Query("")):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Vulnerable f-string query
    query = f"SELECT * FROM products WHERE is_hidden = 0 AND name LIKE '%{q}%'"
    
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        products = [dict(row) for row in rows]
    except Exception as e:
        products = []
        
    conn.close()
    
    is_injected = False
    if len(products) > 7 or any(p.get("is_hidden") == 1 for p in products):
        is_injected = True
        
    return {
        "products": products,
        "query_executed": query,
        "is_injected": is_injected
    }

@app.get("/search/secure")
def search_secure(q: str = Query("")):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Parameterized query
    query = "SELECT * FROM products WHERE is_hidden = 0 AND name LIKE ?"
    
    try:
        cursor.execute(query, (f'%{q}%',))
        rows = cursor.fetchall()
        products = [dict(row) for row in rows]
    except Exception as e:
        products = []
        
    conn.close()
    
    return {
        "products": products,
        "query_executed": query,
    }

@app.get("/health")
def health():
    return {"status": "ok"}

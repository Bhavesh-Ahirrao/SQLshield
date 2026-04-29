from fastapi import FastAPI, Query, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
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

# Serve the frontend files
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/frontend", StaticFiles(directory=frontend_path), name="frontend")

@app.get("/")
def read_root():
    return FileResponse(os.path.join(frontend_path, "index.html"))

@app.get("/admin")
def read_admin():
    return FileResponse(os.path.join(frontend_path, "admin.html"))


# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def check_ip_ban(ip_address: str, conn: sqlite3.Connection):
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM security_logs WHERE ip_address = ?", (ip_address,))
    count = cursor.fetchone()[0]
    if count >= 3:
        raise HTTPException(status_code=403, detail="Forbidden: IP address banned by WAF.")

@app.get("/search/vulnerable")
def search_vulnerable(request: Request, q: str = Query("")):
    conn = get_db_connection()
    
    # Check IP Ban
    client_ip = request.client.host
    check_ip_ban(client_ip, conn)
    
    cursor = conn.cursor()
    
    # --- Intrusion Detection System (IDS) ---
    suspicious_keywords = {
        "UNION": "High",
        "DROP": "Critical",
        "DELETE": "Critical",
        "UPDATE": "High",
        "OR": "Medium",
        "SELECT": "Low",
        "--": "Medium",
        "1=1": "Medium"
    }
    
    ids_alert = False
    severity = "Low"
    
    q_upper = q.upper()
    for keyword, level in suspicious_keywords.items():
        if keyword in q_upper:
            ids_alert = True
            severity = level # Take the highest one found if multiple (simplistic)
            break

    if ids_alert:
        print(f"[IDS ALERT] {severity} severity payload detected: {q}")
        # Log to DB
        cursor.execute("INSERT INTO security_logs (endpoint, payload, ip_address, severity) VALUES (?, ?, ?, ?)", 
                       ("/search/vulnerable", q, client_ip, severity))
        conn.commit()
    # ----------------------------------------
    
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
        "is_injected": is_injected,
        "ids_alert": ids_alert,
        "severity": severity
    }

@app.get("/search/secure")
def search_secure(request: Request, q: str = Query("")):
    conn = get_db_connection()
    
    # Check IP Ban
    client_ip = request.client.host
    check_ip_ban(client_ip, conn)
    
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

@app.get("/admin/logs")
def get_admin_logs():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM security_logs ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return {"logs": [dict(row) for row in rows]}

@app.get("/admin/stats")
def get_admin_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total attacks
    cursor.execute("SELECT COUNT(*) FROM security_logs")
    total_attacks = cursor.fetchone()[0]
    
    # Severity breakdown
    cursor.execute("SELECT severity, COUNT(*) FROM security_logs GROUP BY severity")
    severity_stats = {row[0]: row[1] for row in cursor.fetchall()}
    
    # Top attacker IPs
    cursor.execute("SELECT ip_address, COUNT(*) as count FROM security_logs GROUP BY ip_address ORDER BY count DESC LIMIT 5")
    top_ips = [dict(row) for row in cursor.fetchall()]
    
    # Banned IPs
    cursor.execute("SELECT ip_address, COUNT(*) as count FROM security_logs GROUP BY ip_address HAVING count >= 3")
    banned_ips = [row[0] for row in cursor.fetchall()]
    
    conn.close()
    return {
        "total_attacks": total_attacks,
        "severity_stats": severity_stats,
        "top_ips": top_ips,
        "banned_ips": banned_ips
    }

@app.post("/admin/reset")
def reset_logs():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM security_logs")
    conn.commit()
    conn.close()
    return {"status": "ok", "message": "Logs and bans cleared."}

@app.post("/admin/unban")
def unban_ip(payload: dict):
    ip = payload.get("ip_address")
    if not ip:
        raise HTTPException(status_code=400, detail="IP address required")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    # To "unban", we just delete logs for that IP in this simple implementation
    cursor.execute("DELETE FROM security_logs WHERE ip_address = ?", (ip,))
    conn.commit()
    conn.close()
    return {"status": "ok", "message": f"IP {ip} has been unbanned."}

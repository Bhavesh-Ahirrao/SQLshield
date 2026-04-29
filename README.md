# 🛡️ SQLShield: Advanced SQL Injection Simulation & Defense

SQLShield is a full-stack cybersecurity laboratory designed to demonstrate the catastrophic impact of **SQL Injection (SQLi)** vulnerabilities and the implementation of modern, multi-layered defensive strategies. This project serves as an educational bridge between offensive security (Red Teaming) and defensive operations (Blue Teaming).

---

## 🏗️ Technical Architecture

The system is built using a modern decoupled architecture:

*   **Backend:** Developed with **FastAPI**, a high-performance Python framework. It handles the core security logic, database interactions, and the implementation of the IDS/WAF.
*   **Database:** **SQLite3** is used for demonstration, but the principles apply to any relational database (MySQL, PostgreSQL, etc.). It contains both public product data and sensitive user credentials.
*   **Frontend:** A modern, interactive UI built with **Vanilla JavaScript, HTML5, and CSS3**. It uses a glassmorphism design to provide a premium user experience without the overhead of heavy frameworks.
*   **Security Layer:** A custom-built middleware system that acts as a Web Application Firewall (WAF) and an Intrusion Detection System (IDS).

---

## 🎯 Red Team: Exploitation Mechanics

The "Red Team" side of SQLShield demonstrates how an attacker can manipulate application logic to gain unauthorized access.

### 1. Insecure Search (Raw SQL Concatenation)
In the vulnerable endpoint, the backend uses Python f-strings to build the SQL query:
```python
query = f"SELECT * FROM products WHERE is_hidden = 0 AND name LIKE '%{q}%'"
```
**The Flaw:** By directly embedding user input (`q`) into the command string, the database cannot distinguish between data and executable code.

### 2. Common Attack Vectors Demonstrated:
*   **Tautology (`' OR 1=1 --`):** Forces the query to return all records by creating a condition that is always true. The `--` characters comment out the rest of the original query logic (like `is_hidden=0`).
*   **UNION-Based SQLi:** An advanced technique where the attacker "glues" the results of a second, unauthorized query to the original results.
    *   **Payload Example:** `' UNION SELECT 1, username, password_hash, 'Admin', 'Extracted User', 0 FROM users --`
    *   **Impact:** This allows an attacker to extract sensitive data from entirely different tables, such as administrative passwords (hashed) and usernames.
*   **Error-Based Detection:** Simple single quotes (`'`) are used to test if the database returns a syntax error, signaling a potential vulnerability.

---

## 🛡️ Blue Team: Defense-in-Depth

The "Blue Team" side implements several industry-standard defensive layers to mitigate and monitor threats.

### 1. Parameterized Queries (The Ultimate Fix)
Instead of string concatenation, the secure search uses placeholders:
```python
query = "SELECT * FROM products WHERE is_hidden = 0 AND name LIKE ?"
cursor.execute(query, (f'%{q}%',))
```
**Why it works:** The database engine is pre-compiled with the command structure. The user input is then passed as a literal "parameter." Even if the input contains malicious SQL, it is treated strictly as a search string, not code.

### 2. Intrusion Detection System (IDS)
The IDS layer scans every incoming request for malicious patterns and signatures.
*   **Keyword Detection:** Scans for high-risk SQL keywords like `DROP`, `DELETE`, `UNION`, and `UPDATE`.
*   **Severity Scoring:** Assigns a risk level (Low, Medium, High, Critical) based on the complexity and danger of the payload.
*   **Logging:** Every detected threat is logged to the security database with the attacker's IP, endpoint, and exact payload.

### 3. Web Application Firewall (WAF) & IP Banning
The WAF provides an automated response to active threats.
*   **Threshold Monitoring:** If an IP address triggers the IDS more than **3 times**, the WAF automatically flags that IP.
*   **Dynamic Blocking:** Once the threshold is met, the backend returns a `403 Forbidden` status for all subsequent requests from that IP, effectively neutralizing the attacker.
*   **Real-time Response:** The banning is instantaneous and persists until an administrator clears it from the dashboard.

---

## 📊 Blue Team Security Dashboard

The dashboard provides a high-level overview of the system's security posture:
*   **Threat Statistics:** Visual representation of attack frequency and severity.
*   **Live Traffic Logs:** A real-time feed of malicious attempts, allowing defenders to analyze payloads and origin points.
*   **Active IP Management:** A list of currently banned attackers with the ability to manually "Unban" an IP for testing purposes.
*   **System Health:** Real-time feedback on the backend connectivity and WAF status.

---

## 🧪 Automated Vulnerability Scanning

The project includes a dedicated scanner (`scanner.py`) to demonstrate how automated tools (like Burp Suite or OWASP ZAP) operate:
1.  **Phase 1: Discovery:** Tests the endpoints with normal data.
2.  **Phase 2: Probing:** Sends common SQLi payloads to identify vulnerabilities.
3.  **Phase 3: Validation:** Automatically checks if the IDS/WAF is working by attempting to "brute-force" the injection until the scanner's IP is banned.

---

## 📂 Project Directory Structure

```text
sqlshield/
├── backend/            # FastAPI Server Core
│   ├── main.py         # Routing, IDS/WAF logic, and API handlers
│   ├── database.py     # SQLite schema, product seeding, and security log table
│   └── requirements.txt# Project dependencies
├── frontend/           # Presentation Layer
│   ├── index.html      # Primary Red Team / Vulnerability Demo
│   └── admin.html      # Blue Team Security Monitoring Dashboard
├── scanner.py          # Automated CLI tool for vulnerability testing
├── run.bat             # Automated installation and startup script
└── README.md           # Documentation
```

---

## 🚀 Quick Start Instructions

1.  **Automatic Run:** Simply run `run.bat` in the root directory.
2.  **Manual Setup:**
    ```bash
    pip install -r backend/requirements.txt
    cd backend
    uvicorn main:app --reload
    ```
3.  **Access:**
    -   **Application:** [http://localhost:8000/](http://localhost:8000/)
    -   **Dashboard:** [http://localhost:8000/admin](http://localhost:8000/admin)

---

## ⚠️ Disclaimer
This project is for **educational and research purposes only**. The techniques demonstrated (SQL Injection) should never be used on any system you do not have explicit, written permission to test. Using these techniques against external systems is illegal and unethical.

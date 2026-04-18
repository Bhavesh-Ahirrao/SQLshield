# SQLShield — SQL Injection Demo

A simple, self-contained web application designed to demonstrate the mechanics of SQL Injection (SQLi) vulnerabilities and how to prevent them. Built as a university cybersecurity mini project.

## Project Structure

- **Backend:** FastAPI (Python), SQLite
- **Frontend:** Pure HTML/CSS/JS (No frameworks)

## Prerequisites
- Python 3.8+

## How to Run Locally

1. **Install Dependencies**
   Navigate to the project directory and install the required Python packages:
   ```bash
   pip install -r backend/requirements.txt
   ```

2. **Start the Backend Server**
   Start the FastAPI server. The SQLite database will automatically create and populate itself on the first run.
   ```bash
   cd backend
   uvicorn main:app --reload
   ```
   The backend will run at `http://localhost:8000`.

3. **Open the Frontend**
   Simply open `frontend/index.html` directly in any modern web browser. No build steps or web servers are required for the frontend.

## Demonstration Guide

### 1. Normal Search
In both panels, search for common items like `Laptop` or `Monitor`. Both will return standard results correctly.

### 2. SQL Injection Attack
In the **Insecure Search** panel, enter the payload:
```sql
' OR 1=1 --
```
- **What happens:** The vulnerable backend directly concatenates this into the SQL query: `SELECT * FROM products WHERE is_hidden = 0 AND name LIKE '%' OR 1=1 --%'`. The `--` comments out the rest of the query, and `1=1` makes the condition universally true.
- **Result:** You will see a warning banner, and hidden "CLASSIFIED" products will be exposed.

### 3. The Secure Defense
In the **Secure Search** panel, enter the exact same payload:
```sql
' OR 1=1 --
```
- **What happens:** The secure backend uses parameterized queries. The database safely treats the payload purely as a search string, not as executable code.
- **Result:** No classified products are exposed. It will safely return 0 results since no product has that literal name.

## Deployment on Render (Backend)

1. Create a new Web Service on Render.
2. Connect your repository.
3. Set the Root Directory to `backend` (if applicable) or leave blank if deploying from root.
4. Build Command: `pip install -r backend/requirements.txt`
5. Start Command: `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT`
6. Once deployed, update the `API_URL` constant in `frontend/index.html` to point to your new Render URL.

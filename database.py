import sqlite3
import os

DB_PATH = os.path.join(os.getcwd(), "users.db")

def get_connection():
    """Get a fresh connection — safe for Streamlit's threading model"""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT,
            score REAL,
            ats REAL,
            role TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    return conn

def save_history(email, score, ats, role):
    conn = get_connection()
    conn.execute(
        "INSERT INTO history (email, score, ats, role) VALUES (?, ?, ?, ?)",
        (email, score, ats, role)
    )
    conn.commit()
    conn.close()

def get_history(email):
    conn = get_connection()
    rows = conn.execute(
        "SELECT role, score, ats, timestamp FROM history WHERE email=? ORDER BY timestamp DESC LIMIT 10",
        (email,)
    ).fetchall()
    conn.close()
    return rows
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "hotpot_menu.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn

def query_all(sql, params=()):
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()

def execute(sql, params=()):
    with get_connection() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid

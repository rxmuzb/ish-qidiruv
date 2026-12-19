"""Ma'lumotlar bazasi bilan ishlash (SQLite)."""
import os
import sqlite3

DB_PATH = os.environ.get("DB_PATH", "jobs.db")


def get_db():
    """Bazaga yangi ulanish ochadi."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Jadvallarni yaratadi (agar mavjud bo'lmasa)."""
    conn = get_db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE,
        password TEXT, skills TEXT DEFAULT '');
    CREATE TABLE IF NOT EXISTS jobs(
        id INTEGER PRIMARY KEY, title TEXT, company TEXT, city TEXT,
        category TEXT, salary TEXT, description TEXT, skills TEXT);
    CREATE TABLE IF NOT EXISTS applications(
        id INTEGER PRIMARY KEY, user_id INTEGER, job_id INTEGER,
        created TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(user_id, job_id));
    """)
    conn.commit()
    conn.close()


def query(sql, args=(), one=False):
    """SELECT so'rovini bajaradi. one=True bo'lsa bitta qator qaytaradi."""
    conn = get_db()
    try:
        rows = conn.execute(sql, args).fetchall()
    finally:
        conn.close()
    return (rows[0] if rows else None) if one else rows


def run(sql, args=()):
    """INSERT/UPDATE so'rovini bajaradi va oxirgi qator id sini qaytaradi."""
    conn = get_db()
    try:
        cur = conn.execute(sql, args)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()

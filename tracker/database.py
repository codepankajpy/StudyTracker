import sqlite3
from pathlib import Path
from uuid import uuid4
from datetime import datetime

DB_PATH = Path("data/study.db")

def create_session(name: str) -> str:
    session_id = str(uuid4())

    conn = get_db()

    conn.execute(
        """
        INSERT INTO sessions (
            id,
            name,
            started_at
        )
        VALUES (?, ?, ?)
        """,
        (
            session_id,
            name,
            datetime.now().isoformat()
        )
    )

    conn.commit()
    conn.close()

    return session_id

def end_session(session_id: str):
    conn = get_db()

    conn.execute(
        """
        UPDATE sessions
        SET ended_at = ?
        WHERE id = ?
        """,
        (
            datetime.now().isoformat(),
            session_id
        )
    )

    conn.commit()
    conn.close()

def insert_event(
    session_id: str,
    app_name: str,
    window_title: str,
    browser_url: str | None,
    screenshot_path: str
):
    conn = get_db()

    conn.execute(
        """
        INSERT INTO events (
            session_id,
            timestamp,
            app_name,
            window_title,
            browser_url,
            screenshot_path
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            session_id,
            datetime.now().isoformat(),
            app_name,
            window_title,
            browser_url,
            screenshot_path
        )
    )

    conn.commit()
    conn.close()

def get_latest_session():

    conn = get_db()

    row = conn.execute(
        """
        SELECT *
        FROM sessions
        ORDER BY started_at DESC
        LIMIT 1
        """
    ).fetchone()

    conn.close()

    return row

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        started_at TEXT NOT NULL,
        ended_at TEXT
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        app_name TEXT,
        window_title TEXT,
        browser_url TEXT,
        screenshot_path TEXT
    )
    """)

    conn.commit()
    conn.close()
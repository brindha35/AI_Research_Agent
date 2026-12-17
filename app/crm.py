
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sales_research.db"


def get_crm_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_crm_table():
    conn = get_crm_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS crm_activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prospect_id INTEGER NOT NULL,
                email_subject TEXT NOT NULL,
                body TEXT NOT NULL,
                sent_at TEXT NOT NULL,
                run_id TEXT NOT NULL,
                sender TEXT NOT NULL DEFAULT 'abc_solutions',
                UNIQUE(prospect_id, run_id)
            )
        """)

        columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(crm_activities)"
            ).fetchall()
        ]

        if "sender" not in columns:
            conn.execute("""
                ALTER TABLE crm_activities
                ADD COLUMN sender TEXT NOT NULL DEFAULT 'abc_solutions'
            """)

        conn.commit()

    finally:
        conn.close()


def log_crm_activity(
    prospect_id,
    email_subject,
    body,
    sent_at,
    run_id,
    sender="abc_solutions"
):
    conn = get_crm_connection()

    try:
        cursor = conn.execute("""
            INSERT OR IGNORE INTO crm_activities
            (prospect_id, email_subject, body, sent_at, run_id, sender)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            prospect_id,
            email_subject,
            body,
            sent_at,
            run_id,
            sender
        ))

        conn.commit()
        return cursor.rowcount == 1

    finally:
        conn.close()

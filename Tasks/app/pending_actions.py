
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sales_research.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_pending_actions():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pending_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            tool TEXT NOT NULL,
            args TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING',
            created_at TEXT NOT NULL,
            result TEXT
        )
    """)

    conn.commit()
    conn.close()


def create_pending_action(run_id, tool, args):
    conn = get_connection()
    cursor = conn.cursor()

    created_at = datetime.now(timezone.utc).isoformat()

    cursor.execute("""
        INSERT INTO pending_actions
        (run_id, tool, args, status, created_at)
        VALUES (?, ?, ?, 'PENDING', ?)
    """, (
        run_id,
        tool,
        json.dumps(args),
        created_at
    ))

    action_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return action_id


def get_pending_actions():
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM pending_actions
        ORDER BY id DESC
    """)

    rows = [dict(row) for row in cursor.fetchall()]

    conn.close()

    for row in rows:
        row["args"] = json.loads(row["args"])

    return rows


def get_pending_action(action_id):
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM pending_actions WHERE id = ?",
        (action_id,)
    )

    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None

    result = dict(row)
    result["args"] = json.loads(result["args"])

    return result


def update_pending_action(action_id, status, result=None):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE pending_actions
        SET status = ?, result = ?
        WHERE id = ? AND status = 'PENDING'
    """, (
        status,
        json.dumps(result),
        action_id
    ))

    updated = cursor.rowcount

    conn.commit()
    conn.close()

    return updated > 0

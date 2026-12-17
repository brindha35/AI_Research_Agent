
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sales_research.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_approval_table():
    conn = get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS approval_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                draft_id INTEGER NOT NULL,
                reviewer TEXT NOT NULL,
                decision TEXT NOT NULL,
                decision_time TEXT NOT NULL,
                reason TEXT,
                FOREIGN KEY (draft_id) REFERENCES email_drafts(id)
            )
        """)
        conn.commit()
    finally:
        conn.close()


def get_drafts():
    conn = get_connection()
    try:
        return conn.execute("""
            SELECT d.id, d.company, d.subject, d.subject_b,
                   d.body, d.status, r.research_notes
            FROM email_drafts d
            LEFT JOIN research r
                ON d.company = r.company AND d.run_id = r.run_id
            WHERE d.status = 'DRAFT'
        """).fetchall()
    finally:
        conn.close()


def get_draft(draft_id):
    conn = get_connection()
    try:
        return conn.execute("""
            SELECT d.id, d.company, d.subject, d.subject_b,
                   d.body, d.status, r.research_notes
            FROM email_drafts d
            LEFT JOIN research r
                ON d.company = r.company AND d.run_id = r.run_id
            WHERE d.id = ?
        """, (draft_id,)).fetchone()
    finally:
        conn.close()


def record_decision(draft_id, reviewer, decision, reason=None,
                    subject=None, body=None):

    if decision not in ("APPROVED", "REJECTED"):
        raise ValueError("Invalid decision")

    if not reviewer or not reviewer.strip():
        raise ValueError("Reviewer name is required")

    if decision == "REJECTED" and (not reason or not reason.strip()):
        raise ValueError("Rejection reason is required")

    if decision == "APPROVED" and subject is not None:
        if not body or not body.strip():
            raise ValueError("Email body is required")

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        draft = conn.execute("""
            SELECT status FROM email_drafts WHERE id = ?
        """, (draft_id,)).fetchone()

        if draft is None:
            raise ValueError("Draft not found")

        if draft["status"] != "DRAFT":
            raise ValueError("Only DRAFT emails can be reviewed")

        if decision == "APPROVED" and subject is not None:
            conn.execute("""
                UPDATE email_drafts
                SET subject = ?, body = ?, status = 'APPROVED'
                WHERE id = ?
            """, (subject, body, draft_id))
        else:
            conn.execute("""
                UPDATE email_drafts SET status = ? WHERE id = ?
            """, (decision, draft_id))

        conn.execute("""
            INSERT INTO approval_logs
            (draft_id, reviewer, decision, decision_time, reason)
            VALUES (?, ?, ?, ?, ?)
        """, (
            draft_id,
            reviewer.strip(),
            decision,
            datetime.now(timezone.utc).isoformat(),
            reason
        ))

        conn.commit()

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_rejected_drafts():
    conn = get_connection()
    try:
        return conn.execute("""
            SELECT d.id, d.company, d.subject, d.body,
                   a.reviewer, a.decision_time, a.reason
            FROM email_drafts d
            JOIN approval_logs a ON d.id = a.draft_id
            WHERE d.status = 'REJECTED'
              AND a.decision = 'REJECTED'
            ORDER BY a.decision_time DESC
        """).fetchall()
    finally:
        conn.close()


def mark_as_sent(draft_id):
    conn = get_connection()
    try:
        cursor = conn.execute("""
            UPDATE email_drafts
            SET status = 'SENT'
            WHERE id = ? AND status = 'APPROVED'
        """, (draft_id,))
        conn.commit()

        if cursor.rowcount == 0:
            raise ValueError("Only APPROVED emails can move to SENT")
    finally:
        conn.close()

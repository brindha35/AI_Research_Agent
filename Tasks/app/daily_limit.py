
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sales_research.db"

DAILY_EMAIL_LIMIT = 20


def check_daily_limit(sender):

    today = datetime.now(timezone.utc).date().isoformat()

    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.execute("""
            SELECT COUNT(*)
            FROM crm_activities
            WHERE sender = ?
            AND sent_at LIKE ?
        """, (sender, today + "%"))

        sent_count = cursor.fetchone()[0]

        print(f"Emails sent today by {sender}: {sent_count}")

        if sent_count >= DAILY_EMAIL_LIMIT:
            print("Daily email limit reached!")
            return False

        return True

    finally:
        conn.close()

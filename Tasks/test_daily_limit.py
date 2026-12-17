
import sqlite3
from datetime import datetime, timezone

from app.daily_limit import check_daily_limit
from app.crm import DB_PATH

sender = "abc_solutions"
test_run_id = "daily_limit_test"
today = datetime.now(timezone.utc).isoformat()

conn = sqlite3.connect(DB_PATH)

try:
    # Add 17 temporary records.
    for i in range(17):
        conn.execute("""
            INSERT INTO crm_activities
            (prospect_id, email_subject, body, sent_at, run_id, sender)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            90001 + i,
            "Test email",
            "Temporary test",
            today,
            test_run_id,
            sender
        ))

    conn.commit()

    # Existing 3 + temporary 17 = 20
    result = check_daily_limit(sender)

    if result is False:
        print("PASS: Daily limit of 20 is working!")
    else:
        print("FAIL: Daily limit is not working!")

finally:
    # Remove temporary test records.
    conn.execute(
        "DELETE FROM crm_activities WHERE run_id = ?",
        (test_run_id,)
    )
    conn.commit()
    conn.close()

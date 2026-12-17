
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SENT_EMAILS_FILE = BASE_DIR / "mock_sent_emails.txt"


def send_mock_email(prospect_id, subject, body, run_id):

    sent_at = datetime.now(timezone.utc).isoformat()

    email_record = f"""
----------------------------------------
MOCK EMAIL SENT
Prospect ID: {prospect_id}
Subject: {subject}
Body: {body}
Run ID: {run_id}
Sent At: {sent_at}
----------------------------------------
"""

    print(email_record)

    with open(SENT_EMAILS_FILE, "a", encoding="utf-8") as file:
        file.write(email_record)

    return sent_at

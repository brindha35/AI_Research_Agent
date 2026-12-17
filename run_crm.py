
from app.crm import initialize_crm_table, log_crm_activity, get_crm_connection
from app.mock_sender import send_mock_email
from app.daily_limit import check_daily_limit

SENDER = "abc_solutions"


def process_approved_emails():

    initialize_crm_table()

    conn = get_crm_connection()

    try:
        drafts = conn.execute("""
            SELECT id, run_id, subject, body
            FROM email_drafts
            WHERE status = 'APPROVED'
        """).fetchall()

    finally:
        conn.close()

    for draft in drafts:

        draft_id = draft["id"]
        run_id = draft["run_id"]
        subject = draft["subject"]
        body = draft["body"]

        prospect_id = draft_id

        conn = get_crm_connection()

        try:
            existing = conn.execute("""
                SELECT id FROM crm_activities
                WHERE prospect_id = ? AND run_id = ?
            """, (prospect_id, run_id)).fetchone()

        finally:
            conn.close()

        if existing:
            print(f"Already sent and logged: Draft {draft_id}")
            continue

        # Check daily sending limit
        if not check_daily_limit(SENDER):
            print(f"Sending blocked for Draft {draft_id}")
            continue

        sent_at = send_mock_email(
            prospect_id,
            subject,
            body,
            run_id
        )

        logged = log_crm_activity(
            prospect_id,
            subject,
            body,
            sent_at,
            run_id,
            SENDER
        )

        if logged:
            conn = get_crm_connection()

            try:
                conn.execute("""
                    UPDATE email_drafts
                    SET status = 'SENT'
                    WHERE id = ? AND status = 'APPROVED'
                """, (draft_id,))

                conn.commit()

            finally:
                conn.close()

            print(f"CRM activity logged for Draft {draft_id}")


if __name__ == "__main__":
    process_approved_emails()

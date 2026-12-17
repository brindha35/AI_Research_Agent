
import sqlite3
import json
import re
from pathlib import Path

RUN_ID = "run_2026_001"

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sales_research.db"


def generate_email(company, research_notes):

    notes_lower = research_notes.lower()

    if "company background" in notes_lower:
        personalisation = "Company background"
    elif "services" in notes_lower:
        personalisation = "services"
    else:
        personalisation = "business information"

    subject_a = f"Exploring Technology Collaboration with {company}"
    subject_b = (
        "An Introduction from ABC Solutions - "
        "Partnership Opportunities"
    )

    body = f"""Hello {company} Team,

I hope you are doing well.

I reviewed the available research notes about {company}, particularly the {personalisation} information.

At ABC Solutions, we help businesses improve productivity through technology solutions and automation.

I would welcome an opportunity to introduce our services and explore whether there may be an opportunity for collaboration.

Please let me know if you would be available for a brief discussion.

Best regards,
ABC Solutions"""

    return {
        "subject": subject_a,
        "subject_b": subject_b,
        "body": body,
        "personalisation_points": [personalisation]
    }


def validate_grounding(draft, research_notes):

    if not draft["body"].strip():
        return False, "Email body is empty"

    placeholder_patterns = [
        r"\[[^\]]+\]",
        r"\{[^}]+\}",
        r"your name",
        r"your company name"
    ]

    for pattern in placeholder_patterns:
        if re.search(pattern, draft["body"], re.IGNORECASE):
            return False, "Placeholder detected"

    for point in draft["personalisation_points"]:
        if point.lower() not in research_notes.lower():
            return False, "Unsupported personalisation"

    if "ABC Solutions" not in draft["body"]:
        return False, "Company pitch missing"

    return True, "Approved"


def main():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:

        cursor.execute("""
            SELECT company, research_notes
            FROM research
            WHERE run_id = ?
            AND status = 'researched'
        """, (RUN_ID,))

        prospects = cursor.fetchall()

        created = 0
        rejected = 0

        for company, research_notes in prospects:

            print(f"\nGenerating email for: {company}")

            draft = generate_email(company, research_notes)

            print("Subject A:", draft["subject"])
            print("Subject B:", draft["subject_b"])
            print("Personalisation:", draft["personalisation_points"])

            valid, message = validate_grounding(
                draft,
                research_notes
            )

            if not valid:
                print("Rejected:", message)
                rejected += 1
                continue

            cursor.execute("""
                DELETE FROM email_drafts
                WHERE run_id = ? AND company = ?
            """, (RUN_ID, company))

            cursor.execute("""
                INSERT INTO email_drafts
                (
                    run_id,
                    company,
                    subject,
                    subject_b,
                    body,
                    personalisation_points,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                RUN_ID,
                company,
                draft["subject"],
                draft["subject_b"],
                draft["body"],
                json.dumps(draft["personalisation_points"]),
                "DRAFT"
            ))

            conn.commit()

            print("Draft saved:", company)
            created += 1

        print("\n================================")
        print("Email drafts created:", created)
        print("Rejected:", rejected)
        print("Status: DRAFT")
        print("Run id:", RUN_ID)
        print("================================")

    except sqlite3.Error as error:
        conn.rollback()
        print("Database error:", error)

    finally:
        conn.close()


if __name__ == "__main__":
    main()

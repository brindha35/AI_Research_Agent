
import sqlite3
import csv

DB_NAME = "sales_research.db"
RUN_ID = "run_2026_001"

# Manual ratings for 5 sample emails
ratings = [
    ("Zoho", 2, 4, 5),
    ("Freshworks", 2, 4, 5),
    ("Infosys", 2, 4, 5),
    ("TCS", 2, 4, 5),
    ("Wipro", 2, 4, 5)
]


def save_evaluation():

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS email_evaluation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT,
            company TEXT,
            relevance INTEGER,
            tone INTEGER,
            accuracy INTEGER
        )
    """)

    conn.execute(
        "DELETE FROM email_evaluation WHERE run_id = ?",
        (RUN_ID,)
    )

    conn.executemany("""
        INSERT INTO email_evaluation
        (run_id, company, relevance, tone, accuracy)
        VALUES (?, ?, ?, ?, ?)
    """, [
        (RUN_ID, company, relevance, tone, accuracy)
        for company, relevance, tone, accuracy in ratings
    ])

    conn.commit()

    print("Manual evaluation saved successfully!")
    print("\nEvaluation Results:")

    rows = conn.execute("""
        SELECT company, relevance, tone, accuracy
        FROM email_evaluation
        WHERE run_id = ?
    """, (RUN_ID,)).fetchall()

    for row in rows:
        print(row)

    conn.close()


if __name__ == "__main__":
    save_evaluation()

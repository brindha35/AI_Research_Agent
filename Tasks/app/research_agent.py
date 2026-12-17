
import asyncio
import sqlite3
import json
import time

RUN_ID = "run_2026_001"

prospects = [
    "Zoho",
    "Freshworks",
    "Infosys",
    "TCS",
    "Wipro",
    "HCLTech",
    "Accenture",
    "Microsoft",
    "Google",
    "Unknown Company"
]

semaphore = asyncio.Semaphore(3)


# Audit logging
def log_audit(action, company, status):

    with open("audit_log.json", "a") as file:

        entry = {
            "run_id": RUN_ID,
            "action": action,
            "company": company,
            "status": status,
            "timestamp": time.time()
        }

        file.write(json.dumps(entry) + "\n")


# Mock web search
async def mock_web_search(company):

    await asyncio.sleep(1)

    if company == "Unknown Company":
        return None

    return (
        f"Research notes about {company}: "
        "Company background, services and business information."
    )


# Create database
def create_database():

    conn = sqlite3.connect("sales_research.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS research (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT,
            company TEXT,
            research_notes TEXT,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()

    log_audit("database_created", "all", "success")


# Save research
def save_research(company, notes, status):

    conn = sqlite3.connect("sales_research.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO research
        (run_id, company, research_notes, status)
        VALUES (?, ?, ?, ?)
    """, (RUN_ID, company, notes, status))

    conn.commit()
    conn.close()

    log_audit("database_saved", company, status)


# Research one prospect
async def research_prospect(company):

    async with semaphore:

        log_audit("research_started", company, "started")

        print("Researching:", company)

        result = await mock_web_search(company)

        if result:

            log_audit("research_completed", company, "success")
            print("Completed:", company)

        else:

            log_audit("research_failed", company, "no research")
            print("No research:", company)

        return result


# Main research workflow
async def run_research():

    create_database()

    start = time.time()

    results = await asyncio.gather(
        *[research_prospect(company) for company in prospects]
    )

    researched = 0
    no_research = 0

    for company, notes in zip(prospects, results):

        if notes:
            save_research(company, notes, "researched")
            researched += 1

        else:
            save_research(
                company,
                "No research available",
                "no research"
            )
            no_research += 1

    log_audit("research_run_completed", "all", "success")

    print("\n" + "=" * 40)
    print(f"Researched {researched}/{len(prospects)} prospects ({no_research} no result)")
    print("Run id:", RUN_ID)
    print("Time taken:", round(time.time() - start, 2), "seconds")
    print("=" * 40)


if __name__ == "__main__":
    asyncio.run(run_research())

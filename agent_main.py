
from app.agent_loop import agent_loop
from app.audit_logger import get_run


if __name__ == "__main__":

    tasks = ["zoho", "incomplete", "zoho"]

    run_ids = []

    for task in tasks:

        print("\n" + "=" * 50)
        print("RUNNING TASK:", task)
        print("=" * 50)

        run_id = agent_loop(task)
        run_ids.append(run_id)

    print("\n" + "=" * 50)
    print("VERIFYING AUDIT LOGS")
    print("=" * 50)

    for run_id in run_ids:
        records = get_run(run_id)
        print("Total logged steps:", len(records))

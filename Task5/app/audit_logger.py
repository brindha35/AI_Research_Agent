
import json
import os
from datetime import datetime, timezone
from uuid import uuid4

AUDIT_FILE = "data/audit_log.jsonl"


def log_event(
    run_id,
    step,
    thought,
    action,
    action_input,
    observation,
    tokens=0
):
    os.makedirs("data", exist_ok=True)

    event = {
        "run_id": run_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "thought": thought,
        "action": action,
        "action_input": action_input,
        "observation": observation,
        "tokens": tokens
    }

    with open(AUDIT_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")

    return event


def create_run_id():
    return str(uuid4())

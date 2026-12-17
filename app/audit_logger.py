
import json
import re
from datetime import datetime, timezone
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent.parent / "audit_log.jsonl"


def mask_sensitive(value):
    """Mask email addresses and API keys before logging."""

    if isinstance(value, dict):
        return {
            key: mask_sensitive(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [mask_sensitive(item) for item in value]

    if isinstance(value, str):
        # Mask email addresses
        value = re.sub(
            r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',
            '[EMAIL_MASKED]',
            value
        )

        # Mask common API key formats
        value = re.sub(
            r'(?i)(api[_-]?key|token|secret)\s*[:=]\s*["\']?[^"\'\s,]+',
            r'\1=[API_KEY_MASKED]',
            value
        )

        # Mask common sk- style API keys
        value = re.sub(
            r'\bsk-[A-Za-z0-9_-]{8,}\b',
            '[API_KEY_MASKED]',
            value
        )

    return value


def log_step(
    run_id,
    step,
    thought,
    action,
    action_input,
    observation,
    tokens=0
):
    """Save one agent step to the JSONL audit log."""

    entry = {
        "run_id": run_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "thought": mask_sensitive(thought),
        "action": mask_sensitive(action),
        "action_input": mask_sensitive(action_input),
        "observation": mask_sensitive(observation),
        "tokens": tokens
    }

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(entry) + "\n")

    return entry


def get_run(run_id):
    """Print all audit records for a run in step order."""

    if not LOG_FILE.exists():
        print("No audit log found.")
        return []

    records = []

    with open(LOG_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            entry = json.loads(line)

            if entry["run_id"] == run_id:
                records.append(entry)

    records.sort(key=lambda item: item["step"])

    if not records:
        print("No records found for run:", run_id)
        return []

    print(f"\nAUDIT TRAIL FOR RUN: {run_id}")

    for record in records:
        print(json.dumps(record, indent=2))

    return records

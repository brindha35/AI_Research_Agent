
from fastapi import FastAPI, HTTPException
from app.audit_logger import LOG_FILE
import json

app = FastAPI(title="Task5 Audit Log API")


@app.get("/runs/{run_id}")
def get_run_endpoint(run_id: str):

    if not LOG_FILE.exists():
        raise HTTPException(
            status_code=404,
            detail="Audit log not found"
        )

    records = []

    with open(LOG_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                entry = json.loads(line)

                if entry["run_id"] == run_id:
                    records.append(entry)

    records.sort(key=lambda item: item["step"])

    if not records:
        raise HTTPException(
            status_code=404,
            detail="Run not found"
        )

    return {
        "run_id": run_id,
        "total_steps": len(records),
        "steps": records
    }


from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel

from app.audit_logger import LOG_FILE
from app.pending_actions import (
    initialize_pending_actions,
    get_pending_actions,
    get_pending_action,
    update_pending_action
)
from app.tool_registry import TOOL_REGISTRY
from app.agent_loop import agent_loop, resume_agent
from app.rate_limiter import allow_request

import json


app = FastAPI(title="Task2 Pending Approval and Task5 Audit API")


class AgentRequest(BaseModel):
    task: str


@app.on_event("startup")
def startup():
    initialize_pending_actions()


@app.post("/agent/run")
def start_agent(
    request: AgentRequest,
    client_id: str = Header(default="default_user", alias="X-Client-ID")
):
    if not request.task.strip():
        raise HTTPException(
            status_code=400,
            detail="Task is required"
        )

    rate_result = allow_request(client_id)

    if not rate_result["allowed"]:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Maximum 5 agent runs per hour."
        )

    return agent_loop(request.task)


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


@app.get("/pending-actions")
def list_pending_actions():
    return get_pending_actions()


@app.post("/pending-actions/{action_id}/approve")
def approve_pending_action(action_id: int):

    action = get_pending_action(action_id)

    if action is None:
        raise HTTPException(
            status_code=404,
            detail="Pending action not found"
        )

    if action["status"] != "PENDING":
        raise HTTPException(
            status_code=400,
            detail=f"Action already {action['status']}"
        )

    tool_name = action["tool"]
    args = action["args"]

    if tool_name not in TOOL_REGISTRY:
        raise HTTPException(
            status_code=400,
            detail="Unknown tool"
        )

    tool = TOOL_REGISTRY[tool_name]

    if tool["risk"] != "DELETE_SEND":
        raise HTTPException(
            status_code=400,
            detail="This tool does not require approval"
        )

    try:
        result = tool["fn"](**args)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Tool execution failed: {error}"
        )

    updated = update_pending_action(
        action_id,
        "APPROVED",
        result
    )

    if not updated:
        raise HTTPException(
            status_code=409,
            detail="Action was already processed"
        )

    resume_result = resume_agent(
        action["run_id"],
        str(result)
    )

    return {
        "action_id": action_id,
        "status": "APPROVED",
        "tool_result": result,
        "agent": resume_result
    }


@app.post("/pending-actions/{action_id}/reject")
def reject_pending_action(action_id: int):

    action = get_pending_action(action_id)

    if action is None:
        raise HTTPException(
            status_code=404,
            detail="Pending action not found"
        )

    if action["status"] != "PENDING":
        raise HTTPException(
            status_code=400,
            detail=f"Action already {action['status']}"
        )

    rejection_message = "Email not sent (rejected by reviewer)"

    updated = update_pending_action(
        action_id,
        "REJECTED",
        rejection_message
    )

    if not updated:
        raise HTTPException(
            status_code=409,
            detail="Action was already processed"
        )

    resume_result = resume_agent(
        action["run_id"],
        rejection_message
    )

    return {
        "action_id": action_id,
        "status": "REJECTED",
        "message": rejection_message,
        "agent": resume_result
    }

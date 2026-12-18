
# Task 2 - Pending Action Approval Flow

## Overview

This task implements a Human-in-the-Loop approval workflow. The agent pauses before executing sensitive tools and waits for reviewer approval or rejection.

## Features

- Detects tools with DELETE_SEND risk.
- Creates pending actions in SQLite.
- Stores run ID, tool name, arguments, status and timestamp.
- Pauses the agent while approval is pending.
- Executes the tool after reviewer approval.
- Rejects the action without executing the tool.
- Resumes the agent after the reviewer decision.

## Database

Table: `pending_actions`

Columns:
- id
- run_id
- tool
- args
- status
- created_at
- result

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/agent/run` | Start an agent run |
| GET | `/pending-actions` | List pending actions |
| POST | `/pending-actions/{id}/approve` | Approve an action |
| POST | `/pending-actions/{id}/reject` | Reject an action |

## Approval Workflow

1. Agent receives a task.
2. Agent selects a sensitive tool.
3. A pending action is stored in SQLite.
4. Agent pauses and waits for approval.
5. Reviewer approves or rejects the action.
6. Approved actions execute the tool.
7. Rejected actions return: `Email not sent (rejected by reviewer)`.
8. Agent resumes or completes the workflow.

## Testing

Test command:

```powershell
python -m pytest -v
```

Test results:
- Risk classification tests: 8 passed.
- Pending approval tests: 4 passed.
- Total: 12 passed.

## Implementation Notes

The paused agent state is currently stored in the in-memory `PAUSED_RUNS` dictionary. Therefore, the API must remain running in the same process for approval and resume to work. Restarting the server loses paused agent state.

For production use, persistent agent state storage would be required.

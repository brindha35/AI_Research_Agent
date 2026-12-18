
import pytest
from fastapi.testclient import TestClient

from api import app
from app.pending_actions import (
    initialize_pending_actions,
    create_pending_action,
    get_pending_action
)


client = TestClient(app)


@pytest.fixture
def pending_email(request):
    initialize_pending_actions()

    # Start agent through API so paused state is stored
    # in the same process as the approval endpoint.
    response = client.post(
    "/agent/run",
    json={"task": "send email to customer"},
    headers={"X-Client-ID": f"pending_test_{request.node.name}"}
)

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "PENDING"

    return data["pending_action_id"]


def test_pending_action_created(pending_email):
    action = get_pending_action(pending_email)

    assert action is not None
    assert action["tool"] == "send_email"
    assert action["status"] == "PENDING"


def test_approve_pending_email(pending_email):
    response = client.post(
        f"/pending-actions/{pending_email}/approve"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "APPROVED"
    assert data["tool_result"] == "Email sent to a@x.com"
    assert data["agent"]["status"] == "COMPLETED"


def test_reject_pending_email(pending_email):
    response = client.post(
        f"/pending-actions/{pending_email}/reject"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "REJECTED"
    assert data["message"] == (
        "Email not sent (rejected by reviewer)"
    )
    assert data["agent"]["status"] == "COMPLETED"


def test_cannot_approve_rejected_action(pending_email):
    reject_response = client.post(
        f"/pending-actions/{pending_email}/reject"
    )

    assert reject_response.status_code == 200

    approve_response = client.post(
        f"/pending-actions/{pending_email}/approve"
    )

    assert approve_response.status_code == 400

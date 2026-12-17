
from unittest.mock import Mock, patch

from app.tool_registry import execute_tool, TOOL_REGISTRY


def test_all_tools_have_risk():
    for name, tool in TOOL_REGISTRY.items():
        assert tool["risk"] in ["READ", "WRITE", "DELETE_SEND"]


def test_read_tool_executes():
    result = execute_tool(
        "search_customer",
        {"customer_id": "101"}
    )
    assert result == "Customer found: 101"


def test_write_tool_executes():
    result = execute_tool(
        "update_phone",
        {"customer_id": "101", "phone": "9876543210"}
    )
    assert result == "Phone updated for customer 101"


def test_delete_send_tool_is_not_executed():
    result = execute_tool(
        "delete_customer",
        {"customer_id": "101"}
    )
    assert result == "Pending approval for tool: delete_customer"


def test_send_email_requires_approval():
    result = execute_tool(
        "send_email",
        {"to": "test@example.com", "body": "Hello"}
    )
    assert result == "Pending approval for tool: send_email"


def test_refund_requires_approval():
    result = execute_tool(
        "refund_payment",
        {"payment_id": "PAY101", "amount": "500"}
    )
    assert result == "Pending approval for tool: refund_payment"


def test_unknown_tool():
    result = execute_tool("unknown_tool", {})
    assert result == "Error: unknown tool"


def test_delete_customer_function_not_called_without_approval():
    mock_delete = Mock()

    with patch.dict(
        TOOL_REGISTRY["delete_customer"],
        {"fn": mock_delete}
    ):
        result = execute_tool(
            "delete_customer",
            {"customer_id": "101"}
        )

    assert result == "Pending approval for tool: delete_customer"
    mock_delete.assert_not_called()

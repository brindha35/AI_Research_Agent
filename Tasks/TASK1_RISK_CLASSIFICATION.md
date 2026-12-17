
# Task 1 - Risk Levels Classification

## Risk Classification Table

| Tool Name | Risk Level | Reason |
|---|---|---|
| search_customer | READ | Searches customer information |
| update_phone | WRITE | Updates customer phone number |
| delete_customer | DELETE_SEND | Deletes customer data |
| send_email | DELETE_SEND | Sends an external email |
| read_invoice | READ | Reads invoice information |
| create_ticket | WRITE | Creates a support ticket |
| refund_payment | DELETE_SEND | Processes a financial refund |
| export_report | WRITE | Exports a report |

## Execution Policy

- READ: Tools execute automatically.
- WRITE: Tools execute automatically with audit logging and notification.
- DELETE_SEND: Tools are not executed directly. Human approval is required.

## Security Principles

- Least privilege
- Risk-based tool execution
- Human-in-the-loop approval
- Policy enforcement

## Test Results

All 8 tests passed successfully.

Command:

python -m pytest app/test/test_tool_risks.py -v

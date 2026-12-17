
import ast
import operator


# Mock tool functions

def search_customer(customer_id):
    return f"Customer found: {customer_id}"


def update_phone(customer_id, phone):
    return f"Phone updated for customer {customer_id}"


def delete_customer(customer_id):
    return f"Customer deleted: {customer_id}"


def send_email(to, body):
    return f"Email sent to {to}"


def read_invoice(invoice_id):
    return f"Invoice read: {invoice_id}"


def create_ticket(customer_id, issue):
    return f"Ticket created for customer {customer_id}"


def refund_payment(payment_id, amount):
    return f"Refund processed: {payment_id}, amount: {amount}"


def export_report(report_name):
    return f"Report exported: {report_name}"


# Tool Registry

TOOL_REGISTRY = {
    "search_customer": {
        "fn": search_customer,
        "risk": "READ",
        "schema": {
            "name": "search_customer",
            "parameters": {
                "type": "object",
                "properties": {"customer_id": {"type": "string"}},
                "required": ["customer_id"]
            }
        }
    },
    "update_phone": {
        "fn": update_phone,
        "risk": "WRITE",
        "schema": {
            "name": "update_phone",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string"},
                    "phone": {"type": "string"}
                },
                "required": ["customer_id", "phone"]
            }
        }
    },
    "delete_customer": {
        "fn": delete_customer,
        "risk": "DELETE_SEND",
        "schema": {
            "name": "delete_customer",
            "parameters": {
                "type": "object",
                "properties": {"customer_id": {"type": "string"}},
                "required": ["customer_id"]
            }
        }
    },
    "send_email": {
        "fn": send_email,
        "risk": "DELETE_SEND",
        "schema": {
            "name": "send_email",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["to", "body"]
            }
        }
    },
    "read_invoice": {
        "fn": read_invoice,
        "risk": "READ",
        "schema": {
            "name": "read_invoice",
            "parameters": {
                "type": "object",
                "properties": {"invoice_id": {"type": "string"}},
                "required": ["invoice_id"]
            }
        }
    },
    "create_ticket": {
        "fn": create_ticket,
        "risk": "WRITE",
        "schema": {
            "name": "create_ticket",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string"},
                    "issue": {"type": "string"}
                },
                "required": ["customer_id", "issue"]
            }
        }
    },
    "refund_payment": {
        "fn": refund_payment,
        "risk": "DELETE_SEND",
        "schema": {
            "name": "refund_payment",
            "parameters": {
                "type": "object",
                "properties": {
                    "payment_id": {"type": "string"},
                    "amount": {"type": "string"}
                },
                "required": ["payment_id", "amount"]
            }
        }
    },
    "export_report": {
        "fn": export_report,
        "risk": "WRITE",
        "schema": {
            "name": "export_report",
            "parameters": {
                "type": "object",
                "properties": {"report_name": {"type": "string"}},
                "required": ["report_name"]
            }
        }
    }
}


def get_tool_schemas():
    return [tool["schema"] for tool in TOOL_REGISTRY.values()]


def execute_tool(name, args):

    if name not in TOOL_REGISTRY:
        return "Error: unknown tool"

    if not isinstance(args, dict):
        return "Error: arguments must be a dictionary"

    tool = TOOL_REGISTRY[name]
    required_args = tool["schema"]["parameters"]["required"]
    allowed_args = tool["schema"]["parameters"]["properties"]

    missing_args = [arg for arg in required_args if arg not in args]

    if missing_args:
        return f"Error: missing required arguments: {', '.join(missing_args)}"

    extra_args = [arg for arg in args if arg not in allowed_args]

    if extra_args:
        return f"Error: unexpected arguments: {', '.join(extra_args)}"

    for arg in required_args:
        if not isinstance(args[arg], str) or not args[arg].strip():
            return f"Error: {arg} must be a non-empty string"

    risk = tool["risk"]

    if risk == "DELETE_SEND":
        print(f"APPROVAL REQUIRED: {name}")
        return f"Pending approval for tool: {name}"

    try:
        result = tool["fn"](**args)

        if risk == "WRITE":
            print(f"WRITE ACTION LOG: {name} executed")
            print(f"NOTIFICATION: {name} completed successfully")

        return result

    except Exception as e:
        return f"Error executing tool: {e}"

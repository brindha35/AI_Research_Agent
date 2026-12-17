
import ast
import operator


# Mock tool functions

def search_company(name):
    return f"Company search completed for: {name}"


def get_weather(city):
    return f"Mock weather report for {city}: Sunny, 30°C"


# Safe calculator

def calculate(expression):

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        elif isinstance(node, ast.BinOp):
            op = allowed_operators.get(type(node.op))

            if op is None:
                raise ValueError("Operator not allowed")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent too large")

            return op(left, right)

        elif isinstance(node, ast.UnaryOp):
            op = allowed_operators.get(type(node.op))

            if op is None:
                raise ValueError("Operator not allowed")

            return op(evaluate(node.operand))

        else:
            raise ValueError("Invalid mathematical expression")

    try:
        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree.body)
        return result

    except Exception as e:
        return f"Calculation error: {e}"


# Mock email function

def send_email(to, body):
    return f"Mock email sent to {to}: {body}"


# Tool Registry

TOOL_REGISTRY = {

    "search_company": {
        "fn": search_company,
        "schema": {
            "name": "search_company",
            "description": "Search for a company",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"}
                },
                "required": ["name"]
            }
        },
        "requires_approval": False
    },

    "get_weather": {
        "fn": get_weather,
        "schema": {
            "name": "get_weather",
            "description": "Get mock weather information",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string"}
                },
                "required": ["city"]
            }
        },
        "requires_approval": False
    },

    "calculate": {
        "fn": calculate,
        "schema": {
            "name": "calculate",
            "description": "Perform safe mathematical calculations",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string"}
                },
                "required": ["expression"]
            }
        },
        "requires_approval": False
    },

    "send_email": {
        "fn": send_email,
        "schema": {
            "name": "send_email",
            "description": "Send an email (requires approval)",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["to", "body"]
            }
        },
        "requires_approval": True
    }
}


# Get schemas for LLM

def get_tool_schemas():
    return [
        tool["schema"]
        for tool in TOOL_REGISTRY.values()
    ]


# Execute tool with validation

def execute_tool(name, args):

    if name not in TOOL_REGISTRY:
        return "Error: unknown tool"

    if not isinstance(args, dict):
        return "Error: arguments must be a dictionary"

    tool = TOOL_REGISTRY[name]

    required_args = tool["schema"]["parameters"]["required"]

    missing_args = [
        arg for arg in required_args
        if arg not in args
    ]

    if missing_args:
        return f"Error: missing required arguments: {', '.join(missing_args)}"

    allowed_args = tool["schema"]["parameters"]["properties"]

    extra_args = [
        arg for arg in args
        if arg not in allowed_args
    ]

    if extra_args:
        return f"Error: unexpected arguments: {', '.join(extra_args)}"

    for arg in required_args:
        if not isinstance(args[arg], str) or not args[arg].strip():
            return f"Error: {arg} must be a non-empty string"

    if tool["requires_approval"]:
        return f"Approval required for tool: {name}"

    try:
        return tool["fn"](**args)
    except Exception as e:
        return f"Error executing tool: {e}"

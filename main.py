
from app.tool_registry import (
    TOOL_REGISTRY,
    get_tool_schemas,
    execute_tool
)


if __name__ == "__main__":

    print("Registered tools:")

    for name, tool in TOOL_REGISTRY.items():
        if tool["requires_approval"]:
            print(f"{name} (approval required)")
        else:
            print(name)

    print("\nLLM Tool Schemas:")
    print(get_tool_schemas())

    print("\nTool Execution Tests:")

    print(
        "Company:",
        execute_tool("search_company", {"name": "Google"})
    )

    print(
        "Weather:",
        execute_tool("get_weather", {"city": "Chennai"})
    )

    print(
        "Calculate:",
        execute_tool("calculate", {"expression": "10 + 20 * 2"})
    )

    print(
        "Email:",
        execute_tool(
            "send_email",
            {"to": "test@example.com", "body": "Hello"}
        )
    )

    print(
        "Unknown tool:",
        execute_tool("delete_all", {})
    )

    print(
        "Missing argument:",
        execute_tool("get_weather", {})
    )

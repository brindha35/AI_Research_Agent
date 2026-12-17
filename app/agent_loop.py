
import uuid
from app.tool_registry import execute_tool
from app.audit_logger import log_step


MAX_ITERATIONS = 8
MAX_RETRIES = 2


def llm(messages):
    """Mock LLM response."""

    task = messages["task"]
    step = messages["step"]

    if task == "zoho":

        if step == 0:
            return {
                "thought": "I need to find Zoho's employee count.",
                "action": "search_company",
                "args": {"name": "Zoho"}
            }

        elif step == 1:
            return {
                "thought": "Now I need to calculate 15% of 18000.",
                "action": "calculate",
                "args": {"expression": "18000*0.15"}
            }

        else:
            return {
                "final_answer": "15% of Zoho's employees is 2700."
            }

    else:
        return {
            "thought": "I need another step to complete this task.",
            "action": "get_weather",
            "args": {"city": "Chennai"}
        }


def agent_loop(task):

    run_id = str(uuid.uuid4())

    print("\nRun ID:", run_id)

    messages = {
        "task": task,
        "step": 0,
        "observations": []
    }

    iterations = 0
    retry_counts = {}

    while iterations < MAX_ITERATIONS:

        response = llm(messages)

        if "final_answer" in response:

            print("\nFinal answer:", response["final_answer"])

            log_step(
                run_id=run_id,
                step=iterations + 1,
                thought="Task completed.",
                action="final_answer",
                action_input={},
                observation=response["final_answer"],
                tokens=0
            )

            return run_id

        iterations += 1

        thought = response["thought"]
        tool_name = response["action"]
        args = response["args"]

        print(f"\nStep {iterations}:")
        print("Thought:", thought)
        print("Action:", tool_name, args)

        observation = execute_tool(tool_name, args)

        print("Observation:", observation)

        # Save every agent action and observation
        log_step(
            run_id=run_id,
            step=iterations,
            thought=thought,
            action=tool_name,
            action_input=args,
            observation=observation,
            tokens=0
        )

        # Retry handling
        if isinstance(observation, str) and observation.startswith("Error"):

            retry_counts[tool_name] = retry_counts.get(tool_name, 0)

            if retry_counts[tool_name] < MAX_RETRIES:

                retry_counts[tool_name] += 1

                messages["observations"].append({
                    "tool": tool_name,
                    "observation": observation
                })

                continue

            else:
                print("Maximum retries reached for", tool_name)
                return run_id

        # Terminal signal check
        if isinstance(observation, dict) and observation.get("terminal"):
            print("Agent stopped: Terminal signal received.")
            return run_id

        messages["observations"].append({
            "tool": tool_name,
            "observation": observation
        })

        messages["step"] += 1

    print("\nAgent stopped: Maximum iterations reached.")
    print("Total iterations:", iterations)

    return run_id

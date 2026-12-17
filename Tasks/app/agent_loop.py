
import uuid

from app.tool_registry import execute_tool
from app.audit_logger import log_step
from app.pending_actions import create_pending_action


MAX_ITERATIONS = 8
MAX_RETRIES = 2

# Stores paused agent runs until reviewer approval/rejection.
PAUSED_RUNS = {}


def llm(messages):
    """Mock LLM response for testing."""

    task = messages["task"].lower()
    step = messages["step"]

    if "send email" in task or "email" in task:

        if step == 0:
            return {
                "thought": "I need to send an email to the customer.",
                "action": "send_email",
                "args": {
                    "to": "a@x.com",
                    "body": "Your request has been received."
                }
            }

        return {
            "final_answer": "Email workflow completed."
        }

    return {
        "thought": "I need to search for the customer.",
        "action": "search_customer",
        "args": {"customer_id": "101"}
    }


def continue_agent(run_id, state):
    """Continue an agent run from its saved state."""

    messages = state["messages"]
    iterations = state["iterations"]
    retry_counts = state["retry_counts"]

    while iterations < MAX_ITERATIONS:

        response = llm(messages)

        if "final_answer" in response:

            log_step(
                run_id=run_id,
                step=iterations + 1,
                thought="Task completed.",
                action="final_answer",
                action_input={},
                observation=response["final_answer"],
                tokens=0
            )

            print("\nFinal answer:", response["final_answer"])

            return {
                "status": "COMPLETED",
                "run_id": run_id,
                "final_answer": response["final_answer"]
            }

        iterations += 1

        thought = response["thought"]
        tool_name = response["action"]
        args = response["args"]

        print(f"\nStep {iterations}:")
        print("Thought:", thought)
        print("Action:", tool_name, args)

        # Validate and execute READ/WRITE tools.
        observation = execute_tool(tool_name, args)

        # DELETE_SEND tools are blocked by execute_tool.
        if isinstance(observation, str) and observation.startswith(
            "Pending approval"
        ):

            action_id = create_pending_action(
                run_id=run_id,
                tool=tool_name,
                args=args
            )

            log_step(
                run_id=run_id,
                step=iterations,
                thought=thought,
                action=tool_name,
                action_input=args,
                observation=f"Waiting for approval. Action ID: {action_id}",
                tokens=0
            )

            state["iterations"] = iterations
            PAUSED_RUNS[run_id] = state

            return {
                "status": "PENDING",
                "run_id": run_id,
                "pending_action_id": action_id,
                "message": "Agent paused. Waiting for reviewer approval."
            }

        print("Observation:", observation)

        log_step(
            run_id=run_id,
            step=iterations,
            thought=thought,
            action=tool_name,
            action_input=args,
            observation=observation,
            tokens=0
        )

        if isinstance(observation, str) and observation.startswith("Error"):

            retry_counts[tool_name] = retry_counts.get(tool_name, 0)

            if retry_counts[tool_name] < MAX_RETRIES:
                retry_counts[tool_name] += 1
                messages["observations"].append({
                    "tool": tool_name,
                    "observation": observation
                })
                continue

            return {
                "status": "FAILED",
                "run_id": run_id,
                "message": f"Maximum retries reached for {tool_name}"
            }

        if isinstance(observation, dict) and observation.get("terminal"):
            return {
                "status": "STOPPED",
                "run_id": run_id,
                "message": "Terminal signal received."
            }

        messages["observations"].append({
            "tool": tool_name,
            "observation": observation
        })

        messages["step"] += 1

    return {
        "status": "STOPPED",
        "run_id": run_id,
        "message": "Maximum iterations reached."
    }


def agent_loop(task):
    """Start a new agent run."""

    run_id = str(uuid.uuid4())

    print("\nRun ID:", run_id)

    state = {
        "messages": {
            "task": task,
            "step": 0,
            "observations": []
        },
        "iterations": 0,
        "retry_counts": {}
    }

    return continue_agent(run_id, state)


def resume_agent(run_id, observation):
    """Resume an agent after reviewer approval or rejection."""

    state = PAUSED_RUNS.pop(run_id, None)

    if state is None:
        return {
            "status": "ERROR",
            "message": "Paused agent run not found."
        }

    state["messages"]["observations"].append({
        "tool": "reviewer_decision",
        "observation": observation
    })

    state["messages"]["step"] += 1

    if observation == "Email not sent (rejected by reviewer)":
        log_step(
            run_id=run_id,
            step=state["iterations"] + 1,
            thought="Reviewer rejected the email.",
            action="final_answer",
            action_input={},
            observation=observation,
            tokens=0
        )

        return {
            "status": "COMPLETED",
            "run_id": run_id,
            "final_answer": observation
        }

    return continue_agent(run_id, state)

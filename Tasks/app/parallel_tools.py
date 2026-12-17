
import asyncio
import random
import time

audit_log = []

# Three asynchronous mock tools
async def tool_1():
    await asyncio.sleep(1)
    return "Tool 1 completed successfully"


async def tool_2():
    await asyncio.sleep(1)

    if random.random() < 0.5:
        raise TimeoutError("timeout")

    return "Tool 2 completed successfully"


async def tool_3():
    await asyncio.sleep(1)
    return "Tool 3 completed successfully"


TOOLS = {
    "tool_1": tool_1,
    "tool_2": tool_2,
    "tool_3": tool_3
}


# Mock LLM receives observation and decides next action
def llm_decision(observation, retry_count):

    print("Observation received by LLM:", observation)

    if retry_count < 2:
        return "retry"

    return "stop"


# Execute tool with maximum 2 retries

async def execute_with_recovery(name, initial_observation):

    max_retries = 2
    observation = initial_observation

    for retry_count in range(max_retries + 1):

        decision = llm_decision(observation, retry_count)

        if decision == "stop":
            print("LLM decision: Stop")
            return observation

        print(f"LLM decision: Retry {retry_count + 1}")

        attempt = retry_count + 2
        start = time.time()

        try:
            result = await TOOLS[name]()

            audit_log.append({
                "tool": name,
                "status": "success",
                "attempt": attempt,
                "observation": result,
                "duration": round(time.time() - start, 2)
            })

            return result

        except Exception as error:

            observation = f"{name} failed: {error}"

            audit_log.append({
                "tool": name,
                "status": "error",
                "attempt": attempt,
                "observation": observation,
                "duration": round(time.time() - start, 2)
            })

    return observation

# Sequential timing
async def sequential_execution():

    start = time.time()

    await tool_1()
    await tool_2()
    await tool_3()

    return round(time.time() - start, 2)


# Stable timing comparison
async def sequential_timing():

    start = time.time()

    await asyncio.gather(
        tool_1(),
        tool_2_stable(),
        tool_3()
    )

    return round(time.time() - start, 2)


async def tool_2_stable():
    await asyncio.sleep(1)
    return "Tool 2 completed successfully"


# Parallel execution and error recovery
async def parallel_with_recovery():

    start = time.time()

    results = await asyncio.gather(
        *[TOOLS[name]() for name in TOOLS],
        return_exceptions=True
    )

    for name, result in zip(TOOLS, results):

        if isinstance(result, Exception):

            observation = f"{name} failed: {result}"

            audit_log.append({
                "tool": name,
                "status": "error",
                "attempt": 1,
                "observation": observation,
                "duration": 1.0
            })

            print(observation)

            retry_result = await execute_with_recovery(name, observation)

            print("Final retry result:", retry_result)

        else:

            print(result)

            audit_log.append({
                "tool": name,
                "status": "success",
                "attempt": 1,
                "observation": result,
                "duration": 1.0
            })

    return round(time.time() - start, 2)


async def main():

    print("=" * 50)
    print("PARALLEL EXECUTION AND ERROR RECOVERY")
    print("=" * 50)

    # Stable timing comparison
    start = time.time()

    await tool_1()
    await tool_2_stable()
    await tool_3()

    sequential_time = round(time.time() - start, 2)

    start = time.time()

    await asyncio.gather(
        tool_1(),
        tool_2_stable(),
        tool_3()
    )

    parallel_time = round(time.time() - start, 2)

    print(f"\nSequential: {sequential_time} s")
    print(f"Parallel: {parallel_time} s")

    print("\n" + "=" * 50)
    print("ERROR RECOVERY TEST")
    print("=" * 50)

    await parallel_with_recovery()

    print("\n" + "=" * 50)
    print("AUDIT LOG")
    print("=" * 50)

    for entry in audit_log:
        print(entry)


if __name__ == "__main__":
    asyncio.run(main())


import asyncio
import random
import time


# Audit log
audit_log = []


# Mock async tools
async def tool_1():
    await asyncio.sleep(1)
    return "Tool 1 completed successfully"


async def tool_2():
    await asyncio.sleep(1)

    # Random failure
    if random.random() < 0.5:
        raise TimeoutError("timeout")

    return "Tool 2 completed successfully"


async def tool_3():
    await asyncio.sleep(1)
    return "Tool 3 completed successfully"


tools = {
    "tool_1": tool_1,
    "tool_2": tool_2,
    "tool_3": tool_3
}


# Retry limit = 2
async def execute_tool(tool_name, max_retries=2):

    for attempt in range(max_retries + 1):

        start = time.time()

        try:
            result = await tools[tool_name]()

            audit_log.append({
                "tool": tool_name,
                "status": "success",
                "attempt": attempt + 1,
                "observation": result,
                "duration": round(time.time() - start, 2)
            })

            return result

        except Exception as error:

            observation = f"{tool_name} failed: {error}"

            audit_log.append({
                "tool": tool_name,
                "status": "error",
                "attempt": attempt + 1,
                "observation": observation,
                "duration": round(time.time() - start, 2)
            })

            print(f"Observation sent to LLM: {observation}")

            if attempt < max_retries:
                print(f"Retry {attempt + 1} for {tool_name}")
            else:
                return observation


# Sequential execution
async def sequential_execution():
    start = time.time()

    results = []

    for name in tools:
        results.append(await execute_tool(name))

    return round(time.time() - start, 2), results


# Parallel execution
async def parallel_execution():
    start = time.time()

    results = await asyncio.gather(
        *[execute_tool(name) for name in tools],
        return_exceptions=True
    )

    return round(time.time() - start, 2), results


async def main():

    print("=" * 50)
    print("SEQUENTIAL EXECUTION")
    print("=" * 50)

    sequential_time, _ = await sequential_execution()

    print(f"Sequential: {sequential_time} s")

    print("\n" + "=" * 50)
    print("PARALLEL EXECUTION")
    print("=" * 50)

    parallel_time, results = await parallel_execution()

    print(f"Parallel: {parallel_time} s")

    print("\nResults:")
    for result in results:
        print(result)

    print("\n" + "=" * 50)
    print("AUDIT LOG")
    print("=" * 50)

    for entry in audit_log:
        print(entry)


if __name__ == "__main__":
    asyncio.run(main())

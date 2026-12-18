
import time
from collections import defaultdict, deque

MAX_RUNS = 5
TIME_WINDOW = 60

user_requests = defaultdict(deque)


def check_rate_limit(user_id):
    current_time = time.time()

    requests = user_requests[user_id]

    # Remove expired requests
    while requests and current_time - requests[0] > TIME_WINDOW:
        requests.popleft()

    if len(requests) >= MAX_RUNS:
        return False, "Rate limit exceeded. Try again later."

    requests.append(current_time)

    return True, "Request allowed"

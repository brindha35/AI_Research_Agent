
import sqlite3

from Tasks.app.rate_limiter import (
    allow_request,
    DB_PATH,
    get_connection
)


def test_rate_limit():

    client = "test_user"

    # Initialize database and table first
    conn = get_connection()

    try:
        conn.execute(
            "DELETE FROM request_history WHERE client_id = ?",
            (client,)
        )
        conn.commit()
    finally:
        conn.close()

    print("\n========== RATE LIMITING TESTING ==========\n")

    for i in range(1, 7):
        result = allow_request(client)

        if result["allowed"]:
            print(f"Request {i} -> Allowed (200 OK)")
        else:
            print(f"Request {i} -> Blocked (429 Too Many Requests)")

        if i <= 5:
            assert result["allowed"] is True
        else:
            assert result["allowed"] is False
            assert result["status_code"] == 429


def test_database_persistence():

    client = "persistence_user"

    result = allow_request(client)

    assert result["allowed"] is True

    conn = get_connection()

    try:
        cursor = conn.execute(
            "SELECT COUNT(*) FROM request_history WHERE client_id = ?",
            (client,)
        )

        count = cursor.fetchone()[0]
        assert count >= 1
    finally:
        conn.close()

    print("SQLite persistence -> Verified")


if __name__ == "__main__":
    test_rate_limit()
    test_database_persistence()

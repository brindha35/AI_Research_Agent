
import sqlite3
import logging
from pathlib import Path
from datetime import datetime, timedelta, timezone
from threading import Lock

logger = logging.getLogger(__name__)

MAX_REQUESTS = 5
TIME_WINDOW = 3600

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "rate_limit.db"

lock = Lock()


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS request_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_client_timestamp
        ON request_history(client_id, timestamp)
    """)
    return conn


def allow_request(client_id):

    current_time = datetime.now(timezone.utc)
    cutoff_time = current_time - timedelta(seconds=TIME_WINDOW)

    with lock:
        conn = get_connection()

        try:
            conn.execute("BEGIN IMMEDIATE")

            # Remove expired requests for this user
            conn.execute(
                "DELETE FROM request_history WHERE client_id = ? AND timestamp <= ?",
                (client_id, cutoff_time.isoformat())
            )

            cursor = conn.execute(
                """
                SELECT COUNT(*) FROM request_history
                WHERE client_id = ? AND timestamp > ?
                """,
                (client_id, cutoff_time.isoformat())
            )

            request_count = cursor.fetchone()[0]

            if request_count >= MAX_REQUESTS:
                conn.commit()

                logger.warning(
                    "Rate limit exceeded for client %s",
                    client_id
                )

                return {
                    "allowed": False,
                    "status_code": 429,
                    "reason": "Too Many Requests"
                }

            conn.execute(
                """
                INSERT INTO request_history (client_id, timestamp)
                VALUES (?, ?)
                """,
                (client_id, current_time.isoformat())
            )

            conn.commit()

            return {
                "allowed": True,
                "status_code": 200,
                "reason": "Request allowed"
            }

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

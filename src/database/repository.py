
from src.database.connection import get_db_connection


def save_call(call_result: dict):
    """
    Save call details and detected violations
    in a single database transaction.
    """

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:

            # Save call details
            cursor.execute(
                """
                INSERT INTO calls (
                    call_id,
                    agent_id,
                    status,
                    total_violations,
                    review_required
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    call_result["call_id"],
                    call_result["agent_id"],
                    call_result["status"],
                    call_result["total_violations"],
                    call_result["review_required"],
                ),
            )

            # Save individual violations
            for finding in call_result["findings"]:
                cursor.execute(
                    """
                    INSERT INTO violations (
                        call_id,
                        category,
                        severity,
                        evidence,
                        confidence,
                        detection_method,
                        review_required
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        call_result["call_id"],
                        finding["category"],
                        finding["severity"],
                        finding["evidence"],
                        finding["confidence"],
                        finding["detection_method"],
                        finding["review_required"],
                    ),
                )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

from psycopg.rows import dict_row

def get_recent_calls(limit: int = 100):
    """Retrieve the most recent calls from PostgreSQL."""

    limit = max(1, min(limit, 1000))

    with get_db_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT *
                FROM calls
                ORDER BY created_at DESC
                LIMIT %s
                """,
                (limit,)
            )

            return cursor.fetchall()


def get_call_violations(call_id: str):
    """Retrieve all violations associated with a call."""

    with get_db_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT *
                FROM violations
                WHERE call_id = %s
                ORDER BY created_at DESC
                """,
                (call_id,)
            )

            return cursor.fetchall()


def get_dashboard_stats():
    """Retrieve summary statistics for the dashboard."""

    with get_db_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT
                    COUNT(*) AS total_calls,
                    COUNT(*) FILTER (
                        WHERE status = 'flagged'
                    ) AS flagged_calls,
                    COALESCE(SUM(total_violations), 0)
                        AS total_violations,
                    COUNT(*) FILTER (
                        WHERE review_required = TRUE
                    ) AS calls_requiring_review
                FROM calls
                """
            )

            return cursor.fetchone()

"""SyncJob: records the progress of one profile sync.

OWNER: Mustafa H. (data layer).      Stories: US-01, US-10 (retry a failed sync)

A job moves through the states of the Part A state machine:
    Queued -> Fetching -> Saving -> Completed
    (or Failed at any point, later Stale when the cache gets old)
"""

from app.database import get_connection, now_text

# The only allowed values for a job's status (from the Part A state machine).
VALID_STATUSES = ["Queued", "Fetching", "Saving", "Completed", "Failed", "Stale"]


def create_job(username, platform):
    """Create a new job with status "Queued". Returns the job as a dictionary."""
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO sync_jobs (username, platform, status, started_at, updated_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (username.lower(), platform, "Queued", now_text(), now_text()),
    )
    new_id = cursor.lastrowid  # the database gave the new row this number
    conn.commit()
    conn.close()
    return find_job(new_id)


def find_job(job_id):
    """Return the job as a dictionary, or None if there is no job with that id."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM sync_jobs WHERE id = ?", (job_id,)).fetchone()
    conn.close()

    if row is None:
        return None
    return dict(row)


def update_status(job_id, status, error_message=None):
    """Change a job's status. Returns the updated job as a dictionary.

    Raises ValueError("Invalid status: ...") if `status` is not in VALID_STATUSES.
    """
    # Check the status FIRST, before touching the database.
    if status not in VALID_STATUSES:
        raise ValueError("Invalid status: " + status)

    conn = get_connection()
    conn.execute(
        "UPDATE sync_jobs SET status = ?, error_message = ?, updated_at = ? WHERE id = ?",
        (status, error_message, now_text(), job_id),
    )
    conn.commit()
    conn.close()
    return find_job(job_id)

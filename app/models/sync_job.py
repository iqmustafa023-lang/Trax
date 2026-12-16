"""SyncJob: records the progress of one profile sync.

OWNER: Mustafa H. (data layer).      Stories: US-01, US-10 (retry a failed sync)

TODO for Mustafa H.: write the three functions below, same pattern as player_profile.py.

A job moves through the states of the Part A state machine:
    Queued -> Fetching -> Saving -> Completed
    (or Failed at any point, later Stale when the cache gets old)
"""

from app.database import get_connection, now_text  # noqa: F401  (you will use them)

# The only allowed values for a job's status (from the Part A state machine).
VALID_STATUSES = ["Queued", "Fetching", "Saving", "Completed", "Failed", "Stale"]


def create_job(username, platform):
    """Create a new job with status "Queued". Returns the job as a dictionary.

    HINT:
      1. INSERT INTO sync_jobs (username, platform, status, started_at, updated_at)
         with status "Queued" and now_text() for both times.
      2. The new job's id is   cursor.lastrowid   (store the result of conn.execute(...)
         in a variable called cursor and read cursor.lastrowid before closing).
      3. Commit, close, then return find_job(new_id).
    """
    raise NotImplementedError("TODO (Mustafa H.): write create_job - see the HINT above")


def find_job(job_id):
    """Return the job as a dictionary, or None if there is no job with that id.

    HINT: SELECT * FROM sync_jobs WHERE id = ?  then .fetchone(), like find_cached().
    """
    raise NotImplementedError("TODO (Mustafa H.): write find_job - see the HINT above")


def update_status(job_id, status, error_message=None):
    """Change a job's status. Returns the updated job as a dictionary.

    If `status` is not in VALID_STATUSES, raise:
        ValueError("Invalid status: " + status)

    HINT:
      1. Check the status FIRST (before opening the database).
      2. UPDATE sync_jobs SET status = ?, error_message = ?, updated_at = ? WHERE id = ?
      3. Commit, close, return find_job(job_id).
    """
    raise NotImplementedError("TODO (Mustafa H.): write update_status - see the HINT above")

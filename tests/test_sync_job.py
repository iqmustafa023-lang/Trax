"""Tests for app/models/sync_job.py     OWNER: Mustafa H.

Same rules as tests/test_match_record.py:
delete the `pytestmark` line (and `import pytest`) once sync_job.py is written.
"""

import pytest

from app.models import sync_job

pytestmark = pytest.mark.skip(reason="TODO (Mustafa H.): delete when sync_job.py is done")


# ---- FINISHED EXAMPLE --------------------------------------------------------
def test_new_job_starts_as_queued(fresh_database):
    job = sync_job.create_job("alice", "lichess")

    assert job["status"] == "Queued"
    assert job["username"] == "alice"


# ---- TODO: Mustafa H. writes these 4 --------------------------------------------
# 1. test_update_status_changes_the_status
#      create a job, call update_status(job["id"], "Completed")
#      -> the returned job must have status "Completed"
#
# 2. test_update_status_rejects_an_invalid_status      (an ERROR test)
#      with pytest.raises(ValueError):
#          sync_job.update_status(job["id"], "Banana")
#
# 3. test_find_job_returns_none_for_unknown_id
#      sync_job.find_job(9999) must be None
#
# 4. test_failed_job_keeps_its_error_message
#      update_status(job["id"], "Failed", "API timeout")
#      -> the returned job["error_message"] must be "API timeout"

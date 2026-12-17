"""Extra tests for app/models/sync_job.py.  TEST PARTNER: Hassan.
(Written by Hassan about Mustafa H.'s module.)"""

import pytest

from app.models import sync_job


def test_new_job_starts_as_queued(fresh_database):
    job = sync_job.create_job("alice", "lichess")

    assert job["status"] == "Queued"


def test_failed_job_keeps_its_error_message(fresh_database):
    job = sync_job.create_job("alice", "lichess")

    sync_job.update_status(job["id"], "Failed", "website down")

    assert sync_job.find_job(job["id"])["error_message"] == "website down"


def test_find_job_unknown_id_returns_none(fresh_database):
    assert sync_job.find_job(12345) is None


def test_invalid_status_does_not_change_the_job(fresh_database):
    job = sync_job.create_job("alice", "lichess")

    with pytest.raises(ValueError):
        sync_job.update_status(job["id"], "Banana")

    assert sync_job.find_job(job["id"])["status"] == "Queued"

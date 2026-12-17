"""Tests for app/models/sync_job.py     OWNER: Mustafa H.

Every test gets its own empty database from the `fresh_database` fixture.
"""

import pytest

from app.models import sync_job


def test_new_job_starts_as_queued(fresh_database):
    job = sync_job.create_job("alice", "lichess")

    assert job["status"] == "Queued"
    assert job["username"] == "alice"


def test_update_status_changes_the_status(fresh_database):
    job = sync_job.create_job("alice", "lichess")

    updated = sync_job.update_status(job["id"], "Completed")

    assert updated["status"] == "Completed"


def test_update_status_rejects_an_invalid_status(fresh_database):
    job = sync_job.create_job("alice", "lichess")

    with pytest.raises(ValueError):
        sync_job.update_status(job["id"], "Banana")


def test_find_job_returns_none_for_unknown_id(fresh_database):
    assert sync_job.find_job(9999) is None


def test_failed_job_keeps_its_error_message(fresh_database):
    job = sync_job.create_job("alice", "lichess")

    updated = sync_job.update_status(job["id"], "Failed", "API timeout")

    assert updated["status"] == "Failed"
    assert updated["error_message"] == "API timeout"


@pytest.mark.parametrize("status", ["Fetching", "Saving", "Completed", "Failed", "Stale"])
def test_every_valid_status_can_be_set(fresh_database, status):
    job = sync_job.create_job("alice", "lichess")

    assert sync_job.update_status(job["id"], status)["status"] == status

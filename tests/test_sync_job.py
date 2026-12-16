"""Tests for app/models/sync_job.py     OWNER: Mustafa H."""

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

    assert updated["error_message"] == "API timeout"


@pytest.mark.parametrize("status", sync_job.VALID_STATUSES)
def test_update_status_accepts_every_valid_status(fresh_database, status):
    job = sync_job.create_job("alice", "lichess")

    updated = sync_job.update_status(job["id"], status)

    assert updated["status"] == status


def test_find_job_returns_the_job_that_was_created(fresh_database):
    job = sync_job.create_job("alice", "chesscom")

    found = sync_job.find_job(job["id"])

    assert found["platform"] == "chesscom"
    assert found["error_message"] is None

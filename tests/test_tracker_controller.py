"""Tests for controllers/tracker_controller.py. OWNER: Mustafa M.

The website calls are replaced by fakes (monkeypatch), so no internet is needed.
"""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.controllers import tracker_controller
from app.main import app
from app.models import match_record, player_profile, sync_job
from app.services import chess_api_client

PROFILE = {
    "username": "alice", "platform": "lichess",
    "bullet_elo": 1700, "blitz_elo": 1850, "rapid_elo": None,
    "wins": 10, "losses": 5, "draws": 2,
}
MATCH = {
    "game_id": "g1", "white": "alice", "black": "bob", "result": "win",
    "time_class": "blitz", "played_at": "2026-12-01T10:00:00+00:00",
    "pgn": "1. e4 e5", "eco_code": "C20", "player_rating": 1850,
}


@pytest.fixture
def client(fresh_database):
    return TestClient(app)


def fake_fetch_ok(monkeypatch, calls=None):
    def fake(username, platform):
        if calls is not None:
            calls.append(username)
        return {"profile": dict(PROFILE), "matches": [dict(MATCH)]}
    monkeypatch.setattr(chess_api_client, "fetch_stats", fake)


def fake_fetch_error(monkeypatch, error):
    def fake(username, platform):
        raise error
    monkeypatch.setattr(chess_api_client, "fetch_stats", fake)


def old_profile():
    """Save a profile and make it look 3 days old."""
    from app.database import get_connection
    player_profile.save_profile(PROFILE)
    old = (datetime.now(timezone.utc) - timedelta(days=3)).isoformat()
    conn = get_connection()
    conn.execute("UPDATE profiles SET last_synced_at = ?", (old,))
    conn.commit()
    conn.close()


def test_is_stale_true_for_old_and_false_for_new():
    now = datetime.now(timezone.utc)
    assert tracker_controller.is_stale({"last_synced_at": now.isoformat()}) is False
    old = (now - timedelta(hours=48)).isoformat()
    assert tracker_controller.is_stale({"last_synced_at": old}) is True


def test_search_new_player_fetches_and_shows_profile_and_games(client, monkeypatch):
    fake_fetch_ok(monkeypatch)

    response = client.get("/search?username=Alice&platform=lichess")

    assert response.status_code == 200
    assert "1850" in response.text
    assert "bob" in response.text
    assert player_profile.find_cached("alice", "lichess") is not None


def test_search_uses_cache_when_fresh(client, monkeypatch):
    calls = []
    fake_fetch_ok(monkeypatch, calls)

    client.get("/search?username=alice&platform=lichess")
    client.get("/search?username=alice&platform=lichess")

    assert calls == ["alice"]  # the website was asked only once


def test_search_refresh_asks_the_website_again(client, monkeypatch):
    calls = []
    fake_fetch_ok(monkeypatch, calls)

    client.get("/search?username=alice&platform=lichess")
    client.get("/search?username=alice&platform=lichess&refresh=1")

    assert calls == ["alice", "alice"]


def test_search_unknown_player_shows_404_message(client, monkeypatch):
    fake_fetch_error(monkeypatch, chess_api_client.PlayerNotFoundError("x"))

    response = client.get("/search?username=nobody&platform=lichess")

    assert response.status_code == 404
    assert "No player called" in response.text


def test_search_api_down_without_cache_shows_503(client, monkeypatch):
    fake_fetch_error(monkeypatch, chess_api_client.ApiUnavailableError("down"))

    response = client.get("/search?username=alice&platform=lichess")

    assert response.status_code == 503
    assert "not answering" in response.text


def test_search_api_down_with_cache_shows_stale_banner(client, monkeypatch):
    old_profile()
    fake_fetch_error(monkeypatch, chess_api_client.ApiUnavailableError("down"))

    response = client.get("/search?username=alice&platform=lichess")

    assert response.status_code == 200
    assert "saved data" in response.text
    assert "1850" in response.text


def test_failed_sync_is_recorded_as_failed_job(client, monkeypatch):
    fake_fetch_error(monkeypatch, chess_api_client.ApiUnavailableError("down"))

    client.get("/search?username=alice&platform=lichess")

    assert sync_job.find_job(1)["status"] == "Failed"


def test_successful_sync_is_recorded_as_completed_job(client, monkeypatch):
    fake_fetch_ok(monkeypatch)

    client.get("/search?username=alice&platform=lichess")

    assert sync_job.find_job(1)["status"] == "Completed"
    assert len(match_record.find_matches("alice", "lichess")) == 1


def test_search_empty_username_or_bad_platform_is_rejected(client):
    assert client.get("/search?username=&platform=lichess").status_code == 400
    assert client.get("/search?username=alice&platform=myspace").status_code == 400


def test_search_page_without_any_parameters_just_shows_the_form(client):
    response = client.get("/search")

    assert response.status_code == 200
    assert "Search a player" in response.text
    assert "Please type a username" not in response.text

"""Tests for app/controllers/compare_controller.py     OWNER: Hassan

The first tests check the two small helper functions (no database, no pages).
The last tests load the real pages with FastAPI's TestClient; they replace the
database lookups with fake ones (monkeypatch) so they depend on nobody else's code.
"""

import pytest
from fastapi.testclient import TestClient

from app.controllers import compare_controller
from app.main import app

client = TestClient(app)

ALICE = {"username": "alice", "platform": "lichess", "bullet_elo": 1700,
         "blitz_elo": 1850, "rapid_elo": None, "wins": 60, "losses": 30, "draws": 10}
BOB = {"username": "bob", "platform": "lichess", "bullet_elo": 1600,
       "blitz_elo": 1900, "rapid_elo": 1500, "wins": 0, "losses": 0, "draws": 0}


def make_match(played_at, rating, time_class="blitz"):
    return {"played_at": played_at, "player_rating": rating, "time_class": time_class}


# ---- helper functions --------------------------------------------------------
def test_win_rate_is_wins_divided_by_all_games():
    assert compare_controller.win_rate(ALICE) == 60.0


def test_win_rate_is_zero_for_a_player_with_no_games():
    assert compare_controller.win_rate(BOB) == 0


def test_build_comparison_puts_both_players_side_by_side():
    rows = compare_controller.build_comparison(ALICE, BOB)

    blitz_row = rows[1]
    assert blitz_row == {"stat": "Blitz Elo", "a": 1850, "b": 1900}


def test_build_comparison_keeps_none_for_a_missing_rating():
    rows = compare_controller.build_comparison(ALICE, BOB)

    rapid_row = rows[2]
    assert rapid_row["a"] is None
    assert rapid_row["b"] == 1500


def test_rating_points_are_oldest_first():
    newest_first = [
        make_match("2026-12-03T10:00:00+00:00", 1900),
        make_match("2026-12-01T10:00:00+00:00", 1800),
    ]

    points = compare_controller.rating_points(newest_first, "blitz")

    assert points == [
        {"date": "2026-12-01", "rating": 1800},
        {"date": "2026-12-03", "rating": 1900},
    ]


def test_rating_points_skip_other_time_classes_and_missing_ratings():
    matches = [
        make_match("2026-12-03T10:00:00+00:00", 1900),
        make_match("2026-12-02T10:00:00+00:00", None),
        make_match("2026-12-01T10:00:00+00:00", 1500, time_class="bullet"),
    ]

    points = compare_controller.rating_points(matches, "blitz")

    assert points == [{"date": "2026-12-03", "rating": 1900}]


# ---- pages -------------------------------------------------------------------
def test_compare_page_shows_both_players(monkeypatch):
    profiles = {"alice": ALICE, "bob": BOB}
    monkeypatch.setattr(compare_controller.player_profile, "find_cached",
                        lambda username, platform: profiles.get(username))

    response = client.get("/compare?user_a=alice&user_b=bob&platform=lichess")

    assert response.status_code == 200
    assert "Win rate" in response.text
    assert "1900" in response.text


def test_compare_page_asks_to_search_first_when_a_player_is_unknown(monkeypatch):
    monkeypatch.setattr(compare_controller.player_profile, "find_cached",
                        lambda username, platform: None)

    response = client.get("/compare?user_a=alice&user_b=bob")

    assert response.status_code == 200
    assert "Search both players first" in response.text


def test_compare_page_without_names_just_shows_the_form():
    response = client.get("/compare")

    assert response.status_code == 200
    assert "Compare players" in response.text


def test_trends_page_shows_the_rating_table(monkeypatch):
    saved = [make_match("2026-12-02T10:00:00+00:00", 1900),
             make_match("2026-12-01T10:00:00+00:00", 1800)]
    monkeypatch.setattr(compare_controller.match_record, "find_matches",
                        lambda username, platform, limit: saved)

    response = client.get("/trends?username=alice&platform=lichess&time_class=blitz")

    assert response.status_code == 200
    assert "2026-12-01" in response.text
    assert "1900" in response.text


def test_trends_page_asks_to_search_first_when_there_are_no_games(monkeypatch):
    monkeypatch.setattr(compare_controller.match_record, "find_matches",
                        lambda username, platform, limit: [])

    response = client.get("/trends?username=alice")

    assert "Search this player first" in response.text


@pytest.mark.parametrize("path", ["/compare", "/trends"])
def test_pages_load_without_any_parameters(path):
    assert client.get(path).status_code == 200

"""Tests for app/models/match_record.py     OWNER: Mustafa H.

Every test gets its own empty database from the `fresh_database` fixture
(see tests/conftest.py), so tests never affect each other.
"""

from app.models import match_record


def make_match(game_id, played_at="2026-12-01T10:00:00+00:00"):
    """Build one fake game dictionary for tests."""
    return {
        "game_id": game_id,
        "white": "alice",
        "black": "bob",
        "result": "win",
        "time_class": "blitz",
        "played_at": played_at,
        "pgn": "1. e4 e5",
        "eco_code": "C20",
        "player_rating": 1500,
    }


def test_save_matches_returns_number_of_new_games(fresh_database):
    matches = [make_match("g1"), make_match("g2")]

    new_count = match_record.save_matches("alice", "lichess", matches)

    assert new_count == 2


def test_saving_same_games_twice_saves_nothing_new(fresh_database):
    match_record.save_matches("alice", "lichess", [make_match("g1")])

    second_count = match_record.save_matches("alice", "lichess", [make_match("g1")])

    assert second_count == 0


def test_find_matches_returns_newest_first(fresh_database):
    older = make_match("g1", played_at="2026-12-01T10:00:00+00:00")
    newer = make_match("g2", played_at="2026-12-02T10:00:00+00:00")
    match_record.save_matches("alice", "lichess", [older, newer])

    found = match_record.find_matches("alice", "lichess")

    assert found[0]["game_id"] == "g2"


def test_find_matches_respects_limit(fresh_database):
    matches = [make_match("g1"), make_match("g2"), make_match("g3")]
    match_record.save_matches("alice", "lichess", matches)

    found = match_record.find_matches("alice", "lichess", limit=2)

    assert len(found) == 2


def test_find_matches_returns_empty_list_for_unknown_player(fresh_database):
    assert match_record.find_matches("nobody", "lichess") == []


def test_find_matches_ignores_capital_letters_in_the_username(fresh_database):
    match_record.save_matches("Alice", "lichess", [make_match("g1")])

    assert len(match_record.find_matches("ALICE", "lichess")) == 1


def test_find_match_returns_one_game_by_its_id(fresh_database):
    match_record.save_matches("alice", "lichess", [make_match("g1")])
    saved_id = match_record.find_matches("alice", "lichess")[0]["id"]

    found = match_record.find_match(saved_id)

    assert found["game_id"] == "g1"
    assert found["player_rating"] == 1500


def test_find_match_returns_none_for_unknown_id(fresh_database):
    assert match_record.find_match(9999) is None

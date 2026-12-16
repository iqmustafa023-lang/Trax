"""Tests for app/models/match_record.py     OWNER: Mustafa H."""

import pytest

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
    matches = [make_match("g1")]

    match_record.save_matches("alice", "lichess", matches)
    second_count = match_record.save_matches("alice", "lichess", matches)

    assert second_count == 0


def test_find_matches_returns_newest_first(fresh_database):
    older = make_match("g1", played_at="2026-12-01T10:00:00+00:00")
    newer = make_match("g2", played_at="2026-12-02T10:00:00+00:00")
    match_record.save_matches("alice", "lichess", [older, newer])

    result = match_record.find_matches("alice", "lichess")

    assert result[0]["game_id"] == "g2"


def test_find_matches_respects_limit(fresh_database):
    matches = [
        make_match("g1", played_at="2026-12-01T10:00:00+00:00"),
        make_match("g2", played_at="2026-12-02T10:00:00+00:00"),
        make_match("g3", played_at="2026-12-03T10:00:00+00:00"),
    ]
    match_record.save_matches("alice", "lichess", matches)

    result = match_record.find_matches("alice", "lichess", limit=2)

    assert len(result) == 2


def test_find_matches_returns_empty_list_for_unknown_player(fresh_database):
    result = match_record.find_matches("nobody", "lichess")

    assert result == []


@pytest.mark.parametrize("search_name", ["alice", "ALICE", "Alice"])
def test_find_matches_ignores_username_capitals(fresh_database, search_name):
    # usernames are stored in lowercase, so any spelling must find the same games
    match_record.save_matches("Alice", "lichess", [make_match("g1")])

    result = match_record.find_matches(search_name, "lichess")

    assert len(result) == 1


def test_save_matches_raises_error_when_a_required_key_is_missing(fresh_database):
    broken_match = make_match("g1")
    del broken_match["result"]

    with pytest.raises(KeyError):
        match_record.save_matches("alice", "lichess", [broken_match])


def test_save_matches_accepts_missing_optional_fields(fresh_database):
    match = make_match("g1")
    del match["eco_code"]
    del match["player_rating"]

    new_count = match_record.save_matches("alice", "lichess", [match])
    saved = match_record.find_matches("alice", "lichess")[0]

    assert new_count == 1
    assert saved["eco_code"] is None
    assert saved["player_rating"] is None

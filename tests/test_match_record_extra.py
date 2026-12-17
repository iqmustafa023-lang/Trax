"""Extra tests for app/models/match_record.py.  TEST PARTNER: Mustafa M.
(Written by Mustafa M. about Mustafa H.'s module.)"""

from app.models import match_record


def make_match(game_id, played_at, result="win"):
    return {
        "game_id": game_id, "white": "alice", "black": "bob", "result": result,
        "time_class": "blitz", "played_at": played_at, "pgn": "1. e4 e5",
        "eco_code": "C20", "player_rating": 1800,
    }


def test_find_match_returns_none_for_unknown_id(fresh_database):
    assert match_record.find_match(999) is None


def test_find_match_returns_the_saved_game(fresh_database):
    match_record.save_matches("alice", "lichess", [make_match("g1", "2026-12-01T10:00:00+00:00")])
    match_id = match_record.find_matches("alice", "lichess")[0]["id"]

    found = match_record.find_match(match_id)

    assert found["game_id"] == "g1"
    assert found["pgn"] == "1. e4 e5"


def test_find_matches_respects_the_limit(fresh_database):
    games = []
    for n in range(1, 6):
        games.append(make_match("g" + str(n), "2026-12-0" + str(n) + "T10:00:00+00:00"))
    match_record.save_matches("alice", "lichess", games)

    assert len(match_record.find_matches("alice", "lichess", limit=3)) == 3


def test_same_game_for_two_platforms_is_saved_twice(fresh_database):
    game = make_match("same", "2026-12-01T10:00:00+00:00")

    match_record.save_matches("alice", "lichess", [game])
    match_record.save_matches("alice", "chesscom", [game])

    assert len(match_record.find_matches("alice", "lichess")) == 1
    assert len(match_record.find_matches("alice", "chesscom")) == 1


def test_save_matches_counts_only_new_games(fresh_database):
    first = make_match("g1", "2026-12-01T10:00:00+00:00")
    second = make_match("g2", "2026-12-02T10:00:00+00:00")
    match_record.save_matches("alice", "lichess", [first])

    assert match_record.save_matches("alice", "lichess", [first, second]) == 1

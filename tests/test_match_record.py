"""Tests for app/models/match_record.py     OWNER: Mustafa H.

HOW THIS FILE WORKS
  * The line `pytestmark = ...` below SKIPS every test in this file, because
    the functions are not written yet.
  * When you have written save_matches and find_matches: DELETE that one line
    (and the `import pytest` line above it) and run:  pytest
  * The finished example test below shows the pattern. YOU write the 4 tests
    listed under "TODO" at the bottom (copy the pattern, change the check).
"""

import pytest

from app.models import match_record

pytestmark = pytest.mark.skip(reason="TODO (Mustafa H.): delete when match_record.py is done")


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


# ---- FINISHED EXAMPLE --------------------------------------------------------
def test_save_matches_returns_number_of_new_games(fresh_database):
    matches = [make_match("g1"), make_match("g2")]

    new_count = match_record.save_matches("alice", "lichess", matches)

    assert new_count == 2


# ---- TODO: Mustafa H. writes these 4 (one `def test_...` each) -------------------
# 1. test_saving_same_games_twice_saves_nothing_new
#      save [make_match("g1")] twice -> the second call must return 0
#
# 2. test_find_matches_returns_newest_first
#      save g1 (played_at="2026-12-01...") and g2 (played_at="2026-12-02...")
#      -> find_matches(...)[0]["game_id"] must be "g2"
#
# 3. test_find_matches_respects_limit
#      save 3 games, call find_matches(..., limit=2) -> len(result) must be 2
#
# 4. test_find_matches_returns_empty_list_for_unknown_player
#      call find_matches("nobody", "lichess") on an empty database -> must be []

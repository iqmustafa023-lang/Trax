"""MatchRecord: saves and loads a player's games in the database.

OWNER: Mustafa H. (data layer).      Story: US-01 (recent match history)

TODO for Mustafa H.: write the two functions below.
Copy the pattern from player_profile.py (open connection -> SQL -> commit -> close).
Each function is about 10-15 lines. The HINT in each docstring tells you the steps.

A match is a plain dictionary - see docs/DATA_SHAPES.md. Example:
    {"game_id": "abc123", "white": "alice", "black": "bob", "result": "win",
     "time_class": "blitz", "played_at": "2026-12-01T10:00:00+00:00",
     "pgn": "1. e4 e5 ...", "eco_code": "C50",
     "player_rating": 1850}
"""

from app import config
from app.database import get_connection  # noqa: F401  (you will use it in your code)


def save_matches(username, platform, matches):
    """Save a list of games for a player. Games already saved are skipped.

    Returns how many NEW games were saved (a number).

    HINT:
      1. Open the connection and set new_count = 0.
      2. Loop over `matches`. For each match:
           a. SELECT id FROM matches WHERE platform = ? AND game_id = ? AND username = ?
           b. If .fetchone() is None -> INSERT the match and add 1 to new_count.
              Columns: username, platform, game_id, white, black, result, time_class,
              played_at, pgn, eco_code, player_rating  (use match.get("player_rating")).
      3. conn.commit(), conn.close(), return new_count.
      Remember: username.lower() like in player_profile.py.
    """
    raise NotImplementedError("TODO (Mustafa H.): write save_matches - see the HINT above")


def find_matches(username, platform, limit=config.RECENT_GAMES_LIMIT):
    """Return the player's saved games as a list of dictionaries, NEWEST first.

    Returns at most `limit` games. Returns an empty list [] if there are none.

    HINT:
      SELECT * FROM matches WHERE username = ? AND platform = ?
      ORDER BY played_at DESC LIMIT ?
      then use .fetchall() and turn every row into a dict:  [dict(row) for row in rows]
    """
    raise NotImplementedError("TODO (Mustafa H.): write find_matches - see the HINT above")

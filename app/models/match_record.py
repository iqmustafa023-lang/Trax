"""MatchRecord: saves and loads a player's games in the database.

OWNER: Mustafa H. (data layer).      Story: US-01 (recent match history)

A match is a plain dictionary - see docs/DATA_SHAPES.md. Example:
    {"game_id": "abc123", "white": "alice", "black": "bob", "result": "win",
     "time_class": "blitz", "played_at": "2026-12-01T10:00:00+00:00",
     "pgn": "1. e4 e5 ...", "eco_code": "C50",
     "player_rating": 1850}

Every function opens the database, runs SQL, and closes it again - the same
pattern as player_profile.py.
"""

from app import config
from app.database import get_connection


def _insert_match(conn, username, platform, match):
    """Add one game as a new row in the matches table."""
    conn.execute(
        """
        INSERT INTO matches
            (username, platform, game_id, white, black, result, time_class,
             played_at, pgn, eco_code, player_rating)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            username,
            platform,
            match["game_id"],
            match["white"],
            match["black"],
            match["result"],
            match["time_class"],
            match["played_at"],
            match["pgn"],
            match.get("eco_code"),
            match.get("player_rating"),
        ),
    )


def save_matches(username, platform, matches):
    """Save a list of games for a player. Games already saved are skipped.

    Returns how many NEW games were saved (a number).
    """
    username = username.lower()  # usernames are stored in lowercase
    conn = get_connection()
    new_count = 0

    for match in matches:
        existing = conn.execute(
            "SELECT id FROM matches WHERE platform = ? AND game_id = ? AND username = ?",
            (platform, match["game_id"], username),
        ).fetchone()
        if existing is not None:
            continue  # already saved, so skip it
        _insert_match(conn, username, platform, match)
        new_count += 1

    conn.commit()
    conn.close()
    return new_count


def find_matches(username, platform, limit=config.RECENT_GAMES_LIMIT):
    """Return the player's saved games as a list of dictionaries, NEWEST first.

    Returns at most `limit` games. Returns an empty list [] if there are none.
    Every dictionary also has an "id" (the database id, used by the analysis page).
    """
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM matches WHERE username = ? AND platform = ? "
        "ORDER BY played_at DESC LIMIT ?",
        (username.lower(), platform, limit),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def find_match(match_id):
    """Return one saved game by its database id, or None if there is no such game."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM matches WHERE id = ?", (match_id,)).fetchone()
    conn.close()

    if row is None:
        return None
    return dict(row)

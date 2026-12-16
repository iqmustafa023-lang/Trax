"""PlayerProfile: saves and loads a player's profile in the database.

OWNER: Mustafa H. (data layer).

*** THIS FILE IS THE FINISHED EXAMPLE. ***
Read it line by line before you start. match_record.py and sync_job.py use
exactly the same pattern:  open connection -> run SQL -> commit -> close.

A profile is a plain dictionary, for example:
    {"username": "alice", "platform": "lichess",
     "bullet_elo": 1700, "blitz_elo": 1850, "rapid_elo": None,
     "wins": 260, "losses": 200, "draws": 40}
"""

from app.database import get_connection, now_text


def find_cached(username, platform):
    """Return the saved profile as a dictionary, or None if we never saved it."""
    conn = get_connection()
    # The ? marks are filled in by the values in the brackets. This keeps the
    # SQL safe: never build SQL by gluing strings together.
    row = conn.execute(
        "SELECT * FROM profiles WHERE username = ? AND platform = ?",
        (username.lower(), platform),
    ).fetchone()
    conn.close()

    if row is None:
        return None
    return dict(row)


def save_profile(data):
    """Save a profile. If it is already saved, update it. Returns the saved profile."""
    username = data["username"].lower()  # usernames are stored in lowercase
    platform = data["platform"]

    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM profiles WHERE username = ? AND platform = ?",
        (username, platform),
    ).fetchone()

    values = (
        data.get("bullet_elo"),
        data.get("blitz_elo"),
        data.get("rapid_elo"),
        data.get("wins", 0),
        data.get("losses", 0),
        data.get("draws", 0),
        now_text(),
    )

    if existing is None:
        # New player: add a row.
        conn.execute(
            """
            INSERT INTO profiles
                (username, platform, bullet_elo, blitz_elo, rapid_elo,
                 wins, losses, draws, last_synced_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (username, platform) + values,
        )
    else:
        # Known player: change the existing row.
        conn.execute(
            """
            UPDATE profiles
            SET bullet_elo = ?, blitz_elo = ?, rapid_elo = ?,
                wins = ?, losses = ?, draws = ?, last_synced_at = ?
            WHERE id = ?
            """,
            values + (existing["id"],),
        )

    conn.commit()
    conn.close()
    return find_cached(username, platform)

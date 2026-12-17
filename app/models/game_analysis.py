"""GameAnalysis: saves and loads the Stockfish result for one game.

OWNER: Mohammed Ali.      Story: US-02 (second part: "cached results load immediately")

An analysis is a plain dictionary:  {"accuracy_pct": 91.5, "blunders": 2}
Same pattern as app/models/player_profile.py.
"""

from app.database import get_connection, now_text


def find_analysis(match_id):
    """Return the saved analysis dict for a match, or None if it was never analysed."""
    conn = get_connection()
    row = conn.execute(
        "SELECT accuracy_pct, blunders, analysed_at FROM game_analyses WHERE match_id = ?",
        (match_id,),
    ).fetchone()
    conn.close()

    if row is None:
        return None
    return dict(row)


def save_analysis(match_id, analysis):
    """Save an analysis dict {"accuracy_pct": 91.5, "blunders": 2} for a match.

    If the match already has an analysis, replace it. Returns the saved analysis.
    """
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM game_analyses WHERE match_id = ?", (match_id,)
    ).fetchone()

    values = (analysis["accuracy_pct"], analysis["blunders"], now_text())

    if existing is None:
        conn.execute(
            """
            INSERT INTO game_analyses (match_id, accuracy_pct, blunders, analysed_at)
            VALUES (?, ?, ?, ?)
            """,
            (match_id,) + values,
        )
    else:
        conn.execute(
            """
            UPDATE game_analyses
            SET accuracy_pct = ?, blunders = ?, analysed_at = ?
            WHERE match_id = ?
            """,
            values + (match_id,),
        )

    conn.commit()
    conn.close()
    return find_analysis(match_id)

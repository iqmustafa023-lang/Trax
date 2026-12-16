"""GameAnalysis: saves and loads the Stockfish result for one game.

OWNER: Mohammed Ali.      Story: US-02 (second part: "cached results load immediately")

TODO for Mohammed Ali: write these two functions. The `game_analyses` table
already exists (see app/database.py). Same pattern as app/models/player_profile.py.
"""


def save_analysis(match_id, analysis):
    """Save an analysis dict {"accuracy_pct": 91.5, "blunders": 2} for a match.

    If the match already has an analysis, replace it. Returns the saved analysis.
    """
    raise NotImplementedError("TODO (Mohammed Ali): write save_analysis")


def find_analysis(match_id):
    """Return the saved analysis dict for a match, or None if it was never analysed."""
    raise NotImplementedError("TODO (Mohammed Ali): write find_analysis")

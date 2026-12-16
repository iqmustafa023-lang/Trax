"""AnalysisController: the page that analyses a game with Stockfish.

OWNER: Mohammed Ali.      Story: US-02

Flow (sequence diagram SD-2):
    1. look for a saved analysis (models.game_analysis.find_analysis)
    2. otherwise run services.stockfish_engine.evaluate_pgn on the game's PGN
    3. save it (game_analysis.save_analysis) and show it
"""

from fastapi import APIRouter

router = APIRouter()

# TODO (Mohammed Ali): /analyze/<match_id> page  (US-02)

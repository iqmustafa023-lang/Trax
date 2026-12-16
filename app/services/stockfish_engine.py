"""StockfishEngine: analyses a game with the Stockfish chess engine.

OWNER: Mohammed Ali.      Story: US-02 (analyse a game: accuracy and blunders)

TODO for Mohammed Ali: write evaluate_pgn.

Needs:  pip install chess   (the `python-chess` library; add it to requirements.txt
in your PR)  and the Stockfish program installed on your computer.
Use config.STOCKFISH_DEPTH so the analysis stays within about 15 seconds (NFR-04).
"""

from app import config


def evaluate_pgn(pgn, depth=config.STOCKFISH_DEPTH):
    """Analyse one game (given as PGN text).

    Returns a dictionary:  {"accuracy_pct": 91.5, "blunders": 2}
    Raise ValueError if the PGN cannot be read.
    """
    raise NotImplementedError("TODO (Mohammed Ali): write evaluate_pgn")

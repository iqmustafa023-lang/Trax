"""StockfishEngine: analyses a game with the Stockfish chess engine.

OWNER: Mohammed Ali.      Story: US-02 (analyse a game: accuracy and blunders)

Needs:  pip install chess   (the `python-chess` library; add it to requirements.txt
in your PR)  and the Stockfish program installed on your computer.
Use config.STOCKFISH_DEPTH so the analysis stays within about 15 seconds (NFR-04).
"""

import io

import chess
import chess.engine
import chess.pgn

from app import config

# TODO: move these three numbers to app/config.py (ask Mustafa M., he owns it).
BLUNDER_LOSS_CP = 300   # a move that loses 3 pawns or more is a blunder
MAX_SCORE_CP = 1000     # scores are capped so a mate does not skew the average
ACCURACY_DIVISOR = 3    # every 3 centipawns of average loss costs 1 accuracy point


def _read_game(pgn):
    """Return the game read from the PGN text, or raise ValueError if it is bad."""
    game = chess.pgn.read_game(io.StringIO(pgn))
    if game is None or game.errors:
        raise ValueError("The PGN could not be read")
    if not list(game.mainline_moves()):
        raise ValueError("The PGN has no moves")
    return game


def _white_score(engine, board, limit):
    """Return the position's score in centipawns, from White's side, capped."""
    if board.is_game_over():
        winner = board.outcome().winner
        if winner is None:
            return 0
        return MAX_SCORE_CP if winner == chess.WHITE else -MAX_SCORE_CP
    info = engine.analyse(board, limit)
    score = info["score"].white().score(mate_score=MAX_SCORE_CP)
    return max(-MAX_SCORE_CP, min(MAX_SCORE_CP, score))


def _move_losses(game, engine, depth):
    """Return a list: how many centipawns the player lost with each move."""
    limit = chess.engine.Limit(depth=depth)
    board = game.board()
    previous = _white_score(engine, board, limit)
    losses = []
    for move in game.mainline_moves():
        mover = board.turn
        board.push(move)
        current = _white_score(engine, board, limit)
        drop = previous - current if mover == chess.WHITE else current - previous
        losses.append(max(0, drop))
        previous = current
    return losses


def _summarise(losses):
    """Turn the list of losses into {"accuracy_pct": ..., "blunders": ...}."""
    average_loss = sum(losses) / len(losses)
    accuracy = max(0, 100 - average_loss / ACCURACY_DIVISOR)
    blunders = len([loss for loss in losses if loss >= BLUNDER_LOSS_CP])
    return {"accuracy_pct": round(accuracy, 1), "blunders": blunders}


def evaluate_pgn(pgn, depth=config.STOCKFISH_DEPTH):
    """Analyse one game (given as PGN text).

    Returns a dictionary:  {"accuracy_pct": 91.5, "blunders": 2}
    Raise ValueError if the PGN cannot be read.
    """
    game = _read_game(pgn)  # before starting the engine, so bad input fails fast
    with chess.engine.SimpleEngine.popen_uci(config.STOCKFISH_PATH) as engine:
        losses = _move_losses(game, engine, depth)
    return _summarise(losses)
"""StockfishEngine: analyses a game with the Stockfish chess engine.

OWNER: Mohammed Ali.      Story: US-02 (analyse a game: accuracy and blunders)

How it works, in plain words:
    1. Stockfish gives every position a score in "centipawns" (100 = one pawn up).
    2. For every move we compare the score BEFORE the move with the score AFTER it.
       If the score drops a lot, the move was bad.
    3. A move that loses 200 centipawns or more is a "blunder".
    4. Each move gets an accuracy between 0 and 100 (we convert the scores to a
       "chance of winning" first, because losing 1 pawn matters less when you are
       already winning by 8 pawns). The game's accuracy is the average of its moves.

Needs:  pip install chess   (the `python-chess` library, already in requirements.txt)
and the Stockfish program:  sudo apt-get install -y stockfish
Use config.STOCKFISH_DEPTH so the analysis stays within about 15 seconds (NFR-04).
"""

import io
import math

import chess
import chess.engine
import chess.pgn

from app import config

# A move that loses at least this many centipawns (2 pawns) counts as a blunder.
BLUNDER_LOSS = 200


class EngineUnavailableError(Exception):
    """The Stockfish program could not be started (is it installed?)."""


def open_engine():
    """Start the Stockfish program. Raises EngineUnavailableError if it cannot start."""
    try:
        return chess.engine.SimpleEngine.popen_uci(config.STOCKFISH_PATH)
    except (OSError, chess.engine.EngineError) as error:
        raise EngineUnavailableError(
            "Could not start Stockfish at " + config.STOCKFISH_PATH
            + ". Install it with: sudo apt-get install -y stockfish"
        ) from error


def win_chance(centipawns):
    """Turn a score in centipawns into a chance of winning between 0 and 100.

    This is the same curve Lichess uses: 0 centipawns -> 50, a big advantage -> near 100.
    """
    return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * centipawns)) - 1)


def move_accuracy(win_before, win_after):
    """Return how accurate one move was (0 to 100), from the win chances around it.

    If the win chance did not drop, the move was perfect (100).
    """
    drop = max(0, win_before - win_after)
    accuracy = 103.1668 * math.exp(-0.04354 * drop) - 3.1669
    return max(0, min(100, accuracy))


def read_game(pgn):
    """Read PGN text into a game object. Raises ValueError if there is no game in it."""
    game = chess.pgn.read_game(io.StringIO(pgn))
    if game is None or len(list(game.mainline_moves())) == 0:
        raise ValueError("The PGN contains no moves")
    return game


def evaluate_pgn(pgn, depth=config.STOCKFISH_DEPTH, color=None):
    """Analyse one game (given as PGN text).

    `color` is "white", "black" or None (None = judge the moves of both sides).

    Returns a dictionary:  {"accuracy_pct": 91.5, "blunders": 2}
    Raises ValueError if the PGN cannot be read.
    Raises EngineUnavailableError if Stockfish is not installed.
    """
    game = read_game(pgn)
    engine = open_engine()

    try:
        board = game.board()
        limit = chess.engine.Limit(depth=depth)
        info_before = engine.analyse(board, limit)
        accuracies = []
        blunders = 0

        for move in game.mainline_moves():
            mover = board.turn  # chess.WHITE or chess.BLACK
            board.push(move)
            info_after = engine.analyse(board, limit)

            judged = color is None or (color == "white") == (mover == chess.WHITE)
            if judged:
                # .pov(mover) = the score from the point of view of the side that moved.
                before = info_before["score"].pov(mover).score(mate_score=1000)
                after = info_after["score"].pov(mover).score(mate_score=1000)
                if before - after >= BLUNDER_LOSS:
                    blunders += 1
                accuracies.append(move_accuracy(win_chance(before), win_chance(after)))

            info_before = info_after  # the "after" of this move is the "before" of the next
    finally:
        engine.quit()  # always close Stockfish, even if something went wrong

    if len(accuracies) == 0:
        raise ValueError("That side made no moves in this game")
    return {
        "accuracy_pct": round(sum(accuracies) / len(accuracies), 1),
        "blunders": blunders,
    }

"""AnalysisController: the page that analyses a game with Stockfish.

OWNER: Mohammed Ali.      Story: US-02

Flow (sequence diagram SD-2):
    1. look for a saved analysis (models.game_analysis.find_analysis)
    2. otherwise run services.stockfish_engine.evaluate_pgn on the game's PGN
    3. save it (game_analysis.save_analysis) and show it
"""

from fastapi import APIRouter, HTTPException, Request
from fastapi.templating import Jinja2Templates

from app.models.game_analysis import find_analysis, find_match_pgn, save_analysis
from app.services.stockfish_engine import evaluate_pgn

router = APIRouter()
templates = Jinja2Templates(directory="app/views")


def _show(request, match_id, analysis, error=None):
    """Draw analysis.html with the analysis (or an error message) filled in."""
    context = {"match_id": match_id, "analysis": analysis, "error": error}
    return templates.TemplateResponse(request, "analysis.html", context)


@router.get("/analyze/{match_id}")
def analyze_page(request: Request, match_id: int):
    """Show the analysis of one game: saved one first, otherwise run Stockfish."""
    saved = find_analysis(match_id)
    if saved is not None:
        return _show(request, match_id, saved)  # cached result loads immediately

    pgn = find_match_pgn(match_id)
    if pgn is None:
        raise HTTPException(status_code=404, detail="Match not found")

    try:
        result = evaluate_pgn(pgn)
    except ValueError:
        return _show(request, match_id, None, "This game could not be read, so it cannot be analysed.")
    except FileNotFoundError:
        return _show(request, match_id, None, "Stockfish is not installed on this computer.")

    return _show(request, match_id, save_analysis(match_id, result))
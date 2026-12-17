"""AnalysisController: the page that analyses a game with Stockfish.

OWNER: Mohammed Ali.      Story: US-02

Flow (sequence diagram SD-2):
    1. look for a saved analysis (models.game_analysis.find_analysis)
    2. otherwise run services.stockfish_engine.evaluate_pgn on the game's PGN
    3. save it (game_analysis.save_analysis) and show it
"""

from fastapi import APIRouter, Request

from app.models import game_analysis, match_record
from app.services import stockfish_engine
from app.templating import templates

router = APIRouter()


def get_player_colour(match):
    """Return "white" or "black": the colour the searched player had in this game."""
    if match["white"].lower() == match["username"].lower():
        return "white"
    return "black"


@router.get("/analyze/{match_id}")
def analyze(request: Request, match_id: int):
    """Show the Stockfish analysis of one saved game (US-02)."""
    match = match_record.find_match(match_id)
    if match is None:
        context = {"title": "Game not found", "match": None, "analysis": None,
                   "error": "There is no saved game with that number.", "from_cache": False}
        return templates.TemplateResponse(request, "analysis.html", context, status_code=404)

    context = {"title": "Game analysis", "match": match, "analysis": None,
               "error": None, "from_cache": False}

    analysis = game_analysis.find_analysis(match_id)
    if analysis is not None:
        context["analysis"] = analysis
        context["from_cache"] = True  # loaded from the database, no waiting
    elif not match["pgn"]:
        context["error"] = "This game has no move record (PGN), so it cannot be analysed."
    else:
        try:
            result = stockfish_engine.evaluate_pgn(match["pgn"], color=get_player_colour(match))
            context["analysis"] = game_analysis.save_analysis(match_id, result)
        except ValueError as error:
            context["error"] = "The game could not be read: " + str(error)
        except stockfish_engine.EngineUnavailableError as error:
            context["error"] = str(error)

    return templates.TemplateResponse(request, "analysis.html", context)

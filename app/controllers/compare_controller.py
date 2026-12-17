"""CompareController: the pages that compare two players and show rating trends.

OWNER: Hassan      Stories: US-03 (compare two players), US-04 (rating trends)

This file is separate from tracker_controller.py on purpose, so that two people
never edit the same file at the same time.

Data comes from the models (they read the database), never straight from a website:
    models.player_profile.find_cached(username, platform)   -> a Profile or None
    models.match_record.find_matches(username, platform)    -> a list of Matches
(See docs/DATA_SHAPES.md for the exact keys.)
"""

from fastapi import APIRouter, Request

from app import config
from app.models import match_record, player_profile
from app.templating import templates

router = APIRouter()

TIME_CLASSES = ["bullet", "blitz", "rapid"]


def win_rate(profile):
    """Return the percentage of games the player won, e.g. 54.2 (0 if no games)."""
    total = profile["wins"] + profile["losses"] + profile["draws"]
    if total == 0:
        return 0
    return round(100 * profile["wins"] / total, 1)


def build_comparison(profile_a, profile_b):
    """Build the rows of the comparison table for two profiles.

    Returns a list of rows, for example:
        [{"stat": "Blitz Elo", "a": 1850, "b": 1720}, {"stat": "Wins", ...}, ...]
    """
    return [
        {"stat": "Bullet Elo", "a": profile_a["bullet_elo"], "b": profile_b["bullet_elo"]},
        {"stat": "Blitz Elo", "a": profile_a["blitz_elo"], "b": profile_b["blitz_elo"]},
        {"stat": "Rapid Elo", "a": profile_a["rapid_elo"], "b": profile_b["rapid_elo"]},
        {"stat": "Wins", "a": profile_a["wins"], "b": profile_b["wins"]},
        {"stat": "Losses", "a": profile_a["losses"], "b": profile_b["losses"]},
        {"stat": "Draws", "a": profile_a["draws"], "b": profile_b["draws"]},
        {"stat": "Win rate (%)", "a": win_rate(profile_a), "b": win_rate(profile_b)},
    ]


def rating_points(matches, time_class):
    """Turn saved games into points for the rating chart, OLDEST first.

    Takes the list from find_matches (newest first). Keeps only games of one
    time_class ("bullet", "blitz" or "rapid") that have a player_rating.
    Returns a list like:  [{"date": "2026-12-01", "rating": 1850}, ...]
    """
    points = []
    for match in reversed(matches):  # reversed: find_matches gives the newest first
        if match["time_class"] != time_class:
            continue
        if match["player_rating"] is None:
            continue
        points.append({"date": match["played_at"][:10], "rating": match["player_rating"]})
    return points


@router.get("/compare")
def compare(request: Request, user_a: str = "", user_b: str = "", platform: str = "lichess"):
    """Compare two players side by side (US-03)."""
    context = {"title": "Compare players", "user_a": user_a, "user_b": user_b,
               "platform": platform, "rows": None, "error": None}

    if user_a.strip() != "" and user_b.strip() != "":
        profile_a = player_profile.find_cached(user_a.strip(), platform)
        profile_b = player_profile.find_cached(user_b.strip(), platform)

        if profile_a is None or profile_b is None:
            context["error"] = "Search both players first, then compare them."
        else:
            context["rows"] = build_comparison(profile_a, profile_b)
            context["name_a"] = profile_a["username"]
            context["name_b"] = profile_b["username"]

    return templates.TemplateResponse(request, "compare.html", context)


@router.get("/trends")
def trends(request: Request, username: str = "", platform: str = "lichess",
           time_class: str = "blitz"):
    """Show a player's rating over time (US-04)."""
    context = {"title": "Rating trends", "username": username, "platform": platform,
               "time_class": time_class, "time_classes": TIME_CLASSES,
               "points": None, "error": None}

    if username.strip() != "":
        matches = match_record.find_matches(
            username.strip(), platform, limit=config.TRENDS_MATCH_LIMIT
        )
        points = rating_points(matches, time_class)
        if len(points) == 0:
            context["error"] = (
                "No saved " + time_class + " games with ratings. Search this player first."
            )
        else:
            context["points"] = points

    return templates.TemplateResponse(request, "trends.html", context)

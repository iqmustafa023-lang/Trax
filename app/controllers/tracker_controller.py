"""TrackerController: the pages for searching and syncing a player.

OWNER: Mustafa M.      Stories: US-01 (search), US-07 (API failure)
(Compare and trends are in compare_controller.py, owned by Hassan)

Each page is a function with a decorator, for example:

    @router.get("/search")
    def search(request: Request, username: str, platform: str):
        ...

Part A flow for "search" (sequence diagram SD-1):
    1. look in the cache (models.player_profile.find_cached)
    2. otherwise ask the API (services.chess_api_client.fetch_stats)
    3. save the result (player_profile.save_profile, match_record.save_matches)
    4. show it with templates.TemplateResponse(request, "page.html", {...})
    If the API fails and a cached profile exists, show the cached one with a
    "stale data" banner (US-07).
"""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Request

from app import config
from app.models import match_record, player_profile, sync_job
from app.services import chess_api_client
from app.templating import templates

router = APIRouter()


def is_stale(profile):
    """True if the saved profile is older than config.STALE_AFTER_HOURS."""
    last_synced = datetime.fromisoformat(profile["last_synced_at"])
    age = datetime.now(timezone.utc) - last_synced
    return age > timedelta(hours=config.STALE_AFTER_HOURS)


def sync_player(username, platform):
    """Download the player's data and save it. Tracks progress in a sync job.

    The job goes Queued -> Fetching -> Saving -> Completed (or Failed).
    Errors from the website are raised again so the page can show them.
    """
    job = sync_job.create_job(username, platform)  # status starts as Queued

    try:
        sync_job.update_status(job["id"], "Fetching")
        stats = chess_api_client.fetch_stats(username, platform)

        sync_job.update_status(job["id"], "Saving")
        player_profile.save_profile(stats["profile"])
        match_record.save_matches(username, platform, stats["matches"])
    except Exception as error:
        sync_job.update_status(job["id"], "Failed", str(error))
        raise

    sync_job.update_status(job["id"], "Completed")


def render_search(request, username, platform, status_code=200, **extra):
    """Build the search page. `extra` holds profile / matches / banner / error."""
    context = {
        "title": "Search",
        "username": username,
        "platform": platform,
        "platforms": config.SUPPORTED_PLATFORMS,
        "profile": None,
        "matches": [],
        "banner": None,
        "error": None,
    }
    context.update(extra)
    return templates.TemplateResponse(request, "search.html", context, status_code=status_code)


@router.get("/search")
def search(request: Request, username: str = "", platform: str = "lichess", refresh: str = ""):
    """Search a player (US-01). Uses saved data when it is fresh."""
    username = username.strip().lower()

    if "username" not in request.query_params:  # first visit (menu link): just the form
        return render_search(request, "", platform)

    if username == "":
        return render_search(request, username, platform, 400, error="Please type a username.")
    if platform not in config.SUPPORTED_PLATFORMS:
        return render_search(request, username, platform, 400, error="Unknown platform.")

    profile = player_profile.find_cached(username, platform)
    banner = None

    if profile is None or refresh != "" or is_stale(profile):
        try:
            sync_player(username, platform)
        except chess_api_client.PlayerNotFoundError:
            message = "No player called '" + username + "' on " + platform + "."
            return render_search(request, username, platform, 404, error=message)
        except chess_api_client.ApiUnavailableError:
            if profile is None:  # nothing saved to fall back on
                message = "The website is not answering. Please try again in a minute."
                return render_search(request, username, platform, 503, error=message)
            # US-07: show the saved data and tell the user it may be old
            banner = "The website is not answering, so this is saved data from " \
                + profile["last_synced_at"][:16].replace("T", " ") + " (UTC)."
        else:
            profile = player_profile.find_cached(username, platform)

    matches = match_record.find_matches(username, platform)
    return render_search(
        request, username, platform, profile=profile, matches=matches, banner=banner
    )

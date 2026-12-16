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

from fastapi import APIRouter

router = APIRouter()

# TODO (Mustafa M.): /search page   (US-01, US-07)

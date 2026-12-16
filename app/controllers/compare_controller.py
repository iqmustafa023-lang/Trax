"""CompareController: the pages that compare two players and show rating trends.

OWNER: Hassan      Stories: US-03 (compare two players), US-04 (rating trends)

This file is separate from tracker_controller.py on purpose, so that two people
never edit the same file at the same time.

Data comes from the models (they read the database), never straight from a website:
    models.player_profile.find_cached(username, platform)   -> a Profile or None
    models.match_record.find_matches(username, platform)    -> a list of Matches
(See docs/DATA_SHAPES.md for the exact keys.)
"""

from fastapi import APIRouter

router = APIRouter()

# TODO (Hassan): write these two small helper functions FIRST. They do not touch the
# database or the web, so they are easy to unit test (your 5 tests go here).
#
#   build_comparison(profile_a, profile_b)
#       Takes two Profile dicts, returns a list of rows for the table, e.g.
#       [{"stat": "Blitz Elo", "a": 1850, "b": 1720}, {"stat": "Wins", ...}, ...]
#
#   rating_points(matches)
#       Takes a list of Match dicts (newest first, as find_matches returns them) and
#       returns [{"date": "2026-12-01", "rating": 1850}, ...] OLDEST first, skipping
#       matches whose player_rating is None.  Hint: played_at[:10] is the date.
#
# TODO (Hassan): /compare page  (US-03)
#   @router.get("/compare")  with query parameters user_a, user_b, platform.
#   Use find_cached for both. If one is None, show "Search this player first".
#   Template: app/views/compare.html (extends base.html, a <table> of the rows).
#
# TODO (Hassan): /trends page   (US-04)
#   @router.get("/trends")  with query parameters username, platform.
#   rating_points(find_matches(...)), then show them in app/views/trends.html as a
#   table, or as a line chart with Chart.js from cdn.jsdelivr.net if there is time.

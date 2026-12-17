# AI-use log

The Part B brief requires us to state which AI tools we used and for what, and every
member must be able to explain every line of their own code. **Add a row each time AI helps.**
This log feeds the AI-use note at the end of the report's References.

| Date | Tool | What it helped with | Which files | Who reviewed and understood it |
|---|---|---|---|---|
| 2026-12-16 | Claude | Wrote the project skeleton (folders, config, database schema, one finished example model, stubs with hints, test examples, docs and templates) | whole repository, commit 1 | whole team |

| 2026-12-16 | Claude | Wrote get_json, get_rating and fetch_lichess_profile with their tests; | Mustafa M. | fixed pytest.ini | app/services/chess_api_client.py, tests/test_chess_api_client.py, pytest.ini 


| 2026-12-16 | Claude | Drafted the get_response helper, get_json and fetch_lichess_profile; Mustafa M. Drafted get_rating ran them against the real Lichess API, verified, and wrote the commit | app/services/chess_api_client.py, tests/test_chess_api_client.py | Mustafa M. |

| 2026-12-16 | Claude | Drafted ndjson reading, game conversion, and fetch_lichess_games; found the User-Agent fix after the real API returned 404; Mustafa M.  win/loss/draw logic ; tested it on a real player and explained each function to Claude | app/services/chess_api_client.py, tests/test_chess_api_client.py | Mustafa M. |


| 2026-12-16 | Claude | Wrote the player_rating change for Lichess games: a get_my_colour helper, one new line in convert_lichess_game, and 3 tests; Mustafa M. entered the edits, fixed the indentation and spacing flake8 reported, ran pytest, flake8 and a real Lichess check (DrNykterstein, rating 3195), and explained get_my_colour and why .lower() is used on both names | app/services/chess_api_client.py, tests/test_chess_api_client.py | Mustafa M. |

| 2026-12-17 | Claude | Wrote the Chess.com profile functions (get_chesscom_rating, add_up_records, fetch_chesscom_profile) and their tests; Mustafa M. typed the edits in, fixed the style problems flake8 reported, ran pytest and flake8, ran a real check against the Chess.com API (hikaru), and explained how the functions work | app/services/chess_api_client.py, tests/test_chess_api_client.py | Mustafa M. |

| 2026-12-17 | Claude | Wrote the Chess.com games functions (get_pgn_header, get_chesscom_side, chesscom_result, convert_chesscom_game, is_standard_rated_game, fetch_chesscom_month, fetch_chesscom_games) and their tests; Mustafa M. typed the edits in from Claude's instructions, fixed the style problems flake8 reported, ran pytest and flake8, ran a real check against the Chess.com API (hikaru, 20 games), and explained how the functions work | app/services/chess_api_client.py, tests/test_chess_api_client.py | Mustafa M. |

| 2026-12-17 | Claude | Wrote fetch_stats and its 3 tests as edit blocks; I typed them, fixed the indentation and flake8 warnings myself, ran the tests and can explain them | app/services/chess_api_client.py, tests/test_chess_api_client.py | Mustafa M. |

| 2026-12-17 | Claude | Wrote the shared setup (session middleware, menu bar and styles, config values, home page search form); I typed the config/main edits, pasted the two templates and ran the tests | app/config.py, app/main.py, requirements.txt, app/views/base.html, app/views/home.html | Mustafa M. |


| 2026-12-17 | Claude | Wrote the /search controller (edit blocks I typed), search.html and test_tracker_controller.py (pasted); I ran the tests once the data layer was merged and can explain them | app/controllers/tracker_controller.py, app/views/search.html, tests/test_tracker_controller.py | Mustafa M. |
=======
  | 2026-12-17 | Claude | Claude wrote match_record.py, sync_job.py and their tests; I verified them, ran pytest and flake8 | app/models/match_record.py, app/models/sync_job.py, tests/test_match_record.py, tests/test_sync_job.py | Mustafa H. |


| 2026-12-17 | Claude | Claude wrote the extra tests for chess_api_client.py; I verified and tested them, ran pytest and flake8 and can explain what each test checks | tests/test_chess_api_client_extra.py | Mustafa H. |

| 2026-12-17 | Claude | Claude wrote analysis_controller.py, analysis.html and test_analysis_controller.py for the Stockfish analysis story (US-02); I verified and tested them, ran pytest and flake8 then merged them(fixed missing end-of-file newlines in six files) | app/controllers/analysis_controller.py, app/views/analysis.html, tests/test_analysis_controller.py | Mohammed Ali|

| 2026-12-17 | Claude | Claude wrote stockfish_engine.py, game_analysis.py and their tests for the Stockfish analysis story (US-02); I tested and verified them, ran pytest and flake8 | app/services/stockfish_engine.py, app/models/game_analysis.py, tests/test_stockfish_engine.py, tests/test_game_analysis.py | Mohammed Ali |

| 2026-12-17 | Claude | Claude wrote user_account.py (accounts, password hashing, linked handles) and its tests for US-08 and US-06; I verified and tested them, ran pytest and flake8 and can explain the functions | app/models/user_account.py, tests/test_user_account.py | Nahel |

| 2026-12-17 | Claude | Claude wrote auth_controller.py, register.html, login.html, handles.html and the controller tests for US-08 and US-06; I verified and tested them, ran pytest and flake8 | app/controllers/auth_controller.py, app/views/register.html, app/views/login.html, app/views/handles.html, tests/test_auth_controller.py | Nahel |

| 2026-12-17 | Claude | Claude wrote the extra tests for game_analysis.py; I verified and tested them, ran pytest and flake8  | tests/test_game_analysis_extra.py | Nahel |

| 2026-12-17 | Claude | Claude wrote the compare and trends page templates for US-03 and US-04; I verified and tested and can explain how they show the data | app/views/compare.html, app/views/trends.html | Hassan |

| 2026-12-17 | Claude | Claude wrote compare_controller.py (win rate, comparison table, rating points, the /compare and /trends routes) and its tests for US-03 and US-04; I verified and tested them, ran pytest and flake8 | app/controllers/compare_controller.py, tests/test_compare_controller.py | Hassan |

| 2026-12-17 | Claude | Claude wrote the extra tests for sync_job.py; I verified and tested them, ran pytest and flake8 | tests/test_sync_job_extra.py | Hassan |

| 2026-12-17 | Claude | Claude wrote the extra tests for match_record.py; I verified and tested them, ran pytest and flake8 | tests/test_match_record_extra.py | Mustafa M. |

| 2026-12-17 | Claude | Claude wrote the extra tests for user_account.py; I verified and tested them, ran pytest and flake8 | tests/test_user_account_extra.py | Mohammed Ali |

| 2026-12-17 | Claude | Claude wrote the end-to-end test (register, link a handle, search, trends, analyse) with only the website downloads faked; I verified and tested them, ran pytest and flake8| tests/test_end_to_end.py | Mustafa M. |

| 2026-12-17 | Claude | Claude suggested the fix for the empty /search page (found by clicking the menu link) and the test; I checked the edits, ran pytest and flake8 | app/controllers/tracker_controller.py, tests/test_tracker_controller.py | Mustafa M. |
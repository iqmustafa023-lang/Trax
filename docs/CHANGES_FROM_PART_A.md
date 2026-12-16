# Changes from Part A

The Part B brief asks for a table of every change from the Part A design, with the reason.
**Add a row whenever you change something from the Part A report**, in the same PR as the change.

| # | Part A design | What we did in Part B | Reason | Who |
|---|---|---|---|---|
| 1 | `PlayerProfile.ratings` is a Map | Three columns: `bullet_elo`, `blitz_elo`, `rapid_elo` | Simpler SQL and simpler for the team to read and explain | Hassan |
| 2 | Stockfish runs in async background workers (R-02) | Stockfish runs normally, capped at depth 14 | Async code is too complex for the team; depth cap keeps one game near 15 s (NFR-04) | Mohammed Ali |
| 3 | `OpeningStat` is a class | Not stored; calculated from saved matches when needed | Avoids keeping the same data in two places | |
| 4 | Domain model lists `GameAnalysis`, `UserAccount` | Added tables `game_analyses`, `users`, `linked_handles` | Needed to store them in SQLite | Hassan |
| 5 | Team of four | Team of five (Hassan joined for Part B) | Team change | |

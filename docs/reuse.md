# Reusing Mumei

The SportsPredict contest runs through April 2027. Here is how to carry the work into something else afterwards.

## What carries over unchanged

- **`mumei_core/`**: none of it mentions a contest, a league or a question. Import it anywhere.
- **The method in [`method.md`](method.md)**: research once per game, turn it into a margin, a total, stat gaps and player chances, then shrink, stretch, cap and check.
- **The testing discipline**: exact crowd rescoring and walk-forward backtests before any constant changes.

## What is SportsPredict-only

Everything in `sportspredict/`: the 10 question wordings, the connector tool names, the event and lobby ids, the batch format in `mumei_daily.py`, the Manila-time schedule, and the base rates and constants fitted on this contest's graded games.

The NBA team and player tables inside `mumei_calc.py` and `players.csv` are reusable for any NBA forecasting, but they are a 2026-27 snapshot and need refreshing.

## Starting a new contest or use

1. Create a folder next to `sportspredict/`, named after the new contest or use (for example `kalshi-nba/` or `personal-tracker/`).
2. List its questions and map each one to a formula from `mumei_core.probability`. Watch for ties, "more than" versus "at least", and which team a question names.
3. Write a small calculator for those questions that imports `mumei_core`. If the new place only accepts one uploaded file, copy the needed functions into it, as `sportspredict/mumei_calc.py` does, and add a test in `tests/` that checks the copy still matches the core.
4. Start with honest base rates from past games, keep every number moderate, and only add model tilts once a walk-forward test shows they beat a constant.
5. Keep a lessons file like `sportspredict/mumei-lessons.md`: settings, base rates, constants and dated review results, with the newest section winning.

## Other sports

The formulas are generic, but the constants are not. Re-estimate at least:

- the spread of the final margin (`σ`, about 12 points in the NBA),
- the spread of each count gap (bench points, turnovers, fouls or their equivalents),
- the correlation between the two teams' early scoring,
- the late-game "both lead" table, rebuilt for the sport's scoring rate and period length.

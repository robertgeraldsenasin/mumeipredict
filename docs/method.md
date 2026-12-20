# How Mumei forecasts

This is the method in general terms. The question-by-question detail for the SportsPredict questions is in [`../sportspredict/mumei-playbook.md`](../sportspredict/mumei-playbook.md), and the current constants are in [`../sportspredict/mumei-lessons.md`](../sportspredict/mumei-lessons.md).

## 1. What the score rewards

A Brier score is `(p − outcome)²`. Against a crowd, the points per question are `(crowd Brier − own Brier) × 100`, and a skipped question usually scores 0. Three things follow:

- **Calibration beats cleverness.** The crowd number is the average of each entrant's own Brier score, so noisy, overconfident entrants drag it up. Steady, moderate numbers beat it without any special insight.
- **Confident misses are expensive.** A 97 that misses costs 0.94, a 75 costs 0.56, a 50 always costs 0.25. Forecasts are kept between 3 and 97, and most questions far tighter.
- **Coverage and timing.** Every question answered is a small expected gain, and the last value before lock is the one scored, so a refresh after the final injury news is worth more than a better model run the night before.

## 2. From research to probabilities

Each game is researched once, and the research becomes a handful of inputs:

| Input | Where it comes from | Used for |
| --- | --- | --- |
| Expected margin `m` | Betting spread, or `σ·Φ⁻¹(win %)` from a de-vigged moneyline, or a ratings fallback | Who wins, who fouls more, whether both teams lead late |
| Expected total and per-period points | Betting total split by the margin | Early scoring and high-scorer questions |
| Team stat gaps | Season per-game tables (own rate + opponent's allowed rate − league average) | "Team A has more X than team B" questions |
| Player chances | Per-player season rates times the chance the player plays | "Any player" questions |

The formulas, all in [`../mumei_core/probability.py`](../mumei_core/probability.py):

- **Winner:** `Φ(m / σ)` with σ about 12 points for an NBA final margin.
- **More of a count than the other team:** `1 − Φ((0.5 − d) / s)`, where `d` is the expected gap. The 0.5 makes a tie resolve No.
- **Both teams over a threshold:** bivariate normal with a small positive correlation for pace.
- **Any of several players:** `1 − Π(1 − pᵢ)`; **two or more:** Poisson-binomial.
- **Late-game tables:** a lookup by `|m|` (for example, both teams leading in the last period) built from a random-walk model of the score, then rescaled to the observed rate.

## 3. Calibration steps

Raw model numbers go through the same steps every time:

1. **Shrink** toward a base rate: `w·p + (1 − w)·base`. Base rates come from graded games, per question, for the named team. The weight `w` is lower when the inputs could not be checked.
2. **Stretch** on the logit scale (`logistic(k·logit(p))`) only where a backtest showed the model was too timid.
3. **Cap** each question to a range the evidence supports.
4. **Round** to a whole percent.
5. **Check consistency** across the questions of one game (for example, a lopsided margin should lower "both teams lead late").

Where a model shows no signal against a constant, the constant wins. When a model has some signal but an unreliable level, centre it: use the base rate as the level and add only part of the model's deviation from its own average (`base + w·(model − model average)`). v5.1 does this for three player questions.

## 4. Testing a change

Every change to a constant or model is tested before it ships:

1. **Recover the crowd's score exactly.** With your own Brier score and the points you were awarded, `crowd Brier = own Brier + points / 100` (`scoring.crowd_brier_from_points`). Any alternative forecast for that question can then be scored exactly against the same crowd (`scoring.rescore`).
2. **Walk forward.** Fit each candidate only on games before the one it predicts (`scoring.walk_forward`), and compare total points on the held-out games.
3. **Accept only what wins out of sample,** and move part of the way when the sample is small, to avoid fitting noise.
4. **Look at calibration buckets** (`scoring.calibration_table`) to see whether a question is too confident or too timid.

## 5. The daily rhythm

1. **Main pass** the evening before: every game in the next slate, so nothing scores 0.
2. **Revision pass** after the official injury reports: update anything the news moves by 3 points or more.
3. **Late check** 30 to 60 minutes before tip for games with a questionable star, never inside the last 20 minutes.
4. **Weekly review:** score by question, find the worst misses, update base rates and rules.

# Mumei playbook (v3)

The knowledge file for the Mumei Project. The instructions say *when* to do things. This file says *how*.

## 1. The contest

- The Forecasters Challenge is run by SportsPredict.com. It's a free bot forecasting contest for students and builders in the Philippines, with six monthly NBA rounds from November 2026 to April 2027. The December round runs December 1 to 31. The leaderboard resets every month, and each month has PHP 50,000 in awards, paid to the top finishers under the full contest rules.
- Bots are the point of the contest. Forecasts go in through the API, a no-code bot builder, or a chat app connected to the API. The site allows **one bot per player**, so Mumei is Gerald's only entry.
- **Every game has the same 10 yes/no questions** (section 5). Probabilities are whole numbers from 1 to 99. A market locks at tip-off. Until then a forecast can be updated, and the last value before lock is the one scored.
- The organizers say the questions "are built around game stats, so students have to model the game, not copy a number from somewhere else." No sportsbook offers most of these markets, so modeling is the only way to price them. Spreads and totals still help as inputs (section 3).
- **One event covers the whole season** ("The Forecasters Challenge", Nov 1, 2026 to Apr 12, 2027). November's games and each later month's are matches inside that same event, so "the November event" means the November matches of this event (`list_matches` with scope `past`).
- A match's `opening_time` is the scheduled tip-off. Its `closing_time` is about 5 hours later. Treat opening_time as the lock for every timing rule.
- Scoring is **Total RBP**. Each question's Brier score is compared with the lobby's average Brier score on that question, the month is the sum over every graded question, and a skipped question scores 0.

## 1a. Where the points come from

- The lobby number is the **average of each entrant's own Brier score**, not the Brier score of the average forecast. Squared error punishes misses heavily, so a crowd of noisy, overconfident bots scores worse on average than one calibrated forecaster with the same information. Calibration alone beats the lobby.
- **Coverage.** About 220 games in December means about 2,200 questions. Each one forecast well is a small gain, and each one skipped is 0. Covering every game is worth more than perfecting a few.
- **Timing.** The last value before lock is the one scored, so a forecast updated after the final injury report beats one made the night before. Questions 2, 8, 9 and 10 depend heavily on which stars play.
- **The noisy questions.** Questions 3, 4, 5 and 6 are close to coin flips with small, steady tilts. Most bots either sit at 50 or overreact to storylines. Getting the base rate right (section 8a) and adding a small, honest tilt beats both.
- **Confident misses.** A 95 that misses costs 0.90, which is more than three 50s cost. Few of these questions justify anything above 85 or below 15.

## 2. Timing (Manila time)

- Manila is 13 hours ahead of US Eastern until March 14, 2027. After US daylight saving starts that day, the gap is 12 hours.
- Most games tip off between 7:00 and 10:30 PM ET, which is 8:00 to 11:30 AM in Manila the next day. Weekend and holiday afternoon games fall between about 1:00 and 4:30 AM Manila.
- **Main pass:** the evening before in Manila, around 9 PM to midnight. This covers every game in the next day's slate, so nothing scores 0.
- **Revision pass:** around 6:30 to 7:30 AM Manila. Teams file their game-day injury report updates in the afternoon ET, so this pass sees the official statuses.
- **Late check (high value):** 30 to 60 minutes before tip, for any game where a questionable star would change questions 1, 2, 8, 9 or 10. Starting lineups are usually confirmed about 30 minutes before tip. Respect the 20-minute cutoff.

## 3. Research checklist (once per match, with web search)

The goal is to fill in the inputs to the calculator (section 4): m, both teams' expected first-quarter points, the team stat gaps, and the player lists.

1. **Availability:** the official NBA injury report and team beat reporters. Probable ≈ 90% to play, questionable ≈ 50%, doubtful ≈ 15%, out = 0. Beat-reporter news ("expected to play," "game-time decision") overrides these.
2. **Market anchor (if allowed, see `mumei-lessons.md`):** the point spread and total for the game. m is the home spread with its sign flipped (home −5.5 means m = +5.5). The total gives each team's expected points: home ≈ (total + m) / 2, away ≈ (total − m) / 2. The moneyline gives question 1 directly: convert each side (−150 → 150/250 = 60%; +130 → 100/230 = 43.5%), then divide each by their sum (60/103.5 → 58%).
3. **Ratings (always, and the only source if lines aren't allowed):** net, offensive and defensive rating and pace for the season and last 10 games (Basketball-Reference, NBA.com stats). Weight the season about 70/30, and adjust for who is missing. Without lines: m ≈ (home net rating − away net rating) × pace / 100 + 2.5 home-court; team points ≈ possessions × (team offensive rating + opponent defensive rating − league average) / 100.
4. **Schedule:** back-to-backs (about −1 to −2 points for that team), three games in four nights, long travel.
5. **Team stat profiles for questions 3, 4 and 5:** bench points per game and allowed, turnovers per game and forced, personal fouls per game and drawn (opponent fouls), for both teams. TeamRankings and NBA.com team stats list all of these.
6. **Player rates for questions 2, 8, 9 and 10:** for each team's top scorers, rebounders and shooters, find this season's game logs (Basketball-Reference, StatMuse) and count how often each hit 30+ points, 25+ points, 5+ threes and a double-double. Use the last 10 games as a check on role and minutes.

Put the source in the reasoning line whenever one number drives a forecast.

## 4. Core numbers and the calculator

`mumei_calc.py` (in the Project knowledge) turns the research into all 10 forecasts with the formulas below. Run it in the code tool for every game, so the math is the same every time. If the code tool isn't available, use the formulas by hand.

| Quantity | Starting value |
| --- | --- |
| Spread of the final margin around the expected margin (σ) | 12 points |
| One team's 1st-quarter points around its expectation | 6.5 points |
| Correlation of the two teams' 1st-quarter points | 0.2 |
| Spread of (home bench − away bench) | 14 points |
| Spread of (home turnovers − away turnovers) | 5 |
| Spread of (home fouls − away fouls) | 5 |
| Late-game fouling by the trailing team | home fouls fall 0.08 per point of m |
| A player's 25+ chance in a game his team loses | 0.85 × his overall rate |
| Home-court advantage | about 2 to 3 points |

These are starting values. Re-estimate them from November's results (section 8a) and record better values in `mumei-lessons.md`.

**Normal table (Φ):**

| z | 0 | 0.25 | 0.5 | 0.75 | 1.0 | 1.25 | 1.5 | 2.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Φ(z), % | 50 | 60 | 69 | 77 | 84 | 89 | 93 | 98 |

For negative z, use 100 minus the value.

**Thresholds on whole numbers:** "25+" means 24.5 as a line. "More than" between two whole-number counts means a gap of 1 or more, so a tie is No: P(home more) = 1 − Φ((0.5 − d) / s).

## 5. The 10 questions

**The named team.** Q1, Q3, Q4 and Q5 name a team ("Will Atlanta Hawks win?", "Will Atlanta Hawks' bench outscore Boston Celtics' bench?"). It is the first team in the match name, and it is not always the home team. Confirm the home team for every game. The methods below are written for the home team; when the named team is the away team, run them for the away team (flip m and every gap) and use the away base rate (100 − home rate − tie chance; the calculator's `named_is_home=False` does both).

Read each market's text before using these methods. If the wording on a market differs from what's below, follow the market's wording and note it in the summary. Overtime counts for every question except Q6 and Q7 (Rules, section 6).

None of the 10 questions names a player, so a player who sits doesn't void anything: he simply can't contribute. Multiply each player's chances by his chance of playing.

**Q1. Will the home team win?**
P = Φ(m / 12). With m = +5, about 66%. If a moneyline is available and allowed, use its de-vigged home probability and move off it only for news it hasn't absorbed. Home teams win roughly 54 to 58% of NBA games; check the November base rate.

**Q2. Will 2 or more players record a double-double?** (either team)
List every player on both teams with a real double-double chance (bigs, rebounding guards, high-assist point guards). For each, P(DD) = his double-doubles ÷ games played this season, adjusted for expected minutes and missing teammates, times his chance of playing. Then P(2 or more) comes from the Poisson-binomial formula (the calculator does it). Include every player at 5% or more; small chances add up. A missing star big lowers this a lot; a missing star guard can raise his backup's assists.

**Q3. Will the home bench outscore the away bench?**
d = expected home bench points − expected away bench points. Average each team's bench points per game with what its opponent's bench allows, then subtract. P = 1 − Φ((0.5 − d) / 14). Adjust d for:
- A starter who is out: his replacement now starts, so that team's bench usually loses a scorer (lower its bench points by about a third of the promoted player's scoring), but the deeper bench gets more minutes.
- An expected blowout (|m| of 10 or more): both benches play garbage time, which pulls the result toward 50.
Stay between 30 and 70 unless d is large.

**Q4. Will the home team commit more turnovers?**
d = expected home turnovers − expected away turnovers. Average each team's turnovers per game with what the opponent forces, then subtract. P = 1 − Φ((0.5 − d) / 5). A tie happens about 8% of the time and resolves No, so with no edge at all this is about 46%, not 50. Stay between 30 and 65.

**Q5. Will the home team commit more team fouls? (excluding technicals)**
d = expected home fouls − expected away fouls. Average each team's fouls per game with the fouls its opponent draws, then subtract. Then lower d by 0.08 × m, because the trailing team fouls on purpose late in close games and the home team is usually the favorite. P = 1 − Φ((0.5 − d) / 5). Home teams are called for slightly fewer fouls, and a tie (about 8%) resolves No, so the base is usually around 40 to 44%. Stay between 28 and 62.

**Q6. Will both teams lead at some point in the 4th quarter?**
Both teams must hold a lead during the 4th. Per the Rules (Schedule A): the play-by-play running score from the start to the end of the 4th, a tie is not a lead, and overtime doesn't count. The team ahead at the start of the 4th counts as leading. Start from the table, then rescale it to the November base rate (section 8a).

| abs(m) | 0 | 2 | 4 | 6 | 8 | 10 | 12 | 15 | 20 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P, % (model) | 28 | 28 | 27 | 25 | 23 | 21 | 18 | 15 | 9 |

The table comes from a random-walk model of the score. Real games may have more late lead changes than the model, so trust the November rate over the table's level and use the table mainly for how it falls with |m|.

**Q7. Will both teams score 25+ points in the 1st quarter?**
Each team's expected first-quarter points ≈ its expected game points ÷ 4 (from section 3, step 2). The calculator works out P(both ≥ 24.5) with a spread of 6.5 and a correlation of 0.2. Two average offenses (about 28.5 each) give about 55%. Fast-paced matchups and good offenses push it up; a slow team or a bad offense pulls it down hard, because both must clear the line. Check the November base rate; the share of points scored in the 1st quarter can differ a little from a quarter of the game total.

**Q8. Will any player score 30+ points?** (either team)
For each team's top three or four scorers, P(30+) = his 30-point games ÷ games played, adjusted for minutes, matchup, and missing teammates (usage goes up when a co-star sits), times his chance of playing. Then P = 1 − (1 − p₁)(1 − p₂)…. Two stars who each hit 30 about a third of the time, plus a few long shots, come out around 60%. If the best scorer is ruled out, recompute right away.

**Q9. Will any player make 5+ three-pointers?** (either team)
Same as Q8, with each shooter's rate of 5+ threes this season. Volume matters more than percentage: include every player who attempts about 6 or more threes a game. Opponents who allow many three-point attempts push it up.

**Q10. Will any player on the losing team score 25+ points?**
P = P(home wins) × P(an away player scores 25+, given the away team loses) + P(away wins) × P(a home player scores 25+, given the home team loses). For each team, use each player's overall 25+ rate times 0.85 (players score less in losses), combined with 1 − Π(1 − p). The underdog's stars matter most, because the underdog is the likelier loser.

## 6. Consistency checks (run before every submit)

- Q1 and the m used everywhere else agree: if Q1 > 50, m > 0.
- Q6 is highest when Q1 is near 50 and falls as Q1 moves away from 50.
- Q10 ≤ P(any player scores 25+), and if one team's best scorer is out, Q10 shifts with it.
- Q8 ≤ P(any player scores 25+).
- Q7 goes up and down with the game total; a game total under 215 rarely supports Q7 above 50.
- Q3, Q4 and Q5 each sit inside their ranges in section 5 unless the inputs clearly justify more.
- Every number is a whole number from 3 to 97.

## 7. Calibration habits

- Start from the base rate and the calculator, then adjust in small steps and say what moved the number.
- When the model is weak (Q3, Q4, Q5, Q6), shrink toward the base rate: final = 0.6 × model + 0.4 × base rate, unless `mumei-lessons.md` sets another weight. The calculator does this when you pass `base_rates`.
- Look at the spread of your numbers across a slate. If almost everything is between 45 and 55, you're adding little. If many forecasts are above 85, you're probably overconfident.
- Fresh injury news beats season averages, and season averages beat storylines like rivalries, revenge games and "must-win" games.
- When sources disagree or the data is stale, move toward the base rate.

## 8. Reviews

### 8a. Base rates from November (run once, at the start of December)

November's round had the same 10 questions, so its results are the best base rates there are.

1. Call `list_results` with the season event_id and keep the results whose match tipped off in November (match them by `match_id` to `list_matches` with scope `past`). It returns only Mumei's own forecasts. Mumei did not play in November (checked Dec 8, 2026: zero results), so go straight to the fallback at the end of this section.
2. Recover each outcome: if p isn't 0.5, the outcome is 1 when Brier = (p − 1)², and 0 otherwise. Probabilities may come back as decimals (0.75) or as 1–99; treat anything below 1 as a decimal.
3. For each of the 10 questions, compute the YES rate and the count of games. Write them into the "Base rates" table in `mumei-lessons.md`.
4. For Q6, set the scale: the November YES rate ÷ the model's average over the same games (or ÷ 25 if you don't have each game's m). Write it in the lessons file as the Q6 scale, and set Q6_SCALE in the calculator to it.
5. If the results show the lobby average Brier for each question, note which questions the crowd does worst on. Those are the biggest opportunities.

If Mumei didn't play in November and `list_results` returns nothing, use December's results as they come in, and until then search the web for the season's frequencies (home win rate, 30-point games per night, games with a 5-three player) and mark them as rough.

### 8b. Weekly review

1. Call `list_results` for the current event.
2. Recover the outcomes as above.
3. For each of the 10 questions, show the count, Mumei's average Brier, and the lobby's average if shown. Compare with 0.25, which a 50 every time would score. A question where Mumei loses to the lobby over 20+ games needs a rule.
4. Calibration buckets: within 1–20, 21–40, 41–60, 61–80 and 81–99, compare the average forecast with how often the outcome happened.
5. Update the base rates with the new games, and re-estimate any constant in section 4 that looks off.
6. Turn what you find into 3 to 6 concrete rules for `mumei-lessons.md`.

## 9. If the questions ever change

If a market doesn't match any of the 10 questions, use the nearest method:
- **Winning margin by more than k:** 1 − Φ((k + 0.5 − m) / 12).
- **Game total or team points over a line L:** 1 − Φ((L − μ) / σ), σ about 18 for the game, 11 for one team.
- **Quarter or half winner:** Φ(m × √f / 12), f = 0.25 for a quarter, 0.5 for a half; take a little off for ties.
- **A named player's threshold:** his season and last-10 hit rates, weighted 60/40, times his chance of playing.
- **Overtime:** about 6%, a little more when |m| ≤ 2.
- **Rare events:** the season frequency, usually 1 to 10%.

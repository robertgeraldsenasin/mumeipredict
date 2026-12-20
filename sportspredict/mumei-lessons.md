# Mumei lessons (v5.1, Dec 20 2026)

Settings for the current round, base rates, and rules learned from reviews. Where this file and the playbook disagree, this file wins. The v3 copy of this file, the playbook and the calculator are in `archive/v3-2026-12-08/`.

## This round

(Unchanged from v3, Dec 8.)

- Event: "The Forecasters Challenge", id `6e54f461-33fd-4089-8c88-478880601c26`, Nov 1, 2026 to Apr 12, 2027. Each calendar month is its own contest; a game belongs to the month of its tip-off in Philippine time.
- Lobby: "The Forecasters Challenge" (public, classic), id `14e606a7-0334-4992-b9e0-5b0f9e49cdf9`. Joined Dec 8.
- A match's `opening_time` is the scheduled tip-off and the lock. Questions open 72 hours before.
- Scoring: points = 100 × (crowd's average Brier − Mumei's Brier) per question. Skipped = 0.
- Named team = first team in the match name = home team so far. Pass `named_is_home=False` if that ever changes.
- Ties: No on Q3, Q4, Q5. Q6: regulation 4th only, a tie is not a lead. Q7: 1st quarter only. Overtime counts everywhere else.
- Outside odds and lines are allowed.

## Review, Dec 12 (16 graded games, 160 questions)

Standing: rank 41 of 78, −55.2 RBP (get_event_standing, Dec 12).

| Q | Mumei avg | Crowd avg | YES rate | Mumei Brier | Crowd-mean Brier | RBP |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 win | 44 | 44 | 44% | 0.272 | 0.275 | +16.0 |
| Q2 2+ DD | 48 | 50 | 56% | 0.249 | 0.270 | +45.9 |
| Q3 bench | 49 | 50 | 38% | 0.245 | 0.198 | **−55.2** |
| Q4 turnovers | 46 | 49 | 62% | 0.260 | 0.215 | **−64.3** |
| Q5 fouls | 45 | 49 | 62% | 0.260 | 0.228 | **−43.4** |
| Q6 both lead 4th | 26 | 33 | 38% | 0.253 | 0.246 | −2.7 |
| Q7 both 25+ Q1 | 50 | 52 | 44% | 0.246 | 0.251 | +14.0 |
| Q8 30+ | 53 | 54 | 50% | 0.248 | 0.246 | +11.6 |
| Q9 5+ threes | 49 | 57 | 62% | 0.241 | 0.236 | +3.0 |
| Q10 loser 25+ | 52 | 52 | 38% | 0.239 | 0.246 | +19.9 |

Diagnosis: the loss is not overconfidence. 129 of 160 forecasts sat between 41 and 60, and Q3/Q4/Q9 were the same number (49/46/48) in every game. Those were placeholders: no team stats went into the calculator. The crowd used team stats and picked the right side of Q3 in 13 of 15 games and Q4 in 13 of 16. Q3–Q5 alone cost −163 RBP; the other seven questions earned +108.

Backtest of the v4 team-stat model on the same 16 games (stats fetched Dec 12, so slightly optimistic): Q3 Brier 0.245 → 0.187, Q4 0.260 → 0.180, Q5 0.260 → 0.201, all better than the crowd.

## Base rates (home / named team)

| Question | v4 value | Why |
| --- | --- | --- |
| Q1 | 55 | season home win rate (web) |
| Q2 | 50 | unchanged; December 56% (n=16) |
| Q3 | 47 | ties resolve No; December 38% |
| Q4 | 48 | December 62%, crowd 49; was 46 |
| Q5 | 46 | December 62%, crowd 49; was 42 |
| Q6 | 31 | December 38%, crowd 33; was 25. Q6_SCALE 1.15 |
| Q7 | 55 | unchanged; December 44% |
| Q8 | 50 | unchanged; December 50% |
| Q9 | 58 | December 62%, crowd 57; was 50 |
| Q10 | 52 | December 38% (n=16, keep watching) |

## Better constants for this season (in `mumei_calc.py` v4)

- SIGMA_BENCH 12 (was 14). Backtest best between 10 and 12.
- Shrink weight on the model: Q3, Q4, Q5 0.8; Q6 0.6 (was 0.6 for all). Use 0.4 only if the team tables could not be checked.
- Caps after shrink: Q3 22–78, Q4 27–73, Q5 25–72.
- Q6_SCALE 1.15.
- Team-stat tables (bench ppg, turnovers and forced, fouls and drawn, threes made) are built into the calculator, dated Dec 11–12. `team_gaps(home, away)` returns bench_gap, tov_gap, foul_gap. Five teams' bench ppg are estimated at 27.5 (76ers, Kings, Spurs, Wizards, Nuggets: below statmuse's top 25). Refresh the tables weekly from teamrankings.com (turnovers-per-game, opponent-turnovers-per-game, personal-fouls-per-game, opponent-personal-fouls-per-game, three-pointers-made-per-game) and statmuse ("highest team bench ppg").

## Rules from reviews

- [Dec 12] Never submit Q3, Q4 or Q5 without team_gaps(). The calculator now raises an error on all-zero gaps. Evidence: 48 questions, Brier 0.255 vs crowd 0.214, −163 RBP.
- [Dec 12] Never submit the same number on a question across a whole slate. If Q2, Q3, Q4 or Q9 is identical in every game, the inputs were skipped. Evidence: Q3 = 49 in 16 of 16 games.
- [Dec 12] Q4 and Q5 are not coin flips: season turnover and foul rates differ by up to 5 per game between teams. Move to 25–35 or 65–73 when the gap is 3 or more.
- [Dec 12] A starter ruled out moves bench points: subtract about a third of the promoted player's ppg from that team's bench with `home_out=`/`away_out=` in team_gaps.
- [Dec 12] Q9 starts at 58, not 50. Team threes made per game barely predicted it (backtest), so tilt only ±1 per combined three above league, and rely on the shooter list when you have one.
- [Dec 12] Q6 starts near 31. Mumei's 25s lost to the crowd's 33s.
- [Dec 12] Q1, Q2, Q7, Q8, Q10 were fine (+107 RBP). Keep those methods.

## Strategy review, Dec 12 (v4.1): what it takes to climb

- The standing from get_event_standing is season-long (Nov + Dec). The leader's +4,033 comes mostly from volume: 208 November games plus December. Mumei skipped November and 44 of the first 60 December games. At about +1.5 RBP per question over ~2,700 questions, the leader is not doing anything magic; they forecast every game.
- The connector shows only Mumei's own forecasts plus `crowd_value` (the lobby mean) after a market closes. Other bots' individual forecasts are not visible, so "copy the best bot" is not possible. What the crowd data does show: the crowd underrates Q9 (57 vs 62% YES) and Q6 (33 vs 38%), and overrates Q10 (52 vs 38%). Lean against those, gently.
- Paradigm change, in order of value:
  1. **Coverage first.** Forecast every open game as soon as it opens (72 hours ahead), even with team-level inputs only. A moderate, data-based forecast beats a skip (0) on average. Then refine.
  2. **Team-stat model for Q3–Q5** (v4). Biggest per-question edge found.
  3. **Lines when posted.** Before a line exists, use `game_from_ratings()`. Replace m and the total with the spread and total once books post them (usually the day before).
  4. **Player props for Q2, Q8, Q9, Q10.** Sportsbook player prop lines (points, threes, double-double) are allowed and are the best inputs there. Convert each to a probability and combine with the calculator.
  5. **Last update before lock.** Re-run any game where a starter is ruled in or out (Q1, Q3, Q8–Q10 move most).
- [Dec 12] The first-pass forecasts for the Dec 15 (Manila) games used team-level inputs only for Q2 (53), Q8 and Q10 (total- and spread-tilted). Refresh them with player data in the daily pass.
- [Dec 12] Q1 source: market-guy.com/sports/basketball/nba lists Polymarket/Kalshi win % for every game about 2 weeks ahead, plus spreads and totals for the next day or two. De-vig (home / (home + away)) and use it as Q1; derive m = 12 × Φ⁻¹(Q1) for Q5, Q6 and Q10. It moved Grizzlies–Warriors (Dec 15) from 71 to 51, so the market sees things the ratings don't.
- [Dec 12] Scheduled runs (in the "Recalibrate Mumei" thread): main pass 9:47 PM daily, pre-tip refreshes 7:13 AM and 9:43 AM daily plus 12:47 AM Sun/Mon for US weekend afternoon games, weekly review Monday 2:23 PM, month rollover on the 1st at 6:11 PM (all Manila time).

## Weekly review, Dec 14 (30 graded December games, 300 questions)

Standing: rank 29 of 81, +100.5 RBP (was rank 41, −55.2 on Dec 12). The 14 games graded since the v4 switch earned **+155.7** (about +11 per game).

| Q | Last 14 games RBP | Dec YES rate (30) | Note |
| --- | --- | --- | --- |
| Q1 | +22.4 | 43% | market win % works |
| Q2 | **−34.9** | 50% | worst: still 46–47 placeholders from the old method; crowd Brier 0.210 vs ours 0.245 |
| Q3 | +30.6 | 43% | team model working |
| Q4 | +19.8 | 57% | |
| Q5 | **+40.4** | 63% | best |
| Q6 | +26.6 | 33% | base 31 right |
| Q7 | +8.6 | 40% | forecasts too high (50 avg) |
| Q8 | +24.5 | 53% | |
| Q9 | +11.3 | 70% | still too low (58 avg) |
| Q10 | +6.5 | 50% | |

Calibration (last 14 games): 21–40 bucket said 30, hit 29; 41–60 said 52, hit 51; 61–80 said 68, hit 94 (18 forecasts, +72 RBP), so the confident calls were if anything too timid.

Changes (v4.2, backtest on all 30 games):
- SIGMA_BENCH 12 → 11 and Q3 model weight 0.8 → 0.9 (Q3 Brier 0.186 → 0.179; crowd 0.197).
- Q4 base 48 → 50. Q5 base 46 → 50 and a new FOUL_HOME_ADJ = +0.5 (home team called for more fouls in 63% of games; backtest best was +1.0, half used). Q5 Brier 0.192 → 0.185.
- Q9 base 58 → 62 (YES 70% over 30 games, crowd 57). Q7 base 47 → 44 (YES 40%).
- Team tables refreshed Dec 14 (turnovers, forced, fouls, drawn, scoring margin). Bench ppg source still shows Dec 9 data.

Rules:
- [Dec 14] Q2 is now the weakest question. Count real double-double candidates (bigs averaging 9+ rebounds, point guards averaging 8+ assists) on both teams and use their season DD rates; don't leave 46–47. Without data, use 50, not 46.
- [Dec 14] Forecasts above 60 hit 94% (n=18). When the market and team stats agree, don't shrink further toward 50.

## Recalibration round 2, Dec 15 (v4.3)

Goal from Gerald: pass the top 20 and reach the top 10 or higher.

What the connector shows: get_event_standing gives only the leader's score (+4,116) and the 10 ranks either side of Mumei (rank 19 is +310). It does not show the top 10's names, forecasts or methods, and list_results only shows the lobby's average (crowd_value). So copying the top bots is not possible; the comparison is with the crowd.

Findings (300 graded questions, 30 games):
- Biggest single losses were all old-method placeholders (Q2 at 46–47 on YES, Q4/Q5 at 45–48). None came from the v4 team model.
- Q3–Q5: the model beats the crowd clearly (backtest Brier .178/.194/.189 vs crowd .197/.219/.223), and stretching it further from 50 kept improving the score up to 1.3x on the logit scale. The model was still too timid.
- Q9: YES 70%, crowd 57. Base 66 now (was 62).
- Q2, Q8, Q10: both Mumei and the crowd sit near 0.24 (coin flip). A player-level model built from season per-game stats (mumei_players.py) showed no signal over 30 games without game-day injury data, so its raw levels are not used. Use it only for injury deltas.
- Logit stretch on Q1 and Q6 did not help consistently. Leave them alone.

Changes (v4.3):
- STRETCH = 1.15 on Q3/Q4/Q5 after the shrink (half the backtest-optimal step). Caps widened: Q3 18–82, Q4 23–77, Q5 21–76.
- Q9 base 66; q9_from_teams clamp 57–75.
- mumei_players.py + players.csv (basketball-reference per-game, Dec 13): injury_delta(home, away, p_home, h_out, a_out) gives the shift in Q2/Q8/Q9/Q10 when listed players are out, at half weight. Example: Luka out for the Lakers → Q8 −17, Q9 −18, Q2 −11, Q10 −6.
- mumei_daily.py applies the stretch and keeps two same-named matches apart (#2 suffix).

How to climb (the realistic path): there are about 8–9 games a day for the rest of December. At about +1 RBP a question that is about +80 a day, about +1,300 by month end, which is enough to pass rank 19's +310 within a week if the edge holds. The edge comes from Q3–Q5 (model), Q1 (market odds), Q9 (base rate), and pre-tip injury refreshes. No method can make up November, which the leader banked.

## Dec 15 slate review (v4.3.1)

11 games, −75.3 RBP (rank 29 → 32, +25.3 total). By question: Q3 −47.0, Q5 −29.4, Q10 −16.4, Q2 −14.7, Q9 +24.9, Q6 +13.6, others near 0.
- Q3: home benches outscored in 9 of 11. The manual bench cuts for stars out (Luka → Lakers Q3 18, Tatum → Celtics 63) went the wrong way both times: when a starter sits, the remaining bench plays more minutes. **Rule: no bench_out cut for a starter ruled out.** Q3 base 47 → 50 (YES 54% over 41 games). Backtest on all 41 games still prefers v4.3's weight 0.9 + stretch 1.15 (Brier .192 vs crowd .197), so the edge narrowed but held.
- Q5: home fouled more in only 4 of 11 tonight. On 41 games the home adjustment +0.5 and stretch still score best (.214 vs crowd .233). Keep; this was variance.
- Q2/Q10: the player-model injury deltas lowered both and cost about 31 RBP. injury_delta now returns only Q8 and Q9. Q10 default is 0.52 − 0.004·|m| (YES 54% over 41 games).

## Recalibration round 3, Dec 16 (v4.4)

Standing: rank 37 of 86 at −6.3 (was 29th at +100.5 on Dec 14). Last 13 games: −106.9 RBP. Q3 bench alone: −98.9 in those 13 games.

Root causes found (43 graded games, 430 questions):
1. **Bench table had five invented values.** Denver, Philadelphia, Sacramento, San Antonio and Washington were set to 27.5 because the Dec 9 statmuse list only showed 25 teams. Denver's real figure is 31.5, which is why Blazers–Nuggets went out at 82 and lost 37.4 RBP. Now all 30 teams come from statmuse team pages (Dec 16). **Rule: never fill a stat table with an estimate. Fetch each team's page.**
2. **Manual injury cuts to bench (rule dropped Dec 15)** and the player-model deltas on Q2/Q10 both lost.
3. **Submitted numbers were worse than the model.** On all 43 games, the v4.4 model scores Q3 .189 / Q4 .199 / Q5 .205 (Brier) against submitted .241 / .238 / .239 and crowd .203 / .224 / .231. Most of that gap is the Dec 8–11 placeholders, the invented bench values and the manual tweaks.
4. **Honest caveat:** on the latest 13 games alone, no Q3 or Q5 setting beat the crowd (Q3 best .248 vs crowd .215). Either the crowd got sharper or those games were noisy. Caps are tightened so a bad night costs less.

Changes (v4.4):
- BENCH: all 30 teams real (statmuse, Dec 16).
- Q4: SIGMA_TOV 5 → 4.5, weight 0.8 → 0.9, new TOV_HOME_ADJ +0.5 (home team had more turnovers in 58% of games), caps 25–75.
- Q5: SIGMA_FOULS 5 → 4.5, weight 0.8 → 0.9, FOUL_HOME_ADJ 0.5 → 1.0 (home team fouled more in 58%), caps 28–72.
- Q3: caps 18–82 → 25–75. σ 11, weight 0.9 and stretch 1.15 unchanged.
- Q8 default: 0.55 + 0.003·(total − 226), clamped 45–65 (YES 56%, crowd 53). Q2 default 0.52 (YES 53%).
- Kept: Q1 = market (beats the crowd, .232 vs .237), Q6 (beats the crowd), Q9 base 66.

Where the edge is (43 games, ours vs crowd Brier): Q1 .232/.237, Q6 .218/.222, Q9 tie, Q4–Q5 model clearly better in backtest. No edge: Q2, Q7, Q8, Q10. Keep those at base rates and never move them more than about 5 points on news.


## Recalibration round 4, Dec 17 (v5). This section wins over older ones.

Standing before: rank 32 of 54, −49.0 RBP. The Dec 17 slate (13 games) lost −42.8, mostly Q9 −63.4 (only 5 of 13 YES while Mumei sat at 64–68) and Q2 −15.2.

Method: exact lobby RBP backtest. For every graded market, lobby Brier = Mumei Brier + RBP/100, so any alternative forecast can be scored exactly. Walk-forward: each method is fit only on earlier games and scored on the last 36 of 56.

| Q | Submitted | Best alternative (walk-forward) | Decision |
|---|---|---|---|
| Q5 fouls | +19 | margin-only logistic +166 (fixed 0.30/0.10: +199) | **New model** |
| Q9 5+ threes | −46 | flat 60–62: +11 to +15 | **Flat 61** |
| Q10 loser 25+ | +11 | flat 52–54: +21 to +24 | **Flat 53** |
| Q3 bench | −87 | v4.4 bench model −6 (all others worse) | keep v4.4 |
| Q4 turnovers | +21 | v4.4 model +24 | keep |
| Q2 | −43 | nothing beat it; crowd +28 | keep 52, open problem |
| Q1, Q6, Q7, Q8 | positive | — | keep |

What was wrong:
1. **Q5 used the wrong driver.** Whether the home team fouls more depends mostly on the expected margin (underdogs and trailing teams foul more), not on season foul rates. Corr(outcome, market win %) = −0.41; the team PF tables added noise. v5: P(home fouls more) = logistic(0.30 − 0.10·m), m = 12·Φ⁻¹(Q1). m = −10 → 79, 0 → 57, +10 → 33. Caps 22–78. No shrink or stretch on Q5.
2. **Q9 tilts had zero signal** (corr −0.03 over 56 games) and the base of 66 was too high for recent games. v5: flat 61. Move it only for a confirmed star shooter out (−3) and never above 64.
3. **Q10's margin tilt hurt.** v5: flat 53, no injury tilts.
4. Q3 lost mostly on older versions; the v4.4 bench model is about break-even against the lobby. The lobby beats us on Q3 (crowd Brier .197) with information we have not found yet; do not add manual bench tweaks.

Rules from this round:
- Q5 comes only from `q5_from_margin(m)`. Refresh it whenever the market moves 3+ points.
- Q9 = 61 and Q10 = 53 unless a star is ruled out (Q9 −3; Q10 unchanged).
- Keep using the exact-RBP backtest (lobby Brier = own Brier + RBP/100) for every future change, and accept a change only if it wins walk-forward.


## Recalibration round 5, Dec 20 (v5.1)

Graded games: 75 (19 new since v5). On those 19 new games v5 scored +229 RBP, so the v5 rules for Q1, Q3, Q4, Q5, Q6, Q7 and Q8 stay unchanged.

| Q | Last 55 games, as submitted | Best tested alternative | Decision |
|---|---|---|---|
| Q2 2+ DD | −106 (−63 on the 19 new games) | flat 52 + 0.5 × (player model − 0.456): +28 over 75 games, versus −86 for flat | **adopt** |
| Q9 5+ threes | −41 | flat 61 + 0.5 × (player model − 0.497): +63 over 75, better in all 3 blocks of 25 games | **adopt** |
| Q10 losing team 25+ | +16 | flat 53 + 0.5 × (player model − 0.528): +68 over 75, versus +32 | **adopt** |
| Q5 fouls | v5 margin model +198 | refit on the margin +113; foul gap plus margin +58 | keep v5 |
| Q3 bench | v5 +103 | refits +28 to +39 | keep v5 |
| Q4 turnovers | v5 +69 | refits −6 to +21 | keep v5 |
| Q6 both lead in the 4th | +106 | logistic on the margin +117 (small gain) | keep for now, re-test at 100 games |
| Q8 30+ scorer | +66 | player-model blends lower | keep |

Rules:
- Q2, Q9 and Q10 come from `mumei_calc.player_blend(home, away, p_home, home_out, away_out)`. It needs mumei_players.py and players.csv in the same folder. Pass ruled-out players by name in home_out/away_out.
- The blend is centred on the flat base rate, so the player model only tilts each game. Don't use the raw player-model level, because its Q9 level is about 11 points too low.
- players.csv is dated Dec 13. Refresh it when it's possible (basketball-reference per-game table).

# Mumei lessons

Settings for the current round, base rates, and rules learned from weekly reviews. Where this file and the playbook disagree, this file wins. Gerald updates it and re-uploads it to the Project.

## This round

Updated Dec 8, 2026 from the full Contest Rules (effective Nov 1, last updated Nov 2, 2026) (pasted into the project). Every earlier "check" item is now settled.

- Event: one event for the whole season, "The Forecasters Challenge", id `6e54f461-33fd-4089-8c88-478880601c26`, Nov 1, 2026 to Apr 12, 2027 (from list_events). Under the Rules, each calendar month is still its own contest, with its own leaderboard and prizes. A game belongs to the month of its scheduled tip-off in Philippine time.
- Lobby: "The Forecasters Challenge" (public, classic), id `14e606a7-0334-4992-b9e0-5b0f9e49cdf9`. Mumei joined on Dec 8, 2026.
- Eligible games: regular-season NBA games. Questions open 72 hours before the scheduled tip-off. They lock at the scheduled tip-off, or at the actual start if that is earlier. That is a match's `opening_time`; `closing_time` (about 5 hours later) is not the lock.
- Forecasts: whole numbers from 1 to 99 (Mumei stays within 3 to 97). The last forecast received before lock counts.
- Scoring: points = 100 × (crowd's average Brier − Mumei's Brier) on each question, where the crowd average includes Mumei. The month's score is the sum over graded questions. A skipped question scores 0, and void games are not scored.
- Qualifying: each month has a minimum number of forecasts, announced on the Platform (November: 100). Forecasts on void games still count toward it. Check the December minimum on the site.
- Home team (Q1, Q3–Q5): the team listed as home on the NBA's published schedule. The markets name a team ("Will Atlanta Hawks win?"), and the name is the first team in the match name. So far that has always been the home team (both games on Dec 8 were played at the named team's arena). Confirm it for every game, and pass `named_is_home=False` if a named team is ever the away team.
- Ties: No on Q3, Q4 and Q5 (Schedule A). The calculator already treats them this way.
- Q6: decided from the play-by-play running score from the start to the end of the 4th quarter. A team leads when it is ahead, and a tie is not a lead. The team ahead at the start of the 4th counts as leading. Overtime does not count.
- Q7: the 1st quarter of regulation only.
- Overtime: counts for every question except Q6 and Q7.
- Q2 double-double: 10 or more in two of points, rebounds, assists, steals and blocks, with players on both teams counted.
- Outside odds and lines: allowed. The Rules say a bot can use any method, including statistical models. Use spreads, totals and moneylines as inputs.
- Grades become final 24 hours after the game ends. A game is void if it is postponed, cancelled, or doesn't start within 6 hours of its scheduled tip-off.
- Entries: one bot per account. Hand-entered forecasts are a separate entry, and only the higher-ranked of a person's two entries can win a prize.
- Fair play: don't break the API's rate limits. On a 429, wait instead of retrying fast.
- Eligibility: Philippine-based players, 13 or older (guardian consent if under 18). Prize winners are ID-verified.

## Base rates

All rates are for the HOME team on Q1 and Q3–Q5; the calculator flips them when the named team is away. Mumei has no November results (list_results was empty on Dec 8), so the column below holds web-sourced season rates where one was found, and December's own results get added from the weekly review.

| Question | Starting value | Season rate (web, Dec 8) | Games | December so far |
| --- | --- | --- | --- | --- |
| Q1 home team wins | 55 | 55 (2025-26: 679 of 1,225; 2024-25: 54.4%) | 1,225 | |
| Q2 2+ double-doubles | 50 | | | |
| Q3 home bench outscores away bench | 49 | | | |
| Q4 home commits more turnovers | 46 | | | |
| Q5 home commits more team fouls | 42 | | | |
| Q6 both teams lead in the 4th | 25 | | | |
| Q7 both teams 25+ in the 1st quarter | 55 | | | |
| Q8 any player 30+ | 50 | about 50 (rough: about 850 30-point games in 2024-25, about 0.7 a game) | about 1,230 | |
| Q9 any player 5+ threes | 50 | | | |
| Q10 any player on losing team 25+ | 55 | not found; probably a bit high given Q8 | | |

Q6 scale (YES rate ÷ model average): 1.0 until measured from December results.

Sources: home win rates from splashsports.com's NBA home-court table; 30-point games summed from StatMuse's 2024-25 leaders (top 25 players had 555) plus an estimate for the rest. Every other row is still the kit's starting estimate.

## Better constants for this season

(None yet. Example: margin σ = 12.4 from the last 300 games, Dec 2026.)

## Rules from reviews

Format: `- [date] rule. Evidence: n questions, average Brier x.`

(None yet.)

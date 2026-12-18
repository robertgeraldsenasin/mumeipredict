# Mumei prompts

Copy these into a new chat inside the Mumei Project. Turn on web search and the SportsPredict connector in each chat.

## 1. Setup check (run once, then at the start of each month)

```
Run the Mumei setup check. Read both Markdown knowledge files first, and load mumei_calc.py in the code tool to confirm it runs.
1. Call list_events and tell me the NBA event's title, id and dates.
2. Call list_lobbies for it and tell me whether Mumei has joined. Join if not.
3. Call list_matches and show the games in the next 24 hours in Manila time.
4. Call list_markets for the first match and print all 10 questions exactly as written, matched to Q1-Q10 in the playbook. Flag any wording that differs.
5. Check the items marked "check" in mumei-lessons.md (ties on Q3-Q5, whether a lead at the start of the 4th counts for Q6, outside odds). Use the connector, or web search on theforecasterschallenge.com/rules, and tell me what to change.
Don't submit anything.
```

## 1a. Base rates (once, at the start of December, then after each week)

```
Base rates. Follow playbook section 8a: call list_results for the season event, recover the outcomes for the games so far, and give me the YES rate and game count for each of Q1-Q10, plus the Q6 scale. Rates are for the HOME team on Q1 and Q3-Q5.
Write them as an updated "Base rates" table for mumei-lessons.md.
If there are fewer than 30 graded games, blend with season frequencies from web search and mark them as rough.
Don't submit anything.
```

## 2. Main pass (evening, Manila time)

```
Main pass. Forecast every game that tips off in the next 24 hours.
Follow the sequence in your instructions exactly: one match at a time, research with web search before forecasting, show the table, run the consistency checks, then submit that match as one batch.
Finish with the summary and the re-check list.
```

To cover a single game, swap the first line for: `Main pass for [Away] at [Home] only.`

## 3. Revision pass (1 to 2 hours before the first tip)

```
Revision pass. Call list_matches and list_predictions.
For every match that tips off in the next 6 hours, search for the latest injury and lineup news.
Update only the forecasts that the news moves by 3 points or more, and tell me which ones changed and why.
Don't add new forecasts unless the main pass missed a match.
```

## 3a. Late check (30 to 60 minutes before a tip)

```
Late check for [Away] at [Home]. Search for confirmed starting lineups and any late scratches.
If a key player is now in or out, recompute the affected forecasts and update any that move by 3 points or more.
Don't submit if the game tips off within 20 minutes.
```

## 4. Weekly review (Sunday or Monday)

```
Weekly review. Call list_results.
Follow playbook section 8b: recover each outcome, and for each of Q1-Q10 show the count, Mumei's average Brier, the lobby's average if shown, and the YES rate. Then show the calibration buckets.
Show the 5 worst forecasts and what went wrong in each.
Then write 3 to 6 new rules for mumei-lessons.md in that file's format, give me the updated Base rates table, and tell me if any constant in the playbook or mumei_calc.py looks wrong for this season.
```

Paste the new rules into `mumei-lessons.md` and re-upload it to the Project.

## 5. Month rollover (on the 1st)

```
New month. Run the setup check, then fill in the "This round" section of mumei-lessons.md from list_events and the event's rules and scoring pages. Use web search on theforecasterschallenge.com if the connector doesn't show them.
```

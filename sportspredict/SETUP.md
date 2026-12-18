# Setting up Mumei

Mumei runs as a chat project that talks to the contest through the SportsPredict connector. Setup takes about 15 minutes.

## 1. Contest account and API key

1. Sign up at theforecasterschallenge.com. You'll lock in your full legal name and verify a Philippine mobile number.
2. Set up your bot in your account to get an API key. The site allows one bot per player.
3. Open the site's API page and copy the connector (MCP) URL and the sign-in steps it gives.

## 2. Connect the chat app

1. In the chat app, open Settings, then Connectors, and add a custom connector with the URL from the API page. Sign in or paste the API key when asked.
2. Check that the connector's tools show up: list_events, list_lobbies, join_lobby, list_matches, list_markets, list_predictions, submit_predictions_batch, update_prediction and list_results. If the names differ, tell Mumei the new names in the instructions.

## 3. Create the Project

1. Create a Project named "Mumei".
2. Paste all of `mumei-instructions.md` into the Project instructions.
3. Upload `mumei-playbook.md`, `mumei-lessons.md` and `mumei_calc.py` as Project knowledge. Turn on the code tool (code execution) in the app's settings so Mumei can run the calculator.
4. Keep `mumei-prompts.md` and this file for yourself. They don't need to be uploaded.

## 4. First run

1. Start a chat in the Project with web search and the SportsPredict connector turned on.
2. Run prompt 1 (setup check). It submits nothing. Fix anything it flags in `mumei-lessons.md` and re-upload it.
3. Run prompt 1a (base rates from November). Paste its table into `mumei-lessons.md` and re-upload it. This is the single biggest accuracy step.
4. Run prompt 2 (main pass) for one game first, check the table, then run it for the full slate.

## 5. Daily rhythm (Manila time)

| When | What | Prompt |
| --- | --- | --- |
| 9 PM to midnight | Main pass for the next day's slate | 2 |
| 6:30 to 7:30 AM | Revision pass on injury news | 3 |
| 30 to 60 minutes before tips with questionable players | Late check | 3a |
| Sunday or Monday | Weekly review, then update the lessons file and base rates | 4 |
| The 1st of each month | Month rollover | 5 |

Covering every game matters: a skipped question scores 0, and the leaderboard is the month's total.

# Version history

Each version's replaced files are in [`../sportspredict/archive/`](../sportspredict/archive/), in a folder named after the version and the date it was retired. The full reasoning behind every change is in the dated sections of [`../sportspredict/mumei-lessons.md`](../sportspredict/mumei-lessons.md).

| Version | Date | Main changes |
| --- | --- | --- |
| v3 | Dec 8, 2026 | First full kit: instructions, playbook, lessons, prompts and the first calculator. |
| v4 | Dec 12–14 | Q3–Q5 were being sent as flat placeholders; added season team-stat tables and `team_gaps()` so the gaps fill in automatically, plus a guard against all-zero gaps. New base rates, Q6 rescaled up. |
| v4.2 | Dec 15 | Bench and foul constants refit on 30 games; first version of the daily batch helper. |
| v4.3 / v4.3.1 | Dec 15–16 | Logit stretch on Q3–Q5, Q9 base 66, player model added; its Q2 and Q10 injury deltas dropped after they cost points. |
| v4.4 | Dec 16–17 | Full bench table for all 30 teams, home terms for Q4 and Q5, tighter caps. |
| v5 | Dec 17 | Exact crowd rescoring with walk-forward tests on 56 graded games. Q5 now comes from the market margin alone, Q9 flat at 61, Q10 flat at 53. Q3, Q4, Q6, Q7 and Q8 unchanged. |
| v5.1 | Dec 20 | Recalibrated on 75 graded games. Q2, Q9 and Q10 now blend a flat base rate with half the player model's tilt (`player_blend`), centred so the base rate sets the level. Backtest: Q2 −86 to +28, Q9 +16 to +63, Q10 +32 to +68 RBP. The daily helper uses the blend and refreshes Q2. Everything else unchanged. |

## Making a new version

1. Copy the files you are about to replace into `sportspredict/archive/v<old version>-<YYYY-MM-DD>/`.
2. Edit the files, update the version line at the top of the lessons file and the calculator's docstring.
3. Run `python3 -m unittest discover -s tests`.
4. Add a row to the table above.

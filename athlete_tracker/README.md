# DeeFit: Athlete Progress Tracker

A small Flask web app. A trainer logs athletes' test results, goals, and at-home plans.
Each athlete logs in on their phone and sees only their own progress and plan.

## Files
| File | What it does |
|---|---|
| `app.py` | Every page (route) and the login checks. |
| `db.py` | Connects to Postgres and runs SQL. |
| `logic.py` | Math: personal records, progress %, feet/inches formatting. |
| `test_logic.py` | Tests for `logic.py`. Run `python test_logic.py`. |
| `schema.sql` | The database tables. |
| `seed.py` | Creates the tables, the starting test list, and your trainer login. |
| `templates/` | The HTML pages. `_progress.html` is the goal/chart card both roles see. |
| `public/style.css` | The phone-first stylesheet. |

## How "lower is better" works
Each test has a `lower_is_better` flag (true for sprints and agility, false for jumps and lifts).
- **PR** = `min` or `max` of results, depending on the flag.
- **Progress %** = `(best - start) / (target - start)`. This one formula works both ways because both parts flip sign together.
- **Charts** flip the y-axis for times, so the line always goes up when the athlete improves.

## Deploy on Vercel
1. In Vercel, import the GitHub repo and set **Root Directory** to `athlete_tracker`.
2. In the Vercel project, go to **Storage → Create Database → Neon**. This adds `DATABASE_URL` automatically.
3. In **Settings → Environment Variables**, add `SECRET_KEY` with a long random value. To make one, run `python -c "import secrets; print(secrets.token_hex(32))"`.
4. Redeploy.
5. On your computer, copy `DATABASE_URL` from Vercel and run the seed once (Windows PowerShell):
   ```
   pip install -r requirements.txt
   $env:DATABASE_URL="postgres://...paste..."
   python seed.py
   ```
6. Visit your Vercel URL and log in as the trainer.

## Run locally
Do the same as step 5, then run `python app.py` and open http://127.0.0.1:5000.

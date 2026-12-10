# Athlete Progress Tracker — Design (1 page)

## Why
I test youth athletes on physical metrics, but the numbers live only in my notes.
Athletes can't see their progress, and their at-home plans get lost.
**Success:** at least 3 real athletes log in on their phones, see progress toward their goals, and follow their plan.

## Goals / Non-goals
- Goals: trainer enters results, goals, and plans; athletes see only their own data (read-only); mobile-friendly; hosted online.
- Non-goals: public sign-up, email, team features, storing individual trials.
- Anti-goals: any way for one athlete to see another athlete's data; code the student can't explain line by line.

## Approaches considered
- **Flask + Postgres (Neon) on Vercel** — PICKED. Vercel deletes local files, so SQLite can't persist there; Neon is a free hosted DB added from the Vercel dashboard.
- Flask + SQLite on PythonAnywhere — simplest code, but the user wants Vercel.
- Java web server — 3–4x more boilerplate for the same result.

## Stack
Python 3, Flask, psycopg (Postgres driver), werkzeug.security (password hashing), Jinja templates, one CSS file, Chart.js from a CDN. No ORM, no build step.

## Data (6 tables)
users, test_types (with `lower_is_better` and `display_format`), test_results (best mark per session plus a note),
goals (one per athlete per test, with `start_value`), plan_items (one row per workout), workout_logs (stretch).

## Key rules
- PR = min (lower is better) or max (higher is better).
- Progress % = (current − start) / (target − start), clamped to 0–100. This works for both directions.
- Times use a reversed chart axis so "up = better".
- Broad jump is stored in inches and shown as 8' 6".
- Athlete pages use `session['user_id']` only, never an ID taken from the URL.
- Every SQL query uses placeholders.

## Files
- `app.py`: routes.
- `db.py`: queries.
- `logic.py` + `test_logic.py`: math and its tests.
- `schema.sql` + `seed.py`: tables, the trainer account, and the starting tests.
- `templates/`, `static/style.css`, `requirements.txt`, `vercel.json`.

## Left to builder
Exact styling, page wording, and seed test list details.

# DeeFit Worklog

**Project:** DeeFit (Athlete Progress Tracker), a web app for youth athletic training
**Date:** December 10, 2026
**Live site:** https://free-coding-project-athletetracker.vercel.app
**Repo:** https://github.com/tmiskin33/Free-Coding-Project
**Stack:** Python, Flask, Postgres (Neon), plain HTML/CSS, Chart.js, hosted on Vercel
**Tools:** VS Code, GitHub, Vercel, Claude Code (AI coding assistant)

---

## The problem
I test youth athletes on physical metrics (sprints, jumps, lifts), but the results only lived in my personal notes. Athletes couldn't see their progress between sessions, and their at-home training plans got lost.

**Goal:** a simple site where I (the trainer) enter results, goals, and plans, and each athlete logs in on their phone to see only their own progress and plan.

---

## Timeline

### ~3:30 PM: Planning
- Wrote out the requirements: two roles (trainer = full access, athlete = read-only), 15 athletic tests, progress graphs, a mobile layout, and a safe login.
- Compared Python (Flask) and Java for the server. **Chose Python + Flask**: much less code, and easier to explain line by line.
- Designed the database: `users`, `test_types`, `test_results`, `goals`, `plan_items`, plus `workout_logs` for a later stretch feature.
- Key design decision: each test has a **`lower_is_better`** flag, so one set of code handles both sprint times (lower is better) and jumps/lifts (higher is better).

### ~4:20 PM: Hosting decision
- I wanted to host on **Vercel**. Problem: Vercel deletes files between requests, so a SQLite database file would lose all data.
- **Fix:** switched to a free hosted **Postgres database (Neon)**, which connects from the Vercel dashboard. The code stayed almost the same.
- Wrote a one-page design (`DESIGN.md`) and created the GitHub repo.

### ~4:30–5:15 PM: Built the first version (MVP)
- `logic.py`: the math (personal records, progress %, feet/inches display) with its own tests in `test_logic.py`.
- `schema.sql` + `seed.py`: create the tables, load the 15 tests, and create my trainer login.
- `app.py`: every page and route, with login checks.
- Templates for login, the trainer dashboard, the athlete page, results entry, goals, and test management.
- **Safety rule:** athlete pages only ever use the logged-in user's ID, never an ID from the URL, so athletes can't see each other's data.
- Passwords are hashed with `werkzeug.security` and never stored as plain text.
- Charts flip the y-axis for times, so the line always goes **up** when an athlete improves.
- **Testing:** ran 18 automated end-to-end checks against a test database before going live. All passed, including "athlete can't see another athlete's data" and "athlete can't enter their own scores."
- **Bug caught in testing:** the database driver crashed when a connection was reused (this also happens with Neon's connection pooler). Fixed with one setting (`prepare_threshold=None`).
- Pushed to GitHub (5:18 PM).

### ~5:20–6:10 PM: Deploying (debugging)
| Problem | Cause | Fix |
|---|---|---|
| Site showed "page unavailable" (500 error) | `SECRET_KEY` setting missing on Vercel. The app refuses to start without it, on purpose. | Generated a random key, added it in Vercel settings, redeployed. |
| Login gave "Internal Server Error" | `DATABASE_URL` missing because the Neon database hadn't been created/connected yet | Created the Neon database in Vercel Storage, redeployed. |
| Couldn't type the password when running `seed.py` | The password prompt hides typing completely, so it looked broken | Changed `seed.py` to show the password while typing (it only runs once on my computer). |
| Login still errored | Tried logging in about 20 seconds before the redeploy finished | Waited and retried. It worked. |

**Lesson:** I used Vercel's **Logs** page to read the exact error each time instead of guessing.

### ~6:15 PM: Faster results entry
- The "Enter today's results" form now only lists the tests the athlete **has goals for**, so there's less scrolling on a phone.
- A "Show all tests" link brings back the full list when needed.
- Added 5 more automated checks (23 total, all passing).

### ~6:20 PM: Branding
- Renamed the site to **DeeFit**.
- Switched the color scheme to **royal blue** (`#4169E1`). All colors are defined in one place at the top of `style.css`.

### ~6:30–7:00 PM: Training calendar
- Replaced the old day-label plan list ("Mon", "Tue") with a **real calendar**:
  - **Month, Week, and Day** views, with previous/next arrows and a "Today" button
  - The trainer taps a day to add, edit, or delete workouts (name + notes)
  - Athletes see the same calendar, **view-only**, with today highlighted
  - Old plan items are kept and shown as "Earlier plan", so nothing was lost
- Built by hand with Python's built-in `calendar` module, with no calendar library and no JavaScript.
- New `workouts` table linked to the athlete and a date.
- **Time zone fix:** Vercel's servers run on UTC, so "today" would flip to tomorrow around 5 PM. The app now uses **Denver (Mountain) time**.
- **Testing:** 26 new automated checks (49 total, all passing), plus screenshots of every view at phone and laptop width for both the coach and the athlete.
- **Deploy issue:** calendar pages errored with `relation "workouts" does not exist` because the new table hadn't been created in the live database yet. **Fix:** reran `seed.py` (safe to rerun). Then confirmed all three views work on the live site.

### ~7:05 PM: Menu polish
- Top-right menu links are now boxed buttons, and **Log out** is red.

---

## Where things stand
**Working on the live site:**
- Trainer and athlete login (hashed passwords, 30-day sessions)
- Adding athletes and giving them their own login
- Entering results (fast field entry, notes like "laser-timed", broad jump typed as `8'6`)
- Goals with progress bars, personal record badges, and charts
- Training calendar (month/week/day)
- Managing the test list (add new tests, hide old ones)
- Password change and reset

**Automated tests:** 49 end-to-end checks + date/math unit tests, all passing.

## Next steps
- [ ] Onboard 3 real athletes (the project's definition of success)
- [ ] Stretch: let athletes check off workouts as they complete them
- [ ] Optional: make the app create missing tables automatically, so new features don't need a `seed.py` rerun

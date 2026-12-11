# app.py - every page of the Athlete Progress Tracker.
import os
from datetime import date, datetime, timedelta
from functools import wraps
from zoneinfo import ZoneInfo

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import close_db, execute, query, query_one
from logic import (best_value, format_value, month_weeks, parse_value, progress_percent,
                   shift_date, view_range, week_days)

# static_folder="public" lets Vercel serve style.css directly; locally Flask serves it.
app = Flask(__name__, static_folder="public", static_url_path="")

ON_VERCEL = bool(os.environ.get("VERCEL"))
app.secret_key = os.environ.get("SECRET_KEY")
if not app.secret_key:
    if ON_VERCEL:
        raise RuntimeError("Set SECRET_KEY in the Vercel project settings.")
    app.secret_key = "local-dev-only"

app.config["SESSION_COOKIE_SAMESITE"] = "Lax"   # blocks other websites from submitting our forms
app.config["SESSION_COOKIE_SECURE"] = ON_VERCEL  # cookie only sent over https when hosted
app.permanent_session_lifetime = timedelta(days=30)
app.teardown_appcontext(close_db)
app.jinja_env.globals["fmt"] = format_value

# Vercel's servers run on UTC, so "today" must be worked out in our own time zone.
MOUNTAIN = ZoneInfo("America/Denver")


def today():
    return datetime.now(MOUNTAIN).date()


# ---------- login checks ----------

def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


def trainer_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        if session.get("role") != "trainer":
            abort(403)
        return view(*args, **kwargs)
    return wrapper


def get_athlete(athlete_id):
    """Load one athlete or show a 404 page."""
    athlete = query_one("SELECT * FROM users WHERE id = %s AND role = 'athlete'", (athlete_id,))
    if athlete is None:
        abort(404)
    return athlete


# ---------- progress cards (shared by trainer and athlete pages) ----------

def build_progress(athlete_id):
    """For each test the athlete has results or a goal for, work out PR, progress and chart data."""
    tests = query("SELECT * FROM test_types ORDER BY category, name")
    results = query(
        "SELECT * FROM test_results WHERE athlete_id = %s ORDER BY test_date, id", (athlete_id,)
    )
    goals = {g["test_type_id"]: g for g in query("SELECT * FROM goals WHERE athlete_id = %s", (athlete_id,))}

    cards = []
    for test in tests:
        mine = [r for r in results if r["test_type_id"] == test["id"]]
        goal = goals.get(test["id"])
        if not mine and not goal:
            continue
        values = [r["value"] for r in mine]
        best = best_value(values, test["lower_is_better"])
        percent = progress_percent(goal["start_value"], best, goal["target_value"]) if goal else None
        cards.append({
            "test": test,
            "results": mine,
            "best": best,
            "latest": mine[-1] if mine else None,
            "goal": goal,
            "percent": percent,
            "chart": {
                "id": test["id"],
                "labels": [str(r["test_date"]) for r in mine],
                "values": values,
                "goal": goal["target_value"] if goal else None,
                "reverse": test["lower_is_better"],   # so the line goes UP when times get faster
            },
        })
    return cards


# ---------- training calendar (shared by trainer and athlete pages) ----------

def build_calendar(athlete_id):
    """Read ?view=month|week|day&date=YYYY-MM-DD from the URL and load that range of workouts."""
    view = request.args.get("view", "week")
    if view not in ("month", "week", "day"):
        view = "week"
    try:
        current = date.fromisoformat(request.args.get("date", ""))
    except ValueError:
        current = today()

    start, end = view_range(view, current)
    workouts = query(
        "SELECT * FROM workouts WHERE athlete_id = %s AND workout_date BETWEEN %s AND %s "
        "ORDER BY workout_date, id", (athlete_id, start, end),
    )
    by_day = {}   # date -> list of workouts on that date
    for w in workouts:
        by_day.setdefault(w["workout_date"], []).append(w)

    if view == "month":
        weeks = month_weeks(current)
        title = f"{current:%B %Y}"
    elif view == "week":
        weeks = [week_days(current)]
        title = f"Week of {start:%b} {start.day} - {end:%b} {end.day}, {end.year}"
    else:
        weeks = [[current]]
        title = f"{current:%A, %b} {current.day}, {current.year}"

    return {
        "view": view, "date": current, "today": today(), "title": title,
        "weeks": weeks, "by_day": by_day,
        "prev": shift_date(view, current, -1), "next": shift_date(view, current, 1),
    }


def day_view_url(athlete_id, day):
    """Where to go after adding/editing a workout: the trainer's day view for that date."""
    return url_for("trainer_athlete", athlete_id=athlete_id, view="day", date=str(day)) + "#calendar"


# ---------- shared pages ----------

@app.route("/")
def index():
    if session.get("role") == "trainer":
        return redirect(url_for("trainer_home"))
    if session.get("role") == "athlete":
        return redirect(url_for("athlete_home"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip().lower()
        user = query_one("SELECT * FROM users WHERE username = %s", (username,))
        if user and check_password_hash(user["password_hash"], request.form["password"]):
            session.clear()
            session.permanent = True
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            session["name"] = user["display_name"]
            return redirect(url_for("index"))
        flash("Wrong username or password.")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        user = query_one("SELECT * FROM users WHERE id = %s", (session["user_id"],))
        new = request.form["new_password"]
        if not check_password_hash(user["password_hash"], request.form["current_password"]):
            flash("Your current password is wrong.")
        elif len(new) < 6:
            flash("New password must be at least 6 characters.")
        else:
            execute("UPDATE users SET password_hash = %s WHERE id = %s",
                    (generate_password_hash(new), session["user_id"]))
            flash("Password changed.")
            return redirect(url_for("index"))
    return render_template("password.html")


# ---------- athlete pages (always use session["user_id"], never an id from the URL) ----------

@app.route("/me")
@login_required
def athlete_home():
    if session["role"] == "trainer":
        return redirect(url_for("trainer_home"))
    athlete_id = session["user_id"]
    cards = build_progress(athlete_id)
    plan = query("SELECT * FROM plan_items WHERE athlete_id = %s ORDER BY id", (athlete_id,))
    return render_template("athlete_home.html", cards=cards, plan=plan,
                           cal=build_calendar(athlete_id), can_edit=False)


# ---------- trainer pages ----------

@app.route("/trainer", methods=["GET", "POST"])
@trainer_required
def trainer_home():
    if request.method == "POST":   # add a new athlete
        username = request.form["username"].strip().lower()
        password = request.form["password"]
        name = request.form["display_name"].strip()
        if not username or not name or len(password) < 6:
            flash("Need a username, a name, and a password of at least 6 characters.")
        elif query_one("SELECT id FROM users WHERE username = %s", (username,)):
            flash("That username is taken.")
        else:
            execute(
                "INSERT INTO users (username, password_hash, role, display_name, sport) "
                "VALUES (%s, %s, 'athlete', %s, %s)",
                (username, generate_password_hash(password), name, request.form["sport"].strip()),
            )
            flash(f"Added {name}. Give them username '{username}' and their password.")
        return redirect(url_for("trainer_home"))
    athletes = query("SELECT * FROM users WHERE role = 'athlete' ORDER BY display_name")
    return render_template("trainer_home.html", athletes=athletes)


@app.route("/trainer/athletes/<int:athlete_id>")
@trainer_required
def trainer_athlete(athlete_id):
    athlete = get_athlete(athlete_id)
    cards = build_progress(athlete_id)
    plan = query("SELECT * FROM plan_items WHERE athlete_id = %s ORDER BY id", (athlete_id,))
    tests = query("SELECT * FROM test_types WHERE is_active ORDER BY category, name")
    return render_template("trainer_athlete.html", athlete=athlete, cards=cards, plan=plan, tests=tests,
                           cal=build_calendar(athlete_id), can_edit=True)


@app.route("/trainer/athletes/<int:athlete_id>/results", methods=["GET", "POST"])
@trainer_required
def enter_results(athlete_id):
    athlete = get_athlete(athlete_id)
    # Only list the tests this athlete has goals for, so there is less scrolling.
    goal_tests = query(
        "SELECT test_types.* FROM test_types JOIN goals ON goals.test_type_id = test_types.id "
        "WHERE goals.athlete_id = %s ORDER BY category, name", (athlete_id,),
    )
    # "Show all tests" link (?all=1), or no goals yet: list every active test instead.
    show_all = request.args.get("all") == "1" or not goal_tests
    if show_all:
        tests = query("SELECT * FROM test_types WHERE is_active ORDER BY category, name")
    else:
        tests = goal_tests
    if request.method == "POST":
        test_date = request.form["test_date"]
        to_save = []
        errors = []
        for test in tests:
            text = request.form.get(f"value_{test['id']}", "")
            try:
                value = parse_value(text, test["display_format"])
            except ValueError:
                errors.append(test["name"])
                continue
            if value is not None:
                note = request.form.get(f"note_{test['id']}", "").strip() or None
                to_save.append((athlete_id, test["id"], value, test_date, note))
        if errors:
            flash("Couldn't read the number for: " + ", ".join(errors) + ". Nothing was saved yet.")
        elif not to_save:
            flash("Type at least one result.")
        else:
            for row in to_save:
                execute(
                    "INSERT INTO test_results (athlete_id, test_type_id, value, test_date, note) "
                    "VALUES (%s, %s, %s, %s, %s)", row,
                )
            flash(f"Saved {len(to_save)} result(s).")
            return redirect(url_for("trainer_athlete", athlete_id=athlete_id))
    return render_template("results_entry.html", athlete=athlete, tests=tests, today=today(),
                           show_all=show_all, has_goals=bool(goal_tests))


@app.route("/trainer/results/<int:result_id>/delete", methods=["POST"])
@trainer_required
def delete_result(result_id):
    row = query_one("SELECT athlete_id FROM test_results WHERE id = %s", (result_id,))
    if row is None:
        abort(404)
    execute("DELETE FROM test_results WHERE id = %s", (result_id,))
    flash("Result deleted.")
    return redirect(url_for("trainer_athlete", athlete_id=row["athlete_id"]))


@app.route("/trainer/athletes/<int:athlete_id>/goals", methods=["POST"])
@trainer_required
def set_goal(athlete_id):
    get_athlete(athlete_id)
    test = query_one("SELECT * FROM test_types WHERE id = %s", (request.form["test_type_id"],))
    if test is None:
        abort(400)
    try:
        target = parse_value(request.form["target_value"], test["display_format"])
        start = parse_value(request.form.get("start_value", ""), test["display_format"])
    except ValueError:
        flash("Couldn't read that number.")
        return redirect(url_for("trainer_athlete", athlete_id=athlete_id))
    if start is None:   # default: start from their latest result
        latest = query_one(
            "SELECT value FROM test_results WHERE athlete_id = %s AND test_type_id = %s "
            "ORDER BY test_date DESC, id DESC LIMIT 1", (athlete_id, test["id"]),
        )
        start = latest["value"] if latest else None
    if target is None or start is None:
        flash("Need a target, and a start value if they haven't tested this yet.")
        return redirect(url_for("trainer_athlete", athlete_id=athlete_id))
    execute(
        "INSERT INTO goals (athlete_id, test_type_id, start_value, target_value, target_date) "
        "VALUES (%s, %s, %s, %s, %s) "
        "ON CONFLICT (athlete_id, test_type_id) DO UPDATE SET "
        "start_value = EXCLUDED.start_value, target_value = EXCLUDED.target_value, "
        "target_date = EXCLUDED.target_date",
        (athlete_id, test["id"], start, target, request.form.get("target_date") or None),
    )
    flash(f"Goal saved for {test['name']}.")
    return redirect(url_for("trainer_athlete", athlete_id=athlete_id))


@app.route("/trainer/goals/<int:goal_id>/delete", methods=["POST"])
@trainer_required
def delete_goal(goal_id):
    row = query_one("SELECT athlete_id FROM goals WHERE id = %s", (goal_id,))
    if row is None:
        abort(404)
    execute("DELETE FROM goals WHERE id = %s", (goal_id,))
    return redirect(url_for("trainer_athlete", athlete_id=row["athlete_id"]))


@app.route("/trainer/athletes/<int:athlete_id>/workouts", methods=["POST"])
@trainer_required
def add_workout(athlete_id):
    get_athlete(athlete_id)
    try:
        day = date.fromisoformat(request.form["workout_date"])
    except ValueError:
        abort(400)
    name = request.form["name"].strip()
    if name:
        execute(
            "INSERT INTO workouts (athlete_id, workout_date, name, notes) VALUES (%s, %s, %s, %s)",
            (athlete_id, day, name, request.form.get("notes", "").strip() or None),
        )
        flash(f"Added {name}.")
    else:
        flash("Give the workout a name.")
    return redirect(day_view_url(athlete_id, day))


@app.route("/trainer/workouts/<int:workout_id>/edit", methods=["POST"])
@trainer_required
def edit_workout(workout_id):
    row = query_one("SELECT athlete_id, workout_date FROM workouts WHERE id = %s", (workout_id,))
    if row is None:
        abort(404)
    name = request.form["name"].strip()
    if name:
        execute("UPDATE workouts SET name = %s, notes = %s WHERE id = %s",
                (name, request.form.get("notes", "").strip() or None, workout_id))
        flash(f"Saved {name}.")
    else:
        flash("Give the workout a name.")
    return redirect(day_view_url(row["athlete_id"], row["workout_date"]))


@app.route("/trainer/workouts/<int:workout_id>/delete", methods=["POST"])
@trainer_required
def delete_workout(workout_id):
    row = query_one("SELECT athlete_id, workout_date FROM workouts WHERE id = %s", (workout_id,))
    if row is None:
        abort(404)
    execute("DELETE FROM workouts WHERE id = %s", (workout_id,))
    flash("Workout deleted.")
    return redirect(day_view_url(row["athlete_id"], row["workout_date"]))


@app.route("/trainer/plan/<int:item_id>/delete", methods=["POST"])
@trainer_required
def delete_plan_item(item_id):
    row = query_one("SELECT athlete_id FROM plan_items WHERE id = %s", (item_id,))
    if row is None:
        abort(404)
    execute("DELETE FROM plan_items WHERE id = %s", (item_id,))
    return redirect(url_for("trainer_athlete", athlete_id=row["athlete_id"]) + "#plan")


@app.route("/trainer/athletes/<int:athlete_id>/password", methods=["POST"])
@trainer_required
def reset_password(athlete_id):
    athlete = get_athlete(athlete_id)
    new = request.form["new_password"]
    if len(new) < 6:
        flash("Password must be at least 6 characters.")
    else:
        execute("UPDATE users SET password_hash = %s WHERE id = %s",
                (generate_password_hash(new), athlete_id))
        flash(f"New password set for {athlete['display_name']}.")
    return redirect(url_for("trainer_athlete", athlete_id=athlete_id))


@app.route("/trainer/athletes/<int:athlete_id>/delete", methods=["POST"])
@trainer_required
def delete_athlete(athlete_id):
    athlete = get_athlete(athlete_id)
    execute("DELETE FROM users WHERE id = %s", (athlete_id,))   # CASCADE removes their data too
    flash(f"Deleted {athlete['display_name']} and all their data.")
    return redirect(url_for("trainer_home"))


@app.route("/trainer/tests", methods=["GET", "POST"])
@trainer_required
def manage_tests():
    if request.method == "POST":
        name = request.form["name"].strip()
        if not name or query_one("SELECT id FROM test_types WHERE name = %s", (name,)):
            flash("Need a new, unique test name.")
        else:
            execute(
                "INSERT INTO test_types (name, category, unit, lower_is_better, display_format) "
                "VALUES (%s, %s, %s, %s, %s)",
                (name, request.form["category"].strip(), request.form["unit"].strip(),
                 request.form["lower_is_better"] == "1", request.form["display_format"]),
            )
            flash(f"Added test: {name}")
        return redirect(url_for("manage_tests"))
    tests = query("SELECT * FROM test_types ORDER BY category, name")
    return render_template("tests.html", tests=tests)


@app.route("/trainer/tests/<int:test_id>/toggle", methods=["POST"])
@trainer_required
def toggle_test(test_id):
    execute("UPDATE test_types SET is_active = NOT is_active WHERE id = %s", (test_id,))
    return redirect(url_for("manage_tests"))


if __name__ == "__main__":
    app.run(debug=True)

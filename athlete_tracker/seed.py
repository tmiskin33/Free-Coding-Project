# seed.py - run once on your computer to create the tables, the test list, and your trainer login.
#   Windows PowerShell:  $env:DATABASE_URL="postgres://..."; python seed.py
import os
from getpass import getpass

import psycopg
from werkzeug.security import generate_password_hash

# (name, category, unit, lower_is_better, display_format)
TESTS = [
    ("40-Yard Dash", "Speed", "sec", True, "number"),
    ("10-Yard Split", "Speed", "sec", True, "number"),
    ("20-Yard Split", "Speed", "sec", True, "number"),
    ("Flying 10-Yard Sprint", "Speed", "sec", True, "number"),
    ("Pro Agility (5-10-5)", "Agility", "sec", True, "number"),
    ("3-Cone Drill", "Agility", "sec", True, "number"),
    ("Standing Vertical Jump", "Power", "in", False, "number"),
    ("Approach Vertical Jump", "Power", "in", False, "number"),
    ("Standing Broad Jump", "Power", "in", False, "feet_inches"),
    ("Bench Press", "Strength", "lbs", False, "number"),
    ("Back Squat", "Strength", "lbs", False, "number"),
    ("Trap Bar Deadlift", "Strength", "lbs", False, "number"),
    ("Max Push-ups", "Strength", "reps", False, "number"),
    ("Pull-ups", "Strength", "reps", False, "number"),
    ("Plank Hold", "Strength", "sec", False, "number"),
]

with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, prepare_threshold=None) as conn:
    with open(os.path.join(os.path.dirname(__file__), "schema.sql")) as f:
        conn.execute(f.read())
    print("Tables created.")

    for test in TESTS:
        conn.execute(
            "INSERT INTO test_types (name, category, unit, lower_is_better, display_format) "
            "VALUES (%s, %s, %s, %s, %s) ON CONFLICT (name) DO NOTHING",
            test,
        )
    print(f"{len(TESTS)} test types loaded.")

    username = input("Trainer username: ").strip().lower()
    password = getpass("Trainer password (hidden): ")
    name = input("Your display name: ").strip()
    conn.execute(
        "INSERT INTO users (username, password_hash, role, display_name) "
        "VALUES (%s, %s, 'trainer', %s) ON CONFLICT (username) DO NOTHING",
        (username, generate_password_hash(password), name),
    )
    print(f"Trainer '{username}' ready. You can log in now.")

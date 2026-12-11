-- schema.sql - all the tables. Safe to run more than once.

CREATE TABLE IF NOT EXISTS users (
    id            SERIAL PRIMARY KEY,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('trainer', 'athlete')),
    display_name  TEXT NOT NULL,
    sport         TEXT
);

CREATE TABLE IF NOT EXISTS test_types (
    id              SERIAL PRIMARY KEY,
    name            TEXT NOT NULL UNIQUE,
    category        TEXT NOT NULL,
    unit            TEXT NOT NULL,
    lower_is_better BOOLEAN NOT NULL,
    display_format  TEXT NOT NULL DEFAULT 'number',
    is_active       BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS test_results (
    id           SERIAL PRIMARY KEY,
    athlete_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    test_type_id INTEGER NOT NULL REFERENCES test_types(id) ON DELETE CASCADE,
    value        REAL NOT NULL,
    test_date    DATE NOT NULL,
    note         TEXT
);

CREATE TABLE IF NOT EXISTS goals (
    id           SERIAL PRIMARY KEY,
    athlete_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    test_type_id INTEGER NOT NULL REFERENCES test_types(id) ON DELETE CASCADE,
    start_value  REAL NOT NULL,
    target_value REAL NOT NULL,
    target_date  DATE,
    UNIQUE (athlete_id, test_type_id)
);

CREATE TABLE IF NOT EXISTS plan_items (
    id         SERIAL PRIMARY KEY,
    athlete_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    day_label  TEXT NOT NULL,
    exercise   TEXT NOT NULL,
    details    TEXT
);

-- Calendar workouts: one row per workout on a specific date.
CREATE TABLE IF NOT EXISTS workouts (
    id           SERIAL PRIMARY KEY,
    athlete_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    workout_date DATE NOT NULL,
    name         TEXT NOT NULL,
    notes        TEXT
);

-- Stretch feature: athletes checking off workouts.
CREATE TABLE IF NOT EXISTS workout_logs (
    id             SERIAL PRIMARY KEY,
    plan_item_id   INTEGER NOT NULL REFERENCES plan_items(id) ON DELETE CASCADE,
    athlete_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    completed_date DATE NOT NULL,
    UNIQUE (plan_item_id, completed_date)
);

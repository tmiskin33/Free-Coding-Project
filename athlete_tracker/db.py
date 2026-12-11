# db.py - connects to the Postgres database and runs SQL.
import os

import psycopg
from psycopg.rows import dict_row
from flask import g


def get_db():
    """Open one connection per web request and reuse it."""
    if "db" not in g:
        # prepare_threshold=None keeps it compatible with Neon's connection pooler
        g.db = psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row,
                               autocommit=True, prepare_threshold=None)
    return g.db


def close_db(error=None):
    """Close the connection when the request is finished."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, params=()):
    """Run a SELECT and return a list of rows (each row is a dict)."""
    return get_db().execute(sql, params).fetchall()


def query_one(sql, params=()):
    """Run a SELECT and return just the first row, or None."""
    return get_db().execute(sql, params).fetchone()


def execute(sql, params=()):
    """Run an INSERT, UPDATE or DELETE."""
    get_db().execute(sql, params)

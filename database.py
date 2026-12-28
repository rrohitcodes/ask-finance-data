"""DATA AND SAFETY. Ordinary code, no AI. Loads the sample data and runs only safe, read-only queries."""
import csv
import re
import sqlite3
import time
from pathlib import Path

FOLDER = Path(__file__).parent / "data"
TABLES = {"costs": ("actual", "budget"), "sales": ("net_sales", "budget_sales", "cost_of_goods")}     # each table, and its number columns
MAX_ROWS = 200
MAX_SECONDS = 2
SAFE_FUNCTIONS = set("sum avg min max count total round abs coalesce ifnull nullif iif substr substring upper lower length trim like "
                     "row_number rank dense_rank lag lead first_value last_value".split())


class Blocked(Exception):
    """The query was stopped. The message is safe to show to the user."""


def dictionary():
    return (FOLDER / "dictionary.md").read_text(encoding="utf-8")


def load():
    """A fresh copy in memory for every question, so nothing can harm the real files."""
    db = sqlite3.connect(":memory:")
    for table, numbers in TABLES.items():
        with open(FOLDER / f"{table}.csv", newline="", encoding="utf-8") as f:
            header, *rows = csv.reader(f)
        columns = ", ".join(f"{c} {'REAL' if c in numbers else 'TEXT'}" for c in header)
        db.execute(f"CREATE TABLE {table} ({columns})")
        db.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(header))})", rows)
    db.commit()
    return db


def only_reading(action, a, b, _database, _trigger):
    """SQLite asks this before every single thing a query wants to do. Anything not listed here is refused."""
    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ and (a in TABLES or not a):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and (b or "").lower() in SAFE_FUNCTIONS:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def run_query(sql):
    """Returns (columns, rows, True if rows were left out). Raises Blocked if the query is unsafe or broken."""
    sql = sql.strip().rstrip(";")
    if not re.match(r"(select|with)\b", sql, re.I):
        raise Blocked("Only reading is allowed, so a query must start with SELECT or WITH.")
    db = load()
    try:
        db.set_authorizer(only_reading)
        stop_at = time.monotonic() + MAX_SECONDS
        db.set_progress_handler(lambda: time.monotonic() > stop_at, 10_000)
        cursor = db.execute(sql)
        rows = cursor.fetchmany(MAX_ROWS + 1)
        return [c[0] for c in cursor.description], rows[:MAX_ROWS], len(rows) > MAX_ROWS
    except sqlite3.Error as e:
        raise Blocked(f"The query was stopped: {e}.") from e
    finally:
        db.close()

"""Run every solution in ../solutions against SQLite with small MySQL compatibility shims.

The solutions are written for MySQL 8 (LeetCode's default SQL engine). SQLite 3.44+ understands
almost all of them directly; this runner adds the few MySQL functions SQLite lacks:
DATEDIFF, DATE_FORMAT, CHAR_LENGTH and REGEXP_LIKE, and drops GROUP_CONCAT's SEPARATOR ','
clause (',' is already SQLite's default separator).

Usage: python3 tests/run_tests.py
"""
from __future__ import annotations

import datetime as dt
import pathlib
import re
import sqlite3
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cases import CASES  # noqa: E402

SOLUTIONS = pathlib.Path(__file__).resolve().parent.parent / "solutions"


def _date(value: str) -> dt.date:
    return dt.date.fromisoformat(str(value)[:10])


def _datediff(a, b):
    if a is None or b is None:
        return None
    return (_date(a) - _date(b)).days


def _date_format(value, fmt):
    if value is None:
        return None
    return _date(value).strftime(fmt)


def _regexp_like(text, pattern, flags=""):
    if text is None:
        return None
    re_flags = 0 if "c" in (flags or "") else re.IGNORECASE  # MySQL default is case-insensitive
    return 1 if re.search(pattern, text, re_flags) else 0


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.create_function("DATEDIFF", 2, _datediff, deterministic=True)
    conn.create_function("DATE_FORMAT", 2, _date_format, deterministic=True)
    conn.create_function("CHAR_LENGTH", 1, lambda s: None if s is None else len(s), deterministic=True)
    conn.create_function("REGEXP_LIKE", 2, _regexp_like, deterministic=True)
    conn.create_function("REGEXP_LIKE", 3, _regexp_like, deterministic=True)
    return conn


def to_sqlite(sql: str) -> str:
    return re.sub(r"\s+SEPARATOR\s+','", "", sql)


def normalise(row):
    out = []
    for v in row:
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            out.append(round(float(v), 4))
        else:
            out.append(v)
    return tuple(out)


def sort_key(row):
    return tuple((v is None, str(type(v)), v if v is not None else 0) for v in row)


class SolutionTests(unittest.TestCase):
    def test_every_solution_has_cases(self):
        numbers = {int(p.name.split("-")[0]) for p in SOLUTIONS.glob("*.sql")}
        self.assertEqual(numbers, set(CASES), "solutions and cases must match one to one")

    def test_solutions(self):
        for path in sorted(SOLUTIONS.glob("*.sql")):
            number = int(path.name.split("-")[0])
            sql = to_sqlite(path.read_text())
            for i, case in enumerate(CASES[number]):
                with self.subTest(problem=path.name, scenario=i):
                    conn = connect()
                    for table, (columns, rows) in case["tables"].items():
                        conn.execute(f"CREATE TABLE {table} ({', '.join(columns)})")
                        if rows:
                            marks = ", ".join("?" for _ in columns)
                            conn.executemany(f"INSERT INTO {table} VALUES ({marks})", rows)
                    if "check" in case:
                        conn.executescript(sql)
                        got = conn.execute(case["check"]).fetchall()
                    else:
                        got = conn.execute(sql).fetchall()
                    got = [normalise(r) for r in got]
                    want = [normalise(r) for r in case["expected"]]
                    if not case.get("ordered"):
                        got, want = sorted(got, key=sort_key), sorted(want, key=sort_key)
                    self.assertEqual(got, want)
                    conn.close()


if __name__ == "__main__":
    unittest.main(verbosity=1)

"""Helpers for the tests."""
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from text_to_sql import llm  # noqa: E402
from text_to_sql.database import connect  # noqa: E402

TOLERANCE = 0.06  # lets a model round to one decimal place


def extract_sql(text):
    try:
        return llm.extract_sql(text)
    except llm.NoSQLFound:
        return ""


def execute_sql(sql):
    conn = connect()
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()


def _same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= TOLERANCE
    return a == b


def _same_rows(left, right):
    """Compare two lists of rows, in any order."""

    def key(row):
        return [(isinstance(value, str), value is not None, value or 0) for value in row]

    return all(
        _same(a, b)
        for x, y in zip(sorted(left, key=key), sorted(right, key=key))
        for a, b in zip(x, y)
    )

"""

compare(output, reference_sql) runs the model's query and a correct query, then passes only if:

1. both return the same number of rows
2. every expected column appears in the model's result, in any position
3. the values line up row by row, within 0.06 to allow for rounding

"""
def compare(output, reference_sql):
    """Pass if the reply's SQL returns every reference column, with the same values.

    Row order, column order, column names and extra columns do not matter.
    """

    def result(passed, reason):
        return {"pass": passed, "score": int(passed), "reason": reason}

    expected = execute_sql(reference_sql)
    try:
        actual = execute_sql(extract_sql(output))
    except Exception as e:
        return result(False, f"SQL error: {e}")
    if len(actual) != len(expected):
        return result(False, f"Expected {len(expected)} rows, got {len(actual)}.")

    # For each expected column, find the returned columns that hold the same values.
    candidates = []
    for i in range(len(expected[0])):
        wanted = [(row[i],) for row in expected]
        found = [j for j in range(len(actual[0])) if _same_rows(wanted, [(r[j],) for r in actual])]
        if not found:
            return result(False, f"No returned column matches expected column {i + 1}.")
        candidates.append(found)

    # Then check that the values also line up row by row.
    for columns in product(*candidates):
        if _same_rows(expected, [tuple(row[j] for j in columns) for row in actual]):
            return result(True, "The values match the reference query.")
    return result(False, "The values are right but are matched to the wrong rows.")
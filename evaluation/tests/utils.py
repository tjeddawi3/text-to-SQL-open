"""Helpers for the tests. Same function names as the cookbook's utils.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from text_to_sql import llm  # noqa: E402
from text_to_sql.database import connect  # noqa: E402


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

"""Read the schema and run queries. The connection is read-only."""
import sqlite3

import pandas as pd

from .config import DATABASE_PATH


def connect():
    return sqlite3.connect(f"{DATABASE_PATH.as_uri()}?mode=ro", uri=True)


def get_columns():
    """Return one dict per column: table, column, type."""
    conn = connect()
    try:
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
        return [
            {"table": table, "column": col[1], "type": col[2]}
            for (table,) in tables
            for col in conn.execute(f'PRAGMA table_info("{table}")')
        ]
    finally:
        conn.close()


def get_schema_info():
    """Return the whole schema as text for the prompt."""
    tables = {}
    for col in get_columns():
        tables.setdefault(col["table"], []).append(f"  - {col['column']} ({col['type']})")
    return "\n\n".join(f"Table: {name}\n" + "\n".join(cols) for name, cols in tables.items())


def run_sql(sql):
    conn = connect()
    try:
        return pd.read_sql_query(sql, conn)
    finally:
        conn.close()

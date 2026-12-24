"""Create the test database, if data.db is missing.

The names and salaries are random. The evaluation tests expect the data.db that
ships with the project, so two of them fail against a freshly created one.
"""
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DATABASE_PATH = Path(__file__).with_name("data.db")

SCHEMA = """
CREATE TABLE departments (id INTEGER PRIMARY KEY, name TEXT NOT NULL, location TEXT);
CREATE TABLE employees (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, age INTEGER, department_id INTEGER,
    salary REAL, hire_date DATE, FOREIGN KEY (department_id) REFERENCES departments (id)
);
"""
DEPARTMENTS = [
    (1, "HR", "New York"), (2, "Engineering", "San Francisco"), (3, "Marketing", "Chicago"),
    (4, "Sales", "Los Angeles"), (5, "Finance", "Boston"), (6, "Customer Support", "Dallas"),
    (7, "Research", "Seattle"), (8, "Legal", "Washington D.C."), (9, "Product", "Austin"),
    (10, "Operations", "Denver"),
]
FIRST = "John Jane Bob Alice Charlie Diana Edward Fiona George Hannah Ian Julia Kevin Laura".split()
LAST = "Smith Johnson Williams Jones Brown Davis Miller Wilson Moore Taylor Clark Lewis Hall".split()


def create():
    if DATABASE_PATH.exists():
        print("Database already exists. Nothing to do.")
        return
    employees = [
        (
            i,
            f"{random.choice(FIRST)} {random.choice(LAST)}",
            random.randint(22, 65),
            random.randint(1, 10),
            round(random.uniform(40000, 200000), 2),
            (datetime.now() - timedelta(days=random.randint(0, 3650))).strftime("%Y-%m-%d"),
        )
        for i in range(1, 201)
    ]
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.executescript(SCHEMA)
        conn.executemany("INSERT INTO departments VALUES (?,?,?)", DEPARTMENTS)
        conn.executemany("INSERT INTO employees VALUES (?,?,?,?,?,?)", employees)
    print("Database created.")


if __name__ == "__main__":
    create()

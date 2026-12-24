"""Longest gap in days between consecutive hires in each department."""
from utils import compare

REFERENCE_SQL = """
WITH gaps AS (
    SELECT department_id,
           julianday(hire_date) - julianday(
               LAG(hire_date) OVER (PARTITION BY department_id ORDER BY hire_date)) AS days
    FROM employees
)
SELECT d.name, MAX(g.days)
FROM gaps g JOIN departments d ON d.id = g.department_id
GROUP BY d.id
"""


def get_assert(output, context):
    return compare(output, REFERENCE_SQL)

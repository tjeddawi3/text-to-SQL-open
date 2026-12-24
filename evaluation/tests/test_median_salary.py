"""Median salary in each department."""
from utils import compare

REFERENCE_SQL = """
WITH ranked AS (
    SELECT department_id, salary,
           ROW_NUMBER() OVER (PARTITION BY department_id ORDER BY salary) AS position,
           COUNT(*) OVER (PARTITION BY department_id) AS staff
    FROM employees
)
SELECT d.name, AVG(r.salary)
FROM ranked r JOIN departments d ON d.id = r.department_id
WHERE r.position IN ((r.staff + 1) / 2, (r.staff + 2) / 2)
GROUP BY d.id
"""


def get_assert(output, context):
    return compare(output, REFERENCE_SQL)

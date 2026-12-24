"""Top earner in each department, their salary, and % above the average of the next 3."""
from utils import compare

REFERENCE_SQL = """
WITH ranked AS (
    SELECT name, salary, department_id,
           ROW_NUMBER() OVER (PARTITION BY department_id ORDER BY salary DESC) AS position
    FROM employees
)
SELECT first.name, first.salary, (first.salary / AVG(others.salary) - 1) * 100
FROM ranked first
JOIN ranked others
  ON others.department_id = first.department_id AND others.position BETWEEN 2 AND 4
WHERE first.position = 1
GROUP BY first.department_id
"""


def get_assert(output, context):
    return compare(output, REFERENCE_SQL)
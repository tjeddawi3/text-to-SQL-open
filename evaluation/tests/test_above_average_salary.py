"""Name and percentage above the department average."""
from utils import compare

REFERENCE_SQL = """
SELECT e.name, (e.salary / a.average - 1) * 100
FROM employees e
JOIN (SELECT department_id, AVG(salary) AS average FROM employees GROUP BY department_id) a
  ON a.department_id = e.department_id
WHERE e.salary > a.average
"""


def get_assert(output, context):
    return compare(output, REFERENCE_SQL)
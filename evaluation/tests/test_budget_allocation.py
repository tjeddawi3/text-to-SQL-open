"""Department, budget %, top 3 employees, their % of the budget, efficiency score."""
from utils import compare

REFERENCE_SQL = """
WITH department AS (
    SELECT d.id, d.name, SUM(e.salary) AS budget,
           SUM(e.salary) * 100.0 / (SELECT SUM(salary) FROM employees) AS budget_pct,
           COUNT(*) * 100.0 / (SELECT COUNT(*) FROM employees) AS staff_pct
    FROM employees e JOIN departments d ON d.id = e.department_id
    GROUP BY d.id
),
ranked AS (
    SELECT name, salary, department_id,
           ROW_NUMBER() OVER (PARTITION BY department_id ORDER BY salary DESC) AS position
    FROM employees
)
SELECT d.name, d.budget_pct, r.name, r.salary * 100.0 / d.budget, d.staff_pct / d.budget_pct
FROM department d JOIN ranked r ON r.department_id = d.id
WHERE r.position <= 3
"""


def get_assert(output, context):
    return compare(output, REFERENCE_SQL)
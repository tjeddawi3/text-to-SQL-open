"""Name, age and salary of the oldest employee in Engineering."""
from utils import compare

REFERENCE_SQL = """
SELECT e.name, e.age, e.salary
FROM employees e JOIN departments d ON d.id = e.department_id
WHERE d.name = 'Engineering'
ORDER BY e.age DESC
LIMIT 1
"""


def get_assert(output, context):
    return compare(output, REFERENCE_SQL)
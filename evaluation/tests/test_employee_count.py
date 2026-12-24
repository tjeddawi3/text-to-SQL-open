"""Number of employees in Engineering."""
from utils import compare

REFERENCE_SQL = """
SELECT COUNT(*)
FROM employees e JOIN departments d ON d.id = e.department_id
WHERE d.name = 'Engineering'
"""


def get_assert(output, context):
    return compare(output, REFERENCE_SQL)
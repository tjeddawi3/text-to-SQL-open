"""Average salary in New York departments with more than 5 employees."""
from utils import compare

REFERENCE_SQL = """
SELECT AVG(e.salary)
FROM employees e JOIN departments d ON d.id = e.department_id
WHERE d.location = 'New York'
GROUP BY d.id
HAVING COUNT(*) > 5
"""


def get_assert(output, context):
    return compare(output, REFERENCE_SQL)
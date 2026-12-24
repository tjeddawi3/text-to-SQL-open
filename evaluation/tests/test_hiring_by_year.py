"""Hires per year, running total, and % of each year's hires earning above the company average."""
from utils import compare

REFERENCE_SQL = """
WITH yearly AS (
    SELECT strftime('%Y', hire_date) AS year, COUNT(*) AS hires,
           SUM(salary > (SELECT AVG(salary) FROM employees)) AS above_average
    FROM employees
    GROUP BY year
)
SELECT year, hires, SUM(hires) OVER (ORDER BY year), above_average * 100.0 / hires
FROM yearly
"""


def get_assert(output, context):
    return compare(output, REFERENCE_SQL)

"""One builder per technique. The guide and the evaluation both import these."""

INTRO = "You are an AI assistant that converts natural language queries into SQLite SQL."

EXAMPLES = """\
<example>
<query>List all employees in the HR department.</query>
<sql>SELECT e.name FROM employees e JOIN departments d ON e.department_id = d.id WHERE d.name = 'HR';</sql>
</example>
<example>
<query>What is the average salary of employees in the Engineering department?</query>
<sql>SELECT AVG(e.salary) FROM employees e JOIN departments d ON e.department_id = d.id WHERE d.name = 'Engineering';</sql>
</example>
<example>
<query>Who is the oldest employee?</query>
<sql>SELECT name, age FROM employees ORDER BY age DESC LIMIT 1;</sql>
</example>"""

COT_EXAMPLES = """\
<example>
<query>List all employees in the HR department.</query>
<thought_process>
1. The department name is in departments, so join employees to departments.
2. Match employees.department_id with departments.id.
3. Keep only the HR department and return the employee names.
</thought_process>
<sql>SELECT e.name FROM employees e JOIN departments d ON e.department_id = d.id WHERE d.name = 'HR';</sql>
</example>
<example>
<query>What is the average salary of employees hired in 2022?</query>
<thought_process>
1. Only the employees table is needed.
2. SQLite has no YEAR function, so get the year with strftime('%Y', hire_date).
3. Average the salary column over the matching rows.
</thought_process>
<sql>SELECT AVG(salary) FROM employees WHERE strftime('%Y', hire_date) = '2022';</sql>
</example>"""

RULES = (
    "Rules:\n"
    "- SQLite drops the decimals when it divides two whole numbers. Multiply by 100.0 or use CAST(... AS REAL).\n"
    "- Join every table on its id columns and identify people by id, never by name. Names are not unique.\n"
    "- Only use a column if a table, subquery or CTE in the same FROM clause provides it.\n"
    "- For the top N rows in each group, use ROW_NUMBER() OVER (PARTITION BY ...). LIMIT applies to the whole result.\n"
    "- Filter on a window function in an outer query, never in the WHERE or HAVING of the query that defines it."
)
SQL_ONLY = "Provide only the SQL query in your response, enclosed within <sql> tags."
THINK_THEN_SQL = (
    "Within <thought_process> tags, explain your thought process for creating the SQL query.\n"
    "Then, within <sql> tags, provide your output SQL query."
)


def _build(schema, query, instructions, examples=None):
    parts = [INTRO, f"<schema>\n{schema}\n</schema>"]
    if examples:
        parts.append(f"<examples>\n{examples}\n</examples>")
    parts.append(f"Convert this natural language query into SQL:\n<query>\n{query}\n</query>")
    parts.append(RULES)
    parts.append(instructions)
    return "\n\n".join(parts)


def generate_prompt(schema, query):
    return _build(schema, query, SQL_ONLY)


def generate_prompt_with_examples(schema, query):
    return _build(schema, query, SQL_ONLY, EXAMPLES)


def generate_prompt_with_cot(schema, query):
    return _build(schema, query, THINK_THEN_SQL, COT_EXAMPLES)


def generate_prompt_with_rag(vectordb, query, k=10):
    schema = "\n".join(
        f"Table: {c['table']}, Column: {c['column']}, Type: {c['type']}"
        for c in vectordb.search(query, k=k)
    )
    return generate_prompt_with_cot(schema, query)


def generate_retry_prompt(first_prompt, failures):
    """Repeat the full first prompt, then list every failed attempt so far."""
    attempts = "\n".join(
        f"<attempt>\n<failed_sql>\n{sql}\n</failed_sql>\n<error>\n{error}\n</error>\n</attempt>"
        for sql, error in failures
    )
    return (
        f"{first_prompt}\n\nThese attempts failed:\n{attempts}\n\n"
        "Do not repeat an approach that failed. If an error came up more than once, "
        "rewrite the query a different way instead of making a small edit.\n"
        "Explain the fix within <thought_process> tags, then give the corrected query within <sql> tags."
    )
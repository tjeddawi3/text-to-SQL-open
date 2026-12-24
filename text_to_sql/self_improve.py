"""Generate, run, and retry with the error message until the SQL executes."""
from openai import OpenAIError

from .database import run_sql
from .llm import extract_sql, generate_sql
from .prompts import generate_prompt_with_rag, generate_retry_prompt


def generate_with_self_improvement(vectordb, query, max_attempts=3):
    first_prompt = prompt = generate_prompt_with_rag(vectordb, query)

    failures = []
    for attempt in range(1, max_attempts + 1):
        reply, sql = "", ""
        try:
            reply = generate_sql(prompt)
            sql = extract_sql(reply)
            result = run_sql(sql)
            print(f"Attempt {attempt}: SQL executed successfully")
            return sql, result
        except OpenAIError:
            raise  # the server is unreachable or rejected the call; a new prompt won't help
        except Exception as e:  # no SQL in the reply, or the database refused it
            error = e.__cause__ or e  # the database's own message, without the SQL repeated
            print(f"Attempt {attempt}: failed: {error}")
            failures.append((sql or reply[-1000:], error))
            prompt = generate_retry_prompt(first_prompt, failures)

    return None, None

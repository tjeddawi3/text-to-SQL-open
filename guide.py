"""Run every technique in the order of the cookbook guide.

python guide.py                      all five techniques, with the guide's questions
python guide.py "Who earns most?"    your question, with the self-improvement loop
"""
import sys

from text_to_sql.database import get_schema_info, run_sql
from text_to_sql.llm import extract_sql, generate_sql
from text_to_sql.prompts import (
    generate_prompt,
    generate_prompt_with_cot,
    generate_prompt_with_examples,
    generate_prompt_with_rag,
)
from text_to_sql.self_improve import generate_with_self_improvement
from text_to_sql.vectordb import VectorDB


def show(title, prompt):
    print(f"\n=== {title} ===")
    try:
        sql = extract_sql(generate_sql(prompt))
        print(sql, "\n")
        print(run_sql(sql).head(10))
    except Exception as e:  # keep going, so one bad query does not hide the rest
        print(f"Failed: {e}")


def improve(vectordb, query):
    print("\n=== Self-improvement ===")
    sql, result = generate_with_self_improvement(vectordb, query)
    if sql is None:
        print("No valid SQL after the maximum number of attempts.")
    else:
        print(sql, "\n")
        print(result.head(10))


def main():
    if len(sys.argv) > 1:
        improve(VectorDB(), " ".join(sys.argv[1:]))
        return

    schema = get_schema_info()
    show("Basic prompt", generate_prompt(
        schema, "What are the names of all employees in the Engineering department?"))
    show("Few-shot examples", generate_prompt_with_examples(
        schema, "What are the names and salaries of employees in the Marketing department?"))
    show("Chain of thought", generate_prompt_with_cot(
        schema, "What are the names and hire dates of employees in the Engineering department, "
                "ordered by their salary?"))
    vectordb = VectorDB()
    show("RAG", generate_prompt_with_rag(
        vectordb, "What is the average salary of employees in each department?"))
    improve(vectordb, "For each department, show the ratio of the highest paid employee's salary to "
                      "the lowest paid employee's salary, but only for departments where this ratio "
                      "is greater than 3")


if __name__ == "__main__":
    main()

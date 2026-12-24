"""Adapters from Promptfoo's calling convention to the project's prompt builders."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from text_to_sql import prompts as p  # noqa: E402
from text_to_sql.database import get_schema_info  # noqa: E402


def generate_prompt(context):
    return p.generate_prompt(get_schema_info(), context["vars"]["user_query"])


def generate_prompt_with_examples(context):
    return p.generate_prompt_with_examples(get_schema_info(), context["vars"]["user_query"])


def generate_prompt_with_cot(context):
    return p.generate_prompt_with_cot(get_schema_info(), context["vars"]["user_query"])


def generate_prompt_with_rag(context):
    from text_to_sql.vectordb import VectorDB

    return p.generate_prompt_with_rag(VectorDB(), context["vars"]["user_query"])

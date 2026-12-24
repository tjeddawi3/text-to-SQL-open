"""Promptfoo provider that calls the same model code as guide.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from text_to_sql.llm import complete  # noqa: E402


def call_api(prompt, options, context):
    try:
        response = complete(prompt, model=options.get("config", {}).get("model"))
    except Exception as e:
        return {"error": str(e)}
    result = {"output": response.choices[0].message.content or ""}
    if response.usage:
        result["tokenUsage"] = {
            "total": response.usage.total_tokens,
            "prompt": response.usage.prompt_tokens,
            "completion": response.usage.completion_tokens,
        }
    return result

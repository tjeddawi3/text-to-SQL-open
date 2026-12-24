"""Call the open-weights model and pull the SQL out of its reply."""
import re

from openai import OpenAI

from . import config

client = OpenAI(base_url=config.BASE_URL, api_key=config.API_KEY)


class NoSQLFound(ValueError):
    """The reply held no complete SQL query."""


def complete(prompt, model=None):
    """Send one prompt and return the full API response."""
    return client.chat.completions.create(
        model=model or config.MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        max_tokens=config.MAX_TOKENS,
        extra_body=config.EXTRA_BODY,
    )


def generate_sql(prompt, model=None):
    choice = complete(prompt, model).choices[0]
    if choice.finish_reason == "length":
        raise NoSQLFound(f"The reply was cut off at {config.MAX_TOKENS} tokens.")
    return (choice.message.content or "").strip()


def extract_sql(text):
    """Return the last <sql> block, or the last ```sql fence if there are no tags."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    blocks = re.findall(r"<sql>(.*?)</sql>", text, re.DOTALL | re.IGNORECASE)
    if not blocks:
        blocks = re.findall(r"```sql\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if not blocks:
        raise NoSQLFound("The reply had no <sql>...</sql> block.")
    # Some models put a code fence inside the tags.
    return re.sub(r"^```(?:sql)?\s*|\s*```$", "", blocks[-1].strip(), flags=re.IGNORECASE).strip()

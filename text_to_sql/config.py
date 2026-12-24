"""Every setting that ties the project to a particular model or server."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = ROOT / "data" / "data.db"
VECTOR_DB_PATH = ROOT / "data" / "vector_db.json"

# Any OpenAI-compatible server works. The default is a local Ollama.
BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
API_KEY = os.getenv("LLM_API_KEY", "ollama")  # Ollama needs a value but ignores it

MODEL_NAME = os.getenv("LLM_MODEL", "qwen3.8:27b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "qwen3-embedding:0.6b")

# Extra fields for each chat request, as JSON. The default asks Ollama to switch off
# built-in thinking, so the prompt techniques can be compared fairly. For Qwen on vLLM:
# {"chat_template_kwargs": {"enable_thinking": false}}
EXTRA_BODY = json.loads(os.getenv("LLM_EXTRA_BODY", '{"reasoning_effort": "none"}'))
MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "4096"))

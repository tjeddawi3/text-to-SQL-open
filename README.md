# Text to SQL with an open-weights model

A port of Anthropic's [text-to-SQL cookbook guide](https://platform.claude.com/cookbook/capabilities-text-to-sql-guide)
to any model behind an OpenAI-compatible server. The default is Ollama.

## Run it

Quit any Ollama that is already running, then start it with a larger context window:

    OLLAMA_CONTEXT_LENGTH=16384 ollama serve

In a second terminal:

    pip install -r requirements.txt
    ollama pull qwen3.8:27b            # 18 GB download; suits a 24 GB GPU
    ollama pull qwen3-embedding:0.6b
    python guide.py

With less memory, use a smaller model: `LLM_MODEL=gpt-oss:20b python guide.py`.

If replies are slow or cut off, the model may still be thinking before it answers. Ask Ollama
which thinking values the model accepts, and put one of them in `LLM_EXTRA_BODY`:

    curl http://localhost:11434/api/show -d '{"model": "qwen3.8:27b"}'

## Evaluate it

    ollama pull gpt-oss:20b            # the config compares two models
    cd evaluation
    npx promptfoo@latest eval -c promptfooconfig.yaml -j 1 --no-cache --output ../data/results.csv
    npx promptfoo@latest view

If `python` is not on your PATH, set `PROMPTFOO_PYTHON=python3`.

## Settings (environment variables)

| Variable | Default |
| --- | --- |
| `LLM_BASE_URL` | `http://localhost:11434/v1` |
| `LLM_API_KEY` | `ollama` |
| `LLM_MODEL` | `qwen3.8:27b` |
| `EMBED_MODEL` | `qwen3-embedding:0.6b` |
| `LLM_EXTRA_BODY` | `{"reasoning_effort": "none"}` (use `{}` to send nothing extra) |
| `LLM_MAX_TOKENS` | `4096` |

The chat and embedding models share one server address. The evaluation takes its
model names from `evaluation/promptfooconfig.yaml`, not from `LLM_MODEL`.

`data/data.db`, the seven `evaluation/tests/test_*.py` files and the test cases in
`promptfooconfig.yaml` come from the cookbook (MIT, see LICENSE).

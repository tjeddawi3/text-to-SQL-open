# Text to SQL with Gemma 4

Ask a question in plain English and get SQL plus its result. Everything runs locally:
Gemma 4 12B writes the SQL through Ollama, and SQLite runs it.

Ported from Anthropic's [text-to-SQL cookbook guide](https://platform.claude.com/cookbook/capabilities-text-to-sql-guide).

## Set up

**In PowerShell**, set the context window, then quit Ollama from the system tray and reopen it:

    setx OLLAMA_CONTEXT_LENGTH 8192

Download the models:

    ollama pull gemma4:12b             # about 8 GB
    ollama pull qwen3-embedding:0.6b   # about 640 MB

**In Ubuntu**, from the project folder:

    sudo apt install python3.12-venv
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

## Run

    source .venv/bin/activate          # once per terminal
    python guide.py                    # demo of all five techniques
    python guide.py "Who earns most?"  # your own question, with retries

"SQL executed successfully" means the query ran, not that the answer is right. Check the SQL.

## How it works

1. `vectordb.py` finds the columns closest to the question.
2. `prompts.py` builds the prompt from those columns and worked examples.
3. `llm.py` sends it to Gemma and extracts the SQL.
4. `database.py` runs the SQL on a read-only connection.
5. `self_improve.py` sends any errors back to the model, for up to three attempts in total.

## Evaluate

Needs Node.js 24 and a second model to compare (`ollama pull qwen2.5-coder:14b`, 9 GB).
With the virtual environment active:

    cd evaluation
    npx promptfoo@latest eval -c promptfooconfig.yaml -j 1 --no-cache --output ../data/results.csv
    npx promptfoo@latest view

Add `--filter-first-n 1` for a quick check. The models are set in `promptfooconfig.yaml`, not
`config.py`. The retry loop is not tested, and some tests reject correct SQL, so read the failures.

## Settings

Defaults are in `text_to_sql/config.py`. An `export` in the terminal overrides them.

| Variable         | Default                                                        |
| ---------------- | -------------------------------------------------------------- |
| `LLM_MODEL`      | `gemma4:12b`                                                   |
| `EMBED_MODEL`    | `qwen3-embedding:0.6b`                                         |
| `LLM_BASE_URL`   | `http://localhost:11434/v1` (used for both models)             |
| `LLM_API_KEY`    | `ollama`                                                       |
| `LLM_EXTRA_BODY` | `{"reasoning_effort": "none"}` (asks Gemma not to think first) |
| `LLM_MAX_TOKENS` | `4096`                                                         |

## Credits

The sample database, tests and evaluation questions come from the cookbook (MIT, see `LICENSE`).

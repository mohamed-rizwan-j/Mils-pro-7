# Midstone 7 – G07 Chains & Agent

Kaveri Exports assistant for P3 SQL chat, P4 policy retrieval and P5 web research. The Midstone 6 policy pack, raw FAISS index, chunk metadata, and data dictionary were copied from the adjacent `Mils pro 6` project. The original Midstone 2 sales CSVs were found in `Mils pro 2/data/raw/` and copied into this repository. `python -m src.build_database` validates, cleans in memory, and creates `data/midstone2.db` without changing the CSVs.

## Setup

Use Python 3.10+ and Ollama. Install/pull the required chat model (`ollama pull llama3.2:3b`), then install packages with `python -m pip install -r requirements.txt`. Copy `.env.example` to `.env`, keep the local Ollama settings, set `SERPAPI_API_KEY` to your actual SerpAPI key, and set `REGISTER` to your actual register number. Never commit `.env`.

The default `DATABASE_URL` is `sqlite:///data/midstone2.db`. Run `python -m src.build_database` to construct it from the five copied CSVs. It refuses to overwrite an existing database. `python -m src.verify_database` prints direct SQL counts, FK validation, country revenue and top product.

## Commands

- SQL conversation: `python -m src.sql_chain` (writes `g07_sql_chat.json`)
- RAG: `python -m src.retriever`
- Research: `python -m src.agent --task "Research vector databases" --student-number YOUR-REGISTER`
- All research tasks: `python -m src.agent --all --student-number YOUR-REGISTER`
- Tests: `python -m pytest -v`

P4 uses `indexes/faiss.index` and `indexes/chunks.json` from Midstone 6. Embeddings use `sentence-transformers/all-MiniLM-L6-v2`. P5 uses the local Ollama model for tool selection and reporting, actual SerpAPI Google Search and Wikipedia tools, a maximum of six tool calls and two searches per task, a reusable non-secret SerpAPI result cache at `data/serpapi_search_cache.json`, and SQLite history in ignored `agent_history.db`. Traces are written to `traces/` only after validation. Run all three tasks with `python run_g07.py research` after configuring `.env`.

## Architecture and outputs

- `src/sql_chain.py` inspects the configured sales database, builds a schema-limited prompt, carries prior turns as conversation context, validates generated SQL as read-only, and answers from executed database rows.
- `src/retriever.py` loads the existing Midstone 6 FAISS index and chunk metadata, retrieves LangChain `Document` objects with preserved source metadata, and asks Ollama to answer from those excerpts with citations.
- `src/agent.py` uses Ollama tool calling to select the SerpAPI and Wikipedia tools. It records each executed tool input and output with its research run in `agent_history.db` and writes validated trace JSON to `traces/`.
- `g07_sql_chat.json` contains the three-turn SQL conversation. `traces/r1.json`, `traces/r2.json`, and `traces/r3.json` contain the required research reports, sources, and tool-call traces.

The local-only `.env` holds the SerpAPI credential and student register number. The `.env.example` contains empty credential and register fields. `.gitignore` excludes `.env`, SQLite databases, local sales data, FAISS runtime assets, caches, and Python-generated files; keep those local files out of commits.

## Verification

Run the automated checks from the project root:

```powershell
python -m compileall -q src tests
python -m pytest -v
```

The tests cover SQL read-only validation and conversational context, FAISS retrieval and grounded answers, research tool limits and failures, trace validation, and SQLite run/step recording. Live SerpAPI calls require a valid key in `.env`; local LLM and embedding checks require Ollama and the configured model to be available.

## GitHub submission

The implementation is maintained on `g07-chains-agent`. The required source files, tests, non-secret environment example, documentation, and three trace JSON files belong in version control. Do not add `.env`, `agent_history.db`, the sales database, copied Midstone 6 index files, the SerpAPI cache, or other machine-local data. Review the branch diff before opening a pull request, and use GitHub's **Create a merge commit** option when the assignment requires a merge commit.

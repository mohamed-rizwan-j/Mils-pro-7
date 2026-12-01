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

## Current submission status

The current workspace is not a Git repository, so branch and commit state cannot be verified here. The actual SerpAPI key and student register number must be set in the local `.env` before generating the three live traces. Automated P5 tests use isolated fakes to verify tool limits, cache behavior, error handling, trace checks, and transactional history; they do not replace live API verification.

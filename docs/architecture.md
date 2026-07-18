# Architecture

## Overview

The project has three layers, and — importantly — **two front doors that share one
brain**:

1. **`agent/` + `utils/` + `config.py`** — the research pipeline itself. Unchanged
   regardless of whether it's driven by the CLI or the API.
2. **Two entry points**: `app.py` (CLI) and `backend_api/` (FastAPI, used by the web
   frontend). Neither contains research logic — they only call `ResearchAgent.run()`.
3. **`frontend/`** — a React dashboard that talks to `backend_api/` over HTTP. It has
   zero knowledge of LangChain, Tavily, or LLM providers; it only knows REST endpoints.

## Execution Flow (CLI)

```
app.py --topic "..." → ResearchAgent.run() → search_web() → clean_search_results()
                        → generate_report() → build_text_report()/build_markdown_report()
                        → save_text_report()/save_markdown_report()/save_json_export()
                        → printed to terminal + saved to output/
```

## Execution Flow (Web App)

```
┌─────────────┐        HTTP/JSON         ┌──────────────────┐
│  frontend/   │  ───────────────────▶   │   backend_api/    │
│  (React)     │  ◀───────────────────   │   (FastAPI)        │
└─────────────┘                          └─────────┬──────────┘
                                                     │ calls (unchanged)
                                                     ▼
                                          ┌────────────────────┐
                                          │ ResearchAgent.run() │  agent/research_agent.py
                                          └─────────┬───────────┘
                                                     │
                       ┌─────────────────────────────┼─────────────────────────────┐
                       ▼                             ▼                             ▼
                 search_web()           clean_search_results()           generate_report()
                 agent/tools.py         agent/summarizer.py                agent/chains.py
                 (Tavily API)                                          (OpenAI or Groq, chosen
                                                                         per-request or via .env)
                                                     │
                                                     ▼
                                    save_text_report()/save_markdown_report()/save_json_export()
                                                utils/file_manager.py
                                                     │
                                                     ▼
                                    output/research_report.txt / .md / <topic>_<ts>.json
                                                     │
                                                     ▼
                          backend_api/service.py reads these same files back for
                          GET /api/history, /api/history/{id}, /api/analytics, /api/download
```

## Why `backend_api/` doesn't duplicate logic

`backend_api/service.py` is a thin translation layer: it calls the exact same
`ResearchAgent` instance the CLI uses, and reads the exact same `output/*.json` files
for history/analytics. This means:

- A report generated from the CLI shows up in the web dashboard's History page, and
  vice versa — they share state through the filesystem, not a database.
- Any future improvement to the research pipeline (better prompts, a new search
  provider, etc.) automatically benefits both the CLI and the web app with zero
  duplicated code.

The only changes made to the original `agent/`/`utils/` modules were **additive,
backward-compatible optional parameters** (e.g. `provider`, `model_name`, `temperature`
overrides on `ResearchAgent.run()`, and `execution_time_seconds`/`word_count` tracking)
so the web UI could support per-request provider selection and real analytics — every
existing call site (`app.py`, all of `tests/`) continues to work unchanged, which the
test suite verifies.

## Module Responsibilities

| Module | Responsibility |
|---|---|
| `config.py` | Load and validate all environment variables via Pydantic. |
| `agent/tools.py` | Call the Tavily Search API through LangChain. |
| `agent/summarizer.py` | Clean, deduplicate, and quality-filter raw search results. |
| `agent/prompts.py` | All prompt templates. |
| `agent/chains.py` | Build the LLM (OpenAI or Groq) and the prompt→LLM→parser chain. |
| `agent/research_agent.py` | Orchestrates the full pipeline; the single class both `app.py` and `backend_api/service.py` call. |
| `utils/database.py` | SQLite schema and transactional repository for research runs and normalized sources. |
| `utils/*` | Validation, formatting, export file I/O, logging, retry/timing helpers. |
| `app.py` | CLI argument parsing, prompts, and terminal output. |
| `backend_api/main.py` | FastAPI routes — thin HTTP wiring only. |
| `backend_api/service.py` | Translates between HTTP schemas and `ResearchAgent`/`file_manager`. |
| `backend_api/schemas.py` | Pydantic request/response models for the HTTP contract. |
| `frontend/src/services/api.ts` | Typed Axios client — the only place the frontend knows about HTTP endpoints. |
| `frontend/src/pages/*` | One page per feature: Research, History, History Detail, Analytics, Settings, About, Help. |

## Future Improvements

- Real LangChain **agent** with tool-calling (decides when/how much to search).
- WebSocket or SSE streaming so the frontend's loading steps reflect real backend
  progress instead of a timed simulation.
- Result caching (per-topic, with a TTL) to reduce repeated Tavily/LLM usage.
- `search_depth` / `max_tokens` controls, once exposed by `backend_api/schemas.py`.
- Support more LLM providers (Anthropic, local models via Ollama).
- A lightweight auth layer if this is ever deployed multi-user (currently single-user,
  filesystem-backed — fine for local/portfolio use, not for a shared deployment).

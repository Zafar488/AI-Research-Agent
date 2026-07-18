# 🔎 AI Research Agent

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-Framework-1C3C3C?logo=langchain&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API%20Layer-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react&logoColor=black)
![Tavily](https://img.shields.io/badge/Search-Tavily%20API-orange)
![License](https://img.shields.io/badge/License-MIT-green)

A production-style **AI Research Agent**: a Python/LangChain backend that searches the
live web (Tavily), cleans and deduplicates results, and uses an LLM (**OpenAI GPT** or
**Groq Llama**) to generate a structured research report — usable from the **command
line**, a **REST API**, or a **premium React web dashboard**.

---

## Three ways to run it

| Interface | What it is | Where |
|---|---|---|
| **CLI** | The original terminal tool | `python app.py` |
| **REST API** | FastAPI wrapper around the same `ResearchAgent` | `backend_api/` |
| **Web Dashboard** | React/TypeScript/Tailwind SaaS UI, calls the REST API | `frontend/` |

All three call the exact same, unmodified research pipeline in `agent/` — the CLI and
the API are just different front doors to the same logic (see
[`docs/architecture.md`](docs/architecture.md)).

---

## Quick Start — CLI only

```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # fill in TAVILY_API_KEY + your LLM provider key
python app.py --topic "Agentic AI"
```

## Quick Start — Web App (API + Frontend)

**1. Backend API**
```bash
pip install -r requirements.txt -r backend_api/requirements.txt
cp .env.example .env      # fill in your keys, same as CLI setup
uvicorn backend_api.main:app --reload --port 8000
```
This exposes `http://localhost:8000` with interactive docs at
`http://localhost:8000/docs`.

**2. Frontend**
```bash
cd frontend
npm install
cp .env.example .env      # VITE_API_BASE_URL=http://localhost:8000 (default)
npm run dev
```
Open **http://localhost:5173** — the Research, History, and Analytics pages are all
backed by real data from the API above.

---

## Environment Variables

Same `.env` (project root) powers both the CLI and the API:

| Variable | Required | Description |
|---|---|---|
| `TAVILY_API_KEY` | ✅ Always | Get a free key at [tavily.com](https://tavily.com) |
| `MODEL_PROVIDER` | ✅ Always | `openai` or `groq` (server-side default; overridable per-request from the web UI) |
| `MODEL_NAME` | ✅ Always | e.g. `gpt-4o-mini` or `llama-3.3-70b-versatile` |
| `OPENAI_API_KEY` | If using OpenAI | [platform.openai.com](https://platform.openai.com) |
| `GROQ_API_KEY` | If using Groq | Free at [console.groq.com](https://console.groq.com) |
| `MAX_SEARCH_RESULTS` | Optional (default `5`) | Results per query |
| `LLM_TEMPERATURE` | Optional (default `0.3`) | Server-side default temperature |

The frontend has its own `.env` (in `frontend/`) with just `VITE_API_BASE_URL`.

## Features

- ✔ Live web search via Tavily · ✔ LangChain prompt templates + chains
- ✔ Dual LLM support: OpenAI or Groq, selectable server-wide (`.env`) or per-request (web UI)
- ✔ Duplicate removal & noisy-result filtering · ✔ Source citations
- ✔ Centralized logging, robust exception handling, retries with backoff
- ✔ `.txt` / `.md` / `.json` report export
- ✔ **REST API** (`backend_api/`): research, history, analytics, downloads — all reading/writing the same `output/` folder the CLI uses
- ✔ **Web Dashboard** (`frontend/`): live search-result cards, animated loading steps, a structured report viewer (copy/download/print/share/fullscreen), real analytics charts (Recharts), searchable history, dark/light/system theme

## Folder Structure

```
Research-Agent/
├── app.py                    # CLI entry point
├── config.py                  # Environment/config loading + validation (Pydantic)
├── requirements.txt
│
├── agent/                     # Core research pipeline (used by CLI AND API — unchanged)
│   ├── research_agent.py
│   ├── prompts.py
│   ├── tools.py
│   ├── chains.py
│   └── summarizer.py
│
├── utils/                     # Logging, validation, formatting, file I/O, retry/helpers
│
├── backend_api/                # FastAPI layer — NEW, wraps agent/ over HTTP
│   ├── main.py                  # Routes
│   ├── service.py                # Bridges HTTP <-> ResearchAgent + history/analytics
│   ├── schemas.py                 # Pydantic request/response models
│   └── requirements.txt
│
├── frontend/                   # React/TypeScript/Tailwind SaaS dashboard — NEW
│   ├── src/
│   │   ├── components/ pages/ hooks/ services/ context/ types/
│   └── README.md                 # Frontend-specific docs
│
├── output/                     # Generated reports (.txt/.md/.json) — shared by CLI & API
├── logs/                        # research_agent.log
├── tests/                        # Backend unit tests (pytest)
└── docs/architecture.md           # Full execution-flow diagram
```

## Testing

```bash
pip install pytest
python -m pytest tests/ -v
```
18 tests cover validation, formatting, search, and the cleaning/report pipeline — all
mocked at the network boundary, no real API keys needed.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Configuration error: TAVILY_API_KEY is missing` | Copy `.env.example` → `.env` and fill in your key |
| Frontend shows "Could not reach the backend API" | Make sure `uvicorn backend_api.main:app` is running on the port in `frontend/.env` |
| CORS error in browser console | Add your frontend's origin to `_ALLOWED_ORIGINS` in `backend_api/main.py` |
| History/Analytics pages are empty | Run at least one research query first — both read from `output/*.json` |
| `The AI model failed to generate the report` | Check your provider's API key and that `MODEL_NAME` is valid for it |

## License

Released under the [MIT License](LICENSE).

# AI Research Agent

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

AI Research Agent is a full-stack research application that searches the live web with Tavily, evaluates evidence, and generates structured reports with OpenAI or Groq models. Use it from the command line, through a FastAPI REST API, or from the React dashboard.

## Highlights

- Live web research with Tavily
- OpenAI and Groq model support
- Research planning, evidence evaluation, report review, and source citations
- Text, Markdown, and JSON report exports
- FastAPI endpoints for research, history, downloads, settings, and analytics
- React dashboard with history, analytics, settings, themes, and report tools
- Shared research pipeline across the CLI, API, and web interface

## Architecture

```text
React dashboard (frontend/)
          |
          v
FastAPI service (backend_api/)
          |
          v
Research pipeline (agent/) ----> Tavily search
          |
          +---------------------> OpenAI or Groq
          |
          v
Reports and history (output/)
```

See [docs/architecture.md](docs/architecture.md) for the detailed execution flow.

## Project Structure

```text
.
|-- agent/                 Core research pipeline
|-- backend_api/           FastAPI routes, schemas, and service layer
|-- frontend/              React, TypeScript, Vite, and Tailwind dashboard
|-- tests/                 Backend test suite
|-- utils/                 Logging, validation, storage, and formatting helpers
|-- docs/architecture.md   Architecture documentation
|-- app.py                 CLI entry point
|-- config.py              Environment configuration and validation
`-- requirements.txt       Core Python dependencies
```

## Prerequisites

- Python 3.11 or newer
- Node.js 18 or newer for the web dashboard
- A [Tavily API key](https://tavily.com/)
- An API key for either [OpenAI](https://platform.openai.com/) or [Groq](https://console.groq.com/)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Zafar488/AI-Research-Agent.git
cd AI-Research-Agent
```

### 2. Create a Python environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the repository root. The file is ignored by Git and must never be committed.

Groq example:

```dotenv
TAVILY_API_KEY=your_tavily_key
MODEL_PROVIDER=groq
MODEL_NAME=llama-3.3-70b-versatile
GROQ_API_KEY=your_groq_key
MAX_SEARCH_RESULTS=5
LLM_TEMPERATURE=0.3
```

OpenAI example:

```dotenv
TAVILY_API_KEY=your_tavily_key
MODEL_PROVIDER=openai
MODEL_NAME=gpt-4o-mini
OPENAI_API_KEY=your_openai_key
MAX_SEARCH_RESULTS=5
LLM_TEMPERATURE=0.3
```

| Variable | Required | Description |
|---|---:|---|
| `TAVILY_API_KEY` | Yes | Tavily web-search API key |
| `MODEL_PROVIDER` | Yes | `openai` or `groq`; defaults to `groq` |
| `MODEL_NAME` | Yes | Model used to generate and review reports |
| `OPENAI_API_KEY` | For OpenAI | OpenAI API key |
| `GROQ_API_KEY` | For Groq | Groq API key |
| `MAX_SEARCH_RESULTS` | No | Results per query; default is `5`, range is 1-20 |
| `LLM_TEMPERATURE` | No | Model temperature; default is `0.3`, range is 0-1 |

## Run the CLI

Research one topic:

```bash
python app.py --topic "Agentic AI"
```

Interactive mode:

```bash
python app.py
```

Research multiple comma-separated topics:

```bash
python app.py --multi
```

Skip the JSON export with `--no-json`.

## Run the Web Application

### Backend API

Install the API dependencies in the active Python environment:

```bash
pip install -r backend_api/requirements.txt
uvicorn backend_api.main:app --reload --port 8000
```

The API is available at `http://localhost:8000`, with interactive documentation at `http://localhost:8000/docs`.

### Frontend

In a second terminal:

```bash
cd frontend
npm install
```

Copy `frontend/.env.example` to `frontend/.env`, or create it with:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

Start the development server:

```bash
npm run dev
```

Open `http://localhost:5173` in your browser.

For a deployed frontend, set `FRONTEND_ORIGIN` in the backend environment to the frontend origin allowed by CORS.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/health` | Service and configuration status |
| `GET` | `/api/settings` | Active model configuration |
| `POST` | `/api/research` | Run a research task |
| `GET` | `/api/history` | List saved reports |
| `GET` | `/api/history/{record_id}` | Retrieve one saved report |
| `DELETE` | `/api/history/{record_id}` | Delete one saved report |
| `GET` | `/api/download/{record_id}/{fmt}` | Download `txt`, `md`, or `json` output |
| `GET` | `/api/analytics` | Research usage analytics |

Example request:

```bash
curl -X POST http://localhost:8000/api/research \
  -H "Content-Type: application/json" \
  -d '{"topic":"Agentic AI","provider":"groq","save_json":true}'
```

## Testing and Build

Run the backend tests:

```bash
python -m pytest -q
```

The current suite contains 39 tests and does not require live API calls.

Build the frontend:

```bash
cd frontend
npm run build
```

## Generated Files

- Research reports and history are stored in `output/`.
- Application logs are stored in `logs/`.
- Generated output, logs, virtual environments, dependencies, and real `.env` files are excluded from Git.

## Troubleshooting

| Problem | Resolution |
|---|---|
| Configuration reports a missing key | Check the root `.env` and confirm the selected provider has its API key |
| Frontend cannot reach the API | Start FastAPI on port 8000 and check `VITE_API_BASE_URL` |
| Browser reports a CORS error | Set `FRONTEND_ORIGIN` to the deployed frontend origin |
| History or analytics is empty | Complete at least one research task with JSON saving enabled |
| Model generation fails | Verify the provider key and confirm `MODEL_NAME` exists for that provider |

## Security

Never commit API keys or real `.env` files. If a key is exposed, revoke and rotate it immediately.

## License

Released under the [MIT License](LICENSE).

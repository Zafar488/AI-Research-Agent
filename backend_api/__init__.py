"""
backend_api
===========
A thin FastAPI layer that exposes the existing `ResearchAgent` (from
`agent/research_agent.py`) over HTTP so a web frontend can use it.

IMPORTANT: This package does not contain any research/LLM/search logic.
It only imports and calls the existing `agent` and `utils` packages
exactly as `app.py` (the CLI) does. No file outside `backend_api/` was
modified in a way that changes behavior - only a few optional,
backward-compatible parameters were added upstream (see the NOTE
comments in `agent/chains.py` and `agent/research_agent.py`).
"""

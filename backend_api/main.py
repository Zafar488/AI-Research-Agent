"""
backend_api/main.py
====================
FastAPI application exposing the existing AI Research Agent over HTTP.

Run with:
    uvicorn backend_api.main:app --reload --port 8000

This file only wires HTTP routes to `backend_api/service.py`, which in
turn calls the existing, unmodified `ResearchAgent`. No research logic
lives here.
"""

from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from starlette.concurrency import run_in_threadpool

from backend_api.schemas import (
    AnalyticsResponse,
    HistoryListResponse,
    ResearchRequest,
    ResearchResponse,
    SettingsResponse,
)
from backend_api.service import ServiceError
from backend_api import service
import config
from utils.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="AI Research Agent API",
    description="HTTP API wrapping the existing LangChain-based Research Agent.",
    version="1.0.0",
)

# Vite's default dev server ports. Add your deployed frontend origin here too.
_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    os.environ.get("FRONTEND_ORIGIN", ""),
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o for o in _ALLOWED_ORIGINS if o],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    """Basic health check + whether config loaded successfully."""
    return {
        "status": "ok" if config.settings is not None else "config_error",
        "config_loaded": config.settings is not None,
    }


@app.get("/api/settings", response_model=SettingsResponse)
def get_settings() -> SettingsResponse:
    try:
        return service.get_settings()
    except ServiceError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/research", response_model=ResearchResponse)
async def create_research(payload: ResearchRequest) -> ResearchResponse:
    """
    Run a full research pipeline for a topic. This calls the exact same
    `ResearchAgent.run()` used by the CLI (`python app.py`), just over HTTP.
    Runs in a threadpool since the underlying search/LLM calls are blocking.
    """
    try:
        return await run_in_threadpool(
            service.run_research,
            payload.topic,
            payload.provider,
            payload.model_name,
            payload.temperature,
            payload.save_json,
        )
    except ServiceError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - final safety net
        logger.exception("Unexpected error during research run")
        raise HTTPException(status_code=500, detail="An unexpected server error occurred.") from exc


@app.get("/api/history", response_model=HistoryListResponse)
def get_history() -> HistoryListResponse:
    return service.list_history()


@app.get("/api/history/{record_id}")
def get_history_record(record_id: str) -> dict:
    try:
        return service.get_history_record(record_id)
    except ServiceError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.delete("/api/history/{record_id}")
def delete_history_record(record_id: str) -> dict:
    try:
        service.delete_history_record(record_id)
        return {"deleted": True, "id": record_id}
    except ServiceError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/download/{record_id}/{fmt}", response_class=PlainTextResponse)
def download_record(record_id: str, fmt: str) -> PlainTextResponse:
    try:
        content, filename = service.get_download_content(record_id, fmt)
    except ServiceError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    media_types = {"txt": "text/plain", "md": "text/markdown", "json": "application/json"}
    return PlainTextResponse(
        content=content,
        media_type=media_types.get(fmt, "text/plain"),
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/api/analytics", response_model=AnalyticsResponse)
def get_analytics() -> AnalyticsResponse:
    return service.get_analytics()

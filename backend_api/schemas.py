"""
backend_api/schemas.py
=======================
Pydantic request/response models for the API layer. Kept separate from
the core `config.Settings` model on purpose - these describe the HTTP
contract, not the app's environment configuration.
"""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=200)
    provider: Optional[Literal["openai", "groq"]] = None
    model_name: Optional[str] = None
    temperature: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    save_json: bool = True


class SourceOut(BaseModel):
    title: str
    url: str
    content: str
    snippet: str


class ResearchResponse(BaseModel):
    id: str
    topic: str
    provider: str
    model_name: str
    execution_time_seconds: float
    word_count: int
    source_count: int
    research_objective: str
    research_queries: list[str]
    required_evidence: list[str]
    search_iterations: int
    evidence_sufficient: bool
    information_gaps: list[str]
    evaluation_reason: str
    review_iterations: int
    report_approved: bool
    reviewer_feedback: list[str]
    sources: list[SourceOut]
    report: str
    text_report: str
    markdown_report: str
    created_at: str


class HistoryItem(BaseModel):
    id: str
    topic: str
    provider: str
    model_name: str
    execution_time_seconds: float
    word_count: int
    source_count: int
    created_at: str


class HistoryListResponse(BaseModel):
    items: list[HistoryItem]
    total: int


class AnalyticsResponse(BaseModel):
    total_searches: int
    average_execution_time_seconds: float
    provider_usage: dict[str, int]
    popular_topics: list[dict]
    weekly_searches: list[dict]
    monthly_searches: list[dict]
    recent_activity: list[HistoryItem]


class SettingsResponse(BaseModel):
    default_provider: str
    default_model: str
    default_temperature: float
    max_search_results: int
    openai_configured: bool
    groq_configured: bool


class ErrorResponse(BaseModel):
    detail: str

"""
backend_api/service.py
=======================
Bridges the HTTP layer to the existing, unmodified `ResearchAgent` and
`utils.file_manager` history helpers. All actual research/search/LLM work
happens inside `agent/research_agent.py` exactly as it does for the CLI -
this module only translates between HTTP schemas and that existing code.
"""

from __future__ import annotations

import os
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from typing import Optional

from agent.research_agent import ResearchAgent, ResearchAgentError, ResearchResult
from backend_api.schemas import (
    AnalyticsResponse,
    HistoryItem,
    HistoryListResponse,
    ResearchResponse,
    SettingsResponse,
    SourceOut,
)
import config
from utils.database import DEFAULT_DATABASE_PATH, DatabaseError, ResearchRepository
from utils.file_manager import delete_json_export, list_json_exports, read_json_export
from utils.logger import get_logger

logger = get_logger(__name__)

_agent = ResearchAgent()
_repository = ResearchRepository()
_database_is_new = not os.path.exists(DEFAULT_DATABASE_PATH)
_repository.initialize()


class ServiceError(Exception):
    """User-facing error for the API layer (mirrors ResearchAgentError)."""


def _record_id_from_path(path: str) -> str:
    return os.path.splitext(os.path.basename(path))[0]


def _import_legacy_json_exports() -> None:
    """Import existing file history once when the SQLite database is created."""
    if not _database_is_new:
        return
    for path in list_json_exports():
        try:
            data = read_json_export(path)
            created_at = datetime.fromtimestamp(os.path.getmtime(path)).isoformat()
            _repository.save(_record_id_from_path(path), data, created_at=created_at)
        except (OSError, ValueError, DatabaseError) as exc:
            logger.warning("Could not migrate legacy history file %s: %s", path, exc)


_import_legacy_json_exports()


def run_research(
    topic: str,
    provider: Optional[str],
    model_name: Optional[str],
    temperature: Optional[float],
    save_json: bool,
) -> ResearchResponse:
    """Run the existing ResearchAgent pipeline and shape the result for HTTP."""
    try:
        result: ResearchResult = _agent.run(
            topic,
            save_json=save_json,
            provider=provider,
            model_name=model_name,
            temperature=temperature,
        )
    except ResearchAgentError as exc:
        raise ServiceError(str(exc)) from exc

    record_id = _record_id_from_path(result.json_path) if result.json_path else ""

    return ResearchResponse(
        id=record_id,
        topic=result.topic,
        provider=result.provider,
        model_name=result.model_name,
        execution_time_seconds=result.execution_time_seconds,
        word_count=result.word_count,
        source_count=len(result.sources),
        research_objective=result.research_objective,
        research_queries=result.research_queries,
        required_evidence=result.required_evidence,
        search_iterations=result.search_iterations,
        evidence_sufficient=result.evidence_sufficient,
        information_gaps=result.information_gaps,
        evaluation_reason=result.evaluation_reason,
        review_iterations=result.review_iterations,
        report_approved=result.report_approved,
        reviewer_feedback=result.reviewer_feedback,
        sources=[
            SourceOut(title=s.title, url=s.url, content=s.content, snippet=s.snippet)
            for s in result.sources
        ],
        report=result.report_body,
        text_report=result.text_report,
        markdown_report=result.markdown_report,
        created_at=datetime.now().isoformat(),
    )


def _history_item_from_file(path: str) -> Optional[HistoryItem]:
    try:
        data = read_json_export(path)
    except (OSError, ValueError) as exc:
        logger.warning("Could not read history file %s: %s", path, exc)
        return None

    created_at = datetime.fromtimestamp(os.path.getmtime(path)).isoformat()

    return HistoryItem(
        id=_record_id_from_path(path),
        topic=data.get("topic", "Untitled"),
        provider=data.get("provider", "unknown"),
        model_name=data.get("model_name", "unknown"),
        execution_time_seconds=data.get("execution_time_seconds", 0.0),
        word_count=data.get("word_count", 0),
        source_count=len(data.get("sources", [])),
        created_at=created_at,
    )


def list_history() -> HistoryListResponse:
    items = [
        HistoryItem(
            id=record["id"],
            topic=record["topic"],
            provider=record["provider"],
            model_name=record["model_name"],
            execution_time_seconds=record["execution_time_seconds"],
            word_count=record["word_count"],
            source_count=record["source_count"],
            created_at=record["created_at"],
        )
        for record in _repository.list()
    ]
    return HistoryListResponse(items=items, total=len(items))


def get_history_record(record_id: str) -> dict:
    """Return the full saved research record, normalized to match the
    same shape the frontend's `ResearchResponse` type expects (adds
    `id`, `created_at`, `source_count`, and a `snippet` per source so a
    single `ReportViewer`/`StatsPanel` component can render either a
    fresh result or a re-opened history record)."""
    data = _repository.get(record_id)
    if data is not None:
        return data
    raise ServiceError(f"No research record found with id '{record_id}'.")


def delete_history_record(record_id: str) -> None:
    if not _repository.delete(record_id):
        raise ServiceError(f"No research record found with id '{record_id}'.")

    # Remove the legacy JSON export too, otherwise old installations could
    # re-import a record if their database file is deliberately recreated.
    for path in list_json_exports():
        if _record_id_from_path(path) == record_id:
            delete_json_export(path)
            return


def get_download_content(record_id: str, fmt: str) -> tuple[str, str]:
    """Return (content, filename) for a given record + format (txt/md/json)."""
    data = _repository.get(record_id)
    if data is None:
        raise ServiceError(f"No research record found with id '{record_id}'.")
    if fmt == "json":
        import json as _json
        return _json.dumps(data, indent=2, ensure_ascii=False), f"{record_id}.json"
    if fmt == "txt":
        return data.get("text_report", ""), f"{record_id}.txt"
    if fmt == "md":
        return data.get("markdown_report", ""), f"{record_id}.md"
    raise ServiceError(f"Unsupported format '{fmt}'. Use txt, md, or json.")


def get_analytics() -> AnalyticsResponse:
    items = list_history().items

    if not items:
        return AnalyticsResponse(
            total_searches=0,
            average_execution_time_seconds=0.0,
            provider_usage={},
            popular_topics=[],
            weekly_searches=[],
            monthly_searches=[],
            recent_activity=[],
        )

    total = len(items)
    avg_time = round(sum(i.execution_time_seconds for i in items) / total, 2)

    provider_usage = dict(Counter(i.provider for i in items))
    topic_counts = Counter(i.topic for i in items)
    popular_topics = [
        {"topic": topic, "count": count}
        for topic, count in topic_counts.most_common(10)
    ]

    now = datetime.now()
    weekly: defaultdict[str, int] = defaultdict(int)
    monthly: defaultdict[str, int] = defaultdict(int)
    for item in items:
        try:
            created = datetime.fromisoformat(item.created_at)
        except ValueError:
            continue
        if now - created <= timedelta(days=90):
            week_label = created.strftime("Week of %b %d")
            weekly[week_label] += 1
        month_label = created.strftime("%b %Y")
        monthly[month_label] += 1

    weekly_searches = [{"period": k, "count": v} for k, v in weekly.items()]
    monthly_searches = [{"period": k, "count": v} for k, v in monthly.items()]

    return AnalyticsResponse(
        total_searches=total,
        average_execution_time_seconds=avg_time,
        provider_usage=provider_usage,
        popular_topics=popular_topics,
        weekly_searches=weekly_searches,
        monthly_searches=monthly_searches,
        recent_activity=items[:10],
    )


def get_settings() -> SettingsResponse:
    if config.settings is None:
        raise ServiceError("Configuration failed to load. Check your .env file.")
    s = config.settings
    return SettingsResponse(
        default_provider=s.model_provider,
        default_model=s.model_name,
        default_temperature=s.llm_temperature,
        max_search_results=s.max_search_results,
        openai_configured=bool(s.openai_api_key),
        groq_configured=bool(s.groq_api_key),
    )

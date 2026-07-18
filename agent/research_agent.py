"""
agent/research_agent.py
========================
The `ResearchAgent` class orchestrates the full pipeline:

    validate topic -> search web -> clean results -> generate report
    -> format report -> save report

NOTE ON EXTENSIONS: `run()` accepts optional `provider` / `model_name` /
`temperature` overrides (all default to None = use `.env` settings exactly
as the original CLI does) and now also records execution time / word count
on the returned `ResearchResult`. These are additive fields only - the
pipeline steps themselves (search -> clean -> generate -> save) are
unchanged.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Optional

from agent.chains import LLMError, generate_report
from agent.evidence import EvidenceCollectionError, collect_evidence_round
from agent.evaluator import EvidenceEvaluationError, evaluate_evidence
from agent.planner import PlannerError, plan_agent_state
from agent.reviewer import ReportReviewError, review_report, revise_report
from agent.state import AgentStage, AgentState
from agent.tools import SearchResult
import config
from utils.file_manager import (
    append_search_history,
    save_json_export,
    save_markdown_report,
    save_text_report,
)
from utils.database import DatabaseError, ResearchRepository
from utils.formatter import build_markdown_report, build_text_report
from utils.logger import get_logger
from utils.validator import ValidationError, validate_topic

logger = get_logger(__name__)
repository = ResearchRepository()


class ResearchAgentError(Exception):
    """A user-facing error covering any stage of the research pipeline."""


@dataclass
class ResearchResult:
    """The full output of one research run."""

    topic: str
    sources: list[SearchResult]
    report_body: str
    text_report: str
    markdown_report: str
    provider: str = ""
    model_name: str = ""
    execution_time_seconds: float = 0.0
    word_count: int = 0
    research_objective: str = ""
    research_queries: list[str] = field(default_factory=list)
    required_evidence: list[str] = field(default_factory=list)
    search_iterations: int = 0
    evidence_sufficient: bool = False
    information_gaps: list[str] = field(default_factory=list)
    evaluation_reason: str = ""
    review_iterations: int = 0
    report_approved: bool = False
    reviewer_feedback: list[str] = field(default_factory=list)
    text_path: str = ""
    markdown_path: str = ""
    json_path: str = field(default="")


class ResearchAgent:
    """High-level orchestrator for the research pipeline."""

    def run(
        self,
        topic: str,
        save_json: bool = True,
        provider: Optional[str] = None,
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> ResearchResult:
        start_time = time.perf_counter()

        try:
            clean_topic = validate_topic(topic)
        except ValidationError as exc:
            raise ResearchAgentError(str(exc)) from exc

        logger.info("Starting research run for topic: %s", clean_topic)

        agent_state = AgentState(topic=clean_topic)
        try:
            plan = plan_agent_state(
                agent_state,
                provider=provider,
                model_name=model_name,
                temperature=temperature,
            )
            while True:
                cleaned_sources = collect_evidence_round(agent_state)
                assessment = evaluate_evidence(
                    agent_state,
                    provider=provider,
                    model_name=model_name,
                    temperature=temperature,
                )
                if assessment.sufficient:
                    break
                if not agent_state.can_search_again or not agent_state.pending_queries:
                    break
            agent_state.stage = AgentStage.WRITING
        except (PlannerError, EvidenceCollectionError, EvidenceEvaluationError) as exc:
            raise ResearchAgentError(str(exc)) from exc

        try:
            report_body = generate_report(
                clean_topic, cleaned_sources,
                provider=provider, model_name=model_name, temperature=temperature,
            )
            agent_state.draft_report = report_body
            while agent_state.can_review_again:
                review = review_report(
                    agent_state,
                    provider=provider,
                    model_name=model_name,
                    temperature=temperature,
                )
                if review.approved:
                    break
                if not agent_state.can_review_again:
                    break
                revise_report(
                    agent_state,
                    review,
                    provider=provider,
                    model_name=model_name,
                    temperature=temperature,
                )
            report_body = agent_state.draft_report
            agent_state.final_report = report_body
            agent_state.stage = AgentStage.COMPLETE
        except (LLMError, ReportReviewError) as exc:
            raise ResearchAgentError(str(exc)) from exc

        text_report = build_text_report(clean_topic, report_body, cleaned_sources)
        markdown_report = build_markdown_report(clean_topic, report_body, cleaned_sources)

        resolved_provider = (provider or (config.settings.model_provider if config.settings else "")).lower()
        resolved_model = model_name or (config.settings.model_name if config.settings else "")
        elapsed = round(time.perf_counter() - start_time, 2)
        word_count = len(report_body.split())

        result = ResearchResult(
            topic=clean_topic,
            sources=cleaned_sources,
            report_body=report_body,
            text_report=text_report,
            markdown_report=markdown_report,
            provider=resolved_provider,
            model_name=resolved_model,
            execution_time_seconds=elapsed,
            word_count=word_count,
            research_objective=plan.objective,
            research_queries=list(agent_state.completed_queries),
            required_evidence=list(plan.required_sections),
            search_iterations=agent_state.search_iteration,
            evidence_sufficient=agent_state.evidence_sufficient,
            information_gaps=list(agent_state.information_gaps),
            evaluation_reason=agent_state.evaluation_reason,
            review_iterations=agent_state.review_iteration,
            report_approved=agent_state.report_approved,
            reviewer_feedback=list(agent_state.reviewer_feedback),
        )

        try:
            result.text_path = save_text_report(clean_topic, text_report)
            result.markdown_path = save_markdown_report(clean_topic, markdown_report)
            append_search_history(clean_topic)
            if save_json:
                record_data = {
                    "topic": clean_topic,
                    "provider": resolved_provider,
                    "model_name": resolved_model,
                    "execution_time_seconds": elapsed,
                    "word_count": word_count,
                    "research_objective": plan.objective,
                    "research_queries": list(agent_state.completed_queries),
                    "required_evidence": list(plan.required_sections),
                    "search_iterations": agent_state.search_iteration,
                    "evidence_sufficient": agent_state.evidence_sufficient,
                    "information_gaps": list(agent_state.information_gaps),
                    "evaluation_reason": agent_state.evaluation_reason,
                    "review_iterations": agent_state.review_iteration,
                    "report_approved": agent_state.report_approved,
                    "reviewer_feedback": list(agent_state.reviewer_feedback),
                    "sources": [
                        {
                            "title": s.title,
                            "url": s.url,
                            "content": s.content,
                            "snippet": s.snippet,
                        }
                        for s in cleaned_sources
                    ],
                    "report": report_body,
                    "text_report": text_report,
                    "markdown_report": markdown_report,
                }
                result.json_path = save_json_export(clean_topic, record_data)
                record_id = os.path.splitext(os.path.basename(result.json_path))[0]
                repository.save(record_id, record_data)
        except (OSError, DatabaseError) as exc:
            logger.error("Failed to save report files: %s", exc)
            raise ResearchAgentError(
                "The report was generated but could not be saved to disk. "
                "Check that the 'output/' folder is writable."
            ) from exc

        logger.info("Research run complete for topic: %s", clean_topic)
        return result

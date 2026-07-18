"""LLM evidence sufficiency decisions for bounded autonomous research."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

from agent.chains import LLMError, build_llm
from agent.prompts import EVIDENCE_EVALUATOR_PROMPT
from agent.state import AgentStage, AgentState
from utils.logger import get_logger

logger = get_logger(__name__)


class EvidenceEvaluationError(Exception):
    """Raised when the evidence evaluator cannot make a valid decision."""


class EvidenceAssessment(BaseModel):
    sufficient: bool
    reasoning: str = Field(..., min_length=10, max_length=1000)
    information_gaps: list[str] = Field(default_factory=list, max_length=8)
    follow_up_queries: list[str] = Field(default_factory=list, max_length=4)

    @field_validator("reasoning", mode="before")
    @classmethod
    def clean_reasoning(cls, value: object) -> object:
        return " ".join(value.split()) if isinstance(value, str) else value

    @field_validator("information_gaps", "follow_up_queries", mode="before")
    @classmethod
    def clean_unique_items(cls, value: object) -> object:
        if not isinstance(value, list):
            return value
        cleaned: list[str] = []
        seen: set[str] = set()
        for item in value:
            if not isinstance(item, str):
                cleaned.append(item)
                continue
            normalized = " ".join(item.split())
            key = normalized.casefold()
            if normalized and key not in seen:
                seen.add(key)
                cleaned.append(normalized)
        return cleaned


def _evidence_block(state: AgentState) -> str:
    blocks = []
    for index, source in enumerate(state.sources, start=1):
        blocks.append(
            f"[Source {index}] {source.title}\n"
            f"URL: {source.url}\n"
            f"Evidence: {source.content[:800]}"
        )
    return "\n\n".join(blocks)


def _normalize_assessment(raw: Any) -> EvidenceAssessment:
    if isinstance(raw, EvidenceAssessment):
        return raw
    if isinstance(raw, dict):
        return EvidenceAssessment.model_validate(raw)
    raise EvidenceEvaluationError("The evidence evaluator returned an unsupported format.")


def evaluate_evidence(
    state: AgentState,
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
) -> EvidenceAssessment:
    """Assess evidence, update state, and queue novel follow-up searches."""
    if state.plan is None:
        raise EvidenceEvaluationError("The agent cannot evaluate evidence without a plan.")
    if not state.sources:
        raise EvidenceEvaluationError("The agent cannot evaluate empty evidence.")

    state.stage = AgentStage.EVALUATING
    try:
        llm = build_llm(provider=provider, model_name=model_name, temperature=temperature)
        structured_llm = llm.with_structured_output(EvidenceAssessment)
        prompt = EVIDENCE_EVALUATOR_PROMPT.invoke(
            {
                "topic": state.topic,
                "objective": state.plan.objective,
                "required_evidence": "\n".join(
                    f"- {area}" for area in state.plan.required_sections
                ),
                "completed_queries": "\n".join(
                    f"- {query}" for query in [*state.completed_queries, *state.search_errors]
                ),
                "evidence": _evidence_block(state),
            }
        )
        assessment = _normalize_assessment(structured_llm.invoke(prompt))
    except EvidenceEvaluationError:
        raise
    except LLMError as exc:
        raise EvidenceEvaluationError(str(exc)) from exc
    except Exception as exc:
        logger.error("Evidence evaluation failed: %s", exc)
        raise EvidenceEvaluationError(
            "The AI model failed to evaluate the collected evidence."
        ) from exc

    state.information_gaps = list(assessment.information_gaps)
    state.evaluation_reason = assessment.reasoning
    state.evidence_sufficient = assessment.sufficient

    if assessment.sufficient:
        state.pending_queries.clear()
    elif state.can_search_again:
        state.queue_follow_up_queries(assessment.follow_up_queries)

    return assessment


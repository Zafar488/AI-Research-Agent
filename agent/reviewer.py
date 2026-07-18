"""Bounded fact, structure, and citation review for generated reports."""

from __future__ import annotations

import re
from typing import Any, Optional

from langchain_core.output_parsers import StrOutputParser
from pydantic import BaseModel, Field, field_validator

from agent.chains import LLMError, build_llm
from agent.prompts import REPORT_REVIEW_PROMPT, REPORT_REVISION_PROMPT, format_sources_block
from agent.state import AgentStage, AgentState
from utils.logger import get_logger

logger = get_logger(__name__)

REQUIRED_HEADINGS = (
    "Introduction",
    "Key Findings",
    "Important Facts",
    "Latest Developments",
    "Challenges",
    "Future Scope",
    "Conclusion",
)
_CITATION_RE = re.compile(r"\[Source\s+(\d+)\]", re.IGNORECASE)


class ReportReviewError(Exception):
    """Raised when report review or revision fails."""


class ReportReview(BaseModel):
    approved: bool
    reasoning: str = Field(..., min_length=10, max_length=1200)
    unsupported_claims: list[str] = Field(default_factory=list, max_length=10)
    missing_sections: list[str] = Field(default_factory=list, max_length=7)
    citation_issues: list[str] = Field(default_factory=list, max_length=12)
    revision_instructions: list[str] = Field(default_factory=list, max_length=12)

    @field_validator(
        "unsupported_claims", "missing_sections", "citation_issues", "revision_instructions",
        mode="before",
    )
    @classmethod
    def clean_items(cls, value: object) -> object:
        if not isinstance(value, list):
            return value
        return [" ".join(item.split()) for item in value if isinstance(item, str) and item.strip()]


def deterministic_report_issues(report: str, source_count: int) -> tuple[list[str], list[str]]:
    """Return missing headings and mechanically invalid citation issues."""
    lines = {line.strip().rstrip(":").casefold() for line in report.splitlines()}
    missing = [heading for heading in REQUIRED_HEADINGS if heading.casefold() not in lines]
    citation_numbers = [int(number) for number in _CITATION_RE.findall(report)]
    issues: list[str] = []
    if not citation_numbers:
        issues.append("The report contains no inline [Source N] citations.")
    invalid = sorted({number for number in citation_numbers if number < 1 or number > source_count})
    if invalid:
        issues.append(f"Invalid source numbers cited: {invalid}.")
    return missing, issues


def _normalize_review(raw: Any) -> ReportReview:
    if isinstance(raw, ReportReview):
        return raw
    if isinstance(raw, dict):
        return ReportReview.model_validate(raw)
    raise ReportReviewError("The report reviewer returned an unsupported format.")


def review_report(
    state: AgentState,
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
) -> ReportReview:
    if not state.draft_report:
        raise ReportReviewError("There is no draft report to review.")

    state.stage = AgentStage.REVIEWING
    try:
        llm = build_llm(provider=provider, model_name=model_name, temperature=temperature)
        structured_llm = llm.with_structured_output(ReportReview)
        raw = structured_llm.invoke(
            REPORT_REVIEW_PROMPT.invoke(
                {
                    "topic": state.topic,
                    "sources_block": format_sources_block(
                        state.sources, max_content_chars=400, total_content_chars=6_000
                    ),
                    "draft_report": state.draft_report,
                    "required_headings": ", ".join(REQUIRED_HEADINGS),
                }
            )
        )
        review = _normalize_review(raw)
    except ReportReviewError:
        raise
    except LLMError as exc:
        raise ReportReviewError(str(exc)) from exc
    except Exception as exc:
        logger.error("Report review failed: %s", exc)
        raise ReportReviewError("The AI model failed to review the report.") from exc

    missing, citation_issues = deterministic_report_issues(
        state.draft_report, len(state.sources)
    )
    review.missing_sections = list(dict.fromkeys([*review.missing_sections, *missing]))
    review.citation_issues = list(dict.fromkeys([*review.citation_issues, *citation_issues]))
    if review.missing_sections or review.citation_issues or review.unsupported_claims:
        review.approved = False

    state.review_iteration += 1
    state.report_approved = review.approved
    state.reviewer_feedback = [
        *review.unsupported_claims,
        *review.missing_sections,
        *review.citation_issues,
        *review.revision_instructions,
    ]
    return review


def revise_report(
    state: AgentState,
    review: ReportReview,
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
) -> str:
    feedback = "\n".join(
        f"- {item}"
        for item in [
            review.reasoning,
            *review.unsupported_claims,
            *review.missing_sections,
            *review.citation_issues,
            *review.revision_instructions,
        ]
    )
    try:
        llm = build_llm(provider=provider, model_name=model_name, temperature=temperature)
        chain = REPORT_REVISION_PROMPT | llm | StrOutputParser()
        revised = chain.invoke(
            {
                "topic": state.topic,
                "sources_block": format_sources_block(
                    state.sources, max_content_chars=400, total_content_chars=6_000
                ),
                "draft_report": state.draft_report,
                "review_feedback": feedback,
            }
        )
    except LLMError as exc:
        raise ReportReviewError(str(exc)) from exc
    except Exception as exc:
        logger.error("Report revision failed: %s", exc)
        raise ReportReviewError("The AI model failed to revise the report.") from exc
    state.draft_report = revised
    return revised

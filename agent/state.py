"""Typed state shared by the autonomous research workflow."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from agent.tools import SearchResult


class AgentStage(str, Enum):
    """The current stage of an autonomous research run."""

    PLANNING = "planning"
    SEARCHING = "searching"
    EVALUATING = "evaluating"
    WRITING = "writing"
    REVIEWING = "reviewing"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass(frozen=True)
class ResearchPlan:
    """A validated plan produced before the agent starts searching."""

    objective: str
    sub_queries: tuple[str, ...]
    required_sections: tuple[str, ...]


@dataclass
class AgentState:
    """Mutable memory for one bounded autonomous research run.

    The state deliberately contains no LangChain-specific objects, so it can
    later be serialized for the API, persisted, or resumed by a job worker.
    """

    topic: str
    max_search_iterations: int = 3
    max_review_iterations: int = 2
    stage: AgentStage = AgentStage.PLANNING
    plan: ResearchPlan | None = None
    pending_queries: list[str] = field(default_factory=list)
    completed_queries: list[str] = field(default_factory=list)
    sources: list[SearchResult] = field(default_factory=list)
    source_queries: dict[str, list[str]] = field(default_factory=dict)
    search_errors: dict[str, str] = field(default_factory=dict)
    information_gaps: list[str] = field(default_factory=list)
    evidence_sufficient: bool = False
    evaluation_reason: str = ""
    search_iteration: int = 0
    review_iteration: int = 0
    draft_report: str = ""
    reviewer_feedback: list[str] = field(default_factory=list)
    report_approved: bool = False
    final_report: str = ""
    error: str = ""

    def apply_plan(self, plan: ResearchPlan) -> None:
        """Attach a plan and queue its queries for the future search loop."""
        self.plan = plan
        self.pending_queries = list(plan.sub_queries)
        self.stage = AgentStage.SEARCHING

    def queue_follow_up_queries(self, queries: list[str]) -> list[str]:
        """Queue normalized queries that have not already been attempted."""
        known = {
            query.casefold()
            for query in [*self.pending_queries, *self.completed_queries, *self.search_errors]
        }
        added: list[str] = []
        for query in queries:
            normalized = " ".join(query.split())
            key = normalized.casefold()
            if normalized and key not in known:
                known.add(key)
                self.pending_queries.append(normalized)
                added.append(normalized)
        return added

    @property
    def can_search_again(self) -> bool:
        return self.search_iteration < self.max_search_iterations

    @property
    def can_review_again(self) -> bool:
        return self.review_iteration < self.max_review_iterations

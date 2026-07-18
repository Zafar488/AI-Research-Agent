import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.evidence import EvidenceCollectionError, collect_evidence_round
from agent.state import AgentStage, AgentState, ResearchPlan
from agent.tools import SearchError, SearchResult


def source(title: str, url: str, marker: str) -> SearchResult:
    content = (marker + " ") * 40
    return SearchResult(title=title, url=url, content=content, snippet=content[:200])


def planned_state() -> AgentState:
    state = AgentState(topic="Future of electric vehicles")
    state.apply_plan(
        ResearchPlan(
            objective="Understand the future of electric vehicles",
            sub_queries=("EV battery advances", "EV adoption challenges"),
            required_sections=("Technology", "Challenges"),
        )
    )
    return state


def test_collect_evidence_searches_all_queries_and_deduplicates():
    state = planned_state()
    shared = source("Shared source", "https://example.com/shared", "shared evidence")

    def fake_search(query: str) -> list[SearchResult]:
        if query == "EV battery advances":
            return [shared, source("Battery source", "https://example.com/battery", "battery")]
        return [shared, source("Adoption source", "https://example.com/adoption", "adoption")]

    results = collect_evidence_round(state, search_fn=fake_search)

    assert len(results) == 3
    assert state.search_iteration == 1
    assert state.stage is AgentStage.EVALUATING
    assert state.pending_queries == []
    assert state.completed_queries == ["EV battery advances", "EV adoption challenges"]
    assert state.source_queries["https://example.com/shared"] == [
        "EV battery advances",
        "EV adoption challenges",
    ]


def test_collect_evidence_keeps_success_when_one_query_fails():
    state = planned_state()

    def fake_search(query: str) -> list[SearchResult]:
        if query == "EV battery advances":
            raise SearchError("temporary search failure")
        return [source("Adoption source", "https://example.com/adoption", "adoption")]

    results = collect_evidence_round(state, search_fn=fake_search)

    assert len(results) == 1
    assert "EV battery advances" in state.search_errors
    assert state.completed_queries == ["EV adoption challenges"]
    assert state.stage is AgentStage.EVALUATING


def test_collect_evidence_fails_when_no_usable_sources_exist():
    state = planned_state()

    with pytest.raises(EvidenceCollectionError):
        collect_evidence_round(state, search_fn=lambda _query: [])

    assert state.stage is AgentStage.FAILED


def test_collect_evidence_enforces_round_limit():
    state = planned_state()
    state.search_iteration = state.max_search_iterations

    with pytest.raises(EvidenceCollectionError, match="maximum"):
        collect_evidence_round(state, search_fn=lambda _query: [])


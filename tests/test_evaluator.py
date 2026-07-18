from unittest.mock import MagicMock, patch

from agent.evaluator import EvidenceAssessment, evaluate_evidence
from agent.state import AgentState, ResearchPlan
from agent.tools import SearchResult


def evaluation_state() -> AgentState:
    state = AgentState(topic="Future of electric vehicles")
    state.apply_plan(
        ResearchPlan(
            objective="Understand the future of electric vehicles",
            sub_queries=("EV battery advances", "EV adoption challenges"),
            required_sections=("Technology", "Policy", "Challenges"),
        )
    )
    state.pending_queries.clear()
    state.completed_queries.extend(["EV battery advances", "EV adoption challenges"])
    state.sources.append(
        SearchResult(
            title="EV evidence",
            url="https://example.com/ev",
            content="Evidence about electric vehicles. " * 20,
            snippet="Evidence about electric vehicles.",
        )
    )
    state.search_iteration = 1
    return state


def structured_llm_returning(assessment: EvidenceAssessment) -> MagicMock:
    structured = MagicMock()
    structured.invoke.return_value = assessment
    llm = MagicMock()
    llm.with_structured_output.return_value = structured
    return llm


def test_insufficient_evidence_queues_novel_follow_up_queries():
    state = evaluation_state()
    assessment = EvidenceAssessment(
        sufficient=False,
        reasoning="Policy evidence is missing from the collected sources.",
        information_gaps=["Recent government policy"],
        follow_up_queries=[
            "EV adoption challenges",
            "latest government EV policies 2026",
        ],
    )

    with patch("agent.evaluator.build_llm", return_value=structured_llm_returning(assessment)):
        result = evaluate_evidence(state, provider="groq")

    assert result.sufficient is False
    assert state.evidence_sufficient is False
    assert state.information_gaps == ["Recent government policy"]
    assert state.pending_queries == ["latest government EV policies 2026"]


def test_sufficient_evidence_clears_pending_queries():
    state = evaluation_state()
    state.pending_queries.append("an unnecessary queued query")
    assessment = EvidenceAssessment(
        sufficient=True,
        reasoning="All required evidence areas are supported by multiple sources.",
        information_gaps=[],
        follow_up_queries=[],
    )

    with patch("agent.evaluator.build_llm", return_value=structured_llm_returning(assessment)):
        evaluate_evidence(state)

    assert state.evidence_sufficient is True
    assert state.pending_queries == []


def test_iteration_limit_prevents_follow_up_queue():
    state = evaluation_state()
    state.search_iteration = state.max_search_iterations
    assessment = EvidenceAssessment(
        sufficient=False,
        reasoning="Some evidence remains unavailable after the final search round.",
        information_gaps=["Long-term outcomes"],
        follow_up_queries=["long-term EV adoption outcomes"],
    )

    with patch("agent.evaluator.build_llm", return_value=structured_llm_returning(assessment)):
        evaluate_evidence(state)

    assert state.pending_queries == []
    assert state.information_gaps == ["Long-term outcomes"]


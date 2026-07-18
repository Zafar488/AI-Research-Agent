from unittest.mock import MagicMock, patch

from agent.reviewer import (
    ReportReview,
    deterministic_report_issues,
    review_report,
    revise_report,
)
from agent.state import AgentState
from agent.tools import SearchResult


VALID_REPORT = """Introduction
An evidence-based introduction [Source 1].
Key Findings
- A supported finding [Source 1].
Important Facts
A supported fact [Source 1].
Latest Developments
A recent development [Source 1].
Challenges
A documented challenge [Source 1].
Future Scope
A source-grounded outlook [Source 1].
Conclusion
A concise conclusion [Source 1].
"""


def review_state(report: str = VALID_REPORT) -> AgentState:
    state = AgentState(topic="Autonomous research agents")
    state.sources.append(
        SearchResult(
            title="Agent source",
            url="https://example.com/agent",
            content="Source-grounded evidence. " * 20,
            snippet="Source-grounded evidence.",
        )
    )
    state.draft_report = report
    return state


def test_deterministic_review_detects_missing_heading_and_invalid_source():
    missing, issues = deterministic_report_issues(
        "Introduction\nA claim [Source 99].", source_count=1
    )

    assert "Conclusion" in missing
    assert any("99" in issue for issue in issues)


def test_deterministic_issues_override_llm_approval():
    state = review_state("Introduction\nAn uncited draft.")
    llm_review = ReportReview(
        approved=True,
        reasoning="The model initially considered this report complete.",
    )
    structured = MagicMock()
    structured.invoke.return_value = llm_review
    llm = MagicMock()
    llm.with_structured_output.return_value = structured

    with patch("agent.reviewer.build_llm", return_value=llm):
        result = review_report(state)

    assert result.approved is False
    assert result.missing_sections
    assert result.citation_issues
    assert state.review_iteration == 1


def test_valid_report_can_be_approved():
    state = review_state()
    llm_review = ReportReview(
        approved=True,
        reasoning="Every required section and factual claim is supported and cited.",
    )
    structured = MagicMock()
    structured.invoke.return_value = llm_review
    llm = MagicMock()
    llm.with_structured_output.return_value = structured

    with patch("agent.reviewer.build_llm", return_value=llm):
        result = review_report(state)

    assert result.approved is True
    assert state.report_approved is True


def test_revise_report_replaces_draft():
    state = review_state("Incomplete draft")
    review = ReportReview(
        approved=False,
        reasoning="The draft needs citations and all required sections.",
        revision_instructions=["Add supported inline citations."],
    )
    fake_chain = MagicMock()
    fake_chain.invoke.return_value = VALID_REPORT
    partial_chain = MagicMock()
    partial_chain.__or__.return_value = fake_chain
    fake_prompt = MagicMock()
    fake_prompt.__or__.return_value = partial_chain

    with (
        patch("agent.reviewer.REPORT_REVISION_PROMPT", fake_prompt),
        patch("agent.reviewer.build_llm", return_value=MagicMock()),
    ):
        revised = revise_report(state, review)

    assert revised == VALID_REPORT
    assert state.draft_report == VALID_REPORT

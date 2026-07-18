import os
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.planner import (
    PlannerError,
    PlannerOutput,
    build_research_plan,
    generate_research_plan,
    plan_agent_state,
)
from agent.state import AgentStage, AgentState


def test_build_research_plan_normalizes_and_deduplicates_items():
    plan = build_research_plan(
        {
            "objective": "  Understand the future of electric vehicles  ",
            "sub_queries": [
                " latest EV battery technology ",
                "Latest   EV battery technology",
                "EV adoption challenges",
            ],
            "required_sections": [" Technology ", "technology", "Challenges"],
        }
    )

    assert plan.objective == "Understand the future of electric vehicles"
    assert plan.sub_queries == (
        "latest EV battery technology",
        "EV adoption challenges",
    )
    assert plan.required_sections == ("Technology", "Challenges")


def test_build_research_plan_rejects_too_few_unique_queries():
    with pytest.raises(PlannerError):
        build_research_plan(
            {
                "objective": "Understand the future of electric vehicles",
                "sub_queries": ["EV future", " ev   future "],
                "required_sections": ["Technology", "Challenges"],
            }
        )


def test_agent_state_applies_plan_and_enforces_iteration_limits():
    plan = build_research_plan(
        {
            "objective": "Understand the future of electric vehicles",
            "sub_queries": ["EV battery technology", "EV adoption challenges"],
            "required_sections": ["Technology", "Challenges"],
        }
    )
    state = AgentState(topic="Future of electric vehicles", max_search_iterations=2)

    state.apply_plan(plan)

    assert state.stage is AgentStage.SEARCHING
    assert state.pending_queries == list(plan.sub_queries)
    assert state.can_search_again is True

    state.search_iteration = 2
    assert state.can_search_again is False


def test_generate_research_plan_uses_structured_llm():
    fake_structured_llm = MagicMock()
    fake_structured_llm.invoke.return_value = PlannerOutput(
        objective="Understand current electric vehicle development",
        sub_queries=["EV battery advances", "EV adoption challenges"],
        required_sections=["Technology", "Challenges"],
    )
    fake_llm = MagicMock()
    fake_llm.with_structured_output.return_value = fake_structured_llm

    with patch("agent.planner.build_llm", return_value=fake_llm) as mock_build:
        plan = generate_research_plan(
            "  Future of electric vehicles  ",
            provider="groq",
            model_name="llama-3.3-70b-versatile",
            temperature=0.2,
        )

    mock_build.assert_called_once_with(
        provider="groq",
        model_name="llama-3.3-70b-versatile",
        temperature=0.2,
    )
    fake_llm.with_structured_output.assert_called_once_with(PlannerOutput)
    assert plan.sub_queries == ("EV battery advances", "EV adoption challenges")


def test_plan_agent_state_attaches_generated_plan():
    state = AgentState(topic="Future of electric vehicles")
    expected = build_research_plan(
        {
            "objective": "Understand current electric vehicle development",
            "sub_queries": ["EV battery advances", "EV adoption challenges"],
            "required_sections": ["Technology", "Challenges"],
        }
    )

    with patch("agent.planner.generate_research_plan", return_value=expected):
        returned = plan_agent_state(state, provider="groq")

    assert returned is expected
    assert state.plan is expected
    assert state.stage is AgentStage.SEARCHING


def test_generate_research_plan_wraps_model_failure():
    fake_llm = MagicMock()
    fake_structured_llm = MagicMock()
    fake_structured_llm.invoke.side_effect = RuntimeError("rate limited")
    fake_llm.with_structured_output.return_value = fake_structured_llm

    with patch("agent.planner.build_llm", return_value=fake_llm):
        with pytest.raises(PlannerError, match="failed to create"):
            generate_research_plan("Future of electric vehicles")

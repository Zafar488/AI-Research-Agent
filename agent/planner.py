"""Contracts and validation for the autonomous research planner.

Step 1 intentionally does not call an LLM.  It defines the strict boundary
that Step 2 will use to turn model output into a safe ``ResearchPlan``.
"""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

from agent.chains import LLMError, build_llm
from agent.prompts import PLANNER_PROMPT
from agent.state import AgentState, ResearchPlan
from utils.logger import get_logger
from utils.validator import ValidationError, validate_topic

logger = get_logger(__name__)


class PlannerError(Exception):
    """Raised when planner output cannot become a usable research plan."""


class PlannerOutput(BaseModel):
    """Structured output expected from the planner LLM."""

    objective: str = Field(..., min_length=10, max_length=500)
    sub_queries: list[str] = Field(..., min_length=2, max_length=8)
    required_sections: list[str] = Field(..., min_length=2, max_length=10)

    @field_validator("objective", mode="before")
    @classmethod
    def clean_objective(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("sub_queries", "required_sections", mode="before")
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


def build_research_plan(raw_output: dict) -> ResearchPlan:
    """Validate raw planner data and return an immutable domain object."""
    try:
        output = PlannerOutput.model_validate(raw_output)
    except Exception as exc:
        raise PlannerError(f"The research planner returned an invalid plan: {exc}") from exc

    return ResearchPlan(
        objective=output.objective,
        sub_queries=tuple(output.sub_queries),
        required_sections=tuple(output.required_sections),
    )


def _normalize_model_output(raw_output: Any) -> dict:
    """Convert supported structured-model responses into plain data."""
    if isinstance(raw_output, PlannerOutput):
        return raw_output.model_dump()
    if isinstance(raw_output, dict):
        return raw_output
    raise PlannerError(
        "The research planner returned an unsupported response format."
    )


def generate_research_plan(
    topic: str,
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
) -> ResearchPlan:
    """Use the selected LLM to create and validate a structured plan."""
    try:
        clean_topic = validate_topic(topic)
    except ValidationError as exc:
        raise PlannerError(str(exc)) from exc

    try:
        llm = build_llm(
            provider=provider,
            model_name=model_name,
            temperature=temperature,
        )
        structured_llm = llm.with_structured_output(PlannerOutput)
        prompt_value = PLANNER_PROMPT.invoke({"topic": clean_topic})
        raw_output = structured_llm.invoke(prompt_value)
        return build_research_plan(_normalize_model_output(raw_output))
    except PlannerError:
        raise
    except LLMError as exc:
        raise PlannerError(str(exc)) from exc
    except Exception as exc:
        logger.error("LLM research planning failed: %s", exc)
        raise PlannerError(
            "The AI model failed to create a research plan. Check the selected "
            "provider, model, API key, or temporary rate limits."
        ) from exc


def plan_agent_state(
    state: AgentState,
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
) -> ResearchPlan:
    """Generate a plan and attach it to an existing agent state."""
    plan = generate_research_plan(
        state.topic,
        provider=provider,
        model_name=model_name,
        temperature=temperature,
    )
    state.apply_plan(plan)
    return plan

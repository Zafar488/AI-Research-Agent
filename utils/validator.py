"""utils/validator.py - Small, focused validation helpers."""

from __future__ import annotations


class ValidationError(Exception):
    """Raised when user-provided input fails validation."""


def validate_topic(topic: str) -> str:
    if topic is None:
        raise ValidationError("No research topic was provided.")

    cleaned = topic.strip()

    if len(cleaned) == 0:
        raise ValidationError("The research topic cannot be empty.")
    if len(cleaned) < 3:
        raise ValidationError(
            "The research topic is too short. Please provide at least 3 characters."
        )
    if len(cleaned) > 200:
        raise ValidationError(
            "The research topic is too long. Please keep it under 200 characters."
        )
    return cleaned


def validate_search_results(results: list) -> None:
    if not results:
        raise ValidationError(
            "No search results were found for this topic. Try a different "
            "or more specific query."
        )

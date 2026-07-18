"""agent/summarizer.py - The "cleaning" stage of the pipeline."""

from __future__ import annotations

from agent.tools import SearchResult
from utils.formatter import clean_text, deduplicate_results, filter_low_quality
from utils.logger import get_logger
from utils.validator import ValidationError, validate_search_results

logger = get_logger(__name__)


def clean_search_results(raw_results: list[SearchResult]) -> list[SearchResult]:
    normalized = [
        SearchResult(
            title=clean_text(r.title),
            url=r.url.strip(),
            content=clean_text(r.content),
            snippet=clean_text(r.snippet),
        )
        for r in raw_results
    ]

    deduped = deduplicate_results(normalized)
    filtered = filter_low_quality(deduped)

    logger.info(
        "Cleaning pipeline: %d raw -> %d deduped -> %d after quality filter",
        len(raw_results), len(deduped), len(filtered),
    )

    validate_search_results(filtered)
    return filtered

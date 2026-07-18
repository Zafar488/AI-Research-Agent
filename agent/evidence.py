"""Multi-query evidence collection for the autonomous research workflow."""

from __future__ import annotations

from collections.abc import Callable

from agent.state import AgentStage, AgentState
from agent.summarizer import clean_search_results
from agent.tools import SearchError, SearchResult, search_web
from utils.logger import get_logger
from utils.validator import ValidationError

logger = get_logger(__name__)

SearchFunction = Callable[[str], list[SearchResult]]


class EvidenceCollectionError(Exception):
    """Raised when a search round cannot produce any usable evidence."""


def _source_key(source: SearchResult) -> str:
    return source.url.strip().lower().rstrip("/")


def _remember_source_query(state: AgentState, source: SearchResult, query: str) -> None:
    key = _source_key(source)
    queries = state.source_queries.setdefault(key, [])
    if query not in queries:
        queries.append(query)


def collect_evidence_round(
    state: AgentState,
    search_fn: SearchFunction = search_web,
) -> list[SearchResult]:
    """Search every currently pending query and merge the usable evidence.

    One call represents one bounded search *round*. Individual query failures
    are recorded and do not discard evidence returned by other queries. The
    future gap evaluator can add new pending queries for another round.
    """
    if not state.can_search_again:
        raise EvidenceCollectionError(
            "The autonomous agent has reached its maximum search iterations."
        )
    if not state.pending_queries:
        raise EvidenceCollectionError("The research plan has no pending search queries.")

    state.stage = AgentStage.SEARCHING
    current_queries = list(state.pending_queries)
    state.pending_queries.clear()
    state.search_iteration += 1
    new_results: list[SearchResult] = []

    for query in current_queries:
        try:
            query_results = search_fn(query)
        except SearchError as exc:
            state.search_errors[query] = str(exc)
            logger.warning("Evidence search failed for query '%s': %s", query, exc)
            continue
        except Exception as exc:
            state.search_errors[query] = str(exc)
            logger.exception("Unexpected evidence search failure for query '%s'", query)
            continue

        state.completed_queries.append(query)
        for source in query_results:
            _remember_source_query(state, source, query)
        new_results.extend(query_results)

    try:
        merged_sources = clean_search_results([*state.sources, *new_results])
    except ValidationError as exc:
        state.stage = AgentStage.FAILED
        state.error = str(exc)
        raise EvidenceCollectionError(str(exc)) from exc

    state.sources = merged_sources
    surviving_keys = {_source_key(source) for source in merged_sources}
    state.source_queries = {
        key: queries
        for key, queries in state.source_queries.items()
        if key in surviving_keys
    }
    state.stage = AgentStage.EVALUATING
    state.error = ""

    logger.info(
        "Evidence round %d complete: %d queries, %d new raw results, %d usable sources",
        state.search_iteration,
        len(current_queries),
        len(new_results),
        len(merged_sources),
    )
    return merged_sources


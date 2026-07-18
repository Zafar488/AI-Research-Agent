"""agent/tools.py - Wraps the Tavily Search API (via LangChain)."""

from __future__ import annotations

from dataclasses import dataclass

from langchain_tavily import TavilySearch

import config
from utils.helper import retry, timed
from utils.logger import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True)
class SearchResult:
    title: str
    url: str
    content: str
    snippet: str


class SearchError(Exception):
    """Raised when the web search fails or returns nothing usable."""


def _build_search_tool() -> TavilySearch:
    if config.settings is None:
        raise SearchError("Configuration failed to load. Check your .env file.")
    return TavilySearch(
        tavily_api_key=config.settings.tavily_api_key,
        max_results=config.settings.max_search_results,
    )


@timed
@retry(max_attempts=3, delay_seconds=1.5)
def search_web(query: str) -> list[SearchResult]:
    logger.info("Searching Tavily for query: %s", query)
    tool = _build_search_tool()

    try:
        raw_response = tool.invoke({"query": query})
    except Exception as exc:
        logger.error("Tavily search failed for '%s': %s", query, exc)
        raise SearchError(
            "The web search failed. This is usually caused by an invalid "
            "TAVILY_API_KEY, no internet connection, or a temporary Tavily "
            "outage."
        ) from exc

    raw_results = raw_response.get("results", []) if isinstance(raw_response, dict) else []

    results: list[SearchResult] = []
    for item in raw_results:
        title = (item.get("title") or "Untitled").strip()
        url = (item.get("url") or "").strip()
        content = (item.get("content") or "").strip()
        snippet = content[:200].strip()

        if not url or not content:
            continue

        results.append(SearchResult(title=title, url=url, content=content, snippet=snippet))

    logger.info("Tavily returned %d usable results for '%s'", len(results), query)
    return results

"""utils/formatter.py - Helpers for cleaning raw search data and formatting the final report."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Iterable

from agent.tools import SearchResult

_WHITESPACE_RE = re.compile(r"\s+")


def clean_text(text: str) -> str:
    if not text:
        return ""
    text = text.replace("\xa0", " ")
    text = _WHITESPACE_RE.sub(" ", text)
    return text.strip()


def deduplicate_results(results: Iterable[SearchResult]) -> list[SearchResult]:
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()
    unique: list[SearchResult] = []

    for result in results:
        url_key = result.url.strip().lower().rstrip("/")
        title_key = _WHITESPACE_RE.sub(" ", result.title.strip().lower())

        if not title_key or url_key in seen_urls or title_key in seen_titles:
            continue

        seen_urls.add(url_key)
        seen_titles.add(title_key)
        unique.append(result)

    return unique


def filter_low_quality(results: Iterable[SearchResult], min_content_length: int = 60) -> list[SearchResult]:
    return [r for r in results if len(r.content) >= min_content_length]


def timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def build_text_report(topic: str, report_body: str, sources: list[SearchResult]) -> str:
    divider = "=" * 60
    sub_divider = "-" * 60

    references = "\n".join(
        f"{i}. {r.title} - {r.url}" for i, r in enumerate(sources, start=1)
    )

    return (
        f"{divider}\n"
        f"RESEARCH TOPIC: {topic}\n"
        f"Generated: {timestamp()}\n"
        f"{divider}\n\n"
        f"{report_body.strip()}\n\n"
        f"{sub_divider}\n"
        f"REFERENCES\n"
        f"{sub_divider}\n"
        f"{references}\n"
        f"{divider}\n"
    )


def build_markdown_report(topic: str, report_body: str, sources: list[SearchResult]) -> str:
    references = "\n".join(
        f"{i}. [{r.title}]({r.url})" for i, r in enumerate(sources, start=1)
    )

    return (
        f"# Research Report: {topic}\n\n"
        f"*Generated: {timestamp()}*\n\n"
        f"---\n\n"
        f"{report_body.strip()}\n\n"
        f"---\n\n"
        f"## References\n\n"
        f"{references}\n"
    )

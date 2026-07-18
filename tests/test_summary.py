import os
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.summarizer import clean_search_results
from agent.prompts import format_sources_block
from agent.tools import SearchResult
from utils.validator import ValidationError


def test_clean_search_results_deduplicates_and_filters():
    raw = [
        SearchResult(title="Title A", url="https://example.com/a", content="x" * 100, snippet="x"),
        SearchResult(title="title a", url="https://example.com/a/", content="y" * 100, snippet="y"),
        SearchResult(title="Title B", url="https://example.com/b", content="too short", snippet="short"),
        SearchResult(title="Title C", url="https://example.com/c", content="z" * 150, snippet="z"),
    ]

    cleaned = clean_search_results(raw)

    titles = {r.title for r in cleaned}
    assert titles == {"Title A", "Title C"}


def test_clean_search_results_raises_when_nothing_survives():
    raw = [
        SearchResult(title="Too Short", url="https://example.com/a", content="short", snippet="short"),
    ]
    with pytest.raises(ValidationError):
        clean_search_results(raw)


def test_generate_report_uses_chain(monkeypatch):
    from agent import chains

    sources = [SearchResult(title="A", url="https://example.com", content="x" * 100, snippet="x")]

    fake_chain = MagicMock()
    fake_chain.invoke.return_value = "Generated report body."

    with patch.object(chains, "build_report_chain", return_value=fake_chain):
        report = chains.generate_report("Test Topic", sources)

    assert report == "Generated report body."
    fake_chain.invoke.assert_called_once()
    call_args = fake_chain.invoke.call_args[0][0]
    assert call_args["topic"] == "Test Topic"
    assert "https://example.com" in call_args["sources_block"]


def test_sources_block_respects_content_budget_and_keeps_numbering():
    sources = [
        SearchResult(
            title=f"Source {index}",
            url=f"https://example.com/{index}",
            content="z" * 1000,
            snippet="z",
        )
        for index in range(1, 21)
    ]

    block = format_sources_block(sources, max_content_chars=400, total_content_chars=6000)

    assert block.count("z") == 6000
    assert "[Source 1]" in block
    assert "[Source 20]" in block

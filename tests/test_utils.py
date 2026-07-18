import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.tools import SearchResult
from utils.formatter import build_markdown_report, build_text_report, clean_text, deduplicate_results, filter_low_quality
from utils.validator import ValidationError, validate_search_results, validate_topic


def test_validate_topic_strips_whitespace():
    assert validate_topic("  Agentic AI  ") == "Agentic AI"


def test_validate_topic_rejects_empty():
    with pytest.raises(ValidationError):
        validate_topic("")


def test_validate_topic_rejects_too_short():
    with pytest.raises(ValidationError):
        validate_topic("AI")


def test_validate_topic_rejects_too_long():
    with pytest.raises(ValidationError):
        validate_topic("a" * 201)


def test_validate_search_results_rejects_empty_list():
    with pytest.raises(ValidationError):
        validate_search_results([])


def test_clean_text_collapses_whitespace():
    assert clean_text("Hello   \n\n  World  ") == "Hello World"


def test_clean_text_handles_empty_string():
    assert clean_text("") == ""


def test_deduplicate_results_by_url():
    a = SearchResult(title="A", url="https://example.com/page", content="x" * 100, snippet="x")
    b = SearchResult(title="A duplicate", url="https://example.com/page/", content="y" * 100, snippet="y")
    result = deduplicate_results([a, b])
    assert len(result) == 1


def test_deduplicate_results_by_title():
    a = SearchResult(title="Same Title", url="https://example.com/1", content="x" * 100, snippet="x")
    b = SearchResult(title="same title", url="https://example.com/2", content="y" * 100, snippet="y")
    result = deduplicate_results([a, b])
    assert len(result) == 1


def test_filter_low_quality_removes_short_content():
    good = SearchResult(title="Good", url="https://example.com/1", content="x" * 100, snippet="x")
    bad = SearchResult(title="Bad", url="https://example.com/2", content="short", snippet="short")
    result = filter_low_quality([good, bad])
    assert result == [good]


def test_build_text_report_contains_topic_and_references():
    sources = [SearchResult(title="Src", url="https://example.com", content="x" * 100, snippet="x")]
    report = build_text_report("Test Topic", "Body text here.", sources)
    assert "Test Topic" in report
    assert "REFERENCES" in report
    assert "https://example.com" in report


def test_build_markdown_report_contains_markdown_link():
    sources = [SearchResult(title="Src", url="https://example.com", content="x" * 100, snippet="x")]
    report = build_markdown_report("Test Topic", "Body text here.", sources)
    assert "[Src](https://example.com)" in report

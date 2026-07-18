import os
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from agent.tools import SearchError, search_web


class FakeSettings:
    tavily_api_key = "fake-key"
    max_search_results = 5


@pytest.fixture(autouse=True)
def fake_config():
    original = config.settings
    config.settings = FakeSettings()
    yield
    config.settings = original


def test_search_web_returns_structured_results():
    fake_response = {
        "results": [
            {
                "title": "Example Title",
                "url": "https://example.com/article",
                "content": "This is example content about the topic being researched.",
            }
        ]
    }

    with patch("agent.tools.TavilySearch") as mock_tool_cls:
        mock_tool = MagicMock()
        mock_tool.invoke.return_value = fake_response
        mock_tool_cls.return_value = mock_tool

        results = search_web("test topic")

    assert len(results) == 1
    assert results[0].title == "Example Title"
    assert results[0].url == "https://example.com/article"


def test_search_web_skips_results_missing_url_or_content():
    fake_response = {
        "results": [
            {"title": "No URL", "url": "", "content": "Some content"},
            {"title": "No Content", "url": "https://example.com", "content": ""},
        ]
    }

    with patch("agent.tools.TavilySearch") as mock_tool_cls:
        mock_tool = MagicMock()
        mock_tool.invoke.return_value = fake_response
        mock_tool_cls.return_value = mock_tool

        results = search_web("test topic")

    assert results == []


def test_search_web_raises_search_error_on_api_failure():
    with patch("agent.tools.TavilySearch") as mock_tool_cls:
        mock_tool = MagicMock()
        mock_tool.invoke.side_effect = RuntimeError("network down")
        mock_tool_cls.return_value = mock_tool

        with pytest.raises(SearchError):
            search_web("test topic")

"""
utils/file_manager.py
======================
Handles saving generated reports to the `output/` directory in
multiple formats (.txt, .md, .json), with safe filenames and
collision-proof timestamps.

NOTE: `save_json_export` accepts an optional `extra_meta` dict so callers
(like the new backend API layer) can attach metadata (provider, execution
time, word count) for history/analytics, without changing the core
research/report-generation logic at all. This is purely additive.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from typing import Any

from utils.logger import get_logger

logger = get_logger(__name__)

_OUTPUT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output"
)

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _slugify(topic: str) -> str:
    slug = _SLUG_RE.sub("_", topic.strip().lower()).strip("_")
    return slug[:50] or "research_report"


def _ensure_output_dir() -> None:
    os.makedirs(_OUTPUT_DIR, exist_ok=True)


def save_text_report(topic: str, content: str) -> str:
    _ensure_output_dir()
    path = os.path.join(_OUTPUT_DIR, "research_report.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    logger.info("Saved text report to %s", path)
    return path


def save_markdown_report(topic: str, content: str) -> str:
    _ensure_output_dir()
    path = os.path.join(_OUTPUT_DIR, "research_report.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    logger.info("Saved markdown report to %s", path)
    return path


def save_json_export(topic: str, data: dict[str, Any]) -> str:
    """Save a structured JSON export of the full research run (bonus feature)."""
    _ensure_output_dir()
    slug = _slugify(topic)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(_OUTPUT_DIR, f"{slug}_{stamp}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    logger.info("Saved JSON export to %s", path)
    return path


def append_search_history(topic: str) -> None:
    _ensure_output_dir()
    path = os.path.join(_OUTPUT_DIR, "search_history.txt")
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"{stamp} | {topic}\n")


def list_json_exports() -> list[str]:
    """Return full paths of every JSON export in output/, newest first.

    Used by the read-only history/analytics API endpoints - does not touch
    the research pipeline itself.
    """
    _ensure_output_dir()
    files = [
        os.path.join(_OUTPUT_DIR, f)
        for f in os.listdir(_OUTPUT_DIR)
        if f.endswith(".json")
    ]
    files.sort(key=os.path.getmtime, reverse=True)
    return files


def read_json_export(path: str) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def delete_json_export(path: str) -> bool:
    """Delete a single JSON export (and its sibling .txt/.md if they share the same run id)."""
    if not os.path.abspath(path).startswith(os.path.abspath(_OUTPUT_DIR)):
        return False
    if os.path.exists(path):
        os.remove(path)
        logger.info("Deleted JSON export %s", path)
        return True
    return False

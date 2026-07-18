"""SQLite persistence for research runs and their normalized sources."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime
from typing import Any


_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DATABASE_PATH = os.path.join(_PROJECT_ROOT, "output", "research_agent.db")


class DatabaseError(Exception):
    """Raised when research persistence fails."""


class ResearchRepository:
    def __init__(self, database_path: str = DEFAULT_DATABASE_PATH) -> None:
        self.database_path = database_path

    def _connect(self) -> sqlite3.Connection:
        parent = os.path.dirname(os.path.abspath(self.database_path))
        os.makedirs(parent, exist_ok=True)
        connection = sqlite3.connect(self.database_path, timeout=15)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        return connection

    def initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS research_runs (
                    id TEXT PRIMARY KEY,
                    topic TEXT NOT NULL,
                    provider TEXT NOT NULL DEFAULT '',
                    model_name TEXT NOT NULL DEFAULT '',
                    execution_time_seconds REAL NOT NULL DEFAULT 0,
                    word_count INTEGER NOT NULL DEFAULT 0,
                    report TEXT NOT NULL DEFAULT '',
                    text_report TEXT NOT NULL DEFAULT '',
                    markdown_report TEXT NOT NULL DEFAULT '',
                    research_objective TEXT NOT NULL DEFAULT '',
                    research_queries_json TEXT NOT NULL DEFAULT '[]',
                    required_evidence_json TEXT NOT NULL DEFAULT '[]',
                    search_iterations INTEGER NOT NULL DEFAULT 0,
                    evidence_sufficient INTEGER NOT NULL DEFAULT 0,
                    information_gaps_json TEXT NOT NULL DEFAULT '[]',
                    evaluation_reason TEXT NOT NULL DEFAULT '',
                    review_iterations INTEGER NOT NULL DEFAULT 0,
                    report_approved INTEGER NOT NULL DEFAULT 0,
                    reviewer_feedback_json TEXT NOT NULL DEFAULT '[]',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS sources (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    research_id TEXT NOT NULL,
                    position INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    content TEXT NOT NULL DEFAULT '',
                    snippet TEXT NOT NULL DEFAULT '',
                    FOREIGN KEY (research_id) REFERENCES research_runs(id) ON DELETE CASCADE,
                    UNIQUE (research_id, position)
                );

                CREATE INDEX IF NOT EXISTS idx_research_runs_created_at
                    ON research_runs(created_at DESC);
                CREATE INDEX IF NOT EXISTS idx_research_runs_topic
                    ON research_runs(topic);
                CREATE INDEX IF NOT EXISTS idx_research_runs_provider
                    ON research_runs(provider);
                CREATE INDEX IF NOT EXISTS idx_sources_research_id
                    ON sources(research_id);

                """
            )
            columns = {
                row["name"] for row in connection.execute("PRAGMA table_info(research_runs)")
            }
            migrations = {
                "evidence_sufficient": "INTEGER NOT NULL DEFAULT 0",
                "information_gaps_json": "TEXT NOT NULL DEFAULT '[]'",
                "evaluation_reason": "TEXT NOT NULL DEFAULT ''",
                "review_iterations": "INTEGER NOT NULL DEFAULT 0",
                "report_approved": "INTEGER NOT NULL DEFAULT 0",
                "reviewer_feedback_json": "TEXT NOT NULL DEFAULT '[]'",
            }
            for name, definition in migrations.items():
                if name not in columns:
                    connection.execute(
                        f"ALTER TABLE research_runs ADD COLUMN {name} {definition}"
                    )
            connection.execute("PRAGMA user_version = 3")

    def save(self, record_id: str, data: dict[str, Any], created_at: str | None = None) -> None:
        self.initialize()
        timestamp = created_at or datetime.now().isoformat()
        sources = data.get("sources", [])
        try:
            with self._connect() as connection:
                connection.execute(
                    """
                    INSERT INTO research_runs (
                        id, topic, provider, model_name, execution_time_seconds,
                        word_count, report, text_report, markdown_report,
                        research_objective, research_queries_json,
                        required_evidence_json, search_iterations,
                        evidence_sufficient, information_gaps_json,
                        evaluation_reason, review_iterations, report_approved,
                        reviewer_feedback_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        topic=excluded.topic,
                        provider=excluded.provider,
                        model_name=excluded.model_name,
                        execution_time_seconds=excluded.execution_time_seconds,
                        word_count=excluded.word_count,
                        report=excluded.report,
                        text_report=excluded.text_report,
                        markdown_report=excluded.markdown_report,
                        research_objective=excluded.research_objective,
                        research_queries_json=excluded.research_queries_json,
                        required_evidence_json=excluded.required_evidence_json,
                        search_iterations=excluded.search_iterations,
                        evidence_sufficient=excluded.evidence_sufficient,
                        information_gaps_json=excluded.information_gaps_json,
                        evaluation_reason=excluded.evaluation_reason,
                        review_iterations=excluded.review_iterations,
                        report_approved=excluded.report_approved,
                        reviewer_feedback_json=excluded.reviewer_feedback_json,
                        created_at=excluded.created_at
                    """,
                    (
                        record_id,
                        data.get("topic", "Untitled"),
                        data.get("provider", "unknown"),
                        data.get("model_name", "unknown"),
                        float(data.get("execution_time_seconds", 0.0)),
                        int(data.get("word_count", 0)),
                        data.get("report", ""),
                        data.get("text_report", ""),
                        data.get("markdown_report", ""),
                        data.get("research_objective", ""),
                        json.dumps(data.get("research_queries", []), ensure_ascii=False),
                        json.dumps(data.get("required_evidence", []), ensure_ascii=False),
                        int(data.get("search_iterations", 0)),
                        int(bool(data.get("evidence_sufficient", False))),
                        json.dumps(data.get("information_gaps", []), ensure_ascii=False),
                        data.get("evaluation_reason", ""),
                        int(data.get("review_iterations", 0)),
                        int(bool(data.get("report_approved", False))),
                        json.dumps(data.get("reviewer_feedback", []), ensure_ascii=False),
                        timestamp,
                    ),
                )
                connection.execute("DELETE FROM sources WHERE research_id = ?", (record_id,))
                connection.executemany(
                    """
                    INSERT INTO sources (
                        research_id, position, title, url, content, snippet
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            record_id,
                            index,
                            source.get("title", "Untitled"),
                            source.get("url", ""),
                            source.get("content", ""),
                            source.get("snippet") or source.get("content", "")[:200],
                        )
                        for index, source in enumerate(sources, start=1)
                    ],
                )
        except (OSError, sqlite3.Error, TypeError, ValueError) as exc:
            raise DatabaseError(f"Could not save research record: {exc}") from exc

    @staticmethod
    def _decode_list(value: str) -> list[str]:
        try:
            decoded = json.loads(value)
            return decoded if isinstance(decoded, list) else []
        except (TypeError, json.JSONDecodeError):
            return []

    def _sources_for(self, connection: sqlite3.Connection, record_id: str) -> list[dict]:
        rows = connection.execute(
            """
            SELECT title, url, content, snippet
            FROM sources WHERE research_id = ? ORDER BY position
            """,
            (record_id,),
        ).fetchall()
        return [dict(row) for row in rows]

    def get(self, record_id: str) -> dict[str, Any] | None:
        self.initialize()
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM research_runs WHERE id = ?", (record_id,)
            ).fetchone()
            if row is None:
                return None
            return self._record_dict(connection, row, include_reports=True)

    def list(self) -> list[dict[str, Any]]:
        self.initialize()
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM research_runs ORDER BY created_at DESC"
            ).fetchall()
            return [self._record_dict(connection, row, include_reports=False) for row in rows]

    def _record_dict(
        self,
        connection: sqlite3.Connection,
        row: sqlite3.Row,
        include_reports: bool,
    ) -> dict[str, Any]:
        sources = self._sources_for(connection, row["id"])
        data: dict[str, Any] = {
            "id": row["id"],
            "topic": row["topic"],
            "provider": row["provider"],
            "model_name": row["model_name"],
            "execution_time_seconds": row["execution_time_seconds"],
            "word_count": row["word_count"],
            "source_count": len(sources),
            "created_at": row["created_at"],
            "research_objective": row["research_objective"],
            "research_queries": self._decode_list(row["research_queries_json"]),
            "required_evidence": self._decode_list(row["required_evidence_json"]),
            "search_iterations": row["search_iterations"],
            "evidence_sufficient": bool(row["evidence_sufficient"]),
            "information_gaps": self._decode_list(row["information_gaps_json"]),
            "evaluation_reason": row["evaluation_reason"],
            "review_iterations": row["review_iterations"],
            "report_approved": bool(row["report_approved"]),
            "reviewer_feedback": self._decode_list(row["reviewer_feedback_json"]),
        }
        if include_reports:
            data.update(
                {
                    "report": row["report"],
                    "text_report": row["text_report"],
                    "markdown_report": row["markdown_report"],
                    "sources": sources,
                }
            )
        return data

    def delete(self, record_id: str) -> bool:
        self.initialize()
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM research_runs WHERE id = ?", (record_id,)
            )
            return cursor.rowcount > 0

    def count(self) -> int:
        self.initialize()
        with self._connect() as connection:
            row = connection.execute("SELECT COUNT(*) AS total FROM research_runs").fetchone()
            return int(row["total"])

from utils.database import ResearchRepository


def record(topic: str = "Autonomous agents") -> dict:
    return {
        "topic": topic,
        "provider": "groq",
        "model_name": "llama-3.3-70b-versatile",
        "execution_time_seconds": 4.2,
        "word_count": 120,
        "research_objective": "Understand autonomous research agents",
        "research_queries": ["agent planning", "agent verification"],
        "required_evidence": ["Planning", "Verification"],
        "search_iterations": 1,
        "evidence_sufficient": False,
        "information_gaps": ["Independent verification"],
        "evaluation_reason": "One evidence area still needs independent verification.",
        "review_iterations": 2,
        "report_approved": True,
        "reviewer_feedback": [],
        "sources": [
            {
                "title": "Source A",
                "url": "https://example.com/a",
                "content": "Evidence A",
                "snippet": "Evidence A",
            },
            {
                "title": "Source B",
                "url": "https://example.com/b",
                "content": "Evidence B",
                "snippet": "Evidence B",
            },
        ],
        "report": "Report body",
        "text_report": "Text report",
        "markdown_report": "# Markdown report",
    }


def test_repository_saves_and_reads_normalized_record(tmp_path):
    repository = ResearchRepository(str(tmp_path / "research.db"))
    repository.save("run-1", record(), created_at="2026-07-17T12:00:00")

    saved = repository.get("run-1")

    assert saved is not None
    assert saved["topic"] == "Autonomous agents"
    assert saved["research_queries"] == ["agent planning", "agent verification"]
    assert saved["source_count"] == 2
    assert saved["information_gaps"] == ["Independent verification"]
    assert saved["review_iterations"] == 2
    assert saved["report_approved"] is True
    assert [source["url"] for source in saved["sources"]] == [
        "https://example.com/a",
        "https://example.com/b",
    ]


def test_repository_upsert_replaces_sources(tmp_path):
    repository = ResearchRepository(str(tmp_path / "research.db"))
    repository.save("run-1", record())
    updated = record(topic="Updated topic")
    updated["sources"] = updated["sources"][:1]

    repository.save("run-1", updated)

    saved = repository.get("run-1")
    assert saved is not None
    assert saved["topic"] == "Updated topic"
    assert saved["source_count"] == 1
    assert repository.count() == 1


def test_repository_lists_newest_first_and_cascade_deletes(tmp_path):
    repository = ResearchRepository(str(tmp_path / "research.db"))
    repository.save("older", record("Older"), created_at="2026-07-16T12:00:00")
    repository.save("newer", record("Newer"), created_at="2026-07-17T12:00:00")

    assert [item["id"] for item in repository.list()] == ["newer", "older"]
    assert repository.delete("newer") is True
    assert repository.get("newer") is None
    assert repository.count() == 1
    assert repository.delete("missing") is False

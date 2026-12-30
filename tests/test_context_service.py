
import pytest

from unified_engineering_mcp.application import context_service


def test_engineering_context_success(monkeypatch):
    def fake_analyzer(repo_path):
        return {"repository": "demo", "path": repo_path}

    monkeypatch.setattr(
        context_service,
        "ANALYZERS",
        {
            "repository": fake_analyzer,
            "git": fake_analyzer,
            "code": fake_analyzer,
            "documentation": fake_analyzer,
        },
    )

    result = context_service.get_engineering_context(
        "D:/demo"
    )

    assert result["overall_status"] == "success"
    assert result["summary"]["total_sources"] == 4
    assert result["summary"]["successful_sources"] == 4
    assert result["summary"]["failed_sources"] == 0


def test_engineering_context_partial_failure(monkeypatch):
    def successful_analyzer(repo_path):
        return {"repository": "demo"}

    def failing_analyzer(repo_path):
        raise ValueError("Git repository unavailable")

    monkeypatch.setattr(
        context_service,
        "ANALYZERS",
        {
            "repository": successful_analyzer,
            "git": failing_analyzer,
            "code": successful_analyzer,
            "documentation": successful_analyzer,
        },
    )

    result = context_service.get_engineering_context(
        "D:/demo"
    )

    assert result["overall_status"] == "partial"
    assert result["summary"]["successful_sources"] == 3
    assert result["summary"]["failed_sources"] == 1

    assert result["sources"]["repository"]["status"] == "success"
    assert result["sources"]["git"]["status"] == "error"
    assert result["sources"]["code"]["status"] == "success"
    assert result["sources"]["documentation"]["status"] == "success"

    assert result["sources"]["git"]["error"] is not None


def test_engineering_context_all_failures(monkeypatch):
    def failing_analyzer(repo_path):
        raise RuntimeError("Analysis unavailable")

    monkeypatch.setattr(
        context_service,
        "ANALYZERS",
        {
            "repository": failing_analyzer,
            "git": failing_analyzer,
            "code": failing_analyzer,
            "documentation": failing_analyzer,
        },
    )

    result = context_service.get_engineering_context(
        "D:/demo"
    )

    assert result["overall_status"] == "failed"
    assert result["summary"]["successful_sources"] == 0
    assert result["summary"]["failed_sources"] == 4


def test_engineering_context_preserves_source_data(monkeypatch):
    expected_data = {
        "repository": "demo",
        "total_files": 10,
    }

    def fake_analyzer(repo_path):
        return expected_data

    monkeypatch.setattr(
        context_service,
        "ANALYZERS",
        {"repository": fake_analyzer},
    )

    result = context_service.get_engineering_context(
        "D:/demo"
    )

    assert (
        result["sources"]["repository"]["data"]
        == expected_data
    )


def test_engineering_context_empty_analyzer_registry(monkeypatch):
    monkeypatch.setattr(
        context_service,
        "ANALYZERS",
        {},
    )

    result = context_service.get_engineering_context(
        "D:/demo"
    )

    assert result["summary"]["total_sources"] == 0
    assert result["summary"]["successful_sources"] == 0
    assert result["summary"]["failed_sources"] == 0


def test_engineering_context_preserves_multiple_source_data(monkeypatch):
    expected_repository = {
        "total_files": 10,
        "languages": {".py": 5},
    }

    expected_git = {
        "total_commits_analyzed": 5,
        "branches": ["main"],
    }

    monkeypatch.setattr(
        context_service,
        "ANALYZERS",
        {
            "repository": lambda path: expected_repository,
            "git": lambda path: expected_git,
        },
    )

    result = context_service.get_engineering_context(
        "D:/demo"
    )

    assert (
        result["sources"]["repository"]["data"]
        == expected_repository
    )

    assert (
        result["sources"]["git"]["data"]
        == expected_git
    )

    assert result["summary"]["successful_sources"] == 2
    assert result["summary"]["failed_sources"] == 0


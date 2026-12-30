
from unified_engineering_mcp.application import health_service


def make_context(
    repository=None,
    git=None,
    code=None,
    documentation=None,
):
    return {
        "repository_path": "D:/demo",
        "overall_status": "success",
        "summary": {
            "total_sources": 4,
            "successful_sources": 4,
            "failed_sources": 0,
        },
        "sources": {
            "repository": {
                "status": "success",
                "data": repository or {
                    "total_files": 10,
                    "languages": {".py": 5},
                    "truncated": False,
                },
                "error": None,
            },
            "git": {
                "status": "success",
                "data": git or {
                    "total_commits_analyzed": 5,
                    "branches": ["main"],
                    "contributors": {"Alice": 5},
                    "history_truncated": False,
                },
                "error": None,
            },
            "code": {
                "status": "success",
                "data": code or {
                    "python_files_analyzed": 5,
                    "total_functions": 10,
                    "total_classes": 2,
                    "files": [],
                    "truncated": False,
                },
                "error": None,
            },
            "documentation": {
                "status": "success",
                "data": documentation or {
                    "markdown_files_count": 3,
                    "missing_documentation": [],
                },
                "error": None,
            },
        },
    }


def test_engineering_health_success(monkeypatch):
    context = make_context()

    monkeypatch.setattr(
        health_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = health_service.generate_engineering_health(
        "D:/demo"
    )

    assert result["overall_status"] == "success"
    assert result["health_summary"]["assessment"] == "healthy"

    assert result["health_summary"]["areas_assessed"] == 5
    assert result["health_summary"]["healthy_areas"] == 5
    assert result["health_summary"]["areas_with_warnings"] == 0

    assert result["metrics"]["total_files"] == 10
    assert result["metrics"]["python_files"] == 5
    assert result["metrics"]["total_commits"] == 5

    assert result["warnings"] == []
    assert result["recommendations"] == []


def test_engineering_health_missing_documentation(monkeypatch):
    context = make_context(
        documentation={
            "markdown_files_count": 0,
            "missing_documentation": [
                "README.md",
                "ARCHITECTURE.md",
            ],
        }
    )

    monkeypatch.setattr(
        health_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = health_service.generate_engineering_health(
        "D:/demo"
    )

    assert result["health_summary"]["assessment"] == "needs_attention"

    assert result["metrics"]["missing_documentation_count"] == 2
    assert len(result["warnings"]) == 2
    assert len(result["recommendations"]) == 2


def test_engineering_health_empty_repository(monkeypatch):
    context = make_context(
        repository={
            "total_files": 0,
            "languages": {},
            "truncated": False,
        }
    )

    monkeypatch.setattr(
        health_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = health_service.generate_engineering_health(
        "D:/demo"
    )

    assert result["health_summary"]["assessment"] == "needs_attention"

    assert any(
        "no files" in warning.lower()
        for warning in result["warnings"]
    )


def test_engineering_health_code_file_errors(monkeypatch):
    context = make_context(
        code={
            "python_files_analyzed": 2,
            "total_functions": 3,
            "total_classes": 1,
            "files": [
                {
                    "file": "broken.py",
                    "error": "Syntax error",
                }
            ],
            "truncated": False,
        }
    )

    monkeypatch.setattr(
        health_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = health_service.generate_engineering_health(
        "D:/demo"
    )

    assert result["health_summary"]["assessment"] == "needs_attention"
    assert result["metrics"]["code_file_errors"] == 1

    assert any(
        "Python files" in warning
        for warning in result["warnings"]
    )


def test_engineering_health_partial_analysis_failure(monkeypatch):
    context = make_context()

    context["sources"]["git"] = {
        "status": "error",
        "data": None,
        "error": "Git repository unavailable",
    }

    context["summary"] = {
        "total_sources": 4,
        "successful_sources": 3,
        "failed_sources": 1,
    }

    context["overall_status"] = "partial"

    monkeypatch.setattr(
        health_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = health_service.generate_engineering_health(
        "D:/demo"
    )

    assert result["overall_status"] == "partial"
    assert result["health_summary"]["assessment"] == "needs_attention"

    git_area = next(
        area for area in result["areas"]
        if area["name"] == "git_activity"
    )

    assert git_area["status"] == "unavailable"

    assert result["analysis_coverage"]["failed_sources"] == 1


def test_engineering_health_all_analysis_failures(monkeypatch):
    context = {
        "repository_path": "D:/demo",
        "overall_status": "failed",
        "summary": {
            "total_sources": 4,
            "successful_sources": 0,
            "failed_sources": 4,
        },
        "sources": {
            name: {
                "status": "error",
                "data": None,
                "error": "Analysis failed",
            }
            for name in (
                "repository",
                "git",
                "code",
                "documentation",
            )
        },
    }

    monkeypatch.setattr(
        health_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = health_service.generate_engineering_health(
        "D:/demo"
    )

    assert result["health_summary"]["assessment"] == "insufficient_data"
    assert result["analysis_coverage"]["successful_sources"] == 0
    assert result["analysis_coverage"]["failed_sources"] == 4


def test_engineering_health_truncated_analysis(monkeypatch):
    context = make_context(
        repository={
            "total_files": 5000,
            "languages": {".py": 5000},
            "truncated": True,
        }
    )

    monkeypatch.setattr(
        health_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = health_service.generate_engineering_health(
        "D:/demo"
    )

    assert result["health_summary"]["assessment"] == "needs_attention"

    assert any(
        "file limit" in warning.lower()
        for warning in result["warnings"]
    )


def test_engineering_health_preserves_repository_path(monkeypatch):
    context = make_context()

    monkeypatch.setattr(
        health_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = health_service.generate_engineering_health(
        "D:/demo"
    )

    assert result["repository_path"] == "D:/demo"
    assert len(result["areas"]) == 5

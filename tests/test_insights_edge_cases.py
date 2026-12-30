from unified_engineering_mcp.application import insights_service


def make_context(
    repository=None,
    git=None,
    code=None,
    documentation=None,
    overall_status="success",
):
    def source(data):
        return {
            "status": "success",
            "data": data,
            "error": None,
        }

    return {
        "repository_path": "D:/demo",
        "overall_status": overall_status,
        "summary": {
            "total_sources": 4,
            "successful_sources": 4,
            "failed_sources": 0,
        },
        "sources": {
            "repository": source(repository or {}),
            "git": source(git or {}),
            "code": source(code or {}),
            "documentation": source(documentation or {}),
        },
    }


def test_insights_empty_repository(monkeypatch):
    context = make_context(
        repository={
            "total_files": 0,
            "languages": {},
            "truncated": False,
        }
    )

    monkeypatch.setattr(
        insights_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = insights_service.generate_engineering_insights(
        "D:/demo"
    )

    assert result["metrics"]["total_files"] == 0


def test_insights_missing_python_files(monkeypatch):
    context = make_context(
        code={
            "python_files_analyzed": 0,
            "total_functions": 0,
            "total_classes": 0,
            "total_imports": 0,
            "entry_points": [],
            "truncated": False,
        }
    )

    monkeypatch.setattr(
        insights_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = insights_service.generate_engineering_insights(
        "D:/demo"
    )

    assert result["metrics"]["total_functions"] == 0
    assert result["metrics"]["total_classes"] == 0


def test_insights_missing_git_history(monkeypatch):
    context = make_context(
        git={
            "total_commits_analyzed": 0,
            "branches": [],
            "contributors": {},
            "history_truncated": False,
        }
    )

    monkeypatch.setattr(
        insights_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = insights_service.generate_engineering_insights(
        "D:/demo"
    )

    assert result["metrics"]["total_commits"] == 0
    assert result["metrics"]["branches"] == 0
    assert result["metrics"]["contributors"] == 0


def test_insights_documentation_missing(monkeypatch):
    context = make_context(
        documentation={
            "markdown_files_count": 0,
            "missing_documentation": [
                "README.md",
                "ARCHITECTURE.md",
                "CONTRIBUTING.md",
            ],
        }
    )

    monkeypatch.setattr(
        insights_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = insights_service.generate_engineering_insights(
        "D:/demo"
    )

    assert result["insight_count"] == 3

    assert (
        result["metrics"]["missing_documentation_count"]
        == 3
    )


def test_insights_preserve_partial_status(monkeypatch):
    context = make_context(
        overall_status="partial",
    )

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

    monkeypatch.setattr(
        insights_service,
        "get_engineering_context",
        lambda path: context,
    )

    result = insights_service.generate_engineering_insights(
        "D:/demo"
    )

    assert result["overall_status"] == "partial"
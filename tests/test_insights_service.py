
from unified_engineering_mcp.application import insights_service


def test_engineering_insights_success(monkeypatch):

    context = {
        "repository_path": "D:/demo",
        "overall_status": "success",
        "summary": {
            "successful_sources": 4,
            "failed_sources": 0,
        },
        "sources": {
            "repository": {
                "status": "success",
                "error": None,
                "data": {
                    "total_files": 10,
                    "languages": {".py": 5},
                    "truncated": False,
                },
            },
            "git": {
                "status": "success",
                "error": None,
                "data": {
                    "total_commits_analyzed": 5,
                    "branches": ["main"],
                    "contributors": {"Alice": 5},
                    "history_truncated": False,
                },
            },
            "code": {
                "status": "success",
                "error": None,
                "data": {
                    "python_files_analyzed": 5,
                    "total_functions": 10,
                    "total_classes": 2,
                    "entry_points": ["main.py"],
                    "truncated": False,
                },
            },
            "documentation": {
                "status": "success",
                "error": None,
                "data": {
                    "markdown_files_count": 2,
                    "missing_documentation": [],
                },
            },
        },
    }

    monkeypatch.setattr(
        insights_service,
        "get_engineering_context",
        lambda repo_path: context,
    )

    result = insights_service.generate_engineering_insights(
        "D:/demo"
    )

    assert result["overall_status"] == "success"
    assert result["insight_count"] == 0

    assert result["metrics"]["total_files"] == 10
    assert result["metrics"]["total_functions"] == 10
    assert result["metrics"]["total_classes"] == 2
    assert result["metrics"]["contributors"] == 1


def test_engineering_insights_missing_documentation(monkeypatch):

    context = {
        "repository_path": "D:/demo",
        "overall_status": "success",
        "summary": {
            "successful_sources": 4,
            "failed_sources": 0,
        },
        "sources": {
            "repository": {
                "status": "success",
                "error": None,
                "data": {
                    "total_files": 5,
                    "languages": {".py": 2},
                    "truncated": False,
                },
            },
            "git": {
                "status": "success",
                "error": None,
                "data": {
                    "total_commits_analyzed": 2,
                    "branches": ["main"],
                    "contributors": {"Alice": 2},
                    "history_truncated": False,
                },
            },
            "code": {
                "status": "success",
                "error": None,
                "data": {
                    "python_files_analyzed": 2,
                    "total_functions": 3,
                    "total_classes": 1,
                    "entry_points": [],
                    "truncated": False,
                },
            },
            "documentation": {
                "status": "success",
                "error": None,
                "data": {
                    "markdown_files_count": 0,
                    "missing_documentation": [
                        "README.md",
                        "ARCHITECTURE.md",
                    ],
                },
            },
        },
    }

    monkeypatch.setattr(
        insights_service,
        "get_engineering_context",
        lambda repo_path: context,
    )

    result = insights_service.generate_engineering_insights(
        "D:/demo"
    )

    assert result["insight_count"] == 2

    categories = [
        insight["category"]
        for insight in result["insights"]
    ]

    assert categories == [
        "documentation",
        "documentation",
    ]

    assert result["metrics"]["missing_documentation_count"] == 2

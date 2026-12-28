
from typing import Any, Callable

from unified_engineering_mcp.tools.repository import (
    analyze_repository,
)

from unified_engineering_mcp.tools.git_analysis import (
    analyze_git_repository,
)

from unified_engineering_mcp.tools.code_analysis import (
    analyze_python_repository,
)

from unified_engineering_mcp.tools.documentation_analysis import (
    analyze_documentation,
)


ANALYZERS: dict[str, Callable[[str], dict[str, Any]]] = {
    "repository": analyze_repository,
    "git": analyze_git_repository,
    "code": analyze_python_repository,
    "documentation": analyze_documentation,
}


def _run_analysis(
    analyzer: Callable[[str], dict[str, Any]],
    repo_path: str,
) -> dict[str, Any]:
    """Execute one analyzer without interrupting other analyses."""

    try:
        data = analyzer(repo_path)

        return {
            "status": "success",
            "data": data,
            "error": None,
        }

    except Exception as exc:
        return {
            "status": "error",
            "data": None,
            "error": f"{type(exc).__name__}: {str(exc)[:300]}",
        }


def get_engineering_context(repo_path: str) -> dict[str, Any]:
    """
    Aggregate repository, Git, code and documentation
    intelligence into one structured response.

    Individual analysis failures do not interrupt
    the remaining analyses.
    """

    results = {
        name: _run_analysis(analyzer, repo_path)
        for name, analyzer in ANALYZERS.items()
    }

    successful = sum(
        result["status"] == "success"
        for result in results.values()
    )

    total = len(results)

    if successful == total:
        overall_status = "success"
    elif successful > 0:
        overall_status = "partial"
    else:
        overall_status = "failed"

    return {
        "repository_path": repo_path,
        "overall_status": overall_status,
        "summary": {
            "total_sources": total,
            "successful_sources": successful,
            "failed_sources": total - successful,
        },
        "sources": results,
    }

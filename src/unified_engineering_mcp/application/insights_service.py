
from typing import Any

from unified_engineering_mcp.application.context_service import (
    get_engineering_context,
)


def _create_insight(
    category: str,
    severity: str,
    message: str,
    recommendation: str,
) -> dict[str, str]:
    """Create a standardized engineering insight."""

    return {
        "category": category,
        "severity": severity,
        "message": message,
        "recommendation": recommendation,
    }


def generate_engineering_insights(
    repo_path: str,
) -> dict[str, Any]:
    """
    Generate deterministic engineering insights from
    aggregated repository analysis.

    Only actionable findings are reported.
    Informational metrics do not count as insights.

    Repository code is never executed.
    Individual analysis failures are preserved.
    """

    context = get_engineering_context(repo_path)

    sources = context.get("sources", {})

    insights = []
    metrics = {}

    # -------------------------------------------------
    # Repository analysis
    # -------------------------------------------------

    repository_result = sources.get("repository", {})
    repository = repository_result.get("data") or {}

    if repository_result.get("status") == "success":

        total_files = repository.get("total_files", 0)
        languages = repository.get("languages", {})

        metrics["total_files"] = total_files
        metrics["languages"] = languages
        metrics["language_count"] = len(languages)

        if languages:
            primary_language = max(
                languages,
                key=languages.get,
            )
            metrics["primary_language"] = primary_language

        if repository.get("truncated"):
            insights.append(
                _create_insight(
                    "repository",
                    "warning",
                    "Repository analysis reached its file limit.",
                    "Consider targeted analysis of the remaining files.",
                )
            )

    # -------------------------------------------------
    # Git analysis
    # -------------------------------------------------

    git_result = sources.get("git", {})
    git = git_result.get("data") or {}

    if git_result.get("status") == "success":

        total_commits = git.get(
            "total_commits_analyzed", 0
        )

        branches = git.get("branches", [])
        contributors = git.get("contributors", {})

        metrics["total_commits"] = total_commits
        metrics["branches"] = len(branches)
        metrics["contributors"] = len(contributors)

        if not contributors and total_commits > 0:
            insights.append(
                _create_insight(
                    "git",
                    "warning",
                    "No Git contributor information was identified.",
                    "Review commit author metadata.",
                )
            )

        if git.get("history_truncated"):
            insights.append(
                _create_insight(
                    "git",
                    "warning",
                    "Git history analysis reached its commit limit.",
                    "Consider deeper Git history analysis.",
                )
            )

    # -------------------------------------------------
    # Python code analysis
    # -------------------------------------------------

    code_result = sources.get("code", {})
    code = code_result.get("data") or {}

    if code_result.get("status") == "success":

        python_files = code.get(
            "python_files_analyzed", 0
        )

        total_functions = code.get(
            "total_functions", 0
        )

        total_classes = code.get(
            "total_classes", 0
        )

        total_imports = code.get(
            "total_imports", 0
        )

        entry_points = code.get("entry_points", [])

        metrics["python_files"] = python_files
        metrics["total_functions"] = total_functions
        metrics["total_classes"] = total_classes
        metrics["total_imports"] = total_imports
        metrics["entry_points"] = len(entry_points)

        if code.get("truncated"):
            insights.append(
                _create_insight(
                    "code",
                    "warning",
                    "Python analysis reached its file limit.",
                    "Consider analyzing remaining Python files separately.",
                )
            )

    # -------------------------------------------------
    # Documentation analysis
    # -------------------------------------------------

    documentation_result = sources.get(
        "documentation", {}
    )

    documentation = documentation_result.get(
        "data"
    ) or {}

    if documentation_result.get("status") == "success":

        markdown_files = documentation.get(
            "markdown_files_count", 0
        )

        missing_documentation = documentation.get(
            "missing_documentation", []
        )

        metrics["markdown_files_count"] = markdown_files

        metrics["missing_documentation_count"] = len(
            missing_documentation
        )

        metrics["missing_documentation"] = (
            missing_documentation
        )

        for filename in missing_documentation:
            insights.append(
                _create_insight(
                    "documentation",
                    "warning",
                    f"Missing required documentation file: {filename}",
                    f"Create {filename} to improve project documentation.",
                )
            )

    # -------------------------------------------------
    # Analysis reliability
    # -------------------------------------------------

    source_errors = {}

    for name, result in sources.items():

        if result.get("status") == "error":

            source_errors[name] = result.get("error")

            insights.append(
                _create_insight(
                    "reliability",
                    "warning",
                    f"{name.title()} analysis was unsuccessful.",
                    f"Investigate the {name} analysis error and retry.",
                )
            )

    summary = context.get("summary", {})

    return {
        "repository_path": repo_path,
        "overall_status": context.get("overall_status"),
        "analysis_summary": summary,
        "metrics": metrics,
        "insight_count": len(insights),
        "insights": insights,
        "source_errors": source_errors,
    }


def get_engineering_insights(
    repo_path: str,
) -> dict[str, Any]:
    """Backward-compatible alias."""

    return generate_engineering_insights(repo_path)

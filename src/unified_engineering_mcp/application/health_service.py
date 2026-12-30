
from typing import Any

from unified_engineering_mcp.application.context_service import (
    get_engineering_context,
)


def _create_area(
    name: str,
    status: str,
    details: str,
) -> dict[str, str]:
    """Create a standardized health assessment area."""

    return {
        "name": name,
        "status": status,
        "details": details,
    }


def generate_engineering_health(
    repo_path: str,
) -> dict[str, Any]:
    """
    Assess repository health using aggregated engineering context.

    Assessment is deterministic and based on observable repository
    metadata. No arbitrary numerical quality score is generated.

    Individual analyzer failures are preserved.
    Repository code is never executed.
    """

    context = get_engineering_context(repo_path)

    sources = context.get("sources", {})
    summary = context.get("summary", {})

    areas: list[dict[str, str]] = []
    warnings: list[str] = []
    recommendations: list[str] = []
    metrics: dict[str, Any] = {}

    def add_warning(message: str, recommendation: str) -> None:
        warnings.append(message)
        recommendations.append(recommendation)

    # -------------------------------------------------
    # Repository completeness
    # -------------------------------------------------

    repository_result = sources.get("repository", {})
    repository = repository_result.get("data") or {}

    if repository_result.get("status") == "success":

        total_files = repository.get("total_files", 0)
        languages = repository.get("languages", {})

        metrics["total_files"] = total_files
        metrics["language_count"] = len(languages)

        if total_files > 0:
            areas.append(
                _create_area(
                    "repository_completeness",
                    "healthy",
                    f"Repository contains {total_files} files.",
                )
            )
        else:
            areas.append(
                _create_area(
                    "repository_completeness",
                    "warning",
                    "Repository contains no files.",
                )
            )

            add_warning(
                "Repository contains no files.",
                "Verify the repository path and project contents.",
            )

        if repository.get("truncated"):
            add_warning(
                "Repository analysis reached its file limit.",
                "Consider targeted analysis of remaining files.",
            )

    else:
        areas.append(
            _create_area(
                "repository_completeness",
                "unavailable",
                "Repository analysis was unsuccessful.",
            )
        )

    # -------------------------------------------------
    # Documentation completeness
    # -------------------------------------------------

    documentation_result = sources.get("documentation", {})
    documentation = documentation_result.get("data") or {}

    if documentation_result.get("status") == "success":

        missing = documentation.get(
            "missing_documentation", []
        )

        markdown_count = documentation.get(
            "markdown_files_count", 0
        )

        metrics["markdown_files_count"] = markdown_count
        metrics["missing_documentation_count"] = len(missing)

        if missing:
            areas.append(
                _create_area(
                    "documentation_completeness",
                    "warning",
                    f"{len(missing)} required documentation files are missing.",
                )
            )

            for filename in missing:
                add_warning(
                    f"Missing documentation: {filename}",
                    f"Create {filename} to improve project documentation.",
                )
        else:
            areas.append(
                _create_area(
                    "documentation_completeness",
                    "healthy",
                    "All required documentation files are present.",
                )
            )

    else:
        areas.append(
            _create_area(
                "documentation_completeness",
                "unavailable",
                "Documentation analysis was unsuccessful.",
            )
        )

    # -------------------------------------------------
    # Code structure
    # -------------------------------------------------

    code_result = sources.get("code", {})
    code = code_result.get("data") or {}

    if code_result.get("status") == "success":

        python_files = code.get("python_files_analyzed", 0)
        total_functions = code.get("total_functions", 0)
        total_classes = code.get("total_classes", 0)

        file_errors = [
            item.get("error")
            for item in code.get("files", [])
            if isinstance(item, dict) and item.get("error")
        ]

        metrics["python_files"] = python_files
        metrics["total_functions"] = total_functions
        metrics["total_classes"] = total_classes
        metrics["code_file_errors"] = len(file_errors)

        if file_errors:
            areas.append(
                _create_area(
                    "code_structure",
                    "warning",
                    f"{len(file_errors)} Python files could not be analyzed.",
                )
            )

            add_warning(
                "Some Python files could not be analyzed.",
                "Review the reported file errors and correct encoding, syntax or file-size issues.",
            )
        else:
            areas.append(
                _create_area(
                    "code_structure",
                    "healthy",
                    f"Analyzed {python_files} Python files, "
                    f"{total_functions} functions and "
                    f"{total_classes} classes.",
                )
            )

        if code.get("truncated"):
            add_warning(
                "Python code analysis reached its file limit.",
                "Consider targeted analysis of remaining Python files.",
            )

    else:
        areas.append(
            _create_area(
                "code_structure",
                "unavailable",
                "Python code analysis was unsuccessful.",
            )
        )

    # -------------------------------------------------
    # Git activity
    # -------------------------------------------------

    git_result = sources.get("git", {})
    git = git_result.get("data") or {}

    if git_result.get("status") == "success":

        commits = git.get("total_commits_analyzed", 0)
        branches = git.get("branches", [])
        contributors = git.get("contributors", {})

        metrics["total_commits"] = commits
        metrics["branch_count"] = len(branches)
        metrics["contributor_count"] = len(contributors)

        areas.append(
            _create_area(
                "git_activity",
                "healthy",
                f"Git analysis completed: {commits} commits, "
                f"{len(branches)} branches and "
                f"{len(contributors)} contributors.",
            )
        )

        if git.get("history_truncated"):
            add_warning(
                "Git history analysis reached its commit limit.",
                "Consider deeper Git history analysis.",
            )

    else:
        areas.append(
            _create_area(
                "git_activity",
                "unavailable",
                "Git activity could not be assessed. "
                "The directory may not be a Git repository.",
            )
        )

    # -------------------------------------------------
    # Analysis coverage
    # -------------------------------------------------

    total_sources = summary.get("total_sources", len(sources))
    successful_sources = summary.get("successful_sources", 0)
    failed_sources = summary.get("failed_sources", 0)

    metrics["total_sources"] = total_sources
    metrics["successful_sources"] = successful_sources
    metrics["failed_sources"] = failed_sources

    if total_sources > 0 and failed_sources == 0:
        coverage_status = "healthy"
    elif successful_sources > 0:
        coverage_status = "warning"
    else:
        coverage_status = "unavailable"

    areas.append(
        _create_area(
            "analysis_coverage",
            coverage_status,
            f"{successful_sources} of {total_sources} "
            "analysis sources completed successfully.",
        )
    )

    if failed_sources > 0:
        add_warning(
            f"{failed_sources} analysis sources failed.",
            "Investigate the failed analyzers and retry the assessment.",
        )

    # -------------------------------------------------
    # Final assessment
    # -------------------------------------------------

    successful_area_count = sum(
        area["status"] == "healthy"
        for area in areas
    )

    warning_area_count = sum(
        area["status"] == "warning"
        for area in areas
    )

    unavailable_area_count = sum(
        area["status"] == "unavailable"
        for area in areas
    )

    if successful_sources == 0:
        assessment = "insufficient_data"
    elif warnings:
        assessment = "needs_attention"
    else:
        assessment = "healthy"

    return {
        "repository_path": repo_path,
        "overall_status": context.get("overall_status"),
        "health_summary": {
            "assessment": assessment,
            "areas_assessed": len(areas),
            "healthy_areas": successful_area_count,
            "areas_with_warnings": warning_area_count,
            "unavailable_areas": unavailable_area_count,
        },
        "areas": areas,
        "metrics": metrics,
        "warnings": warnings,
        "recommendations": recommendations,
        "analysis_coverage": {
            "total_sources": total_sources,
            "successful_sources": successful_sources,
            "failed_sources": failed_sources,
        },
    }

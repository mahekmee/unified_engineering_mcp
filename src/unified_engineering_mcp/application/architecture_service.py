
from typing import Any

from unified_engineering_mcp.tools.architecture_analysis import (
    analyze_architecture_repository,
)


def generate_architecture_analysis(
    repo_path: str,
) -> dict[str, Any]:
    """
    Generate structured architecture intelligence.

    Delegates static analysis to the architecture analyzer
    and preserves its structured results.
    """

    result = analyze_architecture_repository(repo_path)

    summary = result["architecture_summary"]

    recommendations = []

    # -------------------------------------------------
    # Circular dependency recommendations
    # -------------------------------------------------

    has_circular_dependencies = bool(
        result["circular_dependencies"]
    )

    if has_circular_dependencies:
        recommendations.append(
            "Review circular module dependencies and consider "
            "introducing clearer dependency boundaries."
        )

    # -------------------------------------------------
    # Analysis error recommendations
    # -------------------------------------------------

    if result["errors"]:
        recommendations.append(
            "Review files that could not be analyzed and "
            "resolve syntax, encoding or file-access errors."
        )

    # -------------------------------------------------
    # Analysis truncation recommendations
    # -------------------------------------------------

    if result["truncated"]:
        recommendations.append(
            "Architecture analysis reached its file limit. "
            "Consider targeted analysis of remaining modules."
        )

    # -------------------------------------------------
    # Empty repository recommendations
    # -------------------------------------------------

    if summary["total_modules"] == 0:
        recommendations.append(
            "No Python modules were discovered. Verify the "
            "repository structure and source file locations."
        )

    # -------------------------------------------------
    # Architectural organisation recommendations
    # -------------------------------------------------

    elif (
        not has_circular_dependencies
        and summary["total_modules"] > 0
        and summary["total_architectural_layers"] == 1
        and "unclassified" in result["architectural_layers"]
    ):
        recommendations.append(
            "Review module organisation and introduce explicit "
            "architectural boundaries where appropriate."
        )

    return {
        "repository": result["repository"],
        "repository_path": result["repository_path"],
        "overall_status": result["overall_status"],
        "architecture_summary": summary,
        "modules": result["modules"],
        "packages": result["packages"],
        "dependencies": result["dependencies"],
        "dependency_edges": result["dependency_edges"],
        "architectural_layers": result["architectural_layers"],
        "circular_dependencies": result["circular_dependencies"],
        "errors": result["errors"],
        "truncated": result["truncated"],
        "recommendations": recommendations,
    }

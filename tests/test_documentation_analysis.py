
import pytest

from unified_engineering_mcp.tools.documentation_analysis import (
    analyze_documentation,
)


def test_analyze_documentation(tmp_path):
    (tmp_path / "README.md").write_text(
        "# My Project\n\nProject description.",
        encoding="utf-8",
    )

    (tmp_path / "ARCHITECTURE.md").write_text(
        "# Architecture\n\nSystem design.",
        encoding="utf-8",
    )

    (tmp_path / "CONTRIBUTING.md").write_text(
        "# Contributing\n\nContribution guidelines.",
        encoding="utf-8",
    )

    (tmp_path / "pyproject.toml").write_text(
        "[project]\nname = 'demo'",
        encoding="utf-8",
    )

    result = analyze_documentation(str(tmp_path))

    assert result["markdown_files_count"] == 3
    assert result["readme_exists"] is True
    assert result["architecture_exists"] is True
    assert "pyproject.toml" in result["configuration_files"]
    assert result["missing_documentation"] == []


def test_analyze_documentation_missing_files(tmp_path):
    result = analyze_documentation(str(tmp_path))

    assert result["readme_exists"] is False
    assert result["architecture_exists"] is False

    assert "README.md" in result["missing_documentation"]
    assert "ARCHITECTURE.md" in result["missing_documentation"]
    assert "CONTRIBUTING.md" in result["missing_documentation"]


def test_analyze_documentation_invalid_path():
    with pytest.raises(ValueError):
        analyze_documentation(
            "Z:/nonexistent-documentation-project"
        )


def test_analyze_documentation_ignores_virtual_environment(tmp_path):
    venv = tmp_path / ".venv"
    venv.mkdir()

    (venv / "README.md").write_text(
        "# Internal documentation",
        encoding="utf-8",
    )

    (tmp_path / "README.md").write_text(
        "# Project",
        encoding="utf-8",
    )

    result = analyze_documentation(str(tmp_path))

    assert result["markdown_files_count"] == 1
    assert result["markdown_files"] == ["README.md"]

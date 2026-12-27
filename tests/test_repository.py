
from unified_engineering_mcp.tools.repository import analyze_repository


def test_analyze_repository(tmp_path):
    (tmp_path / "main.py").write_text(
        "print('hello')",
        encoding="utf-8",
    )

    (tmp_path / "README.md").write_text(
        "# Test Project",
        encoding="utf-8",
    )

    result = analyze_repository(str(tmp_path))

    assert result["repository"] == tmp_path.name
    assert result["total_files"] == 2
    assert ".py" in result["languages"]
    assert "README.md" in result["configuration_files"]


def test_analyze_repository_rejects_invalid_path():
    import pytest

    with pytest.raises(ValueError):
        analyze_repository("Z:/nonexistent-repository")


def test_analyze_repository_ignores_git(tmp_path):
    git_dir = tmp_path / ".git"
    git_dir.mkdir()

    (git_dir / "config").write_text(
        "test",
        encoding="utf-8",
    )

    (tmp_path / "main.py").write_text(
        "print('hello')",
        encoding="utf-8",
    )

    result = analyze_repository(str(tmp_path))

    assert result["total_files"] == 1
    assert not any(".git" in f for f in result["files"])


import subprocess

import pytest

from unified_engineering_mcp.tools.git_analysis import (
    analyze_git_repository,
)


def run_git(path, *args):
    subprocess.run(
        ["git", "-C", str(path), *args],
        check=True,
        capture_output=True,
    )


@pytest.fixture
def git_repo(tmp_path):
    run_git(tmp_path, "init")
    run_git(tmp_path, "config", "user.name", "Test Engineer")
    run_git(tmp_path, "config", "user.email", "test@example.com")

    (tmp_path / "main.py").write_text(
        "print('hello')",
        encoding="utf-8",
    )

    run_git(tmp_path, "add", "main.py")
    run_git(tmp_path, "commit", "-m", "Initial commit")

    return tmp_path


def test_git_repository_analysis(git_repo):
    result = analyze_git_repository(str(git_repo))

    assert result["repository"] == git_repo.name
    assert result["total_commits_analyzed"] == 1
    assert result["current_branch"] in result["branches"]
    assert "Test Engineer" in result["contributors"]


def test_git_repository_recent_commits(git_repo):
    result = analyze_git_repository(str(git_repo))

    commit = result["recent_commits"][0]

    assert commit["message"] == "Initial commit"
    assert commit["author"] == "Test Engineer"
    assert len(commit["hash"]) == 40


def test_git_repository_rejects_non_git_directory(tmp_path):
    with pytest.raises(ValueError):
        analyze_git_repository(str(tmp_path))

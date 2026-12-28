
import subprocess
from pathlib import Path
from collections import Counter
from typing import Any


MAX_COMMITS = 100
COMMAND_TIMEOUT = 10


def _run_git(repo_path: Path, *args: str) -> str:
    """Run a fixed Git command without invoking a shell."""

    result = subprocess.run(
        ["git", "-C", str(repo_path), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=COMMAND_TIMEOUT,
        shell=False,
    )

    if result.returncode != 0:
        raise ValueError(
            result.stderr.strip() or "Git command failed."
        )

    return result.stdout.strip()


def analyze_git_repository(repo_path: str) -> dict[str, Any]:
    """
    Analyze Git history, branches, contributors,
    and frequently modified files.
    """

    root = Path(repo_path).expanduser().resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("A valid repository directory is required.")

    if root.is_symlink():
        raise ValueError("Symbolic-link repository paths are not allowed.")

    try:
        git_root = Path(
            _run_git(root, "rev-parse", "--show-toplevel")
        ).resolve()
    except (ValueError, subprocess.TimeoutExpired):
        raise ValueError("The provided directory is not a valid Git repository.")

    if git_root != root:
        raise ValueError("Provide the Git repository root directory.")

    commit_output = _run_git(
        root,
        "log",
        f"-{MAX_COMMITS}",
        "--format=%H%x1f%an%x1f%ae%x1f%s%x1f%cI",
    )

    commits = []

    for line in commit_output.splitlines():
        fields = line.split("\x1f", 4)

        if len(fields) != 5:
            continue

        commit_hash, author, email, message, date = fields

        commits.append({
            "hash": commit_hash,
            "author": author,
            "email": email,
            "message": message,
            "date": date,
        })

    branch_output = _run_git(
        root,
        "branch",
        "--list",
        "--format=%(refname:short)",
    )

    branches = [
        branch.strip()
        for branch in branch_output.splitlines()
        if branch.strip()
    ]

    try:
        current_branch = _run_git(
            root,
            "branch",
            "--show-current",
        )
    except ValueError:
        current_branch = ""

    contributors = Counter(
        commit["author"] for commit in commits
    )

    file_output = _run_git(
        root,
        "log",
        f"-{MAX_COMMITS}",
        "--format=",
        "--name-only",
    )

    modified_files = Counter(
        line.strip()
        for line in file_output.splitlines()
        if line.strip()
    )

    return {
        "repository": root.name,
        "total_commits_analyzed": len(commits),
        "recent_commits": commits,
        "branches": branches,
        "current_branch": current_branch,
        "contributors": dict(contributors.most_common()),
        "frequently_modified_files": dict(
            modified_files.most_common(20)
        ),
        "history_truncated": len(commits) == MAX_COMMITS,
    }

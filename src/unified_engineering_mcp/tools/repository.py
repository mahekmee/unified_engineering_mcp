
from pathlib import Path
from collections import Counter
from typing import Any


IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
}

MAX_FILES = 5000
MAX_DEPTH = 8


def analyze_repository(repo_path: str) -> dict[str, Any]:
    """
    Analyze a local repository and return its structure
    and basic project metadata.

    Does not execute repository code.
    """

    root = Path(repo_path).expanduser().resolve()

    if not root.exists():
        raise ValueError("Repository path does not exist.")

    if not root.is_dir():
        raise ValueError("Provided path must be a directory.")

    languages = Counter()
    file_count = 0
    directories = []
    files = []
    config_files = []

    important_configs = {
        "pyproject.toml",
        "package.json",
        "Cargo.toml",
        "go.mod",
        "pom.xml",
        "requirements.txt",
        "Dockerfile",
        "docker-compose.yml",
        "README.md",
    }

    for current_path, dirnames, filenames in __import__(
        "os"
    ).walk(root):

        current = Path(current_path)

        try:
            depth = len(current.relative_to(root).parts)
        except ValueError:
            continue

        if depth >= MAX_DEPTH:
            dirnames[:] = []
            continue

        dirnames[:] = sorted(
            d for d in dirnames
            if d not in IGNORED_DIRS
            and not (current / d).is_symlink()
        )

        directories.append(
            str(current.relative_to(root))
            if current != root else "."
        )

        for filename in filenames:

            file_path = current / filename

            if file_path.is_symlink():
                continue

            if not file_path.is_file():
                continue

            relative_path = str(
                file_path.relative_to(root)
            )

            files.append(relative_path)
            file_count += 1

            if file_path.suffix:
                languages[file_path.suffix.lower()] += 1

            if filename in important_configs:
                config_files.append(relative_path)

            if file_count >= MAX_FILES:
                break

        if file_count >= MAX_FILES:
            break

    return {
        "repository": root.name,
        "path": str(root),
        "total_files": file_count,
        "directories": directories[:500],
        "files": files[:MAX_FILES],
        "languages": dict(languages.most_common()),
        "configuration_files": config_files,
        "truncated": file_count >= MAX_FILES,
    }

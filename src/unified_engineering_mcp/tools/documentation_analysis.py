
from pathlib import Path


DOCUMENTATION_NAMES = {
    "README.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "ARCHITECTURE.md",
    "DEVELOPMENT.md",
    "SECURITY.md",
}

CONFIGURATION_NAMES = {
    "pyproject.toml",
    "package.json",
    "requirements.txt",
    "Cargo.toml",
    "go.mod",
    "Dockerfile",
}


def analyze_documentation(repo_path: str) -> dict:
    """
    Analyze repository documentation and configuration.

    Extract Markdown files, documentation sections,
    architecture references, and documentation gaps.
    """

    root = Path(repo_path).resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("Invalid repository directory.")

    ignored = {
        ".git",
        ".venv",
        "venv",
        "node_modules",
        "__pycache__",
        ".pytest_cache",
    }

    markdown_files = []
    documentation_files = []
    configuration_files = []
    documentation_details = []

    for file_path in root.rglob("*"):

        if not file_path.is_file():
            continue

        relative_path = file_path.relative_to(root)

        if any(part in ignored for part in relative_path.parts):
            continue

        if file_path.suffix.lower() == ".md":
            markdown_files.append(str(relative_path))

        if file_path.name in DOCUMENTATION_NAMES:
            documentation_files.append(str(relative_path))

        if file_path.name in CONFIGURATION_NAMES:
            configuration_files.append(str(relative_path))

        if file_path.suffix.lower() == ".md":
            try:
                content = file_path.read_text(
                    encoding="utf-8",
                    errors="replace",
                )

                headings = [
                    line.lstrip("#").strip()
                    for line in content.splitlines()
                    if line.startswith("#")
                ]

                documentation_details.append({
                    "file": str(relative_path),
                    "size_bytes": file_path.stat().st_size,
                    "word_count": len(content.split()),
                    "headings": headings,
                })

            except OSError:
                continue

    readme_exists = any(
        Path(name).name.lower() == "readme.md"
        for name in markdown_files
    )

    architecture_exists = any(
        Path(name).name.lower() == "architecture.md"
        for name in markdown_files
    )

    missing_documentation = []

    if not readme_exists:
        missing_documentation.append("README.md")

    if not architecture_exists:
        missing_documentation.append("ARCHITECTURE.md")

    if not any(
        Path(name).name.lower() == "contributing.md"
        for name in markdown_files
    ):
        missing_documentation.append("CONTRIBUTING.md")

    return {
        "repository": root.name,
        "markdown_files_count": len(markdown_files),
        "markdown_files": sorted(markdown_files),
        "documentation_files": sorted(documentation_files),
        "configuration_files": sorted(configuration_files),
        "documentation_details": documentation_details,
        "readme_exists": readme_exists,
        "architecture_exists": architecture_exists,
        "missing_documentation": missing_documentation,
    }

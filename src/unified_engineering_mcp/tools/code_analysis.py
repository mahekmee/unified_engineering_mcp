
import ast
import os
from pathlib import Path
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

MAX_FILES = 1000
MAX_DEPTH = 8
MAX_SOURCE_BYTES = 1_000_000


def _is_main_guard(node: ast.AST) -> bool:
    """Detect: if __name__ == '__main__'."""

    return (
        isinstance(node, ast.If)
        and isinstance(node.test, ast.Compare)
        and isinstance(node.test.left, ast.Name)
        and node.test.left.id == "__name__"
        and len(node.test.ops) == 1
        and isinstance(node.test.ops[0], ast.Eq)
        and len(node.test.comparators) == 1
        and isinstance(node.test.comparators[0], ast.Constant)
        and node.test.comparators[0].value == "__main__"
    )


def analyze_python_file(file_path: Path) -> dict[str, Any]:
    """Statically analyze a single Python source file."""

    try:
        if file_path.stat().st_size > MAX_SOURCE_BYTES:
            return {
                "file": file_path.name,
                "error": "File exceeds analysis size limit.",
            }

        source = file_path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=file_path.name)

    except (OSError, UnicodeDecodeError, SyntaxError, ValueError) as exc:
        return {
            "file": file_path.name,
            "error": str(exc)[:300],
        }

    functions = []
    classes = []
    imports = []
    async_functions = []

    for node in ast.walk(tree):

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append({
                "name": node.name,
                "line": node.lineno,
            })

            if isinstance(node, ast.AsyncFunctionDef):
                async_functions.append(node.name)

        elif isinstance(node, ast.ClassDef):
            classes.append({
                "name": node.name,
                "line": node.lineno,
            })

        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)

        elif isinstance(node, ast.ImportFrom):
            imports.append({
                "module": node.module,
                "level": node.level,
            })

    entry_point = any(
        _is_main_guard(node)
        for node in ast.walk(tree)
    )

    return {
        "file": file_path.name,
        "functions": functions,
        "classes": classes,
        "imports": imports,
        "async_functions": async_functions,
        "is_entry_point": entry_point,
        "function_count": len(functions),
        "class_count": len(classes),
        "import_count": len(imports),
    }


def analyze_python_repository(repo_path: str) -> dict[str, Any]:
    """
    Analyze Python source files in a repository.

    Uses static AST analysis. Repository code is never executed.
    """

    root = Path(repo_path).expanduser().resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("A valid repository directory is required.")

    if root.is_symlink():
        raise ValueError("Symbolic-link repository paths are not allowed.")

    results = []
    entry_points = []
    total_functions = 0
    total_classes = 0
    total_imports = 0
    scanned_files = 0
    truncated = False

    for current_path, dirnames, filenames in os.walk(
        root,
        followlinks=False,
    ):
        current = Path(current_path)

        try:
            depth = len(current.relative_to(root).parts)
        except ValueError:
            continue

        if depth >= MAX_DEPTH:
            dirnames[:] = []
            continue

        dirnames[:] = sorted(
            directory
            for directory in dirnames
            if directory not in IGNORED_DIRS
            and not (current / directory).is_symlink()
        )

        for filename in sorted(filenames):

            file_path = current / filename

            if file_path.suffix.lower() != ".py":
                continue

            if file_path.is_symlink() or not file_path.is_file():
                continue

            if scanned_files >= MAX_FILES:
                truncated = True
                break

            result = analyze_python_file(file_path)
            result["path"] = str(file_path.relative_to(root))

            results.append(result)
            scanned_files += 1

            if "error" in result:
                continue

            total_functions += result["function_count"]
            total_classes += result["class_count"]
            total_imports += result["import_count"]

            if result["is_entry_point"]:
                entry_points.append(result["path"])

        if truncated:
            break

    return {
        "repository": root.name,
        "python_files_analyzed": scanned_files,
        "total_functions": total_functions,
        "total_classes": total_classes,
        "total_imports": total_imports,
        "entry_points": entry_points,
        "files": results,
        "truncated": truncated,
    }

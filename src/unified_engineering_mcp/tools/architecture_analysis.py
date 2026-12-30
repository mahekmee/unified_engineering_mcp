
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

LAYER_NAMES = {
    "presentation": {
        "presentation", "api", "interfaces", "controllers",
        "routes", "views",
    },
    "application": {
        "application", "services", "use_cases",
    },
    "domain": {
        "domain", "entities", "models", "business",
    },
    "infrastructure": {
        "infrastructure", "adapters", "database",
        "repositories", "external",
    },
    "tools": {
        "tools", "analyzers", "analysis",
    },
}


def _module_name(relative_path: Path) -> str:
    """Convert a Python file path into a dotted module name."""

    parts = list(relative_path.with_suffix("").parts)

    if parts and parts[-1] == "__init__":
        parts.pop()

    return ".".join(parts)


def _identify_layer(module_name: str) -> str:
    """Identify an architectural layer from package names."""

    parts = set(module_name.lower().split("."))

    for layer, names in LAYER_NAMES.items():
        if parts.intersection(names):
            return layer

    return "unclassified"


def _resolve_import(
    module_name: str,
    is_package: bool,
    imported_module: str | None,
    relative_level: int,
    aliases: list[str],
    known_modules: set[str],
) -> set[str]:
    """Resolve imports that refer to discovered repository modules."""

    if relative_level:
        package_parts = (
            module_name.split(".")
            if is_package
            else module_name.split(".")[:-1]
        )

        remove_count = relative_level - 1

        if remove_count >= len(package_parts):
            return set()

        base_parts = package_parts[:len(package_parts) - remove_count]

        if imported_module:
            base_parts.extend(imported_module.split("."))

        base = ".".join(base_parts)

    else:
        base = imported_module or ""

    candidates = set()

    if base:
        candidates.add(base)

    for alias in aliases:
        if base:
            candidates.add(f"{base}.{alias}")

    resolved = set()

    for candidate in candidates:
        if candidate in known_modules:
            resolved.add(candidate)
            continue

        # Resolve imports of submodules through a known parent package.
        matching_parents = [
            known
            for known in known_modules
            if candidate.startswith(known + ".")
        ]

        if matching_parents:
            resolved.add(max(matching_parents, key=len))

    return resolved


def _find_circular_dependencies(
    dependencies: dict[str, list[str]],
) -> list[list[str]]:
    """
    Find strongly connected module groups using Tarjan's algorithm.

    A group with multiple modules represents a circular dependency.
    """

    index = 0
    indices: dict[str, int] = {}
    low_links: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    components: list[list[str]] = []

    def visit(module: str) -> None:
        nonlocal index

        indices[module] = index
        low_links[module] = index
        index += 1

        stack.append(module)
        on_stack.add(module)

        for dependency in dependencies.get(module, []):

            if dependency not in indices:
                visit(dependency)
                low_links[module] = min(
                    low_links[module],
                    low_links[dependency],
                )

            elif dependency in on_stack:
                low_links[module] = min(
                    low_links[module],
                    indices[dependency],
                )

        if low_links[module] == indices[module]:
            component = []

            while True:
                member = stack.pop()
                on_stack.remove(member)
                component.append(member)

                if member == module:
                    break

            if len(component) > 1:
                components.append(sorted(component))

    for module in sorted(dependencies):
        if module not in indices:
            visit(module)

    return sorted(components)


def analyze_architecture_repository(
    repo_path: str,
) -> dict[str, Any]:
    """
    Analyze Python repository architecture without executing code.

    Discovers modules, packages, internal dependencies,
    architectural layers and potential circular dependencies.
    """

    root = Path(repo_path).expanduser().resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("A valid repository directory is required.")

    if root.is_symlink():
        raise ValueError(
            "Symbolic-link repository paths are not allowed."
        )

    discovered_files: list[Path] = []
    truncated = False

    for current_path, dirnames, filenames in os.walk(
        root,
        followlinks=False,
    ):
        current = Path(current_path)

        depth = len(current.relative_to(root).parts)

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

            if len(discovered_files) >= MAX_FILES:
                truncated = True
                break

            discovered_files.append(file_path)

        if truncated:
            break

    modules: dict[str, dict[str, Any]] = {}
    errors: list[dict[str, str]] = []

    for file_path in discovered_files:

        relative_path = file_path.relative_to(root)
        module = _module_name(relative_path)

        if not module:
            continue

        try:
            if file_path.stat().st_size > MAX_SOURCE_BYTES:
                errors.append({
                    "file": str(relative_path),
                    "error": "File exceeds analysis size limit.",
                })
                continue

            source = file_path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(relative_path))

        except (OSError, UnicodeDecodeError, SyntaxError, ValueError) as exc:
            errors.append({
                "file": str(relative_path),
                "error": str(exc)[:300],
            })
            continue

        is_package = file_path.name == "__init__.py"

        modules[module] = {
            "path": str(relative_path),
            "is_package": is_package,
            "layer": _identify_layer(module),
            "imports": [],
        }

        modules[module]["_tree"] = tree

    known_modules = set(modules)

    dependencies: dict[str, list[str]] = {}

    for module, information in modules.items():

        tree = information.pop("_tree")

        imports = set()

        for node in ast.walk(tree):

            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.update(
                        _resolve_import(
                            module,
                            information["is_package"],
                            alias.name,
                            0,
                            [],
                            known_modules,
                        )
                    )

            elif isinstance(node, ast.ImportFrom):
                aliases = [
                    alias.name
                    for alias in node.names
                    if alias.name != "*"
                ]

                imports.update(
                    _resolve_import(
                        module,
                        information["is_package"],
                        node.module,
                        node.level,
                        aliases,
                        known_modules,
                    )
                )

        imports.discard(module)

        information["imports"] = sorted(imports)
        dependencies[module] = sorted(imports)

    package_structure = sorted(
        module
        for module, information in modules.items()
        if information["is_package"]
    )

    layer_summary: dict[str, list[str]] = {}

    for module, information in modules.items():
        layer = information["layer"]

        layer_summary.setdefault(layer, []).append(module)

    for layer in layer_summary:
        layer_summary[layer].sort()

    circular_dependencies = _find_circular_dependencies(
        dependencies
    )

    dependency_edges = [
        {
            "source": module,
            "target": dependency,
        }
        for module, targets in dependencies.items()
        for dependency in targets
    ]

    architecture_summary = {
        "total_modules": len(modules),
        "total_packages": len(package_structure),
        "total_internal_dependencies": len(dependency_edges),
        "total_architectural_layers": len(layer_summary),
        "circular_dependency_groups": len(circular_dependencies),
        "files_with_errors": len(errors),
    }

    return {
        "repository": root.name,
        "repository_path": str(root),
        "overall_status": (
            "partial" if errors or truncated else "success"
        ),
        "modules": modules,
        "packages": package_structure,
        "dependencies": dependencies,
        "dependency_edges": dependency_edges,
        "architectural_layers": layer_summary,
        "circular_dependencies": circular_dependencies,
        "architecture_summary": architecture_summary,
        "errors": errors,
        "truncated": truncated,
    }


import pytest

from unified_engineering_mcp.tools.code_analysis import (
    analyze_python_repository,
)


def test_analyze_python_repository(tmp_path):
    source = '''
import os
import json

class Engineer:
    def build(self):
        return True

async def fetch_data():
    return {}

if __name__ == "__main__":
    print("Running")
'''

    (tmp_path / "main.py").write_text(
        source,
        encoding="utf-8",
    )

    result = analyze_python_repository(str(tmp_path))

    assert result["python_files_analyzed"] == 1
    assert result["total_classes"] == 1
    assert result["total_functions"] == 2
    assert result["total_imports"] == 2
    assert "main.py" in result["entry_points"]


def test_analyze_python_repository_invalid_path():
    with pytest.raises(ValueError):
        analyze_python_repository(
            "Z:/nonexistent-project"
        )


def test_analyze_python_repository_syntax_error(tmp_path):
    (tmp_path / "broken.py").write_text(
        "def broken(:",
        encoding="utf-8",
    )

    result = analyze_python_repository(str(tmp_path))

    assert result["python_files_analyzed"] == 1
    assert "error" in result["files"][0]
    assert result["total_functions"] == 0

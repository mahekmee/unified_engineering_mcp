
from unified_engineering_mcp.tools import architecture_analysis
from unified_engineering_mcp.application import architecture_service


def write_file(root, relative_path, content):
    file_path = root / relative_path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")
    return file_path


def test_architecture_discovers_modules_and_packages(tmp_path):
    write_file(tmp_path, "application/__init__.py", "")
    write_file(
        tmp_path,
        "application/service.py",
        "def run():\n    return True\n",
    )
    write_file(tmp_path, "tools/__init__.py", "")
    write_file(tmp_path, "tools/analyzer.py", "import os\n")

    result = architecture_analysis.analyze_architecture_repository(
        str(tmp_path)
    )

    assert result["overall_status"] == "success"
    assert result["architecture_summary"]["total_modules"] == 4
    assert "application" in result["packages"]
    assert "tools" in result["packages"]
    assert "application.service" in result["modules"]


def test_architecture_identifies_layers(tmp_path):
    write_file(tmp_path, "application/service.py", "")
    write_file(tmp_path, "domain/models.py", "")
    write_file(tmp_path, "infrastructure/database.py", "")
    write_file(tmp_path, "api/routes.py", "")

    result = architecture_analysis.analyze_architecture_repository(
        str(tmp_path)
    )

    layers = result["architectural_layers"]

    assert "application.service" in layers["application"]
    assert "domain.models" in layers["domain"]
    assert "infrastructure.database" in layers["infrastructure"]
    assert "api.routes" in layers["presentation"]


def test_architecture_maps_internal_imports(tmp_path):
    write_file(tmp_path, "a.py", "import b\n")
    write_file(tmp_path, "b.py", "import os\n")

    result = architecture_analysis.analyze_architecture_repository(
        str(tmp_path)
    )

    assert result["dependencies"]["a"] == ["b"]
    assert result["dependencies"]["b"] == []
    assert result["architecture_summary"][
        "total_internal_dependencies"
    ] == 1


def test_architecture_resolves_relative_imports(tmp_path):
    write_file(tmp_path, "application/__init__.py", "")
    write_file(tmp_path, "application/service.py", "from . import helper\n")
    write_file(tmp_path, "application/helper.py", "VALUE = 1\n")

    result = architecture_analysis.analyze_architecture_repository(
        str(tmp_path)
    )

    assert (
        "application.helper"
        in result["dependencies"]["application.service"]
    )


def test_architecture_detects_circular_dependencies(tmp_path):
    write_file(tmp_path, "a.py", "import b\n")
    write_file(tmp_path, "b.py", "import a\n")

    result = architecture_analysis.analyze_architecture_repository(
        str(tmp_path)
    )

    assert result["circular_dependencies"] == [["a", "b"]]
    assert result["architecture_summary"][
        "circular_dependency_groups"
    ] == 1


def test_architecture_handles_acyclic_dependencies(tmp_path):
    write_file(tmp_path, "a.py", "import b\n")
    write_file(tmp_path, "b.py", "import c\n")
    write_file(tmp_path, "c.py", "VALUE = 1\n")

    result = architecture_analysis.analyze_architecture_repository(
        str(tmp_path)
    )

    assert result["circular_dependencies"] == []


def test_architecture_reports_syntax_errors(tmp_path):
    write_file(tmp_path, "valid.py", "VALUE = 1\n")
    write_file(tmp_path, "broken.py", "def invalid(\n")

    result = architecture_analysis.analyze_architecture_repository(
        str(tmp_path)
    )

    assert result["overall_status"] == "partial"
    assert result["architecture_summary"]["files_with_errors"] == 1
    assert result["errors"][0]["file"] == "broken.py"


def test_architecture_rejects_invalid_repository(tmp_path):
    invalid_path = tmp_path / "missing"

    import pytest

    with pytest.raises(ValueError):
        architecture_analysis.analyze_architecture_repository(
            str(invalid_path)
        )


def test_architecture_respects_file_limit(tmp_path, monkeypatch):
    write_file(tmp_path, "a.py", "VALUE = 1\n")
    write_file(tmp_path, "b.py", "VALUE = 2\n")

    monkeypatch.setattr(
        architecture_analysis,
        "MAX_FILES",
        1,
    )

    result = architecture_analysis.analyze_architecture_repository(
        str(tmp_path)
    )

    assert result["truncated"] is True
    assert result["overall_status"] == "partial"
    assert result["architecture_summary"]["total_modules"] == 1


def test_architecture_application_service(tmp_path):
    write_file(tmp_path, "a.py", "import b\n")
    write_file(tmp_path, "b.py", "import a\n")

    result = architecture_service.generate_architecture_analysis(
        str(tmp_path)
    )

    assert result["overall_status"] == "success"
    assert result["architecture_summary"]["total_modules"] == 2
    assert len(result["circular_dependencies"]) == 1
    assert len(result["recommendations"]) == 1


def test_architecture_application_recommends_on_empty_repository(
    tmp_path,
):
    result = architecture_service.generate_architecture_analysis(
        str(tmp_path)
    )

    assert result["architecture_summary"]["total_modules"] == 0
    assert result["recommendations"]

import pytest

from unified_engineering_mcp.server import (
    hello_engineer,
    server_info,
)


def test_hello_engineer():
    result = hello_engineer("Alex")

    assert "Hello, Alex!" in result
    assert "Unified Engineering Context MCP" in result


def test_hello_engineer_strips_whitespace():
    result = hello_engineer("  Alex  ")

    assert "Hello, Alex!" in result


def test_hello_engineer_rejects_empty_name():
    with pytest.raises(ValueError, match="Name cannot be empty"):
        hello_engineer("   ")


def test_hello_engineer_rejects_long_name():
    with pytest.raises(ValueError, match="Name cannot exceed 50"):
        hello_engineer("A" * 51)


def test_server_info():
    result = server_info()

    assert result["name"] == "Unified Engineering Context MCP"
    assert result["version"] == "0.1.0"
    assert result["environment"] == "development"
    assert result["status"] == "running"
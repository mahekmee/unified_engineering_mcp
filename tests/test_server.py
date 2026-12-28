import pytest

from mcp.shared.memory import create_connected_server_and_client_session
from unified_engineering_mcp.server import mcp


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_server_register_tools():
    async with create_connected_server_and_client_session(
        mcp._mcp_server
    ) as client:
        result = await client.list_tools()

        tool_names = {tool.name for tool in result.tools}

        assert "hello_engineer" in tool_names
        assert "server_info" in tool_names
        assert "code_repository_analysis" in tool_names
        assert "documentation_repository_analysis" in tool_names
        assert "engineering_context" in tool_names


@pytest.mark.anyio
async def test_hello_engineer():
    async with create_connected_server_and_client_session(
        mcp._mcp_server
    ) as client:
        result = await client.call_tool(
            "hello_engineer",
            {"name": "Alex"},
        )

        assert not result.isError
        assert "Hello, Alex!" in result.content[0].text


@pytest.mark.anyio
async def test_hello_engineer_rejects_empty_name():
    async with create_connected_server_and_client_session(
        mcp._mcp_server
    ) as client:
        result = await client.call_tool(
            "hello_engineer",
            {"name": "   "},
        )

        assert result.isError


@pytest.mark.anyio
async def test_hello_engineer_rejects_long_name():
    async with create_connected_server_and_client_session(
        mcp._mcp_server
    ) as client:
        result = await client.call_tool(
            "hello_engineer",
            {"name": "A" * 81},
        )

        assert result.isError


@pytest.mark.anyio
async def test_server_info():
    async with create_connected_server_and_client_session(
        mcp._mcp_server
    ) as client:
        result = await client.call_tool(
            "server_info",
            {},
        )

        assert not result.isError

        response_text = result.content[0].text

        assert "Unified Engineering Context MCP" in response_text
        assert "0.1.0" in response_text
        assert "development" in response_text

@pytest.mark.anyio
async def test_engineering_context_tool(tmp_path):
    async with create_connected_server_and_client_session(
        mcp._mcp_server
    ) as client:

        result = await client.call_tool(
            "engineering_context",
            {"repo_path": str(tmp_path)},
        )

        assert not result.isError

        response_text = result.content[0].text

        assert "overall_status" in response_text
        assert "repository" in response_text
        assert "documentation" in response_text
        
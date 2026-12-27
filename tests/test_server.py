import pytest

from mcp import Client

from unified_engineering_mcp.server import mcp

@pytest.fixture
def anio_backend():
    return "asyncio"

@pytest.fixture
async def Client():
    async with Client(mcp, raise_exception=True) as test_client:
       yield test_client


@pytest.mark.anyio
async def test_server_register_tools(client):
    tools = await client.list_tools()

    tool_names = {tool.name for tool in tools}

    assert "hello_engineer" in tool_names
    assert "server_info" in tool_names


@pytest.mark.anyio
async def test_hello_engineer(client):
    result = await client.call_tool(
        "hello_engineer",
        {"name": "Alex"},
    )

    assert not result.is_error
    assert "Hello, Alex!" in result.content[0].text

@pytest.mark.anyio
async def test_hello_engineer_rejects_empty_name(client):
    result = await client.call_tool(
        "hello_engineer",
        {"name": "   "},
    )

    assert result.is_error
    
@pytest.mark.anyio
async def test_hello_engineer_rejects_long_name(client):
    result = await client.call_tool(
        "hello_engineer",
        {"name": "A" * 81},
    )

    assert result.is_error

@pytest.mark.anyio
async def test_server_info(client):
    result = await client.call_tool(
        "server_info",
        {},
    )

assert not result.is_error

response_text = result.content[0].text

assert "unified Engineering Context MCP" in response_text
assert "0.1.0" in response_text

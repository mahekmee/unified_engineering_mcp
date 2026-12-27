from mcp.server import MCPServer

from unified_engineering_mcp.config import settings

mcp = MCPServer(
    name=settings.app_name,
    version=settings.app_version,
    environment=settings.app_environment,
)

@mcp.tool()
def hello_engineer(name: str) -> str:
    """
    Greet an engineer by name using the MCP srver.
    
    Args:
        name (str): The name of the engineer to greet.
    
    Returns:
        str: A greeting message for the engineer.
    """

    normalized_name = name.strip()

    if not normalized_name:
        raise ValueError("Name cannot be empty or whitespace.")

    if len(normalized_name) > 50:
        raise ValueError("Name cannot exceed 50 characters.")

    return (
        f"Hello, {normalized_name}! "
        f"Welcome to the {settings.app_name} (version {settings.app_version}) running in {settings.app_environment} mode."
    )

@mcp.tool()
def server_info() -> dict[str, str]:
    """
    Return basic information about the MCP server.
    
    Returns:
        Server name, version, and environment as a dictionary.
    """

    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_environment,
        "status": "running",
    }

if __name__ == "__main__":
    #Default transport: stdio.
    mcp.run()
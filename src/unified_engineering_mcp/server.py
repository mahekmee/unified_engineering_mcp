from mcp.server.fastmcp import FastMCP

from unified_engineering_mcp.config import settings

from unified_engineering_mcp.tools.repository import analyze_repository

from unified_engineering_mcp.tools.git_analysis import (
    analyze_git_repository,
)

from unified_engineering_mcp.tools.code_analysis import (
    analyze_python_repository,
)

from unified_engineering_mcp.tools.documentation_analysis import (
    analyze_documentation,
)

from unified_engineering_mcp.application.context_service import (
    get_engineering_context,
)

from unified_engineering_mcp.application.insights_service import (
    generate_engineering_insights,
)

from unified_engineering_mcp.application.insights_service import (
    generate_engineering_insights,
)

mcp = FastMCP(name=settings.app_name)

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

@mcp.tool()
def repository_analysis(repo_path: str) -> dict:
    """
    Analyze a repository's structure, languages,
    and configuration files.
    """
    return analyze_repository(repo_path)

@mcp.tool()
def git_repository_analysis(repo_path: str) -> dict:
    """
    Analyze Git history, contributors, branches,
    and frequently modified files.
    """
    return analyze_git_repository(repo_path)

@mcp.tool()
def code_repository_analysis(repo_path: str) -> dict:
    """
    Analyze Python source code, functions, classes,
    imports, async functions and entry points.
    """
    return analyze_python_repository(repo_path)

@mcp.tool()
def documentation_repository_analysis(repo_path: str) -> dict:
    """
    Analyze repository documentation, Markdown files,
    architecture documentation, and configuration files.
    """
    return analyze_documentation(repo_path)

@mcp.tool()
def engineering_context(repo_path: str) -> dict:
    """
    Generate unified engineering context by combining
    repository, Git, Python code and documentation analysis.
    """
    return get_engineering_context(repo_path)


@mcp.tool()
def engineering_insights(repo_path: str) -> dict:
    """
    Generate actionable engineering insights from aggregated
    repository analysis.
    """
    return generate_engineering_insights(repo_path)

@mcp.tool()
def engineering_insights(repo_path: str) -> dict:
    """
    Generate actionable engineering insights from aggregated
    repository analysis.
    """
    return generate_engineering_insights(repo_path)

if __name__ == "__main__":
    #Default transport: stdio.
    mcp.run()
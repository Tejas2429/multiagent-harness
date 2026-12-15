"""No-key web search adapter exposed as an MCP tool through DuckDuckGo."""

from ddgs import DDGS
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("createhq-web-search", log_level="WARNING")


@mcp.tool()
def web_search(query: str, max_results: int = 5) -> str:
    """Search public web results for a query. No API key is required."""
    results = DDGS().text(query, max_results=min(max_results, 8))
    if not results:
        return "No search results were returned."
    return "\n\n".join(
        f"{item.get('title', 'Result')}\n{item.get('href', '')}\n"
        f"{item.get('body', '')}"
        for item in results
    )


if __name__ == "__main__":
    mcp.run()

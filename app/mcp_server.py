"""Read-only MCP server. Issue creation is deliberately NOT exposed here."""
from fastmcp import FastMCP
from app.tools import search_runbooks, query_error_logs

mcp = FastMCP("triage")
mcp.tool(search_runbooks)
mcp.tool(query_error_logs)

if __name__ == "__main__":
    mcp.run()

"""MCP server (stdio) exposing toolkit data to Claude Code / Claude Desktop."""

from mcp.server.mcpserver import MCPServer

from poe2_tools.filters.files import FilterFileInfo, list_filter_files
from poe2_tools.game_paths import resolve_game_paths

server = MCPServer(
    name="poe2-tools",
    instructions="Path of Exile 2 toolkit: inspect the player's local item filters and build files.",
)


@server.tool()
def list_item_filters() -> list[FilterFileInfo]:
    """List the item filter files in the player's Path of Exile 2 documents folder."""
    return list_filter_files(resolve_game_paths().filters_dir)


def main() -> None:
    """Entry point: run over stdio."""
    server.run("stdio")

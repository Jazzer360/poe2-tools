"""MCP server (stdio) exposing toolkit data and actions to Claude Code / Claude Desktop."""

from mcp.server.mcpserver import MCPServer

from poe2_tools.filters.files import FilterFileInfo, list_filter_files
from poe2_tools.filters.model import Visibility
from poe2_tools.filters.overrides import TierOverride, TierStyle
from poe2_tools.filters.project import FilterProject
from poe2_tools.filters.service import FilterService, TierView, WriteResult
from poe2_tools.game_paths import resolve_game_paths
from poe2_tools.workspace import resolve_workspace

server = MCPServer(
    name="poe2-tools",
    instructions=(
        "Path of Exile 2 toolkit. Item filters: the player's filter = NeverSink base + overrides keyed by "
        "'type_path/tier' (from find_filter_tiers). Change overrides, then call write_item_filter and tell the "
        "player to press the filter refresh button in Options."
    ),
)


def _filter_service() -> FilterService:
    return FilterService(resolve_game_paths(), resolve_workspace())


@server.tool()
def list_item_filters() -> list[FilterFileInfo]:
    """List the item filter files in the player's Path of Exile 2 documents folder."""
    return list_filter_files(resolve_game_paths().filters_dir)


@server.tool()
def get_filter_project() -> FilterProject:
    """The player's filter setup: base strictness/style and all current overrides."""
    return _filter_service().project()


@server.tool()
def find_filter_tiers(search: str) -> list[TierView]:
    """Find filter tiers by text in key, section or conditions (e.g. 'gold', 'Rings', 'waystone', 'Rarity Magic').

    Each result has its key, visibility, conditions (what items match) and current style actions.
    """
    return _filter_service().tiers(search)


@server.tool()
def set_filter_tier_override(key: str, visibility: Visibility | None = None, style: TierStyle | None = None) -> str:
    """Show/hide and/or restyle one tier. Replaces any existing override for that key. Does not write the file."""
    service = _filter_service()
    service.set_override(TierOverride(key=key, visibility=visibility, style=style or TierStyle()))
    return f"Override saved for {key}. Call write_item_filter to apply it in game."


@server.tool()
def clear_filter_tier_override(key: str) -> str:
    """Remove the override for a tier, restoring the base filter's behaviour."""
    _filter_service().clear_override(key)
    return f"Override cleared for {key}."


@server.tool()
def write_item_filter() -> WriteResult:
    """Generate the filter (base + overrides) and write it into the game folder, backing up the previous file."""
    return _filter_service().write()


def main() -> None:
    """Entry point: run over stdio."""
    server.run("stdio")

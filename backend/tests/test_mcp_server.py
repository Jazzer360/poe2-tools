import asyncio
from pathlib import Path

import pytest

from poe2_tools.filters.neversink import cache_path
from poe2_tools.game_paths import DOCUMENTS_OVERRIDE_ENV
from poe2_tools.mcp_server import server
from poe2_tools.workspace import DATA_DIR_OVERRIDE_ENV

BASE = '# VERSION: 1.0.0a\nShow # $type->gold $tier->any\n\tBaseType == "Gold"\n'


def test_tools_registered() -> None:
    names = {tool.name for tool in asyncio.run(server.list_tools())}
    assert {"find_filter_tiers", "set_filter_tier_override", "write_item_filter"} <= names


def test_override_and_write_via_tools(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(DOCUMENTS_OVERRIDE_ENV, str(tmp_path / "game"))
    monkeypatch.setenv(DATA_DIR_OVERRIDE_ENV, str(tmp_path / "data"))
    cached = cache_path(tmp_path / "data" / "cache", "1-REGULAR", "DEFAULT")
    cached.parent.mkdir(parents=True)
    cached.write_text(BASE, encoding="utf-8")

    asyncio.run(server.call_tool("set_filter_tier_override", {"key": "gold/any", "visibility": "Hide"}))
    asyncio.run(server.call_tool("write_item_filter", {}))
    written = (tmp_path / "game" / "PoE2Tools.filter").read_text(encoding="utf-8")
    assert "Hide # $type->gold $tier->any" in written

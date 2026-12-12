# PoE2 Tools

Local Path of Exile 2 toolkit. Runs on your PC; open the UI in a browser on a second monitor while playing.

- **Loot filters** — start from NeverSink's filter, tweak tiers/styles in the browser, write the `.filter` into your game folder (then Options > Game > Filters > refresh).
- **Builds** — passive tree path-finding and export to the game's native Build Planner (`.build` files).
- **Claude coaching** — MCP server + Claude Code skill: describe a problem, get tree/gem/gear suggestions with your build as context. No API key; uses your Claude Code session.

Status: early scaffold. Roadmap: [docs/TRACKER.md](docs/TRACKER.md). Design: [docs/DECISIONS.md](docs/DECISIONS.md).

## Setup
Requires [uv](https://docs.astral.sh/uv/) and Node 22.

```
python scripts/setup.py
cd frontend && npm run build
cd ../backend && uv run poe2-tools serve
```
Open http://127.0.0.1:8765. If your Documents folder is redirected (OneDrive), set `POE2_DOCUMENTS_DIR` to your `.../My Games/Path of Exile 2` folder.

Claude Code: open this repo; the `poe2-tools` MCP server is registered via `.mcp.json`.

Not affiliated with Grinding Gear Games.

# PoE2 Tools

Local Path of Exile 2 toolkit. Runs on your PC; open the UI in a browser on a second monitor while playing.

- **Loot filters** — start from NeverSink's filter, tweak tiers/styles in the browser, write the `.filter` into your game folder (then Options > Game > Filters > refresh).
- **Builds** — passive tree path-finding and export to the game's native Build Planner (`.build` files).
- **Claude coaching** — MCP server + Claude Code skill: describe a problem, get tree/gem/gear suggestions with your build as context. No API key; uses your Claude Code session.

Status: loot filter manager works; builds/gems/coaching in progress. Roadmap: [docs/TRACKER.md](docs/TRACKER.md). Design: [docs/DECISIONS.md](docs/DECISIONS.md).

## Setup
Requires [uv](https://docs.astral.sh/uv/) and Node 22.

```
uv run scripts/setup.py
cd frontend && npm run build
cd ../backend && uv run poe2-tools serve
```
Open http://127.0.0.1:8765. The game folder is found via the OS Documents folder (OneDrive redirection included); set `POE2_DOCUMENTS_DIR` to override.

In game: Options > Game > Item Filter > select `PoE2Tools`, and press the refresh button after each write.

Claude Code: open this repo; the `poe2-tools` MCP server is registered via `.mcp.json`. Ask e.g. "hide all gold piles under 500 after act 2" — Claude finds the tiers, saves overrides and writes the filter.

Data: settings/cache/backups in the OS user data dir (`%LOCALAPPDATA%\poe2-tools` on Windows; override with `POE2_TOOLS_DATA_DIR`). Each write backs up the previous filter into `backups/`.

Not affiliated with Grinding Gear Games.

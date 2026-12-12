# Development

Prereqs: [uv](https://docs.astral.sh/uv/) (it installs/manages Python 3.13; a system `python` is not needed — `uv run scripts/…` uses a uv-managed interpreter), Node 22 (`frontend/.nvmrc`). Works on Windows and Linux.

| Task | Command |
|---|---|
| Setup (install locked deps) | `uv run scripts/setup.py` |
| Full check (= CI) | `uv run scripts/check.py` |
| Run app (one click: setup if missing, rebuild UI if stale, serve on http://127.0.0.1:8765, open browser) | `uv run scripts/start.py` |
| Run server only (UI must be built) | `cd backend && uv run poe2-tools serve` |
| Frontend dev server (hot reload, proxies /api to :8765) | backend `uv run poe2-tools serve` + `cd frontend && npm run dev` |
| MCP server (stdio) | `cd backend && uv run poe2-tools-mcp` — auto-registered for Claude Code via `.mcp.json`. Run setup first: on a fresh clone the first `uv run` builds the venv and Claude Code's 30 s connect timeout expires (reconnect via `/mcp`). |

## Layout
- `backend/src/poe2_tools/` — FastAPI app (`web_app.py`), MCP server (`mcp_server.py`), game-folder logic.
- `frontend/src/` — React UI.
- `scripts/` — setup/check, cross-platform Python.

## API types
Frontend types come from the backend's OpenAPI schema: `cd frontend && npm run gen:api` (regenerates `src/api-schema.ts`). The check fails if it is stale — rerun after changing API models.

## Config
- `POE2_TOOLS_DATA_DIR`: toolkit data dir (default per-OS user data dir).
- `POE2_DOCUMENTS_DIR`: override the game documents folder (default `<Documents>/My Games/Path of Exile 2`, where Documents is the OS folder, so OneDrive redirection is followed automatically).

## Tests
- `pytest -m local` = tests needing a real game install; excluded from CI. Core tests use temp dirs.

## Release / deploy
Local app, not deployed. `main` must stay green. Rollback = check out previous commit.

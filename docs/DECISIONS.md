# Decisions

Format: date — decision. Why. Replaces.

## 2026-12-12 — Tier: personal
Single user (Derek), local use. Repo happens to be public; no support promises. Replaces: n/a.

## 2026-12-12 — Local app, not hosted
Everything the tool touches (filters, `.build` files, Client.txt, clipboard) lives on the gaming PC. FastAPI on 127.0.0.1:8765 serves the API + built React UI; browser on second monitor. No hosting cost. Replaces: n/a.

## 2026-12-12 — Stack: FastAPI + React/TS + Python MCP server in one package
Default stack; MCP server and web API share the same domain code (`poe2_tools`), so the UI and Claude see identical data. MCP via official `mcp` SDK v2 (`MCPServer`). Replaces: n/a.

## 2026-12-12 — Strict typing; TypeScript pinned <6.1
pyright strict + ruff ANN; TS strict + noUncheckedIndexedAccess + exactOptionalPropertyTypes, ESLint strict-type-checked. typescript-eslint 8.x peer range is `<6.1`, so TS 7 is held back (Dependabot ignore). Reopen when typescript-eslint supports TS 7.

## 2026-12-12 — Item filters: NeverSink base + user overrides, regenerated
Don't author filters from scratch. Download NeverSink's PoE2 filter (MIT, machine-generated, stable `$type->…` / `$tier->…` block tags), apply user overrides keyed on those tags (show/hide/style), write a generated `.filter` into the documents folder. Upstream updates = re-download + re-apply. Overrides stored as JSON in the repo-independent user config. Why: filters are ~5–6k lines of tier knowledge maintained per patch; hand-authoring would rot every league. Alternative considered: FilterBlade (web, does the same with sync). Our edge: local, scriptable, editable by Claude via MCP, overrides versioned with git if wanted.

## 2026-12-12 — Passive tree: emit native `.build` files; don't build a planner
Since 0.5 the game has an in-game Build Planner reading JSON `.build` files from `Documents/My Games/Path of Exile 2/BuildPlanner/` and highlighting next nodes. So "load a build into the game" = write a `.build`. Tree data from GGG's official `grindinggear/poe2-skilltree-export` (fetched by script, not committed). Toolkit adds: path-finding between owned nodes and targets, level-staged ordering (`level_interval`), import from PoB share codes. Not building a full planner/calculator UI — PoB-PoE2 and poe.ninja already do that well.

## 2026-12-12 — Build math: delegate to Path of Building, don't reimplement
DPS/defence calculation is PoB's job. For Claude coaching, pair our MCP server with an existing PoB MCP (candidate: juddisjudd/pob-mcp — headless PoB, MIT). Our MCP covers what they don't: filters, `.build` output, tree path-finding, live context (Client.txt zone/level, clipboard item text). Evaluate before adopting; don't fork.

## 2026-12-12 — Character data: PoB/PoB-code import first; own OAuth later only if approved
Official API (`/character/poe2/<name>`, OAuth PKCE public client) returns equipment, passives, skills+supports. Registering a client needs manual GGG approval (email; may be closed; LLM-written applications rejected). Do not reuse another tool's client_id or POESESSID (ToS). Path: user exports a PoB code (PoB has its own OAuth import) → paste/drop into the toolkit. Reopen if Derek gets an OAuth client approved.

## 2026-12-12 — Derek: no PoB, Steam client
Asked before M2. Derek doesn't use Path of Building; he plays on Steam (install `C:\Program Files (x86)\Steam\steamapps\common\Path of Exile 2`).
- Character import: PoB-code import stays (guides publish PoB codes and poe.ninja exports them), but it is not how *his* character gets in. Primary route for his own character becomes poe.ninja's public character page (no install, public data), verify it covers PoE2 1.0 characters before building on it; fallback is marking owned nodes in the tree UI. Replaces the "PoB/PoB-code import first" plan for his own character.
- PoB-backed calc (juddisjudd/pob-mcp) needs a PoB checkout even if he never opens PoB; still the calc route (M4), but lower priority.
- Client.txt: default to the Steam path, found via Steam's `libraryfolders.vdf` + app id 2694490 (libraries can be on other drives); `POE2_LOG_FILE` override. Tail `Client.txt` (cumulative) not `LatestClient.txt` (current session only, recreated per launch).

## 2026-12-12 — Run via `uv run scripts/…`, one-click launcher
A uv-only Windows install has no `python` on PATH. Scripts carry inline metadata and run as `uv run scripts/x.py`; CI runs the same. `scripts/start.py` is the app launcher (setup if missing, rebuild stale UI, serve, open browser) so playing doesn't need a terminal. Replaces: `python scripts/…` and the manual build-then-serve steps.

## 2026-12-12 — Coaching = Claude Code skill + MCP, no API calls from the app
Derek runs Claude Code (subscription) in this repo; `.mcp.json` registers our server; a repo skill (`.claude/skills/poe2-coach`) carries the workflow: load build context, ask about the problem, propose tree/gem/gear changes, optionally write `.build`/filter changes. No Anthropic API key, no per-call cost.

## 2026-12-12 — No game-client automation
Read-only integration only: user-folder files, Client.txt tailing, clipboard text the user copies. No memory reading, input injection, or overlays that act on the game (GGG ToS).

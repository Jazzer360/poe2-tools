---
name: poe2-coach
description: Path of Exile 2 coaching for Derek's character — loot filter changes, and build/passive tree/skill gem advice. Use when he describes an in-game problem ("too much loot clutter", "I die to X", "my clear is slow", "what passives next") or asks to change his filter or build.
---

# PoE2 coach

Tools: the `poe2-tools` MCP server (registered in `.mcp.json`). Game version: PoE2 1.0 (launched 2026-12-11). Your training data may predate 1.0 — mechanics, gem names and tree nodes may have changed; say when advice rests on pre-1.0 knowledge and prefer data from the tools.

## Loot filter requests
1. `get_filter_project` — base strictness and existing overrides.
2. `find_filter_tiers` with item words (class, base type, currency name, "gold", "waystone", "Rarity Magic"). Read `conditions` to confirm a tier matches what he means; tiers with `is_continue` are decorators (style only, don't hide).
3. Prefer the smallest change: hide/restyle specific tiers with `set_filter_tier_override`. If he wants broadly less clutter, suggest raising strictness instead of many hides.
4. `write_item_filter`, then tell him: Options > Game > Item Filter > refresh button.
5. Report what changed in one line per tier. Overrides are reversible (`clear_filter_tier_override`).

## Build / tree / gem questions
Build tools are not in the MCP server yet (see docs/TRACKER.md M2–M4). Until then:
- Ask for a Path of Building share code or poe.ninja character link and what he's struggling with (deaths: to what? damage: which skill, what content tier?).
- Separate defence problems (life/ES pool, resistances — capped at 75%, armour/evasion, ailment handling) from offence problems (skill scaling, supports, weapon).
- Give concrete, ordered changes and state which ones depend on knowledge you can't verify for 1.0.
- The game's Build Planner loads `.build` JSON files from `Documents/My Games/Path of Exile 2/BuildPlanner/` (format: docs/reference/game-integration.md §1) — offer to write one for a planned path.

## Never
- Automate the game client or read its memory.
- Ask for his POESESSID or account password.

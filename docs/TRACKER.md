# Tracker

Single source of open work. Order = priority.

## M1 — Loot filter manager
- [x] Filter parser (byte-exact round trip; NeverSink tags) — `filters/model.py`
- [x] NeverSink download + cache (strictness × DEFAULT/DARKMODE)
- [x] Overrides per `type_path/tier`: visibility, font size, colours, sound, minimap icon, beam, remove actions
- [x] Generate + write `PoE2Tools.filter` with backup
- [x] UI: strictness/style, sections, search, label preview, hide toggle, style editor, write
- [x] MCP tools: find_filter_tiers, set/clear_filter_tier_override, write_item_filter
- [ ] Custom user blocks (prepended rules with own conditions, e.g. "show Sapphire Rings ilvl 82+").
- [ ] Per-class/BaseType overrides inside a tier (split a tier).
- [ ] Show NeverSink's commented-out (disabled) tiers and allow enabling them.
- [ ] Verify in game: refresh-button path, Minimal/Import/CustomAlertSound support, font-size range.
- [ ] Preview: play alert sound ids; render minimap icon/beam in preview.

## M2 — Builds & passive tree
- [ ] Script to fetch `grindinggear/poe2-skilltree-export` data.json (pinned tag) into cache.
- [ ] Tree graph model + shortest path / Steiner approximation: owned nodes + targets → nodes to take, in order.
- [ ] `.build` read/write (schema in docs/reference/game-integration.md), level_interval staging.
- [ ] PoB share code decode (URL-safe base64 + zlib XML) → tree hashes → `.build` (for guide builds; Derek doesn't use PoB).
- [ ] Own character into the tree: verify poe.ninja's public PoE2 character page exposes passives/gear/skills; else mark owned nodes in the tree UI (see DECISIONS "no PoB, Steam").
- [ ] UI: tree view (canvas/SVG), click targets, see path + point cost, export `.build`.
- [ ] MCP tools: describe build, path cost to node, write `.build`.

## M3 — Gems
- [ ] Gem data (RePoE PoE2 export) fetch; support compatibility by tags.
- [ ] UI: skill → supports planner; flag lineage/duplicates; include in `.build`.

## M4 — Claude coaching
- [ ] `.claude/skills/poe2-coach/SKILL.md`: workflow + build context loading.
- [ ] Evaluate juddisjudd/pob-mcp for calc; document combined setup.
- [ ] Live context: tail Steam `Client.txt` (zone + area level, level-ups, deaths). Formats verified on a real 1.0 log (game-integration.md §6); find the Steam library via `libraryfolders.vdf`.
- [ ] Clipboard item parser (Ctrl+C / Ctrl+Alt+C text) → "keep/sell/upgrade?" tool.

## Housekeeping
- [ ] Derek: set GitHub default branch to `main` and enable branch protection (required check: CI) — agent lacks settings rights.

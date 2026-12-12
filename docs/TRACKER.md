# Tracker

Single source of open work. Order = priority.

## M1 — Loot filter manager
- [ ] Filter parser: blocks (Show/Hide/Minimal), conditions, actions, NeverSink header tags (`$type`, `$tier`, `%D`, `!style`), round-trip exact.
- [ ] Fetch NeverSink PoE2 release (strictness + style variants) into a local cache with version stamp.
- [ ] Override model (JSON): per `$type/$tier` → show/hide, font size, colours, sound, minimap icon, beam. Custom prepended blocks.
- [ ] Generator: base + overrides → `PoE2Tools-<strictness>.filter` in documents folder, backup of previous output. Tell user to press Options > Game > Filters refresh.
- [ ] UI: pick base strictness; browse sections/tiers with sample styling preview; toggle/restyle; diff vs base; one-click write.
- [ ] MCP tools: list tiers, apply override, regenerate (so Claude can do "hide white bases after act 3").
- [ ] Verify unconfirmed keywords (Minimal, Import, CustomAlertSound) against in-game behaviour.

## M2 — Builds & passive tree
- [ ] Script to fetch `grindinggear/poe2-skilltree-export` data.json (pinned tag) into cache.
- [ ] Tree graph model + shortest path / Steiner approximation: owned nodes + targets → nodes to take, in order.
- [ ] `.build` read/write (schema in docs/reference/game-integration.md), level_interval staging.
- [ ] PoB share code decode (URL-safe base64 + zlib XML) → tree hashes → `.build`.
- [ ] UI: tree view (canvas/SVG), click targets, see path + point cost, export `.build`.
- [ ] MCP tools: describe build, path cost to node, write `.build`.

## M3 — Gems
- [ ] Gem data (RePoE PoE2 export) fetch; support compatibility by tags.
- [ ] UI: skill → supports planner; flag lineage/duplicates; include in `.build`.

## M4 — Claude coaching
- [ ] `.claude/skills/poe2-coach/SKILL.md`: workflow + build context loading.
- [ ] Evaluate juddisjudd/pob-mcp for calc; document combined setup.
- [ ] Live context: tail Client.txt (zone, area level, level-ups, deaths) — verify PoE2 line formats on a real log.
- [ ] Clipboard item parser (Ctrl+C / Ctrl+Alt+C text) → "keep/sell/upgrade?" tool.

## Housekeeping
- [ ] Derek: set GitHub default branch to `main` and enable branch protection (required check: CI) — agent lacks settings rights.

# Game integration reference

Research snapshot 2026-12-12 (PoE2 1.0.0). Tags: **[verified]** = read from downloaded files; **[search]** = search snippets only; **[unverified]** = inference. Re-verify [search]/[unverified] items against the real game before relying on them.

## 1. Build Planner `.build` format
- JSON, one Build object per file. The extension must be `.build`. Location: `%USERPROFILE%\Documents\My Games\Path of Exile 2\BuildPlanner\`. Added in 0.5 "Return of the Ancients" (2026-05-29). The official spec is the "buildplanner" section of https://www.pathofexile.com/developer/docs/game, labelled "Version 1 (Experimental)". The game cannot edit or create builds; it only imports them. [search]
- Schema (from the official sample plus the lossless parser in https://github.com/poe2-tools/poe2-build-planner `src/buildfile/{types,parse}.ts`) [verified]:
  - Top level: `name` (string), `author?`, `description?`, `ascendancy?` (ascendancy **id**, e.g. `"Warrior1"`, matching `classes[].ascendancies[].id` in the tree export), `passives[]`, `skills[]`, `inventory_slots[]`. The legacy key `items` also appears in older files. There is no explicit class field in the sample.
  - `passives[]`: either a bare string or `{id, weapon_set?, level_interval?, additional_text?}`. `id` is the tree node's **string `id`** (e.g. `"melee17"`, `"strength17"`), not the numeric skill hash. All 34 ids in the sample resolved against the 1.0.0 `data.json` node `.id`.
  - `skills[]`: `{id: "Metadata/Items/Gems/SkillGemX", level_interval?, additional_text?, support_skills: [string | {id, level_interval?, additional_text?}]}`.
  - `inventory_slots[]`: `{inventory_id: "Weapon1"|"BodyArmour1"|"Boots1"|"Helm"|"Amulet"|..., unique_name?, additional_text?, level_interval?, slot_x?, slot_y?}`. Per the docs, `slot_x` and `slot_y` default to 0. [search]
  - `level_interval`: either a number or `[min,max]` (docs example `[0,100]`). This is how level-stage ordering works: there are no separate stages, and each entry carries its own level range.
  - `additional_text` supports markup such as `<red>{...}`, `<green>{...}`, `<grey>{...}`, `<silver>{...}` and `<m>{...}`.
- Official sample (author "Grinding Gear Games", vendored at `Builds/sample.build`), trimmed:
```json
{ "name": "Titan Warrior", "author": "Grinding Gear Games", "ascendancy": "Warrior1",
  "passives": ["melee17","melee18","marauder_brute_notable1",
    {"id":"strength17","additional_text":"<m>{<red>{Strength +5 is recommended}}"}],
  "skills": [
    {"id":"Metadata/Items/Gems/SkillGemEarthquake",
     "additional_text":"Intended to be taken <green>{BEFORE} BoneShatter",
     "support_skills":["Metadata/Items/Gems/SupportGemFastForward","Metadata/Items/Gems/SupportGemAftershock"]},
    {"id":"Metadata/Items/Gems/SkillGemBoneshatter",
     "support_skills":[{"id":"Metadata/Items/Gems/SupportGemImpactShockwave","additional_text":"..."}]}],
  "inventory_slots": [
    {"inventory_id":"Weapon1","additional_text":"<silver>{Any Two Handed Mace}\n\n<grey>{Stat Priority ...}"},
    {"inventory_id":"Boots1","additional_text":"<red>{Armour (Str Base)} ..."}] }
```
  Raw file: https://raw.githubusercontent.com/poe2-tools/poe2-build-planner/master/Builds/sample.build. The sample mixes `Metadata/Items/Gem/` and `Metadata/Items/Gems/` prefixes, and both exist in the gem data. Weapon-set tagging uses `weapon_set` (a number) on passives.
- Generators:
  - poe.ninja has a "Build Planner Export" button next to its PoB export, launched as a prototype on 2026-05-29: https://poe.ninja/posts/poe2-build-planner-prototype [search]
  - Mobalytics guides ship .build files. [search]
  - zediir/poe2-pob-mcp has a `build_export_game` tool that converts a PoB build into a .build file, turning one tree per act into level ranges. [verified README]
  - poe2-tools/poe2-build-planner is a local web editor. [verified]
  - I found no evidence that PoB-PoE2 exports .build natively. [unverified]
  - Maxroll's PoE2Planner is a separate web planner; I found no confirmed .build export. [search]

## 2. Item filter syntax (PoE2)
- Block types: `Show`, `Hide`, and `Minimal` (the official about page lists Minimal; historically Ruthless-only, and I could not confirm it in PoE2). `Continue` is a line inside a block. `Import "file.filter" [Optional]` is listed on the official page. Sources: https://pathofexile.com/item-filter/about (the page is the PoE1/shared reference) [search]. That Minimal and Import work in PoE2 is [unverified].
- Keywords seen in NeverSink 1.0.0a REGULAR (5,633 lines, 458 Show / 19 Hide blocks). This list shows what 1.0 accepts in practice, but it is not exhaustive [verified]:
  - Conditions: `Class`, `BaseType`, `Rarity`, `AreaLevel`, `ItemLevel`, `Quality`, `Sockets`, `StackSize`, `GemLevel`, `Width`, `Height`, `BaseArmour`, `BaseEvasion`, `BaseEnergyShield`, `HasExplicitMod >=1 "Hellion's"`, `UnidentifiedItemTier >= 5`, `WaystoneTier >= 15`, `Corrupted`, `TwiceCorrupted`, `Mirrored`, `Identified`, `AnyEnchantment`, `IsVaalUnique`, `HasVaalUniqueMod`.
  - Actions: `SetFontSize`, `SetTextColor/SetBorderColor/SetBackgroundColor R G B A`, `PlayAlertSound <id> <vol>`, `PlayEffect <Color> [Temp]`, `MinimapIcon <size> <Color> <Shape>`, `DisableDropSound True`, `AlwaysShow True`, `Continue`.
  - Operators: `==`, `>=`, `>`, `<=`, `<`, `!`/`!=`; `HasExplicitMod` takes a count prefix such as `>=1`.
- Other keywords from the official list or earlier PoE2 posts: `Imbued` (bool, PoE2 0.3 era), `Foulborn` (bool, PoE1 Keepers of the Flame). Shared PoE1 keywords such as `DropLevel`, `CustomAlertSound "file" [vol]`, `CustomAlertSoundOptional`, `DisableDropSoundIfAlertSound`, `EnableDropSound`, `HasEnchantment` and `HasImplicitMod` are probably accepted, but I did not confirm them for PoE2 [search/unverified]. Per-patch additions: https://www.pathofexile.com/forum/view-thread/3828542 (Third Edict). I could not find or fetch the 1.0 "Item Filter Information" post; NeverSink's changelog says 1.0 "filter notes [were] released very late".
- File location: `%USERPROFILE%\Documents\My Games\Path of Exile 2\*.filter`, in the root, **not** `OnlineFilters\`. Linux/Proton: `steamapps/compatdata/2694490/pfx/drive_c/users/steamuser/My Documents/My Games/Path of Exile 2`. [verified NeverSink README]
- Reloading: edit and save the file while the game runs, then Options > Game > Filters > refresh button. No restart is needed. The refresh button is greyed out for files inside OnlineFilters. A `/reloaditemfilter` chat command was claimed only by a low-quality site and is [unverified] for PoE2. https://pathofexile.com/forum/view-thread/3146081 [search]

## 3. NeverSink PoE2 filter
- Repo: **NeverSinkDev/NeverSink-Filter-for-PoE2** (branch `main`). The old URL NeverSinkDev/NeverSink-PoE2litefilter serves the same README, so it was presumably renamed. Licence: **MIT** ("Copyright (c) 2026 NeverSink"). [verified]
- Layout in the repo root [verified]:
  - `NeverSink's filter 2 - {0-SOFT,1-REGULAR,2-SEMI-STRICT,3-STRICT,4-VERY-STRICT,5-UBER-STRICT,6-UBER-PLUS-STRICT}.filter`
  - Style folder, e.g. `(STYLE) DARKMODE/NeverSink's filter 2 - 1-REGULAR (darkmode) .filter` (note the space before `.filter`)
  - `CHANGELOG.md` (VERSION 1.0.0 = "Official Release Filters"; file header `VERSION: 1.0.0a`)
- Getting it: GitHub releases (https://github.com/NeverSinkDev/NeverSink-Filter-for-PoE2/releases/latest), raw files on `main`, FilterBlade, or the ladder subscription (auto-updates, cannot be edited).
- Tag stability for programmatic overriding [verified, inferred from structure]:
  - Every block header looks like `Show # %D7 $type->gold $tier->stack3 !gold_pilehuge`. The header holds `%D/%H` display codes, `$type->a->b`, `$tier->x` and a `!style` ref.
  - Sections use `# [[0100]] ...` / `[0301]` numeric markers, plus a TOC. There is an "OVERRIDE AREA 1 - Override ALL rules here" at `[[0100]]`, and FilterBlade "Waypoint" comments.
  - The filter is generated by FilterPolishZ/"Exo", so tags are machine-emitted and consistent.
  - REGULAR and STRICT have the **identical set of 547 `$type/$tier` pairs**. Strictness only flips `Show` to `Hide` (or omits blocks).
  - Tags can still change between versions: the 1.0 changelog mentions new tierlists such as "Xeno-Tierlist". Key on `$type`+`$tier`, and validate after each update.
  - The usual approach is to prepend your own blocks, since the first match wins unless the block has `Continue`.

## 4. Official passive tree export
- Repo: https://github.com/grindinggear/poe2-skilltree-export. **Tag `1.0.0` exists, and its `data.json` is byte-identical to `master`** (md5 prefix c61457ee). Older tags: `0.5.2`, `0.5.0`, `0.4.0`. The README only points to the developer docs (https://www.pathofexile.com/developer/docs/data). There is **no LICENSE file** (404), so use falls under GGG's developer/API terms [unverified]. Sprite asset filenames could not be listed (API blocked).
- `data.json` (5.3 MB) top-level keys [verified]:
  - `tree` ("Default")
  - `classes[12]`: `{name, base_str/dex/int, image, ascendancies:[{id:"Witch1", name:"Infernalist", flavourText...}], overridePairs?}`
  - `groups{2046}`: `{x, y, orbits[], nodes[]}`
  - `nodes{5593}`, keyed by the numeric skill hash as a string; `"root"` holds class starts
  - `skillOverrides{324}`
  - `jewelSlots[68]`
  - `min_x`, `min_y`, `max_x`, `max_y`
  - There is **no `constants` key** (orbit radii/skillsPerOrbit are absent).
- Node fields: `id` (string, the value .build files use), `skill` (int hash), `name`, `icon`, `stats[]`, `group`, `orbit`, `orbitIndex`, `x`, `y`, `connections[{to, orbit, orbitX, orbitY}]`, `in`, `out`, `isNotable`, `isKeystone`, `isJewelSocket`, `isAscendancyStart`, `ascendancyId`, `isGenericAttribute`, `grantedStrength/Dexterity/Intelligence`, `grantedSkill`, `grantedPassivePoints`, `weaponPassivePointsGranted`, `isMultipleChoice*`, `unlockConstraint`, `variantEffects`, `isBlighted`, `recipe`, `keystonesInRadius`, `flavourText`, `activeEffectImage`.
- 1.0 ascendancies:
  - Witch: Infernalist, Blood Mage, Lich, Abyssal Lich (`Witch3b`)
  - Ranger: Deadeye, Pathfinder
  - Duelist: Master at Arms, Knight
  - Shadow: Assassin, Infiltrator
  - Warrior: Titan, Warbringer, Smith of Kitava
  - Sorceress: Stormweaver, Chronomancer, Disciple of Varashta
  - Huntress: Amazon, Spirit Walker, Ritualist
  - Mercenary: Tactician, Witchhunter, Gemling Legionnaire
  - Monk: Martial Artist, Invoker, Acolyte of Chayula
  - Druid: Oracle, Shaman
  - Marauder and Templar have no ascendancies yet. Some slots have `name: None` (placeholders).

## 5. Official API / OAuth
- From PoB-PoE2's `src/Classes/PoEAPI.lua` (dev branch), which shows a real working **public client** [verified]:
  - `client_id=pob`, authorization code + **PKCE S256**, redirect `http://localhost:<port>`.
  - Scopes: `account:profile account:leagues account:characters account:trade`.
  - Base URL `https://api.pathofexile.com`. Endpoints `GET /character/poe2` (list) and `GET /character/poe2/<name>`. `realm=pc` is the default when omitted; others are `xbox`, `sony`, `poe2`.
  - The refresh grant also uses only the client_id (no secret).
- Character payload fields as PoB consumes them [verified]:
  - `name`, `class`, `level`, `league`, `equipment[]`, `jewels[]`
  - `passives{hashes[], specialisations{set1[], set2[]}` (weapon-set nodes)`, alternate_ascendancy, mastery_effects, quest_stats}`
  - `skills[]`: each skill gem item with `socketedItems[]` (= its supports), and `properties` (level/quality)
  - The game saves character state on zone change or logout. [verified zediir README]
- Policy [search]:
  - Confidential clients use a secret. Public clients are for desktop apps (credentials cannot be stored securely).
  - Access tokens last 28 days; refresh tokens last 90 days. https://www.pathofexile.com/developer/docs/authorization
  - Registration is manual, by email to oauth@grindinggear.com (per poedb). The docs at one point said "We are currently unable to process new applications", and the developer page says low-effort or LLM-generated requests will be rejected. https://www.pathofexile.com/developer
  - Public clients get restricted scopes, and `account:characters` is allowed for public clients. [unverified]
  - Practical shortcut: zediir/poe2-pob-mcp reuses PoB's own login (client `pob`), so the toolkit never touches tokens.
- POESESSID / legacy `character-window` endpoints: GGG staff say sharing session IDs breaks the ToS and direct people to OAuth (https://www.pathofexile.com/forum/view-thread/3328601) [search]. Whether `character-window/get-items?realm=poe2` still works is [unverified]. Avoid it.

## 6. Client.txt
Checked 2026-12-12 against a real Steam 1.0 log (Derek's PC; ~2 sessions, acts 1–2). **[verified-log]** = seen in that log.
- Paths:
  - Steam: `<library>\steamapps\common\Path of Exile 2\logs\` holds **both** `Client.txt` (cumulative across launches) and `LatestClient.txt` (current launch only; starts with `***** LOG FILE OPENING *****`). Libraries are listed in `<Steam>\steamapps\libraryfolders.vdf`; PoE2 is app id `2694490` (`appmanifest_2694490.acf`). Steam path is in `HKCU\Software\Valve\Steam\SteamPath`. [verified-log]
  - Standalone: `C:\Program Files (x86)\Grinding Gear Games\Path of Exile 2\logs\Client.txt` [unverified]
- Line format: `YYYY/MM/DD HH:MM:SS <ms-tick> <hex> [LEVEL Client <pid>] <msg>`, LEVEL ∈ `DEBUG|INFO|CRIT|…`. [verified-log]
- Events:
  - Zone + area level: `[DEBUG Client N] Generating level 16 area "G2_1" with seed 2150119165`; towns/hideouts use seed 1 (e.g. `"G2_town"`). One per zone load; paired with `Connecting to instance server at <ip>` (same counts). [verified-log]
  - `[INFO Client N] [SCENE] Set Source [<value>]`: frequent (~5 per zone); value is often `(unknown)` / `(null)`, so it is not a reliable zone-name source. [verified-log]
  - Level up: `[INFO Client N] : <Name> (<Class>) is now level <N>` (class name e.g. `Sorceress`). [verified-log]
  - Death: `: <Name> has been slain.` [verified-log]
  - `: You have entered <Area>.` — **absent** in PoE2 1.0 (0 occurrences across all zone changes). Use `Generating level … area` instead. [verified-log]
  - Not yet checked (no occurrences inspected; chat lines deliberately not read): whispers `@From/@To`, `has joined the area`, `Trade accepted|cancelled`, `You have died N times` (PoE1 regexes from npm `poe-log-monitor` 1.2.6). [unverified]
- Area ids are internal (`G2_1`, `G2_town`); a display-name map needs game data (e.g. RePoE `world_areas`). [unverified source]

## 7. Path of Building PoE2
- Share code [verified, ImportTab.lua]: `base64(Deflate(xml)):gsub("+","-"):gsub("/","_")`, i.e. URL-safe base64 of zlib-deflated build XML. Decoding reverses this with Inflate. The licence is MIT-style (LICENSE.md, © 2016 David Gowor).
- Headless: `src/HeadlessWrapper.lua` exists. It stubs SimpleGraphic, skips lcurl, `dofile("Launch.lua")`, and runs under LuaJIT; PoB's CI uses it. Installed releases **omit** it (manifest), so juddisjudd/pob-mcp ships its own fork, `lua/pob_bridge.lua`. [verified]
- MCP servers:
  - **juddisjudd/pob-mcp**
    - Python ≥3.12, MIT, v0.1.0.
    - Headless PoB via LuaJIT subprocess plus JSON-RPC. Works with a git checkout or an installed release; needs zlib for codes.
    - Tools (~44): `load_build` (code, pobb.in, maxroll, ninja, poe2db, pastebin, rentry, xml), `new_build`, `get_stats`, `get_tree_state`, `node_info`, `search_tree`, `alloc_node`/`dealloc_node`, `node_path_cost`, `select_class`, `equip_item_raw`, `add_gem`/`set_gem`, `list_valid_supports`, `set_config`, spec and item-set CRUD, `optimize_build`, `compare_builds`, `export_build`.
    - Last-update date unknown (GitHub API blocked). Note: the PyPI name `pob-mcp` belongs to a *different* project (MudcrabWarrior, 0.3.1, 2026-08-03).
  - **zediir/poe2-pob-mcp**
    - MIT (© 2026 Antti Korhonen). The README states it is "fully vibe coded".
    - Windows only. A Lua bridge runs *inside the PoB GUI*, listening on 127.0.0.1:49100 with a token; tested on PoB 0.23.1.
    - Tools include `build_*`, `build_import`/`build_export`, `build_export_game` (.build), `account_*`/`characters_list`/`character_import` (via PoB OAuth), `stats_*`, `build_simulate`, `affix_rank`, `anoint_rank`, `build_issues`, `gear_compare`, `tree_*`, `skills_*`, `items_*`, `config_*`, `snapshot_*`.
    - It has strong security notes, including consent-gated build notes.
  - **HivemindOverlord/poe2-mcp**
    - PyPI `poe2-mcp` 1.0.15 (first 2025-12-16, latest 2026-10-25). Licence: "MIT with Contribution Restrictions".
    - 38 tools, including `analyze_character` (data from poe.ninja), `inspect_*`/`list_all_*` game data, `validate_support_combination`, `import_pob`/`export_pob`, `compare_to_top_players`, `search_trade_items`, and a live PoB bridge. Its changelog shows patch-0.5 data (2026-05/06).
    - Maturity: the most "product-like", but it relies on scraped or derived data.

## 8. Gems in 1.0
- System [general knowledge, partly search]:
  - Skill gems socket into the gem panel, not into items. Support gems socket *into skill gems*.
  - Uncut Skill/Spirit/Support Gems drop, and you choose which gem to cut.
  - Spirit gems (persistent buffs/minions) reserve Spirit.
  - Lineage supports are unique-like supports, flagged `is_lineage`, e.g. "Ailith's Chimes" `SupportGemAilithLineage`. 1.0 adds about 70 new supports including more Lineage ones, and the Hooded One can reshape a gem back to uncut for gold [search, beebom/keengamer 1.0 patch-note coverage].
  - Restrictions such as one copy of each support and limits on lineage supports are [unverified].
- Structured data:
  - RePoE fork for PoE2 at `https://repoe-fork.github.io/poe2/skill_gems.json` (also base_items etc.). The host was blocked here; a vendored copy in poe2-tools/poe2-build-planner `public/data/poe2/skill_gems.json` (snapshot date unknown) [verified].
    - It is keyed by gem metadata path, with 1,188 entries: 502 active, 642 support, 44 spirit.
    - Fields: `base_item{display_name, id, release_state}`, `color`, `gem_type`, `grants_skills`, `is_lineage`, `recommended_supports`, `requirement_weights`, `support_text`, `tags`, `crafting_types`, `crafting_level`, `icon_dds_file`.
  - Also: PoB-PoE2 `src/Data/Skills/*.lua`, poe2db.tw (HTML/wiki), and npm `@poe2-toolkit/{gem,item,tree}-extractor`, published 2026-12-01/11, which extract directly from the GGPK/patch server [verified npm metadata only].

## 9. Item copy text (Ctrl+C; Ctrl+Alt+C = advanced, which adds mod names and tiers and `{ Prefix Modifier "Name" (Tier: N) }` headers)
Section labels verified from Exiled-Exchange-2 `renderer/public/data/en/client_strings.js`:
- Line labels: `Item Class: `, `Rarity: `, `Requires: `, `Item Level: `, `Sockets: `, `Quality: `, `Spirit: `, `Waystone Tier: `, `Area Level: `, `Stack Size: `, `Level: `, `Note: `.
- Status lines: `Corrupted`, `Mirrored`, `Sanctified`, `Unmodifiable`, `Unidentified (Tier N)`.
- Advanced-mode headers: `Prefix Modifier`, `Suffix Modifier`, `Implicit Modifier`, `Desecrated Suffix`, with the regex `^type( "name")?( \(Tier: N\))?( \(Rank: N\))?$`.
- Separator: `--------`.

The example below is representative only. Its exact values are not copied from the game [unverified]:
```
Item Class: Body Armours
Rarity: Rare
Doom Shell
Advanced Chain Mail
--------
Quality: +20% (augmented)
Armour: 812 (augmented)
Evasion Rating: 640 (augmented)
--------
Requires: Level 65, 86 Str, 86 Dex
--------
Sockets: S S
--------
Item Level: 79
--------
+30% to Fire Resistance (rune)
--------
+112 to maximum Life
88% increased Armour and Evasion
+38% to Cold Resistance
+27% to Lightning Resistance
--------
Corrupted
```
Implicits are suffixed ` (implicit)`, rune or soul-core stats ` (rune)`, and enchants ` (enchant)` [unverified].

## Sources
- https://raw.githubusercontent.com/grindinggear/poe2-skilltree-export/1.0.0/data.json
- https://raw.githubusercontent.com/poe2-tools/poe2-build-planner/master/{README.md,Builds/sample.build,src/buildfile/types.ts,src/buildfile/parse.ts,scripts/fetch-data.mjs,public/data/poe2/skill_gems.json}
- https://raw.githubusercontent.com/NeverSinkDev/NeverSink-Filter-for-PoE2/main/{README.md,LICENSE,CHANGELOG.md,NeverSink's filter 2 - 1-REGULAR.filter}
- https://raw.githubusercontent.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/dev/src/{HeadlessWrapper.lua,Classes/PoEAPI.lua,Classes/ImportTab.lua}
- https://raw.githubusercontent.com/{juddisjudd/pob-mcp,zediir/poe2-pob-mcp,HivemindOverlord/poe2-mcp}/main/README.md ; https://pypi.org/project/poe2-mcp/
- https://raw.githubusercontent.com/Kvan7/Exiled-Exchange-2/master/renderer/public/data/en/client_strings.js
- npm poe-log-monitor 1.2.6 resource/events.json
- Docs (via search only): https://www.pathofexile.com/developer/docs/game , /developer/docs/authorization , /developer/docs/reference , https://pathofexile.com/item-filter/about , https://poe.ninja/posts/poe2-build-planner-prototype , https://www.pathofexile.com/forum/view-thread/3328601 , https://pathofexile.com/forum/view-thread/3146081

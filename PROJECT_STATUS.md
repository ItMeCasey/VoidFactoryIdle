# Project Status
<!-- status-format: 1 -->
Updated: 2026-12-09
Summary: Void Factory: Idle has its economy kernel, script API, game data and a Trade Terminal on NeoForge 26.2; the ModJS hooks it needs are on an unmerged ModJS branch, and the world, nodes, machines, belts and monument are not built.
Spend: PixelLab credits for textures (planned, none used yet)

## Foundation
- [x] Gradle module neoforge-26.2 with shared common/ and version-26.2/ source folders, builds clean (w:2)
- [x] Unit tests for the economy, shop rules and ModJS fallback, 8 passing (w:2)
- [ ] CI build.yml and release.yml (w:2)
- [x] GitHub repository created, public (w:1)
- [x] Build plan written and decisions recorded (PLAN.md) (w:2)
- [x] Headless dev-server self test printing SELFTEST DONE failures=0 (scripts/dev_server_check.sh, 6 checks so far) (w:3)

## Economy (first task)
- [x] EconomyState and SavedData for Coins, Astral Shards, shop purchases, Monument progress (w:3)
- [x] Item sell values as a NeoForge data map (voidfactoryidle:sell_values) (w:2)
- [x] Trade Terminal block, block entity and selling item handler (Capabilities.Item.BLOCK) (w:3)
- [x] Trade Terminal menu and screen: shop list, sell slots, Sell all (w:3)
- [ ] Trade Terminal seen on a real client (not run yet) (w:2)
- [x] Sell multiplier, lifetime earnings, permanent upgrades, 64 bit amounts as strings (19 tests) (w:3)
- [x] Game data JSON (items, machines, nodes, monument, upgrades, settings) with a zero-vanilla validator (w:3)
- [ ] Shop catalog moved from Java to JSON (w:2)

## World and progression
- [ ] Zero crafting: cancel crafting menus and remove the 2x2 grid (w:3)
- [x] Void Factory world type, 5x5 starter platform with terminal and Stone Node, ghost monument, forced chunks, verified headless (w:4)
- [ ] Resource nodes that regenerate, manual harvest and Auto-Harvester (w:4)
- [ ] Processing machines: Crusher, Smelter, Washer, Infuser (w:5)
- [ ] Conveyor belts, splitters and mergers with a lightweight renderer (w:5)
- [ ] Platform tiles bought in the shop expand the floor (w:3)
- [~] Monument: ghost textures, 4 ghost blocks, a blueprint per section and a place function written and validated, not run; solid swap on completion, input ports and quotas not built (w:5)
- [ ] Void Collapse prestige and Astral Shard upgrades (w:4)

## ModJS-first plan phases (see PLAN.md)
- [~] Phase 0: nine ModJS capability probes: static pass done (docs/probes.md), runtime checks pending (w:3)
- [ ] Phase 9: custom UI shell: own hotbar, inventory, font, GUI textures, sounds (w:5)
- [x] Item art: our 18 items registered in our namespace with ModJS Unify art (real vanilla shading, tinted); script written, not run yet (w:3)
- [~] Block art: the 25 generated block textures are in assets and wired to 22 blocks in blocks.js, validator checks every face exists; not run in a game, washer and infuser fronts and ghost variants done, ghost blocks still to do (w:3)

## Scripting (ModJS only; no recipe viewers and no KubeJS, per Casey 2026-12-09)
- [x] ModJS VoidFactory global with read and write calls, amounts as strings (w:3)
- [ ] VoidFactoryEvents (sold, purchased, sectionCompleted, collapsed) as a native ModJS event group (w:2)
- [ ] ModJS events and content hooks for every system as it is added (w:3)

## Release
- [ ] Branding, CurseForge description, wiki (Compatibility and Scripting pages) (w:3)
- [ ] Command Center entry (w:1)

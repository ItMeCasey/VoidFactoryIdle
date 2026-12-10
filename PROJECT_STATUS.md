# Project Status
<!-- status-format: 1 -->
Updated: 2026-12-10
Summary: The game is built and checked: idle nodes, 11 machines with moving parts, turning belts, 38 recipes, research, skills, mastery, a name-only New Game, and the branding, description and wiki for it; what is left needs Casey (ModJS release in every build, push and CI, wiki deploy, CurseForge project, release).
Spend: PixelLab credits for the first rejected texture drafts (30 generations); the kept art is Unify-generated and synthesized sounds, no spend

## Foundation
- [x] Gradle module neoforge-26.2 with shared common/ and version-26.2/ source folders, builds clean (w:2)
- [x] Unit tests for the kernel, shop rules and script API, 22 passing (w:2)
- [x] CI build.yml: data validator, build and unit tests (the game self test needs a ModJS jar with the hooks) (w:2)
- [ ] release.yml and CurseForge upload (w:2)
- [x] GitHub repository created, public (w:1)
- [x] Build plan written and decisions recorded (PLAN.md) (w:2)
- [x] Headless dev-server self test, scripts/dev_server_check.sh, about 90 checks, prints SELFTEST DONE failures=0 (w:4)

## Kernel (Java)
- [x] Coins, Astral Shards, purchases, monument progress, lifetime earnings, permanent upgrades, sell multiplier as 64 bit values (strings in scripts) (w:3)
- [x] Script API on the VoidFactory global: reads, writes, buyEntry, sellItem, penalize, collapse (w:3)
- [x] Sell values as a NeoForge data map matching data/items.json (w:1)
- [x] Script pack loader: ModJS loads the game's scripts from inside the mod jar (w:3)
- [x] VoidFactoryEvents (sold, purchased, sectionCompleted, collapsed) as a script-level event bus, global in server scripts, covered by self test checks (w:2)

## Game (ModJS scripts, verified headless unless noted)
- [x] Void Factory world type, 5x5 starter platform with Trade Terminal and Stone Node, forced chunks (w:4)
- [x] Zero crafting: no recipes at all, all loot tables empty (w:3)
- [x] Resource nodes (6), hand harvesting and regrow timers (the click itself needs a player: not run) (w:4)
- [x] Machines: Crusher, Washer, Smelter, Infuser with recipes from data/machines.json (w:5)
- [x] Conveyor belt, splitter, merger, Auto-Harvester, belt speed upgrade (w:5)
- [x] Trade Terminal: auto-sell, shop with 20 entries and 4 shard upgrades (the screen itself not seen) (w:4)
- [x] Platform expansion in a spiral around the monument (w:3)
- [x] Monument: ghost and solid blocks, input ports, quotas, sections turn solid, Void Harvester appears (w:5)
- [x] Void Collapse: Astral Shards from lifetime earnings, run reset, upgrades kept, New Game Plus quotas (w:4)
- [x] Fall penalty back to the platform (needs a player: not run) (w:1)
- [x] Wireless Relay upgrade sells machine output with no belts (w:2)
- [x] Custom UI shell: main menu, own hotbar (no health, food, armor or experience bars), own inventory screen without the crafting grid, armor and off-hand slots, and own 5x7 font, all seen in a real client in a world (hotbar and inventory frames; the menu and options screens earlier) (w:5)
- [~] Hover and pressed button states, clicks on the menu buttons and the inventory slots are not exercised (no click simulation); the vanilla slot highlight sprite is still used (w:1)
- [~] Seen on a real client in a world: platform tiles, stone node, terminal block, translucent ghost monument, HUD pills, hotbar, inventory. The Trade Terminal screen (icon, name and price buttons with tooltips) is seen too. A shop purchase through the game's own button handler works (a Crusher bought for 250, Coins 5,000 to 4,750, the item in the inventory), and the Crusher screen is seen. Not yet seen: belts and machines running with a player, sounds (w:3)

## Art and sound
- [x] 25 block textures (generated, kept by Casey's decision) wired to 27 blocks (w:3)
- [x] 18 item icons from ModJS Unify (real vanilla shading, tinted), registered in our namespace (w:3)
- [x] 4 ghost textures, 7 sounds synthesized from scratch (w:2)
- [x] Item and block art reviewed in game (seen in the hotbar, inventory and world frames) (w:1)

## Depth (docs/depth.md): idle play, chains, skills, research
- [x] Idle nodes: nodes harvest themselves into the block next to them, Auto Harvester removed, starter node touches the terminal (w:3)
- [x] Kernel: Research Points and skill XP, saved, kept through a collapse, script API, unit tests (w:3)
- [x] Skills engine: four skills with levels 1 to 50, XP sources, level effects, level-up notices and a skills list on the HUD, tested (w:4)
- [x] Production chains data: 4 new nodes (10 in all), 22 new items (40), 4 new machines (8 with the Research Lab to come), 30 recipes tested one by one, sell values, bigger monument quotas, reachability check in the validator (w:5)
- [x] New machine blocks and textures: Alloy Furnace, Press, Assembler, Void Reactor, Research Lab (w:4)
- [x] Research tree: 20 nodes in three branches (industry, automation, economy), exclusive choices, Research Lab block and screen, shop gating, effects, validator and 25 tests (w:5)
- [x] UI states: owned, locked and unaffordable buttons, live platform price, balances on the terminal and lab, RP pill, skills list, clean pause menu (w:3)
- [x] Tests for every new system: unit tests, self test (about 200 checks incl. all 30 recipes, skills, research), and real-client frames of every screen (w:3)
- [x] Gallery, banners, CurseForge description and wiki pages refreshed for the finished game (wiki written locally, not deployed) (w:2)

## More depth (second pass)
- [x] New Game asks only for a name, always a Void Factory world on the void platform, no other choices (w:3)
- [x] Tier 6: Aether Node, Aether chain, Singularity Core in the monument core; Centrifuge with two output slots and byproducts; 2 research nodes (w:4)
- [x] Item mastery: levels from items sold, extra pay per level, HUD list, announcements, tested (w:3)

## Belts and look
- [x] Belt models built in Blockbench: low profile belt with rails and rollers, connected lines (no roller where belts join), left and right curves with a cut outer corner, T splitter, cross merger; animated belt surface; belts change their own shape from their neighbors, 13 tests (w:4)
- [x] Platform tile: clean checkered laboratory floor (w:1)
- [x] Unique models with moving parts for all 11 machines: bodies and parts as cubes (centrifuge drawn in Blockbench, the rest generated by scripts/make_machine_models.py), 18 hidden part blocks, a block entity renderer (MachineRenderer) with pivots, spin, slide and swing, easing between idle and working; seen working in a real client (w:5)

## ModJS dependencies
- [x] Hooks merged and pushed to ModJS main (script packs, block entity neighbors, tick stagger, block look, fill, forceLoad, tab removal) (w:3)
- [x] Slot rules, be.getFacing and title screen button sprites merged and pushed to ModJS main (w:2)
- [x] ModJS 2026.12.4 released (GitHub prerelease and CurseForge file id 10182264, NeoForge 26.2) with every hook the game needs (w:2)

## Release
- [x] Branding kit (icon, banner, headers, gallery with real frames), CurseForge description and listing (w:3)
- [x] Wiki pages written in the site folder (home, first steps, nodes and machines, belts and ports, monument, scripting, compatibility, known gaps) (w:2)
- [ ] Wiki deployed to itmecasey.com (needs Casey's OK; pages are written in the site folder) (w:1)
- [x] Command Center entry (w:1)
- [x] release.yml and upload script (the dry run resolves the game version ids; the upload needs the project id) (w:2)
- [ ] CurseForge project created by Casey, then the repository variable CURSEFORGE_PROJECT_ID set (w:1)
- [ ] ModJS released with the pack-model change in every build (the ModJS session is doing it), then Void Factory's CI pointed at that release, pushed and green (w:2)
- [ ] First release tag, upload and post-release checks (w:2)

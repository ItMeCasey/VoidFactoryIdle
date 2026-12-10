# Void Factory: Idle

A 3D skyblock and Factorio-style idle game for Minecraft 26.2 on NeoForge. You start on a small platform in an empty void with no
crafting at all. Harvest regenerating nodes by hand, sell items for Coins at the Trade Terminal, buy machines, belts and platform
tiles, and feed the Monument Input Ports to turn the ghost monument solid. Finish it and collapse the void for Astral Shards and
permanent upgrades.

Everything you meet is ours: no vanilla recipes, loot or content (the data validator enforces the namespace).

## How it is built

The game is [ModJS](https://github.com/ItMeCasey/ModJS) scripts. A small Java mod keeps what scripts cannot.

```
scripts/startup_scripts/   items, blocks (with their behavior), world type, creative tab
scripts/server_scripts/    world, nodes, expansion, monument, collapse, fall penalty, HUD numbers, self test
scripts/client_scripts/    the HUD, the main menu, toast hiding
scripts/shared/            logic modules used by both (machines, belts, ports, shop, expansion, collapse)
scripts/data/              items, machines, nodes, monument blueprint, shop, upgrades, settings (JSON)
scripts/assets/            block textures, ghost textures, the game font, synthesized sounds
common/ version-26.2/      the Java kernel: Coins, Shards, purchases, progress as 64 bit values, and the VoidFactory script global
neoforge-26.2/             the NeoForge build; the scripts ship inside the jar and ModJS loads them as a script pack
```

Needs ModJS 2026.12.4 or newer (script packs, slot rules, `be.getFacing()`, title screen button sprites). See `PROJECT_STATUS.md`.

## Working on it

```
python scripts/validate_data.py        check the JSON data (zero vanilla, references, monument blueprint, shop)
python scripts/sync_data.py            copy data and shared modules next to each script folder
bash scripts/dev_server_check.sh       run the headless dev server with the self test; prints SELFTEST DONE failures=0
cd neoforge-26.2 && ./gradlew build    build the jar and run the unit tests
```

The dev server runs on port 8850 and needs `neoforge-26.2/run/eula.txt` (git-ignored) and a ModJS jar in `neoforge-26.2/devlibs/`.

## License

MIT, see `LICENSE`.

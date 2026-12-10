# Void Factory: Idle

A 3D skyblock and Factorio-style idle game for Minecraft 26.2 on NeoForge. You start on a small platform in an empty void with no
crafting at all. Harvest regenerating nodes, sell items for Coins, buy platform tiles and machines, route belts, and rebuild a ruined
monument. Reaching the end lets you collapse the void for Astral Shards and start again with permanent upgrades.

This is an early scaffold. What exists today:

- **Run state** (`VoidFactorySavedData`): Coins, Astral Shards, shop purchases and Monument progress, stored once per world.
- **Sell values**: a NeoForge data map `voidfactoryidle:sell_values` on the item registry, so datapacks can price any item.
- **Trade Terminal**: right-click for the shop and sell screen; hoppers and conveyors that insert into it sell what they bring.
- **ModJS**: a read-only `VoidFactory` global when ModJS is installed (see `docs/design.md`).

See `PROJECT_STATUS.md` for what is done and what is next.

## Layout

```
common/             shared code with no Minecraft types where possible, and unit tests
version-26.2/       Minecraft 26.2 code (blocks, menus, screens, saved data)
neoforge-26.2/      the NeoForge build and entry point
```

Build: `cd neoforge-26.2 && ./gradlew build`.

## License

MIT, see `LICENSE`.

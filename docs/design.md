# Design notes

## State

`EconomyState` (common, no Minecraft types) holds Coins, Astral Shards, a purchase count per shop entry id, and delivered item counts
per Monument section. `VoidFactorySavedData` wraps it in the overworld's data storage and marks itself dirty on every change, so all
players and dimensions of a world share one run. Void Collapse keeps only Astral Shards.

## Selling

`SellValues.TYPE` is a data map on the item registry. File: `data/voidfactoryidle/data_maps/item/sell_values.json`:

```json
{ "values": { "minecraft:cobblestone": { "coins": 1 } } }
```

An item with no entry cannot be sold. The terminal sells three ways: shift-click from the inventory, the sell slots plus Sell all, and
`TerminalSellHandler`, an item handler on `Capabilities.Item.BLOCK` (NeoForge 26.x `ResourceHandler<ItemResource>`, which replaced
`IItemHandler`). The handler holds nothing: an insert is a sale, and a rolled-back transaction gives the Coins back.

## Shop

`ShopCatalog` lists the entries. The entry index is the menu button id and its bit in the bought mask the screen reads. Menu data
travels as 16 bit pieces because the menu data channel carries shorts.

## Scripting

With ModJS installed, server and startup scripts get `VoidFactory` (installed by reflection, nothing loads without ModJS). Amounts of
Coins and Astral Shards cross the API as decimal strings, because JavaScript numbers lose precision past 2^53; the arithmetic stays in
Java. Counts, levels and basis points are plain numbers.

```js
VoidFactory.coins()                       // "1234567890123456789"
VoidFactory.hasCoins("500")
VoidFactory.addCoins("120")               // false for a bad amount or no world yet
VoidFactory.sell(VoidFactory.sellValue("voidfactoryidle:iron_plate"))   // applies the multiplier, returns Coins credited
VoidFactory.trySpend("500")
VoidFactory.buy("monument_foundation")
VoidFactory.addMonumentProgress("foundation", "250")
VoidFactory.setUpgradeLevel("belt_speed", 3)
VoidFactory.setSellMultiplierBp(12000)    // 10000 is 1.0; a collapse keeps it
VoidFactory.collapse("17")                // reset the run, award 17 Astral Shards
```

Reads: `coins`, `totalEarned`, `astralShards`, `monumentProgress`, `purchases`, `upgradeLevel`, `sellMultiplierBp`, `sellValue`,
`shopEntries`, `shopCost`. A call before a world exists answers `"0"` or false and never throws; a bad amount is logged once.

Events (`VoidFactoryEvents.sold`, `purchased`, `sectionCompleted`, `collapsed`) come after ModJS settles: they register a native ModJS
event group, which touches ModJS code that another session is working on.

## Data

`scripts/data/*.json` holds items, machine recipes, nodes, monument quotas, upgrades and settings. `python scripts/validate_data.py`
checks that every id is in the `voidfactoryidle` namespace (zero vanilla), every item a recipe, node or quota names exists and is
producible, processing always adds value, and the sell-value data map matches `items.json`.

## Not built yet

Zero crafting, the void dimension, nodes, machines, belts, platform tiles, the monument and Void Collapse. Platform Tile purchases are
counted but do not place anything yet.

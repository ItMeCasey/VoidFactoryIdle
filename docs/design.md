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

With ModJS installed, server and startup scripts get `VoidFactory` (installed by reflection, nothing loads without ModJS):

```js
VoidFactory.coins()
VoidFactory.astralShards()
VoidFactory.purchases("monument_foundation")
VoidFactory.monumentProgress("foundation")
VoidFactory.sellValue("minecraft:iron_ingot")
VoidFactory.shopEntries()
VoidFactory.shopCost("monument_pillars")
```

Events and content hooks (add or change sell values, machine recipes, monument quotas) are added with each system.

## Not built yet

Zero crafting, the void dimension, nodes, machines, belts, platform tiles, the monument and Void Collapse. Platform Tile purchases are
counted but do not place anything yet.

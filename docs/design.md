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

The catalog is `scripts/data/shop.json`: each entry has a price, an optional prerequisite entry, whether it can be bought again, and
what it gives (an item for the player, a platform tile, a monument section). The kernel only checks the price and the prerequisite
(`buyEntry`); the scripts give the item. There is no crafting, so machines, belts, nodes and ports are bought here.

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
VoidFactory.buyEntry("monument_foundation", "500", "", false)
VoidFactory.addMonumentProgress("foundation", "250")
VoidFactory.setUpgradeLevel("belt_speed", 3)
VoidFactory.setSellMultiplierBp(12000)    // 10000 is 1.0; a collapse keeps it
VoidFactory.collapse("17")                // reset the run, award 17 Astral Shards
```

Reads: `coins`, `totalEarned`, `astralShards`, `monumentProgress`, `purchases`, `upgradeLevel`, `sellMultiplierBp`, `sellValue`.
Writes also include `buyEntry`, `sellItem` (count times value times the multiplier), `penalize` (a percentage of the Coins) and `trySpendShards`. A call before a world exists answers `"0"` or false and never throws; a bad amount is logged once.

Events: `VoidFactoryEvents.sold`, `purchased`, `sectionCompleted` and `collapsed` are a script-level event bus (`scripts/shared/events.js`), a global
in server scripts. A listener gets `sold` (`item`, `count`, `coins`), `purchased` (`id`, `cost`, `count`), `sectionCompleted` (`id`) or `collapsed`
(`shards`, `earned`); amounts are text. The game scripts emit them where the run changes, a listener that throws is logged and skipped, and a
reload clears the listeners. (A native ModJS event group would mean reflection into ModJS internals, so the bus lives in the scripts.)

## Data

`scripts/data/*.json` holds items, machine recipes, nodes, monument quotas, upgrades and settings. `python scripts/validate_data.py`
checks that every id is in the `voidfactoryidle` namespace (zero vanilla), every item a recipe, node or quota names exists and is
producible, processing always adds value, and the sell-value data map matches `items.json`.

## How the pieces play together

- **Nodes** are scripted blocks that keep their next harvest time in their own data. A left-click gives one yield from the node's weighted
  table; an Auto-Harvester takes from every ready node next to it.
- **Machines, belts, splitters, harvesters, ports and the terminal** are scripted blocks with an inventory. Items move by calling `insert` on
  the next block (`be.neighbor`). A belt carries items the way its arrow points; a machine or harvester puts its output out of its back.
  Output slots refuse anything inserted from outside. With the Wireless Relay upgrade, output with nowhere to go is sold directly.
- **The monument** is four sections of boxes in `data/monument.json`, ghost blocks until the quota is delivered through a port, solid after.
  When all four stand, the Void Harvester appears; right-clicking it runs Void Collapse.
- **Platform tiles** are 5 by 5, placed in a spiral around the starter platform, always in the same order and place.
- **Rhino:** a `const` inside a loop body keeps its first value, so loop bodies use `let`. Startup scripts share one scope, so each is
  wrapped in a function.

## Not built or not seen

The custom UI shell is built (`UiShell.java`, `VoidInventoryScreen.java`, `scripts/make_font.py`) and was seen in a real client in a world. Still unseen on a real client in play: the terminal
screen, the textures, the translucent ghost blocks, the sounds. A client was started once to check that the assets and scripts load
(205 asset files generated, no missing models or textures); nobody has played it.

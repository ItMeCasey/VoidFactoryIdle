# Depth plan: production chains, research and skills

The first build is a short loop (6 nodes, 4 machines, 4 monument sections, a few upgrades). This plan makes it a long game in the way Melvor Idle
and Universal Paperclips are: many resources, a tree of choices, numbers that keep climbing, and systems that unlock each other. Everything stays
data-driven (`scripts/data/*.json`) so recipes, costs and trees can be tuned without code.

## 0. Idle first

The game plays itself once it is wired. Nodes harvest on their own timer and push what they make into the belt, machine, terminal or monument port
next to them (no hand breaking, no Auto Harvester block). The starter platform has a Stone Node touching the Trade Terminal, so Coins flow from
the first second. The Wireless Relay upgrade sells a node's or machine's output directly when nothing is next to it.

## 1. Production chains

Five tiers. A node of tier N gives a raw item; the chain below turns it into plates, alloys, parts and finally cores the monument and the
research lab ask for.

| Tier | Nodes (raw item) | Processing |
|---|---|---|
| 1 | Stone (rubble), Sand (sand pile) | rubble to stone dust to refined stone; sand to lens |
| 2 | Iron (iron chunk), Copper (copper chunk), Carbon (carbon lump) | chunk to dust to clean dust to plate; carbon lump to carbon dust |
| 3 | Tin (tin chunk), Crystal (crystal shard) | tin as copper; crystal to crystal dust |
| 4 | Silver (silver chunk), Ember (ember dust) | silver as copper; ember crystal and ember alloy in the Infuser |
| 5 | Void (void shard) | void shard to void dust |

New machines (all scripted blocks with recipes in `machines.json`):

| Machine | Inputs | Makes |
|---|---|---|
| Alloy Furnace | two plates | bronze ingot (copper + tin), steel plate (iron + carbon dust), electrum plate (silver + copper) |
| Press | one plate or ingot | iron gear, bronze sheet, steel beam |
| Assembler | three parts | machine core (gear + steel beam + lens), circuit (electrum + lens + carbon dust), data chip (circuit + silver plate + lens) |
| Void Reactor | void dust, ember alloy | void core |
| Research Lab | data chips | Research Points |

Machine speed comes from Refining skill levels and research (Overclock). The monument's later sections ask for the new parts, so the player must
build a real chain, not just more of the same line.

## 2. Skills and XP (Melvor style)

Four skills with levels 1 to 50. XP comes from running the factory, so it grows while idle, and it survives a Void Collapse.

| Skill | XP from | Effect per level |
|---|---|---|
| Harvesting | every node harvest (more for higher tiers) | nodes regrow faster (down to a floor), small chance of a double yield |
| Refining | every finished recipe | machines run faster |
| Logistics | every item a belt delivers to a machine, terminal or port | belts and splitters move more items per step at set levels |
| Trading | Coins earned from sales | higher sell multiplier |

Level n needs `round(60 * n^2.2)` XP in total (data in `skills.json`).

## 3. Research tree

Research Points (RP) come from the Research Lab, which consumes data chips. RP and finished research survive a collapse. The tree has three
branches with real choices (a cost grows with each node; some nodes exclude each other):

- **Industry:** unlocks buying the Alloy Furnace, Press, Assembler and Void Reactor; Mk2 and Mk3 machine upgrades.
- **Automation:** Overclock (machine speed), larger belt stacks, Wireless Relay range, auto-collect from nodes without neighbors.
- **Economy:** sell multiplier steps, cheaper platform expansion, bigger Shard payouts.

A shop entry can require research; the terminal shows locked entries dimmed.

## 4. Interface

The Trade Terminal buttons show owned and affordable states and open tooltips. The Research Lab has its own screen (the tree as buttons with
cost and state). Skills have a screen opened with a key and level pills on the HUD.

## 5. Build order

1. Idle nodes and the starter layout. 2. Kernel: Research Points and skill XP (Java), saved with the run and kept through a collapse.
3. Skills engine and effects. 4. Data: new nodes, items, machines, recipes, sell values, monument quotas. 5. New machine blocks and textures.
6. Research tree, Research Lab and shop gating. 7. UI states and screens. 8. Tests for every system, headless and on a real client.
9. Gallery, banners and wiki last, once the game is complete.

## 6. Second pass: more depth

- **Tier 6 and byproducts:** an Aether Node (tier 6) and the Centrifuge, which splits dust into a product and a byproduct (machines can now
  have two outputs). Slag is a cheap byproduct the Smelter turns back into refined stone; Rare Earth comes from silver and, with Aether Dust,
  makes Aether Crystals in the Infuser. The Void Reactor turns an Aether Crystal and a Void Core into a Singularity Core, which the monument core
  now asks for. Two new research nodes (Centrifugation, Aether Tuning) gate them.
- **Item mastery:** every item has a Mastery level from how many of it were sold (level n at 25 * n^2 sold, up to 20); each level pays 0.5%
  more for that item. Mastery shows on the HUD for the four most sold items, and levels are announced on the action bar.
- **New game:** the New Game screen asks only for a name and always makes a Void Factory world.

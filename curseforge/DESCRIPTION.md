![Void Factory: Idle](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/banner.png)

[![Discord](https://img.shields.io/badge/Discord-Join-5865F2?logo=discord&logoColor=white)](https://discord.gg/gV7nrNPWU3)

**An idle factory game in an empty void. No crafting, no vanilla content: nodes harvest themselves, belts and machines build the chain, and research, skills and mastery make every run stronger.**

You start on a clean platform floating in the void. A node touches the Trade Terminal, so Coins flow from the first second. Spend them on more nodes, machines and belts, wire them into longer and longer chains, and feed the parts to a ghost monument that turns solid. Finish it and collapse the void for Astral Shards that carry over into the next, faster run.

![Features](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/h_features.png)

![Features](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/features.png)

- **Idle by design.** Nodes harvest on their own timer and pass what they make to the belt, machine, terminal or monument port next to them. There is no hand mining and no crafting.
- **Eleven nodes in six tiers:** stone, sand, iron, copper, carbon, tin, crystal, silver, ember, void and aether.
- **Nine machines with 38 recipes:** Crusher, Washer, Smelter, Infuser, Alloy Furnace, Press, Assembler, Void Reactor and Centrifuge, which splits dust into a product and a byproduct. Every machine has its own model with moving parts: rollers, a paddle, a bellows, a crystal and ring, a stirrer, a piston, a robot arm, reactor rings and a drum.
- **Real logistics.** Belts are low and continuous, turn corners, join into lines and feed splitters and mergers, each with its own shape and an animated surface.
- **Long chains.** Ore becomes dust, clean dust, plates, alloys, gears, beams, circuits, data chips and cores. Rare Earth and Aether lead to the Singularity Core.
- **A research tree** of 22 upgrades in three branches (Industry, Automation, Economy) with real choices: some nodes exclude each other. Research unlocks machines and adds speed, belt, sell and Shard bonuses.
- **Four skills, levels 1 to 50:** Harvesting, Refining, Logistics and Trading level up while you are away and make nodes faster, machines quicker, belts bigger and sales better.
- **Item Mastery.** The more of an item you sell, the more each one pays.
- **A monument and a Void Collapse.** Four sections with growing quotas; collapse for Astral Shards and permanent upgrades.
- **Its own interface.** A name-only New Game screen, main menu, hotbar, inventory without a crafting grid, shop with icons, prices and tooltips, a pixel font and a clean checkered laboratory platform.

![How it plays](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/h_how.png)

1. **Start** a new game: type a name and you are on the platform.
2. **Watch the first coins** come in from the node beside the terminal.
3. **Buy** more nodes, belts and machines in the Trade Terminal and build a line.
4. **Research** at the Research Lab: feed it lenses, dusts and finished parts for Research Points.
5. **Fill the monument:** buy a section and route its items into Monument Ports until the ghost blocks turn solid.
6. **Collapse the void** when the whole monument stands. Shards, upgrades, skills and research stay; the quotas grow.

Falling off the platform brings you back and costs a small share of your Coins.

![For players](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/h_players.png)

![In the game](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/ingame.png)

- The HUD shows your Coins with income per second, Astral Shards, Research Points, your four skills and your most-sold items.
- Worlds use the **Void Factory** world type; New Game only asks for a name.
- Permanent upgrades bought with Astral Shards: faster belts, a higher sell multiplier, a Wireless Relay that sells output with no belts, and a harder monument.

![Research and skills](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/ingame2.png)

![For modders](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/h_modders.png)

The game is written as [ModJS](https://www.curseforge.com/minecraft/mc-mods/modjs) scripts, so you can read, change or extend all of it.

- **Data:** items, blocks, machine recipes, nodes, the monument, the shop, upgrades, skills and research are JSON files. Override one in your script folder.
- **Script API:** the `VoidFactory` global reads and changes Coins, Shards, purchases, progress, upgrades and permanent counters (Research Points, skill experience) as exact values passed as text.
- **Events:** `VoidFactoryEvents.sold`, `purchased`, `sectionCompleted`, `collapsed`, `levelUp`, `researched` and `masteryUp`.
- **Models:** every belt and machine model is a normal block model JSON; the moving parts are listed in `machine_parts.json`.

![FAQ](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/h_faq.png)

**Does it need ModJS?** Yes. The game is ModJS scripts plus a small Java core, and ModJS is listed as a required dependency.

**Can I craft?** No. There is no crafting at all; the shop and the machines make everything.

**Does it work in multiplayer?** One run is shared by everyone in a world.

**Does it keep running while I am away?** Machines, belts and nodes work whenever their chunks are loaded.

**What is the license?** MIT. Source and issues are on [GitHub](https://github.com/ItMeCasey/VoidFactoryIdle).

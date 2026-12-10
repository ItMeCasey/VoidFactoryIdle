![Void Factory: Idle](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/banner.png)

**An idle factory game in an empty void. No crafting, no vanilla items: harvest, sell, automate, and rebuild a ruined monument.**

You start on a small platform floating in the void. Nodes regrow what you harvest, a Trade Terminal turns items into Coins, and Coins buy machines, belts, more platform and the parts of a ghost monument that turns solid as you feed it. Finish it and collapse the void for Astral Shards that make the next run faster.

![Features](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/h_features.png)

![Features](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/features.png)

- **Everything is its own.** Every item, block, machine, sound, menu screen and font is made for this game. There are no vanilla recipes, loot or items.
- **Six nodes** that regrow what you harvest: stone, sand, iron, copper, crystal and ember.
- **Four machines:** Crusher, Washer, Smelter and Infuser, each with its own recipes and progress.
- **Logistics:** Conveyor Belts, a Splitter, a Merger, an Auto Harvester and Monument Ports, all moving real items between blocks.
- **A Trade Terminal** that sells everything it receives, at your sell multiplier.
- **A shop of Coins** for machines, belts, nodes, platform tiles and the four sections of the monument: Foundation, Pillars, Conduit Rings and Core.
- **Void Collapse:** when the monument stands, a Void Harvester appears. Collapse the void to reset the run for Astral Shards, then spend them on permanent upgrades.
- **Big numbers done right.** Coins and Shards are exact 64 bit values, shown as 1.23M and so on.
- **Its own interface:** a main menu and wallpaper, hotbar, inventory without a crafting grid, buttons and a pixel font.

![How it plays](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/h_how.png)

1. **Harvest** a node by hand and sell what you get at the Trade Terminal.
2. **Buy** platform tiles, machines and belts with the Coins.
3. **Automate:** a node feeds a Crusher, a belt carries the result to the Terminal, and the Coins come in while you build the next line.
4. **Fill the monument:** buy a section, then route the items it asks for into the Monument Ports. When the quota is delivered the ghost blocks turn solid.
5. **Collapse the void** once the whole monument stands. You keep Astral Shards and your permanent upgrades; everything else starts over, and the quotas grow.

Falling off the platform brings you back and costs a small share of your Coins.

![For players](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/h_players.png)

- **Permanent upgrades** bought with Astral Shards: faster belts, a higher sell multiplier, a Wireless Relay that sells machine output with no belts at all, and Harder Monument for bigger quotas.
- The HUD shows your Coins with income per second, your Shards, and the progress of the monument section you are building.
- Worlds use the **Void Factory** world type, picked on the Create World screen.
- Nothing needs setting up: a new world is ready to play.

![For modders](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/h_modders.png)

The game is written as [ModJS](https://www.curseforge.com/minecraft/mc-mods/modjs) scripts, so you can read, change or extend all of it.

- **Data:** items, blocks, machine recipes, nodes, monument quotas, the shop and upgrades are JSON files. Override one in your script folder.
- **Script API:** the `VoidFactory` global reads and changes Coins, Shards, purchases, progress and upgrades as exact values passed as text.
- **Events:** `VoidFactoryEvents.sold`, `purchased`, `sectionCompleted` and `collapsed` tell your scripts what the run just did.

![FAQ](https://raw.githubusercontent.com/ItMeCasey/VoidFactoryIdle/main/branding/banners/h_faq.png)

**Does it need ModJS?** Yes. The game is ModJS scripts plus a small Java core, and ModJS is listed as a required dependency.

**Can I craft?** No. There is no crafting at all; the shop and the machines make everything.

**Does it work in multiplayer?** One run is shared by everyone in a world.

**What is the license?** MIT. Source and issues are on [GitHub](https://github.com/ItMeCasey/VoidFactoryIdle).

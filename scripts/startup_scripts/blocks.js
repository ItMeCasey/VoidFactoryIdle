// Registers every block of the game in our namespace with the textures in assets/voidfactoryidle/textures/block, and gives the working
// blocks their behavior: nodes hold a harvest timer, machines process, belts and splitters carry, the Auto-Harvester pulls from nodes,
// ports feed the monument, and the Trade Terminal sells and runs the shop. The logic is in lib/ (shared modules) so it can be tested.
// Data: data/blocks.json. Startup scripts share one scope, so everything here is inside a function.
(function () {
  const blocks = require('data/blocks.json').blocks;
  const dirs = require('lib/dirs');
  const machines = require('lib/machines');
  const logistics = require('lib/logistics');
  const shop = require('lib/shop');
  const collapse = require('lib/collapse');
  const upgrades = require('data/upgrades.json').upgrades;
  const NAMESPACE = 'voidfactoryidle';

  // ModJS stops calling a block's tick for the rest of the session after one error, so every tick is wrapped: an error is logged once
  // (per block and message) and the next tick runs normally.
  const logged = {};
  function safe(name, fn) {
    return function (be) {
      try {
        return fn(be);
      } catch (e) {
        const key = name + ': ' + e;
        if (!logged[key]) { logged[key] = true; console.log('Void Factory: ' + key); }
        return null;
      }
    };
  }

  const rnd = function () { return Utils.random(); };
  const now = function () { return global.vfTick || 0; };

  // gives items to a player through the game's own give command (works for any item)
  const host = {
    give: function (player, itemId, count) {
      Utils.runCommand('give ' + player.getName().getString() + ' ' + itemId + ' ' + count);
    }
  };

  // the terminal's buttons: every shop entry, then every Astral Shard upgrade (ids 'upgrade:<id>')
  const terminalEntries = shop.entries.map(e => ({ id: e.id, name: e.name, cost: String(e.cost), shards: false }))
    .concat(Object.keys(upgrades).map(id => ({ id: 'upgrade:' + id, name: upgrades[id].name, cost: String(upgrades[id].shardCost[0]), shards: true })));

  // The terminal panel: four columns of buttons. ModJS puts the player's inventory at (width - 176) / 2 + 8, and the sell slots use the same
  // left edge so the two rows line up.
  const TERMINAL = { colW: 104, rowH: 16, gap: 2, left: 8, top: 18, height: 232 };
  TERMINAL.width = TERMINAL.left * 2 + 4 * TERMINAL.colW + 3 * TERMINAL.gap;
  const SLOT_LEFT = Math.floor((TERMINAL.width - 176) / 2) + 8;

  function terminalSlots() {
    const slots = [];
    for (let i = 0; i < 9; i++) slots.push({ x: SLOT_LEFT + i * 18, y: 118 });
    return slots;
  }

  // The terminal's buttons, in four columns. Each cell: [entry id, short name, icon item, tooltip]. The icon is drawn by the Java UiShell
  // (an isometric block icon at the left, the name beside it, the price at the right); it reads the button label, which is
  // icon|name|price|shards|tooltip, so a label never needs changing in two places.
  const NS_ = NAMESPACE + ':';
  const TERMINAL_COLUMNS = [
    [['platform_tile', 'Platform', 'platform_tile', 'Adds a tile to your platform. Each one costs a little more than the last.'],
     ['belt', 'Belt (8)', 'conveyor_belt', 'Eight conveyor belts. They carry items one block in the direction they face.'],
     ['splitter', 'Splitter', 'splitter', 'Sends the items it gets out to its left and right in turn.'],
     ['merger', 'Merger', 'merger', 'Joins two belts into one.'],
     ['auto_harvester', 'Harvester', 'auto_harvester', 'Takes from every ready node next to it and passes the items out of its back.'],
     ['monument_port', 'Port', 'monument_port', 'Takes the items a bought, unfinished monument section still needs.']],
    [['stone_node', 'Stone', 'stone_node', 'Stone Node. Regrows after a break and gives Rubble.'],
     ['sand_node', 'Sand', 'sand_node', 'Sand Node. Regrows after a break and gives Sand Piles.'],
     ['iron_node', 'Iron', 'iron_node', 'Iron Node. Regrows after a break and gives Iron Chunks.'],
     ['copper_node', 'Copper', 'copper_node', 'Copper Node. Regrows after a break and gives Copper Chunks.'],
     ['crystal_node', 'Crystal', 'crystal_node', 'Crystal Node. Regrows slowly and gives Crystal Shards.'],
     ['ember_node', 'Ember', 'ember_node', 'Ember Node. Regrows very slowly and gives Ember Dust.']],
    [['crusher', 'Crusher', 'crusher', 'Crushes rubble and chunks into dust.'],
     ['washer', 'Washer', 'washer', 'Washes dust into clean dust.'],
     ['smelter', 'Smelter', 'smelter', 'Smelts dust into plates and refined stone.'],
     ['infuser', 'Infuser', 'infuser', 'Combines two inputs into crystals, alloy and lenses.'],
     ['upgrade:wireless_relay', 'Relay', 'lens', 'Wireless Relay. Machine output sells at once, with no belts. Costs Astral Shards.'],
     ['upgrade:new_game_plus', 'Harder', 'monument_core', 'Harder Monument. Raises the monument quotas for your next run. Costs Astral Shards.']],
    [['monument_foundation', 'Foundation', 'monument_foundation', 'Monument section 1. Buy it, then feed its quota into Monument Ports.'],
     ['monument_pillars', 'Pillars', 'monument_pillar', 'Monument section 2. Needs the Foundation.'],
     ['monument_conduit_rings', 'Conduits', 'monument_conduit_ring', 'Monument section 3. Needs the Pillars.'],
     ['monument_core', 'Core', 'monument_core', 'Monument section 4. Needs the Conduit Rings.'],
     ['upgrade:belt_speed', 'Belt Speed', 'conveyor_belt', 'Belt Speed. Belts carry more items per step. Costs Astral Shards.'],
     ['upgrade:sell_multiplier', 'Sell Mult.', 'trade_terminal', 'Sell Multiplier. Everything sells for more. Costs Astral Shards.']]
  ];

  function terminalScreen(screen) {
    const colW = TERMINAL.colW, rowH = TERMINAL.rowH, gap = TERMINAL.gap, left = TERMINAL.left, top = TERMINAL.top;
    screen.size(TERMINAL.width, TERMINAL.height);
    screen.background(0x181426);   // a color without the alpha byte: ModJS adds it
    screen.text('Trade Terminal', { x: 8, y: 6, left: true, color: 0xE8ECF2 });
    const byId = {};
    terminalEntries.forEach(e => { byId[e.id] = e; });
    TERMINAL_COLUMNS.forEach((column, c) => {
      column.forEach((cell, r) => {
        const entry = byId[cell[0]];
        if (!entry) { console.log('Void Factory: the terminal layout names an entry that does not exist: ' + cell[0]); return; }
        const label = [NS_ + cell[2], cell[1], entry.cost, entry.shards ? '1' : '0', cell[3]].join('|');
        screen.button(label, { id: entry.id, x: left + c * (colW + gap), y: top + r * rowH, width: colW, height: rowH - 1 });
      });
    });
  }

  function machineScreen(name) {
    return function (screen) {
      screen.background(0x181426);
      screen.text(name, { x: 8, y: 6, left: true, color: 0xE8ECF2 });
      screen.bar({ value: 'progress', max: 'max', x: 84, y: 38, width: 28, height: 8, color: 0x35B6C4, background: 0x2A2640 });
    };
  }

  StartupEvents.registry('block', event => {
    event.namespace(NAMESPACE);
    blocks.forEach(block => {
      const path = block.id.split(':')[1];
      const b = event.create(path).displayName(block.name).tab(NAMESPACE + ':main').model(block.model).textures(block.textures);
      if (block.noOcclusion) b.noOcclusion();
      if (block.noCollision) b.noCollision();
      if (block.renderType) b.renderType(block.renderType);

      if (block.kind === 'ghost') {
        // the unbuilt monument: see-through, walk-through, placed and removed by the monument script, never an item
        b.hardness(-1).resistance(3600000).dropsNothing().noItem();
      } else if (block.kind === 'node') {
        // indestructible: nodes are harvested by clicking, and keep their next harvest time in their own data
        b.hardness(-1).resistance(3600000).dropsNothing().entity();
      } else if (block.kind === 'platform' || block.kind === 'monument' || block.kind === 'collapse') {
        b.hardness(-1).resistance(3600000);
        if (block.kind === 'collapse') b.noItem();
      } else if (block.kind === 'station') {
        b.hardness(-1).resistance(3600000)
          .inventory({ slots: terminalSlots(), stackLimit: 64 })
          .stagger(true)
          .onTick(10, safe('terminal', be => logistics.terminalTick(be, VoidFactory, () => dirs.at(be, 'sell', 0.25))))
          .onButton((id, be, player) => {
            const ok = id.indexOf('upgrade:') === 0 ? collapse.buyUpgrade(id.slice(8), VoidFactory) : shop.buy(id, player, VoidFactory, host);
            dirs.toPlayer(player, ok ? 'buy' : 'deny', 0.8);
          })
          .screen(terminalScreen);
      } else if (machines.inputCount && block.kind === 'machine') {
        b.hardness(3).resistance(6)
          .inventory({ slots: machines.slots(path), stackLimit: 64, values: ['progress', 'max'] })
          .stagger(true)
          .onTick(5, safe(path, be => machines.tick(be, path, 5, 1, VoidFactory)))
          .screen(machineScreen(block.name));
      } else if (path === 'conveyor_belt' || path === 'merger') {
        b.hardness(1).resistance(3).inventory({ slots: [{ x: 80, y: 35 }], stackLimit: 8 }).stagger(true)
          .onTick(8, safe(path, be => logistics.beltTick(be, VoidFactory)));
      } else if (path === 'splitter') {
        b.hardness(1).resistance(3).inventory({ slots: [{ x: 80, y: 35 }], stackLimit: 8 }).stagger(true)
          .onTick(8, safe('splitter', be => logistics.splitterTick(be, VoidFactory)));
      } else if (path === 'auto_harvester') {
        b.hardness(3).resistance(6).inventory({ slots: [{ x: 80, y: 35, output: true }], stackLimit: 64 }).stagger(true)
          .onTick(10, safe('auto_harvester', be => logistics.harvesterTick(be, now(), rnd, VoidFactory)));
      } else if (path === 'monument_port') {
        b.hardness(3).resistance(6).inventory({ slots: 9, stackLimit: 64 }).stagger(true)
          .onTick(10, safe('monument_port', be => logistics.portTick(be, VoidFactory)));
      } else {
        b.hardness(3).resistance(6);
      }
    });
  });
})();

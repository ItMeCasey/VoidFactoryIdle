// Registers every block of the game in our namespace with the textures in assets/voidfactoryidle/textures/block, and gives the working
// blocks their behavior: nodes hold a harvest timer, machines process, belts and splitters carry, nodes harvest themselves,
// ports feed the monument, and the Trade Terminal sells and runs the shop. The logic is in lib/ (shared modules) so it can be tested.
// Data: data/blocks.json. Startup scripts share one scope, so everything here is inside a function.
(function () {
  const blocks = require('data/blocks.json').blocks;
  const dirs = require('lib/dirs');
  const machines = require('lib/machines');
  const logistics = require('lib/logistics');
  const shop = require('lib/shop');
  const skills = require('lib/skills');
  const research = require('lib/research');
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
  const TERMINAL = { colW: 104, rowH: 12, gap: 2, left: 8, top: 18, rows: 9, height: 244 };
  TERMINAL.width = TERMINAL.left * 2 + 4 * TERMINAL.colW + 3 * TERMINAL.gap;
  TERMINAL.sellY = TERMINAL.top + TERMINAL.rows * TERMINAL.rowH + 4;
  const SLOT_LEFT = Math.floor((TERMINAL.width - 176) / 2) + 8;

  function terminalSlots() {
    const slots = [];
    for (let i = 0; i < 9; i++) slots.push({ x: SLOT_LEFT + i * 18, y: TERMINAL.sellY });
    return slots;
  }

  // The terminal's buttons, in four columns of up to eight. Each cell: [entry id, short name, icon item, tooltip]. The icon is drawn by the
  // Java UiShell (an isometric block icon at the left, the name beside it, the price at the right); it reads the button label, which is
  // icon|name|price|currency|tooltip|id, so a label never needs changing in two places.
  const NS_ = NAMESPACE + ':';
  function nodeCell(id, name, makes, speed) { return [id + '_node', name, id + '_node', name + ' Node. Harvests itself' + (speed ? ', ' + speed + ',' : '') + ' and passes ' + makes + ' to the block next to it.']; }
  const TERMINAL_COLUMNS = [
    [nodeCell('stone', 'Stone', 'Rubble'), nodeCell('sand', 'Sand', 'Sand Piles'), nodeCell('iron', 'Iron', 'Iron Chunks'), nodeCell('copper', 'Copper', 'Copper Chunks'),
     nodeCell('carbon', 'Carbon', 'Carbon Lumps'), nodeCell('tin', 'Tin', 'Tin Chunks'), nodeCell('crystal', 'Crystal', 'Crystal Shards', 'slowly'),
     nodeCell('silver', 'Silver', 'Silver Chunks', 'slowly'), nodeCell('ember', 'Ember', 'Ember Dust', 'very slowly')],
    [['platform_tile', 'Platform', 'platform_tile', 'Adds a tile to your platform. Each one costs a little more than the last.'],
     ['belt', 'Belt (8)', 'conveyor_belt', 'Eight conveyor belts. They carry items one block in the direction they face.'],
     ['splitter', 'Splitter', 'splitter', 'Sends the items it gets out to its left and right in turn.'],
     ['merger', 'Merger', 'merger', 'Joins two belts into one.'],
     ['monument_port', 'Port', 'monument_port', 'Takes the items a bought, unfinished monument section still needs.'],
     ['research_lab', 'Lab', 'research_lab', 'Turns lenses, crystal dust, circuits and more into Research Points. Research unlocks machines and bonuses.'],
     nodeCell('void', 'Void', 'Void Shards', 'very slowly'),
     nodeCell('aether', 'Aether', 'Aether Motes', 'extremely slowly')],
    [['crusher', 'Crusher', 'crusher', 'Crushes raw materials into dust.'],
     ['washer', 'Washer', 'washer', 'Washes dust into clean dust.'],
     ['smelter', 'Smelter', 'smelter', 'Smelts dust into plates and refined stone.'],
     ['infuser', 'Infuser', 'infuser', 'Combines two inputs into crystals and alloy.'],
     ['alloy_furnace', 'Alloys', 'alloy_furnace', 'Alloy Furnace. Melts two plates into bronze, steel or electrum.'],
     ['press', 'Press', 'press', 'Presses plates and ingots into gears, sheets and beams.'],
     ['assembler', 'Assembly', 'assembler', 'Builds machine cores, circuits and data chips from three parts.'],
     ['void_reactor', 'Reactor', 'void_reactor', 'Void Reactor. Turns void dust and ember alloy into void cores, and void cores into singularity cores.'],
     ['centrifuge', 'Centrifuge', 'centrifuge', 'Splits dust into a product and a byproduct: slag, or rare earth from silver.']],
    [['monument_foundation', 'Foundation', 'monument_foundation', 'Monument section 1. Buy it, then feed its quota into Monument Ports.'],
     ['monument_pillars', 'Pillars', 'monument_pillar', 'Monument section 2. Needs the Foundation.'],
     ['monument_conduit_rings', 'Conduits', 'monument_conduit_ring', 'Monument section 3. Needs the Pillars.'],
     ['monument_core', 'Core', 'monument_core', 'Monument section 4. Needs the Conduit Rings.'],
     ['upgrade:belt_speed', 'Belt Speed', 'conveyor_belt', 'Belt Speed. Belts carry more items per step. Costs Astral Shards.'],
     ['upgrade:sell_multiplier', 'Sell Mult.', 'trade_terminal', 'Sell Multiplier. Everything sells for more. Costs Astral Shards.'],
     ['upgrade:wireless_relay', 'Relay', 'lens', 'Wireless Relay. Output sells at once with no belts. Costs Astral Shards.'],
     ['upgrade:new_game_plus', 'Harder', 'monument_core', 'Harder Monument. Raises the monument quotas for your next run. Costs Astral Shards.']]
  ];

  function terminalScreen(screen) {
    const colW = TERMINAL.colW, rowH = TERMINAL.rowH, gap = TERMINAL.gap, left = TERMINAL.left, top = TERMINAL.top;
    screen.size(TERMINAL.width, TERMINAL.height);
    screen.background(0x181426);   // a color without the alpha byte: ModJS adds it
    screen.text('Trade Terminal', { x: 8, y: 6, left: true, color: 0xE8ECF2 });
    const byId = {};
    terminalEntries.forEach(e => { byId[e.id] = e; });
    const placed = {};
    TERMINAL_COLUMNS.forEach((column, c) => {
      column.forEach((cell, r) => {
        const entry = byId[cell[0]];
        if (!entry) { console.log('Void Factory: the terminal layout names an entry that does not exist: ' + cell[0]); return; }
        placed[entry.id] = true;
        // what a locked entry needs, so its tooltip can say so
        const e = shop.byId(entry.id);
        const needs = [];
        if (e && e.requires) needs.push((shop.byId(e.requires) || { name: e.requires }).name);
        if (e && e.requiresResearch) needs.push((research.byId(e.requiresResearch) || { name: e.requiresResearch }).name + ' research');
        const tip = cell[3] + (needs.length ? ' Needs ' + needs.join(' and ') + '.' : '');
        const label = [NS_ + cell[2], cell[1], entry.cost, entry.shards ? '1' : '0', tip, entry.id].join('|');
        screen.button(label, { id: entry.id, x: left + c * (colW + gap), y: top + r * rowH, width: colW, height: rowH - 1 });
      });
    });
    terminalEntries.forEach(e => { if (!placed[e.id]) console.log('Void Factory: the terminal layout has no button for ' + e.id); });
  }

  // The Research Lab: three columns (industry, automation, economy) of research buttons, and one slot for the items it turns into Research
  // Points. A button label is icon|name|cost|flag|tooltip like the terminal's, with flag 2 for Research Points.
  const LAB = { colW: 132, rowH: 13, gap: 3, left: 8, top: 18, rows: 8, height: 240 };
  LAB.width = LAB.left * 2 + 3 * LAB.colW + 2 * LAB.gap;
  LAB.slotX = Math.floor((LAB.width - 176) / 2) + 8 + 4 * 18;
  LAB.slotY = LAB.top + LAB.rows * LAB.rowH + 4;

  function labScreen(screen) {
    screen.size(LAB.width, LAB.height);
    screen.background(0x181426);
    screen.text('Research Lab', { x: 8, y: 6, left: true, color: 0xE8ECF2 });
    research.branches.forEach((branch, c) => {
      research.nodes.filter(n => n.branch === branch).forEach((n, r) => {
        const needs = (n.requires || []).map(r => research.byId(r).name);
        const tip = n.tip + (needs.length ? ' Needs ' + needs.join(' and ') + '.' : '');
        const label = [NAMESPACE + ':' + n.icon, n.name, String(n.cost), '2', tip, n.id].join('|');
        screen.button(label, { id: n.id, x: LAB.left + c * (LAB.colW + LAB.gap), y: LAB.top + r * LAB.rowH, width: LAB.colW, height: LAB.rowH - 1 });
      });
    });
  }

  function machineScreen(name, inputs) {
    return function (screen) {
      screen.background(0x181426);
      screen.text(name, { x: 8, y: 6, left: true, color: 0xE8ECF2 });
      const xs = machines.inputXs(inputs), barX = xs[xs.length - 1] + 22;
      screen.bar({ value: 'progress', max: 'max', x: barX, y: 38, width: 112 - barX, height: 8, color: 0x35B6C4, background: 0x2A2640 });
    };
  }

  StartupEvents.registry('block', event => {
    event.namespace(NAMESPACE);
    blocks.forEach(block => {
      const path = block.id.split(':')[1];
      const b = event.create(path).displayName(block.name).tab(NAMESPACE + ':main').model(block.model).textures(block.textures);
      if (block.variantOf) b.noItem().drops(block.variantOf);   // a belt's other shapes are not items: they drop the plain belt
      if (block.shape) b.shape(block.shape);   // a box of the block's size, in 16ths: [[x1, y1, z1, x2, y2, z2]]
      if (block.noOcclusion) b.noOcclusion();
      if (block.noCollision) b.noCollision();
      if (block.renderType) b.renderType(block.renderType);

      if (block.kind === 'part') {
        // a moving part of a machine: never placed in the world, only drawn by the machine's renderer (MachineRenderer.java)
        b.hardness(-1).resistance(3600000).dropsNothing().noItem().noOcclusion().noCollision();
      } else if (block.kind === 'ghost') {
        // the unbuilt monument: see-through, walk-through, placed and removed by the monument script, never an item
        b.hardness(-1).resistance(3600000).dropsNothing().noItem();
      } else if (block.kind === 'node') {
        // indestructible; a node harvests itself into the block next to it and keeps its next harvest time in its own data
        // picked up like a placed machine: tapping it speeds it up (manual.js), holding the button for a couple of seconds picks it up
        b.hardness(1.5).resistance(6).entity().stagger(true)
          .onTick(10, safe('node', be => logistics.nodeTick(be, now(), rnd, VoidFactory)));
      } else if (block.kind === 'platform' || block.kind === 'monument' || block.kind === 'collapse') {
        b.hardness(-1).resistance(3600000);
        if (block.kind === 'collapse') b.noItem();
      } else if (block.kind === 'station') {
        b.hardness(1.5).resistance(6)
          .inventory({ slots: terminalSlots(), stackLimit: 64 })
          .stagger(true)
          .onTick(10, safe('terminal', be => logistics.terminalTick(be, VoidFactory, () => dirs.at(be, 'sell', 0.6))))
          .onButton((id, be, player) => {
            const ok = id.indexOf('upgrade:') === 0 ? collapse.buyUpgrade(id.slice(8), VoidFactory) : shop.buy(id, player, VoidFactory, host);
            dirs.at(be, ok ? 'buy' : 'deny', 0.9);
          })
          .screen(terminalScreen);
      } else if (block.kind === 'lab') {
        b.hardness(1.5).resistance(6)
          .inventory({ slots: [{ x: LAB.slotX, y: LAB.slotY, accepts: research.sourceIds() }], stackLimit: 64 })
          .stagger(true)
          .onTick(10, safe('research_lab', be => research.labTick(be, VoidFactory)))
          .onButton((id, be, player) => { dirs.at(be, research.buy(id, VoidFactory) ? 'buy' : 'deny', 0.9); })
          .screen(labScreen);
      } else if (machines.inputCount && block.kind === 'machine') {
        b.hardness(1.5).resistance(6)
          .inventory({ slots: machines.slots(path), stackLimit: 64, values: ['progress', 'max'] })
          .stagger(true)
          .onTick(5, safe(path, be => machines.tick(be, path, 5, skills.machineSpeed(VoidFactory), VoidFactory)))
          .screen(machineScreen(block.name, machines.inputCount(path)));
      } else if (path.indexOf('conveyor_belt') === 0 || path === 'merger') {
        b.hardness(0.1).resistance(3).inventory({ slots: [{ x: 80, y: 35 }], stackLimit: 8 }).stagger(true)
          .onTick(8, safe(path, be => logistics.beltTick(be, VoidFactory)));
      } else if (path === 'splitter') {
        b.hardness(0.1).resistance(3).inventory({ slots: [{ x: 80, y: 35 }], stackLimit: 8 }).stagger(true)
          .onTick(8, safe('splitter', be => logistics.splitterTick(be, VoidFactory)));
      } else if (path === 'monument_port') {
        b.hardness(1.5).resistance(6).inventory({ slots: 9, stackLimit: 64 }).stagger(true)
          .onTick(10, safe('monument_port', be => logistics.portTick(be, VoidFactory)));
      } else {
        b.hardness(1.5).resistance(6);
      }
    });
  });
})();

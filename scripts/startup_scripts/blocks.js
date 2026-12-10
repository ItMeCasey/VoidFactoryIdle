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
  const terminalEntries = shop.entries.map(e => ({ id: e.id, label: e.name + ' ' + e.cost }))
    .concat(Object.keys(upgrades).map(id => ({ id: 'upgrade:' + id, label: upgrades[id].name + ' ' + upgrades[id].shardCost[0] })));

  function terminalSlots() {
    const slots = [];
    for (let i = 0; i < 9; i++) slots.push({ x: 54 + i * 18, y: 146 });
    return slots;
  }

  function terminalScreen(screen) {
    const columns = 3, colW = 86, rowH = 14, left = 8, top = 20;
    screen.size(270, 252);
    screen.text('Trade Terminal', { x: 8, y: 6, left: true, color: 0x404040 });
    terminalEntries.forEach((entry, i) => {
      const col = i % columns, row = Math.floor(i / columns);
      screen.button(entry.label, { id: entry.id, x: left + col * (colW + 2), y: top + row * rowH, width: colW, height: rowH - 1 });
    });
  }

  function machineScreen(name) {
    return function (screen) {
      screen.text(name, { x: 8, y: 6, left: true, color: 0x404040 });
      screen.bar({ value: 'progress', max: 'max', x: 84, y: 38, width: 28, height: 8, color: 0x35B6C4 });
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

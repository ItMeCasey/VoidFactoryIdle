// The running game: hand harvesting, platform expansion, the monument turning solid, Void Collapse, the fall penalty, and the numbers
// sent to the HUD. Block behavior (machines, belts, ports, the terminal) lives in the startup scripts; the logic of both is in lib/.
(function () {
  const dirs = require('lib/dirs');
  const logistics = require('lib/logistics');
  const expansion = require('lib/expansion');
  const collapse = require('lib/collapse');
  const events = require('lib/events');
  const monumentLib = require('lib/monument');
  const settings = require('data/settings.json');
  const monument = require('data/monument.json');
  const nodes = require('data/nodes.json').nodes;

  // VoidFactoryEvents: other scripts listen with VoidFactoryEvents.sold(e => ...) (see lib/events.js); a reload starts with no handlers
  events.reset();
  VoidFactoryEvents = events.api;
  global.VoidFactoryEvents = events.api;

  const NS = 'voidfactoryidle:';
  const FLOOR_Y = 63;
  const ORIGIN = monumentLib.originFor({ x: 0, y: FLOOR_Y, z: 0 });

  global.vfTick = 0;
  global.vfBuiltTiles = 0;
  global.vfSolid = {};

  function give(player, itemId, count) {
    Utils.runCommand('give ' + player.getName().getString() + ' ' + itemId + ' ' + count);
  }

  // ---- hand harvesting: left-click a node ----
  Object.keys(nodes).forEach(id => {
    BlockEvents.leftClicked(NS + id, event => {
      event.cancel();
      const be = event.blockEntity;
      if (!be || !logistics.nodeReady(be, global.vfTick)) return;
      const got = logistics.roll(id, Utils.random);
      give(event.player, got.id, got.count);
      logistics.nodeHarvested(be, global.vfTick, 1);
      dirs.toPlayer(event.player, 'harvest', 0.7, 0.9 + Utils.random() * 0.3);
    });
  });

  // ---- keeping the world in step with the run (every second) ----
  function syncWorld(world) {
    // platform tiles bought but not built yet
    const want = VoidFactory.purchases('platform_tile');
    if (global.vfBuiltTiles < want) {
      expansion.buildUpTo(world, global.vfBuiltTiles + 1, want);
      global.vfBuiltTiles = want;
    }
    // sections whose quota is delivered turn from ghost to solid
    logistics.completedSections(VoidFactory).forEach(id => {
      if (!global.vfSolid[id]) {
        monumentLib.place(world, ORIGIN, id, 'solid');
        global.vfSolid[id] = true;
        events.emit('sectionCompleted', { id: id });
        dirs.world('complete', ORIGIN.x, ORIGIN.y + 2, ORIGIN.z, 2);
      }
    });
    // the Void Harvester appears when the whole monument stands
    if (collapse.finished(VoidFactory) && world.getBlockId(0, FLOOR_Y + 1, 0) !== NS + 'void_harvester') {
      world.setBlock(0, FLOOR_Y + 1, 0, NS + 'void_harvester');
    }
  }
  global.voidFactorySyncWorld = syncWorld;

  // ---- the HUD numbers ----
  let lastCoins = 0;
  function hudState() {
    const coins = VoidFactory.coins();
    const rate = Math.max(0, Number(coins) - lastCoins);
    lastCoins = Number(coins);
    let section = null, pct = 0, label = '', done = 0, total = 0;
    monument.sections.forEach(s => {
      if (section || !logistics.sectionUnlocked(s, VoidFactory) || logistics.sectionComplete(s, VoidFactory)) return;
      section = s;
      let sum = 0;
      s.quota.forEach(q => { sum += Math.min(1, logistics.progressOf(s, q.id, VoidFactory) / logistics.quotaOf(s, q.id, VoidFactory)); });
      pct = Math.round(100 * sum / s.quota.length);
      label = s.name;
    });
    return {
      coins: coins, shards: VoidFactory.astralShards(), rate: String(rate),
      sections: logistics.completedSections(VoidFactory).length, sectionTotal: monument.sections.length,
      section: label, sectionPct: pct, mult: VoidFactory.sellMultiplierBp()
    };
  }
  global.voidFactoryHudState = hudState;

  ServerEvents.tick(() => {
    global.vfTick++;
    if (global.vfTick % 20 !== 0) return;
    if (global.vfWorld) syncWorld(global.vfWorld);
    Network.sendToAll('voidfactoryidle:state', hudState());
  });

  // ---- Void Collapse: right-click the Void Harvester ----
  function clearAll(world) {
    // everything the run built goes: a box around the platform and the monument, in pieces the fill limit allows
    const reach = 30 + 5 * Math.ceil(Math.sqrt(global.vfBuiltTiles + 1)) + 10;
    for (let x = -reach; x <= reach; x += 40) {
      for (let z = -reach; z <= reach; z += 40) {
        world.fill(x, FLOOR_Y - 2, z, Math.min(x + 39, reach), FLOOR_Y + 24, Math.min(z + 39, reach), 'minecraft:air');
      }
    }
  }

  // returns the shards awarded, or -1 when the monument is not finished
  function doCollapse(world) {
    const shards = collapse.collapse(VoidFactory);
    if (shards < 0) return -1;
    clearAll(world);
    global.vfBuiltTiles = 0;
    global.vfSolid = {};
    global.voidFactoryBuildStarter(world);
    Utils.runCommand('tp @a 0 ' + (FLOOR_Y + 1) + ' 0');
    dirs.world('collapse', 0, FLOOR_Y + 1, 0, 3);
    console.log('Void Factory: collapse gave ' + shards + ' Astral Shards');
    return shards;
  }
  global.voidFactoryCollapse = doCollapse;

  BlockEvents.rightClicked(NS + 'void_harvester', event => {
    event.cancel();
    doCollapse(event.world);
  });

  // ---- falling into the void: back to the platform with a Coin penalty ----
  PlayerEvents.tick(event => {
    const p = event.player;
    if (p.getY() > FLOOR_Y - 40) return;
    const name = p.getName().getString();
    VoidFactory.penalize(settings.fallPenaltyPercent);
    Utils.runCommand('tp ' + name + ' 0 ' + (FLOOR_Y + 1) + ' 0');
  });
})();

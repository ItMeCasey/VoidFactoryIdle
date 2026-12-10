// The running game: platform expansion, the monument turning solid, Void Collapse, the fall penalty, and the numbers
// sent to the HUD. Block behavior (machines, belts, ports, the terminal) lives in the startup scripts; the logic of both is in lib/.
(function () {
  const dirs = require('lib/dirs');
  const logistics = require('lib/logistics');
  const expansion = require('lib/expansion');
  const collapse = require('lib/collapse');
  const events = require('lib/events');
  const skills = require('lib/skills');
  const research = require('lib/research');
  const shop = require('lib/shop');
  const upgradesData = require('data/upgrades.json').upgrades;
  const itemsData = require('data/items.json').items;
  const monumentLib = require('lib/monument');
  const settings = require('data/settings.json');
  const monument = require('data/monument.json');
  const nodes = require('data/nodes.json').nodes;
  const manual = require('lib/manual');

  // VoidFactoryEvents: other scripts listen with VoidFactoryEvents.sold(e => ...) (see lib/events.js); a reload starts with no handlers
  events.reset();
  VoidFactoryEvents = events.api;
  global.VoidFactoryEvents = events.api;
  // a Trading level changes the sell multiplier
  events.api.levelUp(e => { if (e.skill === 'trading') collapse.applyUpgrades(VoidFactory); });
  // finished research can add to the sell multiplier too
  events.api.researched(() => collapse.applyUpgrades(VoidFactory));
  // a short notice for level-ups and finished research, on the action bar
  function notice(text) { Utils.runCommand('title @a actionbar {"text":"' + text + '","color":"gold"}'); }
  events.api.levelUp(e => notice(skills.data.skills[e.skill].name + ' level ' + e.level));
  events.api.researched(e => notice('Research finished: ' + e.name));
  events.api.masteryUp(e => notice('Mastery ' + e.level + ': ' + (itemsData.find(i => i.id === e.item) || { name: e.item }).name));

  const NS = 'voidfactoryidle:';
  const FLOOR_Y = 63;
  const ORIGIN = monumentLib.originFor({ x: 0, y: FLOOR_Y, z: 0 });

  global.vfTick = 0;
  global.vfBuiltTiles = 0;
  global.vfSolid = {};

  function give(player, itemId, count) {
    Utils.runCommand('give ' + player.getName().getString() + ' ' + itemId + ' ' + count);
  }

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
    // what the screens need to show states: owned things, locked things, the skills, the Research Points and the current tile price
    const owned = [], locked = [];
    research.nodes.forEach(n => {
      const why = research.blocker(n.id, VoidFactory);
      if (why === 'owned') owned.push(n.id); else if (why === 'locked' || why === 'excluded') locked.push(n.id);
    });
    shop.entries.forEach(e => {
      if (!e.repeatable && VoidFactory.purchases(e.id) > 0) owned.push(e.id);
      else if (!shop.unlocked(e, VoidFactory) || (e.requires && VoidFactory.purchases(e.requires) <= 0)) locked.push(e.id);
    });
    Object.keys(upgradesData).forEach(id => { if (VoidFactory.upgradeLevel(id) >= upgradesData[id].maxLevel) owned.push('upgrade:' + id); });
    return {
      mastery: itemsData.map(i => ({ name: i.name, level: skills.masteryLevel(VoidFactory, i.id) })).filter(m => m.level > 0).sort((a, b) => b.level - a.level).slice(0, 4),
      owned: owned.join(','), locked: locked.join(','), rp: VoidFactory.counter('rp'),
      tile: shop.priceOf(shop.byId('platform_tile'), VoidFactory),
      skills: skills.names.map(n => ({ id: n, name: skills.data.skills[n].name, level: skills.level(VoidFactory, n), pct: Math.round(100 * skills.progress(VoidFactory, n)) })),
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

  // ---- manual speed up: right-click a node to bring its harvest closer, crouch and right-click a working machine to push its recipe ahead.
  // Left-click stays for picking blocks up. ----
  function manualClick(event, push) {
    const be = Utils.blockEntity(event.dimension, event.x, event.y, event.z);
    if (!be) return;
    if (push(be)) {
      dirs.world('click', event.x, event.y, event.z, 0.8);
      // a small burst over the block so a click can be seen as well as heard
      try { Utils.spawnParticles(event.dimension, 'minecraft:crit', event.x + 0.5, event.y + 1.1, event.z + 0.5, 8, 0.25, 0.1, 0.25, 0.15, false); } catch (e) { /* no particles */ }
    }
  }
  Object.keys(nodes).forEach(id => {
    BlockEvents.rightClicked(NS + id, event => {
      if (event.itemId !== 'minecraft:air') return;
      event.cancel();
      manualClick(event, be => manual.clickNode(be, global.vfTick || 0, () => Utils.random(), VoidFactory));
    });
  });
  manual.machineIds().forEach(id => {
    BlockEvents.rightClicked(NS + id, event => {
      if (!event.sneaking) return;   // a plain right-click still opens the machine
      event.cancel();
      manualClick(event, be => manual.clickMachine(be, global.vfTick || 0));
    });
  });

  // ---- falling into the void: back to the platform with a Coin penalty ----
  PlayerEvents.tick(event => {
    const p = event.player;
    if (p.getY() > FLOOR_Y - 40) return;
    const name = p.getName().getString();
    VoidFactory.penalize(settings.fallPenaltyPercent);
    Utils.runCommand('tp ' + name + ' 0 ' + (FLOOR_Y + 1) + ' 0');
    // the fall so far must not kill the player on arrival: slow falling cancels the damage and the fall distance
    Utils.runCommand('effect give ' + name + ' minecraft:slow_falling 3 0 true');
  });

  // a player who joins before the platform stands (a new world) or in the void (an old save) starts on the platform, without a penalty
  PlayerEvents.loggedIn(event => {
    const p = event.player;
    if (p.getY() < FLOOR_Y - 2) {
      const name = p.getName().getString();
      Utils.runCommand('tp ' + name + ' 0 ' + (FLOOR_Y + 1) + ' 0');
      Utils.runCommand('effect give ' + name + ' minecraft:slow_falling 3 0 true');
    }
  });
})();

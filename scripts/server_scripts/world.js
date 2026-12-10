// The world: no vanilla recipes or loot, a fixed calm day, the starter platform and the ghost monument, and the chunks that keep the
// factory running kept loaded. Runs on the server when a world loads.
(function () {
  const settings = require('data/settings.json');
  const blocks = require('data/blocks.json').blocks;
  const monument = require('lib/monument');

  const OVERWORLD = 'minecraft:overworld';
  const PLATFORM = 'voidfactoryidle:platform_tile';
  const FLOOR_Y = 63;

  // zero crafting, zero vanilla loot
  ServerEvents.recipes(event => { event.remove({ mod: 'minecraft' }); });
  ServerEvents.lootDrops(event => { if (event.tableMatches('minecraft:*')) event.clear(); });

  // game rules were renamed in 26.x, so each rule is tried under every name it has had; an unknown one is logged, never fatal
  function rule(names, value) {
    for (let i = 0; i < names.length; i++) {
      try { GameRule.set(names[i], value); return true; } catch (e) { /* try the next name */ }
    }
    console.log('Void Factory: no game rule named ' + names.join(' or '));
    return false;
  }

  ServerEvents.loaded(() => {
    console.log('Void Factory: game rules: ' + GameRule.list());
    rule(['advance_time', 'doDaylightCycle'], false);
    rule(['advance_weather', 'doWeatherCycle'], false);
    rule(['spawn_mobs', 'doMobSpawning'], false);
    rule(['show_advancement_messages', 'announceAdvancements'], false);
    rule(['spawn_phantoms', 'doInsomnia'], false);
    rule(['keep_inventory', 'keepInventory'], true);
    Utils.runCommand('time set day');
    Utils.runCommand('setworldspawn 0 ' + (FLOOR_Y + 1) + ' 0');
  });

  // the starter platform: a 5 by 5 floor with a Trade Terminal and a Stone Node touching it, and the ghost monument beside it
  function buildStarter(world) {
    const half = Math.floor(settings.platform.startSize / 2);
    if (world.getBlockId(0, FLOOR_Y, 0) !== PLATFORM) {
      world.fill(-half, FLOOR_Y, -half, half, FLOOR_Y, half, PLATFORM);
      world.setBlock(0, FLOOR_Y + 1, -half, 'voidfactoryidle:trade_terminal[facing=south]');
      world.setBlock(0, FLOOR_Y + 1, -half + 1, 'voidfactoryidle:stone_node');   // touching the terminal: it sells what the node makes from the first second
      console.log('Void Factory: built the starter platform');
    }
    const origin = monument.originFor({ x: 0, y: FLOOR_Y, z: 0 });
    const marker = world.getBlockId(origin.x, origin.y, origin.z);
    if (marker !== 'voidfactoryidle:ghost_foundation' && marker !== 'voidfactoryidle:monument_foundation') {
      monument.build(world, origin, []);
      console.log('Void Factory: placed the ghost monument');
    }
    // keep the platform and the monument loaded so the factory keeps running while players are away from it
    for (let cx = -1; cx <= 1; cx++) {
      for (let cz = -1; cz <= 1; cz++) world.forceLoad(cx, cz, true);
    }
    for (let cx = Math.floor((origin.x - 5) / 16); cx <= Math.floor((origin.x + 5) / 16); cx++) world.forceLoad(cx, 0, true);
  }

  LevelEvents.loaded(event => {
    if (event.dimension !== OVERWORLD || !event.world) return;
    buildStarter(event.world);
    global.vfWorld = event.world;
    global.vfBuiltTiles = 0;
    global.vfSolid = {};
    if (global.voidFactorySyncWorld) global.voidFactorySyncWorld(event.world);
  });

  global.voidFactoryBuildStarter = buildStarter;
})();

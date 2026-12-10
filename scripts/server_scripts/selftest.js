// Headless self test. Runs only when run/modjs/dev.json exists (written by scripts/dev_server_check.sh), prints SELFTEST lines, and stops
// the server. Real players and clicks are not available headless, so the game logic is written as modules that take plain arguments and
// are tested directly here; the world is checked through the same level helper the scripts use.
(function () {
  if (!JsonIO.exists('dev.json')) return;
  const dev = JsonIO.read('dev.json') || {};
  const items = require('data/items.json').items;
  const blocks = require('data/blocks.json').blocks;

  let failures = 0;
  function check(name, ok) {
    if (ok) console.log('SELFTEST PASS ' + name);
    else { failures++; console.log('SELFTEST FAIL ' + name); }
  }

  global.voidFactoryTests = global.voidFactoryTests || [];

  function finish() {
    console.log('SELFTEST DONE failures=' + failures);
    Utils.runAfter(20, () => Utils.runCommand('stop'));
  }

  // real scripted blocks in the real world: a crusher full of rubble hands dust to a belt, the belt to a terminal, and the terminal sells it
  function integration(world) {
    const DIM = 'minecraft:overworld';
    const NS = 'voidfactoryidle:';
    const Y = 70;
    try {
      world.setBlock(5, Y, 9, NS + 'crusher[facing=north]');
      world.setBlock(5, Y, 10, NS + 'conveyor_belt[facing=east]');
      world.setBlock(6, Y, 10, NS + 'trade_terminal[facing=north]');
      const crusher = Utils.blockEntity(DIM, 5, Y, 9);
      check('real blocks: the crusher has a block entity with 2 slots and faces north', !!crusher && crusher.getSize() === 2 && crusher.getFacing() === 'north');
      check('real blocks: the belt faces east and the terminal has 9 slots', Utils.blockEntity(DIM, 5, Y, 10).getFacing() === 'east' && Utils.blockEntity(DIM, 6, Y, 10).getSize() === 9);
      const leftover = crusher.insert(NS + 'rubble', 20);
      check('real blocks: insert puts rubble into the crusher input and not into its output slot', leftover === 0 && crusher.getCount(0) === 20 && crusher.getCount(1) === 0);
      check('real blocks: the crusher input refuses an item it cannot use', crusher.insert(NS + 'stone_dust', 1) === 1);
      const before = Number(VoidFactory.coins());
      Utils.runAfter(560, () => {
        try {
          const after = Number(VoidFactory.coins());
          check('real blocks: dust made by the crusher travelled by belt into the terminal and sold (coins ' + before + ' to ' + after + ')', after > before);
          check('real blocks: the crusher used up rubble (' + crusher.getCount(0) + ' left)', crusher.getCount(0) < 20);
          check('real blocks: the sold coins count as earned', Number(VoidFactory.totalEarned()) >= after - before);
        } catch (e) {
          check('integration check threw: ' + e, false);
        }
        finish();
      });
    } catch (e) {
      check('integration threw: ' + e, false);
      finish();
    }
  }

  LevelEvents.loaded(event => {
    if (event.dimension !== 'minecraft:overworld' || !event.world) return;
    const world = event.world;
    Utils.runAfter(40, () => {
      try {
        check('data: 18 items and 27 blocks loaded', items.length === 18 && blocks.length === 27);
        check('world: platform floor is ours', world.getBlockId(0, 63, 0) === 'voidfactoryidle:platform_tile'
          && world.getBlockId(2, 63, 2) === 'voidfactoryidle:platform_tile' && world.getBlockId(-2, 63, -2) === 'voidfactoryidle:platform_tile');
        const beside = world.getBlockId(3, 63, 0);
        const below = world.getBlockId(0, 62, 0);
        check('world: nothing around the platform (got ' + beside + ' and ' + below + ')', beside === 'minecraft:air' && below === 'minecraft:air');
        check('world: terminal and stone node stand on the platform', world.getBlockId(0, 64, -2) === 'voidfactoryidle:trade_terminal'
          && world.getBlockId(0, 64, 2) === 'voidfactoryidle:stone_node');
        check('world: ghost foundation, pillar, ring and core are placed', world.getBlockId(12, 63, 0) === 'voidfactoryidle:ghost_foundation'
          && world.getBlockId(16, 64, -4) === 'voidfactoryidle:ghost_pillar' && world.getBlockId(12, 70, -4) === 'voidfactoryidle:ghost_conduit_ring'
          && world.getBlockId(12, 65, 0) === 'voidfactoryidle:ghost_core');
        check('kernel: the VoidFactory global exists', typeof VoidFactory !== 'undefined');
        global.voidFactoryTests.forEach(t => { try { t(check, world); } catch (e) { check('test threw: ' + e, false); } });
      } catch (e) {
        check('self test threw: ' + e, false);
      }
      integration(world);
    });
  });
})();

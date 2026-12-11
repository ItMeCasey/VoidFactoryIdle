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
      // manual speed up: a click pushes a working machine ahead and brings a node's harvest closer, and a second click right away does nothing
      Utils.runAfter(10, () => {
        try {
          const manual = require('lib/manual');
          const tick = (global.vfTick || 0) + 1000;
          const p0 = crusher.getValue('progress');
          check('manual: the crusher is working before the click (progress ' + p0 + ' of ' + crusher.getValue('max') + ')', crusher.getValue('max') > 0);
          const pushed = manual.clickMachine(crusher, tick);
          const p1 = crusher.getValue('progress');
          check('manual: a click pushes the working crusher ahead (' + p0 + ' to ' + p1 + ')', pushed && p1 > p0 && p1 < crusher.getValue('max'));
          check('manual: a second click in the same tick does nothing', manual.clickMachine(crusher, tick) === false && crusher.getValue('progress') === p1);
          world.setBlock(12, Y, 12, NS + 'stone_node');
          const node = Utils.blockEntity(DIM, 12, Y, 12);
          node.setData('readyAt', tick + 30);
          manual.clickNode(node, tick, () => 0.5, VoidFactory);
          const moved = tick + 30 - node.getData('readyAt');
          check('manual: a click brings the node harvest closer (by ' + moved + ' ticks)', moved > 0);
          node.setData('readyAt', tick + 90000);   // left over from an earlier launch (the tick counter restarts at 0)
          check('a node time left over from an earlier launch does not stall the node', require('lib/logistics').nodeReady(node, tick));
        } catch (e) {
          check('manual speed up threw: ' + e, false);
        }
      });
      // a machine hands its output to a belt beside it, not only to the block behind it
      world.setBlock(30, Y, 20, NS + 'crusher[facing=north]');
      world.setBlock(31, Y, 20, NS + 'conveyor_belt[facing=east]');
      const sideCrusher = Utils.blockEntity(DIM, 30, Y, 20);
      sideCrusher.insert(NS + 'rubble', 5);
      Utils.runAfter(240, () => {
        try {
          const sideBelt = Utils.blockEntity(DIM, 31, Y, 20);
          check('a belt at the side of a machine takes its output (belt holds ' + sideBelt.getCount(0) + ' ' + sideBelt.getItemId(0) + '; crusher in ' + sideCrusher.getCount(0) + ', out ' + sideCrusher.getCount(1) + ', progress ' + sideCrusher.getValue('progress') + '/' + sideCrusher.getValue('max') + ', belt block ' + sideBelt.getBlockId() + ' faces ' + sideBelt.getFacing() + ')', sideBelt.getCount(0) > 0);
        } catch (e) { check('side belt check threw: ' + e, false); }
      });
      // belts in and out of the washer and the smelter, as with the crusher: a belt at the side feeds them, a belt behind takes the product
      [['washer', 38, 'iron_dust', 'clean_iron_dust'], ['smelter', 44, 'clean_iron_dust', 'iron_plate']].forEach(row => {
        const mx = row[1];
        world.setBlock(mx, Y, 26, NS + row[0] + '[facing=north]');
        world.setBlock(mx - 1, Y, 26, NS + 'conveyor_belt[facing=east]');
        world.setBlock(mx, Y, 27, NS + 'conveyor_belt[facing=south]');
        const feeder = Utils.blockEntity(DIM, mx - 1, Y, 26);
        const left = feeder.insert(NS + row[2], 4);
        Utils.runAfter(400, () => {
          try {
            const mach = Utils.blockEntity(DIM, mx, Y, 26);
            const out = Utils.blockEntity(DIM, mx, Y, 27);
            check('belts: a belt at the side feeds the ' + row[0] + ' and a belt behind it takes ' + row[3] + ' (left over ' + left + '; belt behind holds ' + out.getCount(0) + ' ' + out.getItemId(0)
              + '; machine in ' + mach.getCount(0) + ' ' + mach.getItemId(0) + ', out ' + mach.getCount(1) + ' ' + mach.getItemId(1) + ', progress ' + mach.getValue('progress') + '/' + mach.getValue('max') + ')',
              out.getCount(0) > 0 && out.getItemId(0) === NS + row[3]);
          } catch (e) { check(row[0] + ' belt check threw: ' + e, false); }
        });
      });
      // idle play: the starter Stone Node touches the starter terminal, so Coins arrive with nobody doing anything (the crusher line needs longer)
      const earned0 = Number(VoidFactory.totalEarned());
      Utils.runAfter(35, () => check('idle: the starter node sold into the terminal on its own (earned ' + earned0 + ' to ' + VoidFactory.totalEarned() + ')',
        Number(VoidFactory.totalEarned()) > earned0));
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
        integration2(world);
      });
    } catch (e) {
      check('integration threw: ' + e, false);
      finish();
    }
  }

  // expansion, the monument turning solid, and Void Collapse, driven through the kernel like real play does
  function integration2(world) {
    const NS = 'voidfactoryidle:';
    const expansion = require('lib/expansion');
    const monument = require('data/monument.json');
    const shop = require('lib/shop');
    try {
      VoidFactory.addCoins('100000000');
      for (let n = 0; n < 3; n++) VoidFactory.buyEntry('platform_tile', expansion.cost(n), '', true);
      monument.sections.forEach(s => {
        VoidFactory.buyEntry('monument_' + s.id, String(shop.byId('monument_' + s.id).cost), shop.byId('monument_' + s.id).requires || '', false);
        s.quota.forEach(q => VoidFactory.addMonumentProgress(s.id + '/' + q.id, String(q.count)));
      });
      check('kernel: three tiles and four sections were bought', VoidFactory.purchases('platform_tile') === 3 && VoidFactory.purchases('monument_core') === 1);
    } catch (e) {
      check('integration2 setup threw: ' + e, false);
      finish();
      return;
    }
    Utils.runAfter(60, () => {
      try {
        const c1 = expansion.tileCentre(1), c3 = expansion.tileCentre(3);
        check('expansion: bought tiles appear in the world', world.getBlockId(c1.x, 63, c1.z) === NS + 'platform_tile' && world.getBlockId(c3.x + 2, 63, c3.z - 2) === NS + 'platform_tile');
        check('monument: finished sections turned solid', world.getBlockId(12, 63, 0) === NS + 'monument_foundation' && world.getBlockId(16, 64, -4) === NS + 'monument_pillar'
          && world.getBlockId(12, 70, -4) === NS + 'monument_conduit_ring' && world.getBlockId(12, 65, 0) === NS + 'monument_core');
        check('collapse: the Void Harvester appears when the monument is whole', world.getBlockId(0, 64, 0) === NS + 'void_harvester');
        const coinsBefore = VoidFactory.coins();
        const shards = global.voidFactoryCollapse(world);
        check('collapse: it awards Astral Shards (' + shards + ')', shards >= 5 && Number(VoidFactory.astralShards()) === shards);
        check('collapse: Coins and purchases reset, shards stay', VoidFactory.coins() === '0' && VoidFactory.purchases('platform_tile') === 0 && VoidFactory.purchases('monument_core') === 0);
        check('collapse: the built tiles are gone and the starter platform is back', world.getBlockId(c1.x, 63, c1.z) === 'minecraft:air' && world.getBlockId(0, 63, 0) === NS + 'platform_tile'
          && world.getBlockId(0, 64, -2) === NS + 'trade_terminal');
        check('collapse: the monument is ghost again', world.getBlockId(12, 63, 0) === NS + 'ghost_foundation' && world.getBlockId(12, 65, 0) === NS + 'ghost_core'
          && world.getBlockId(12, 70, -4) === NS + 'ghost_conduit_ring');
        check('collapse: the real crusher chain from before is gone too', world.getBlockId(5, 70, 9) === 'minecraft:air');
        VoidFactory.setSellMultiplierBp(10000);
      } catch (e) {
        check('integration2 threw: ' + e, false);
      }
      finish();
    });
  }

  LevelEvents.loaded(event => {
    if (event.dimension !== 'minecraft:overworld' || !event.world) return;
    const world = event.world;
    Utils.runAfter(40, () => {
      try {
        check('data: 46 items and 65 blocks loaded', items.length === 46 && blocks.length === 65);
        check('world: platform floor is ours', world.getBlockId(0, 63, 0) === 'voidfactoryidle:platform_tile'
          && world.getBlockId(2, 63, 2) === 'voidfactoryidle:platform_tile' && world.getBlockId(-2, 63, -2) === 'voidfactoryidle:platform_tile');
        const beside = world.getBlockId(3, 63, 0);
        const below = world.getBlockId(0, 62, 0);
        check('world: nothing around the platform (got ' + beside + ' and ' + below + ')', beside === 'minecraft:air' && below === 'minecraft:air');
        check('world: terminal and stone node stand on the platform', world.getBlockId(0, 64, -2) === 'voidfactoryidle:trade_terminal'
          && world.getBlockId(0, 64, -1) === 'voidfactoryidle:stone_node');
        check('world: ghost foundation, pillar, ring and core are placed', world.getBlockId(12, 63, 0) === 'voidfactoryidle:ghost_foundation'
          && world.getBlockId(16, 64, -4) === 'voidfactoryidle:ghost_pillar' && world.getBlockId(12, 70, -4) === 'voidfactoryidle:ghost_conduit_ring'
          && world.getBlockId(12, 65, 0) === 'voidfactoryidle:ghost_core');
        check('kernel: the VoidFactory global exists', typeof VoidFactory !== 'undefined');
        const Registries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries');
        const Identifier = Java.loadClass('net.minecraft.resources.Identifier');
        const has = id => Registries.ITEM.getOptional(Identifier.parse(id)).isPresent();
        const missing = items.filter(i => !has(i.id)).map(i => i.id);
        check('registry: all 46 items exist (missing: ' + missing.join(', ') + ')', missing.length === 0);
        const blockMissing = blocks.filter(b => b.kind !== 'ghost' && b.kind !== 'collapse' && !b.variantOf && b.kind !== 'part' && !has(b.id)).map(b => b.id);
        check('registry: every block that has an item exists as one (missing: ' + blockMissing.join(', ') + ')', blockMissing.length === 0);
        const noItem = blocks.filter(b => (b.kind === 'ghost' || b.kind === 'collapse' || b.kind === 'part' || b.variantOf) && has(b.id)).map(b => b.id);
        check('registry: ghost blocks, the Void Harvester and the belt shapes have no item (found: ' + noItem.join(', ') + ')', noItem.length === 0);
        try {
          const all = Utils.server.getRecipeManager().getRecipes();
          const ids = [];
          all.forEach(r => ids.push(String(r.id())));
          check('zero crafting: no recipe at all is left (left: ' + ids.join(', ') + ')', ids.length === 0);
        } catch (e) { check('zero crafting: could not read the recipes: ' + e, false); }
        global.voidFactoryTests.forEach(t => { try { t(check, world); } catch (e) { check('test threw: ' + e, false); } });
      } catch (e) {
        check('self test threw: ' + e, false);
      }
      integration(world);
    });
  });
})();

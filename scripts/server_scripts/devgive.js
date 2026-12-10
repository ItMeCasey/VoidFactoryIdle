// Development only: when run/modjs/dev_give.json exists, a player who joins gets a few of our items so the hotbar and the inventory screen
// have something in them for screenshots. Does nothing for players.
(function () {
  if (!JsonIO.exists('dev_give.json')) return;
  PlayerEvents.loggedIn(event => {
    const name = event.player.getName().getString();
    const give = [
      ['voidfactoryidle:rubble', 48], ['voidfactoryidle:iron_chunk', 17], ['voidfactoryidle:copper_chunk', 9],
      ['voidfactoryidle:crystal_shard', 5], ['voidfactoryidle:stone_node', 3], ['voidfactoryidle:trade_terminal', 1],
      ['voidfactoryidle:sand_pile', 64], ['voidfactoryidle:ember_dust', 12], ['voidfactoryidle:stone_dust', 30],
      ['voidfactoryidle:iron_dust', 7], ['voidfactoryidle:copper_dust', 22]
    ];
    give.forEach(g => event.runCommand('give ' + name + ' ' + g[0] + ' ' + g[1]));
    VoidFactory.addCoins('5000');
    VoidFactory.addCounter('rp', '300');
    VoidFactory.setUpgradeLevel('research_ind_alloys', 1);   // so the Alloy Furnace is unlocked and the Press is still locked
    ['harvesting:1500', 'refining:900', 'logistics:400', 'trading:2600'].forEach(x => VoidFactory.addCounter('xp_' + x.split(':')[0], x.split(':')[1]));
    event.runCommand('setblock 1 64 0 voidfactoryidle:crusher');
    event.runCommand('setblock 1 64 1 voidfactoryidle:alloy_furnace');
    event.runCommand('setblock 2 64 1 voidfactoryidle:assembler');
    event.runCommand('setblock 0 64 1 voidfactoryidle:research_lab');
    // a showroom of every machine in a row north of the platform, fronts toward the spawn, each one fed so it is working
    const row = [['crusher', -10, [['rubble', 60]]], ['washer', -8, [['iron_dust', 40]]], ['smelter', -6, [['clean_iron_dust', 40]]],
      ['infuser', -4, [['crystal_dust', 30], ['ember_dust', 30]]], ['alloy_furnace', -2, [['copper_plate', 30], ['tin_plate', 20]]],
      ['press', 0, [['iron_plate', 40]]], ['assembler', 2, [['iron_gear', 20], ['steel_beam', 20], ['lens', 20]]],
      ['void_reactor', 4, [['void_dust', 30], ['ember_alloy', 15]]], ['centrifuge', 6, [['iron_dust', 60]]], ['research_lab', 8, []], ['trade_terminal', 10, []]];
    row.forEach(m => event.runCommand('setblock ' + m[1] + ' 64 -6 voidfactoryidle:' + m[0] + '[facing=south]'));
    Utils.runAfter(60, () => row.forEach(m => {
      const be = Utils.blockEntity('minecraft:overworld', m[1], 64, -6);
      if (be) m[2].forEach(i => be.insert('voidfactoryidle:' + i[0], i[1]));
    }));
    // belts in the open past the south edge of the platform, to look at them: a line that turns right and runs south, a line that turns
    // left and runs north, a splitter with its outputs, and a merger with its inputs. Every belt is placed as the plain belt; the belts
    // change their own shape from what is next to them.
    const belt = (x, z, facing, id) => event.runCommand('setblock ' + x + ' 64 ' + z + ' voidfactoryidle:' + (id || 'conveyor_belt') + '[facing=' + facing + ']');
    [[-2, 5, 'east'], [-1, 5, 'east'], [0, 5, 'east'], [1, 5, 'south'], [1, 6, 'south'], [1, 7, 'south']].forEach(c => belt(c[0], c[1], c[2]));
    [[-2, 11, 'east'], [-1, 11, 'east'], [0, 11, 'east'], [1, 11, 'north'], [1, 10, 'north'], [1, 9, 'north']].forEach(c => belt(c[0], c[1], c[2]));
    belt(3, 5, 'east'); belt(4, 5, 'east', 'splitter'); belt(4, 4, 'north'); belt(4, 6, 'south');
    belt(3, 11, 'east'); belt(4, 11, 'east', 'merger'); belt(4, 10, 'south'); belt(4, 12, 'north'); belt(5, 11, 'east');
  });
})();

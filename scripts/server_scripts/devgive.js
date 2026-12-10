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
    event.runCommand('setblock 2 64 0 voidfactoryidle:centrifuge');
    ['rubble:80', 'iron_dust:40', 'silver_dust:30'].forEach(x => VoidFactory.addCounter('sold_' + x.split(':')[0], String(Number(x.split(':')[1]) * 10)));   // some Mastery to show
  });
})();

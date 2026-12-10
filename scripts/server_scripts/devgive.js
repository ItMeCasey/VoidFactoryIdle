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
    event.runCommand('setblock 1 64 0 voidfactoryidle:crusher');
  });
})();

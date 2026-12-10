// The creative tab of the game, and removing everything that is not ours from the creative inventory.
// Needs the voidfactory-hooks changes in ModJS (CreativeTab remove and removeAll); NOT RUN YET.
(function () {
const data = require('data/items.json');

StartupEvents.registry('creative_tab', event => {
  event.create('voidfactoryidle:main').displayName('Void Factory: Idle').icon('voidfactoryidle:iron_plate');
});

// the helper items Unify registers as modjs:<...> only exist to supply textures: keep them out of every tab
const helperIds = data.items.map(item => 'modjs:' + (function (a) {
  switch (a.kind) {
    case 'raw': return 'raw_' + a.material;
    case 'crushed': return 'crushed_' + a.material;
    case 'gem': return a.material + '_gem';
    default: return a.material + '_' + a.kind;
  }
})(item.art));

['minecraft:building_blocks', 'minecraft:ingredients', 'minecraft:natural_blocks', 'minecraft:functional_blocks',
 'minecraft:tools_and_utilities', 'minecraft:combat', 'minecraft:food_and_drinks', 'minecraft:redstone_blocks',
 'minecraft:colored_blocks', 'minecraft:spawn_eggs'].forEach(tab => {
  StartupEvents.modifyCreativeTab(tab, event => { event.removeAll(); });
});
StartupEvents.modifyCreativeTab('voidfactoryidle:main', event => { event.remove.apply(event, helperIds); });
})();

// Registers every item of the game in our namespace, with art that ModJS's Unify generates from the game's own textures
// (an ingot from the iron ingot, dust from gunpowder, a shard from the amethyst shard...), tinted per material.
//
// Unify itself registers its items as modjs:<material>_<kind>. We ask it for exactly the (material, kind) pairs our items need, then
// register our own voidfactoryidle:<id> items and point each at the texture Unify made. The modjs: duplicates stay out of every
// creative tab (see creative_tabs.js).
//
// Data: data/items.json is copied next to this folder by scripts/sync_data.py. NOT RUN YET: ModJS is not set up for a game run.

(function () {
const data = require('data/items.json');

const NAMESPACE = 'voidfactoryidle';
const UNIFY = 'modjs';

// the id Unify gives an entry, by kind (see UnifyMaterials: raw_ and crushed_ are prefixes, the rest are suffixes)
function unifyId(material, kind) {
  switch (kind) {
    case 'raw': return 'raw_' + material;
    case 'crushed': return 'crushed_' + material;
    case 'gem': return material + '_gem';
    default: return material + '_' + kind;
  }
}

const colors = {};
Object.keys(data.colors).forEach(m => { colors[m] = parseInt(data.colors[m].slice(1), 16); });
Unify.colors(colors);

// one Unify call per material, with only the kinds we use. The materials are named so that no id collides with a vanilla item
// (iron_chunk and copper_chunk, not iron and copper, for the raw kind): Unify would otherwise add recipes that convert vanilla items.
const kindsByMaterial = {};
data.items.forEach(item => {
  const m = item.art.material;
  (kindsByMaterial[m] = kindsByMaterial[m] || new Set()).add(item.art.kind);
});
Object.keys(kindsByMaterial).forEach(m => {
  Unify.materials({ materials: [m], kinds: Array.from(kindsByMaterial[m]) });
});

StartupEvents.registry('item', event => {
  event.namespace(NAMESPACE);
  data.items.forEach(item => {
    const path = item.id.split(':')[1];
    event.create(path)
      .displayName(item.name)
      .tab(NAMESPACE + ':main')
      .texture(UNIFY + ':item/' + unifyId(item.art.material, item.art.kind));
  });
});
})();

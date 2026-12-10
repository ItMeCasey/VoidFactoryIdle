// Registers every block of the game in our namespace with the textures in assets/voidfactoryidle/textures/block.
// Behavior (nodes that regenerate, machines that process, belts that move items) comes in the server scripts and later steps; this file
// only creates the blocks, their faces and their names. Data: data/blocks.json (copied here by scripts/sync_data.py). NOT RUN YET.

(function () {
const blocks = require('data/blocks.json').blocks;
const NAMESPACE = 'voidfactoryidle';

StartupEvents.registry('block', event => {
  event.namespace(NAMESPACE);
  blocks.forEach(block => {
    const path = block.id.split(':')[1];
    const b = event.create(path).displayName(block.name).tab(NAMESPACE + ':main').model(block.model).textures(block.textures);
    if (block.noOcclusion) b.noOcclusion();
    if (block.noCollision) b.noCollision();
    if (block.renderType) b.renderType(block.renderType);
    if (block.kind === 'ghost') {
      // the unbuilt monument: see-through, walk-through, placed and removed by the monument script, never an item
      b.hardness(-1).resistance(3600000).dropsNothing().noItem();
    } else if (block.kind === 'node') {
      b.hardness(-1).resistance(3600000).dropsNothing();   // indestructible: nodes are harvested by clicking, never broken
    } else if (block.kind === 'platform' || block.kind === 'monument') {
      b.hardness(-1).resistance(3600000);
    } else {
      b.hardness(3).resistance(6);
    }
  });
});
})();

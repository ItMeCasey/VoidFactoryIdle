// Belts, splitters, auto-harvesters, monument ports and the terminal. All of them are scripted blocks with an inventory; items move by
// calling insert on the next block. `kernel` is the run state (pass a fake in tests).
// A module (lib/): loaded with require('lib/logistics').
const dirs = require('lib/dirs');
const events = require('lib/events');
const nodes = require('data/nodes.json').nodes;
const monument = require('data/monument.json');
const AIR = 'minecraft:air';

// items a belt may carry per move: one, plus one per Belt Speed level
exports.batch = function (kernel) { return 1 + (kernel ? kernel.upgradeLevel('belt_speed') : 0); };

// moves up to `batch` items out of slot 0 into the block in direction d; returns how many moved
function push(be, slot, d, batch) {
  const count = be.getCount(slot);
  if (count <= 0) return 0;
  const next = dirs.neighbor(be, d);
  if (!next) return 0;
  const take = Math.min(count, batch);
  const left = next.insert(be.getItemId(slot), take);
  const moved = take - left;
  if (moved > 0) be.shrink(slot, moved);
  return moved;
}
exports.push = push;

exports.beltTick = function (be, kernel) {
  return push(be, 0, dirs.facing(be), exports.batch(kernel));
};

// a splitter alternates between its left and its right; when one side is full it uses the other
exports.splitterTick = function (be, kernel) {
  const f = dirs.facing(be);
  const sides = [dirs.left(f), dirs.right(f)];
  const flip = be.getData('flip') === 1 ? 1 : 0;
  let moved = push(be, 0, sides[flip], exports.batch(kernel));
  if (moved === 0) moved = push(be, 0, sides[1 - flip], exports.batch(kernel));
  if (moved > 0) be.setData('flip', 1 - flip);
  return moved;
};

// weighted pick from a node's yield table; rnd() is a function returning a number in [0, 1)
exports.roll = function (nodeId, rnd) {
  const node = nodes[nodeId];
  let total = 0;
  node.yield.forEach(y => { total += y.weight; });
  let pick = rnd() * total;
  for (let i = 0; i < node.yield.length; i++) {
    pick -= node.yield[i].weight;
    if (pick < 0) return { id: node.yield[i].id, count: node.yield[i].count };
  }
  const last = node.yield[node.yield.length - 1];
  return { id: last.id, count: last.count };
};

exports.nodeIdOf = function (blockId) {
  const path = blockId.split(':')[1];
  return nodes[path] ? path : null;
};

// a node is ready when the game time has passed the time stored in it; harvesting sets the next time
exports.nodeReady = function (nodeEntity, now) {
  const t = nodeEntity.getData('readyAt');
  return t === null || t === undefined || now >= t;
};
exports.nodeHarvested = function (nodeEntity, now, speedFactor) {
  const id = exports.nodeIdOf(nodeEntity.getBlockId());
  nodeEntity.setData('readyAt', now + Math.max(1, Math.round(nodes[id].regenTicks * (speedFactor || 1))));
};

// an Auto-Harvester takes from every ready node next to it into its output slot (slot 0, an output slot), then pushes it out the back
exports.harvesterTick = function (be, now, rnd, kernel) {
  dirs.HORIZONTAL.forEach(d => {
    const n = dirs.neighbor(be, d);
    if (!n) return;
    const id = exports.nodeIdOf(n.getBlockId());
    if (!id || !exports.nodeReady(n, now)) return;
    const have = be.getCount(0);
    const got = exports.roll(id, rnd);
    if (have > 0 && be.getItemId(0) !== got.id) return;
    if (have + got.count > 64) return;
    be.setItem(0, got.id, have + got.count);
    exports.nodeHarvested(n, now, 1);
  });
  const count = be.getCount(0);
  if (count <= 0) return 0;
  const id = be.getItemId(0);
  const next = dirs.neighbor(be, dirs.opposite(dirs.facing(be)));
  if (next) {
    const left = next.insert(id, count);
    if (left < count) be.shrink(0, count - left);
    return count - left;
  }
  if (kernel && kernel.upgradeLevel('wireless_relay') > 0) {
    events.sellItem(kernel, id, count);
    be.shrink(0, count);
    return count;
  }
  return 0;
};

// the terminal sells everything in its slots at once
exports.terminalTick = function (be, kernel, onSold) {
  let sold = 0;
  for (let i = 0; i < be.getSize(); i++) {
    let count = be.getCount(i);
    if (count <= 0) continue;
    if (events.sellItem(kernel, be.getItemId(i), count) !== '0') { be.shrink(i, count); sold += count; }
  }
  if (sold > 0 && onSold) onSold(sold);
  return sold;
};

// ---- the monument ----
function quotaFactor(kernel) { return 1 + kernel.upgradeLevel('new_game_plus') * 0.5; }
exports.quotaOf = function (section, item, kernel) {
  let base = 0;
  section.quota.forEach(q => { if (q.id === item) base = q.count; });
  return Math.ceil(base * quotaFactor(kernel));
};
exports.progressKey = function (sectionId, item) { return sectionId + '/' + item; };
exports.progressOf = function (section, item, kernel) { return Number(kernel.monumentProgress(exports.progressKey(section.id, item))); };

exports.sectionUnlocked = function (section, kernel) { return kernel.purchases('monument_' + section.id) > 0; };
exports.sectionComplete = function (section, kernel) {
  for (let i = 0; i < section.quota.length; i++) {
    let item = section.quota[i].id;
    if (exports.progressOf(section, item, kernel) < exports.quotaOf(section, item, kernel)) return false;
  }
  return true;
};

// a port takes every item a bought, unfinished section still needs; the rest stays in the port
exports.portTick = function (be, kernel) {
  let delivered = 0;
  for (let slot = 0; slot < be.getSize(); slot++) {
    let count = be.getCount(slot);
    if (count <= 0) continue;
    let item = be.getItemId(slot);
    for (let s = 0; s < monument.sections.length; s++) {
      let section = monument.sections[s];
      if (!exports.sectionUnlocked(section, kernel) || exports.sectionComplete(section, kernel)) continue;
      let need = exports.quotaOf(section, item, kernel) - exports.progressOf(section, item, kernel);
      if (need <= 0) continue;
      let take = Math.min(be.getCount(slot), need);
      if (take > 0) {
        kernel.addMonumentProgress(exports.progressKey(section.id, item), String(take));
        be.shrink(slot, take);
        delivered += take;
      }
    }
  }
  return delivered;
};

exports.completedSections = function (kernel) {
  const done = [];
  monument.sections.forEach(s => { if (exports.sectionUnlocked(s, kernel) && exports.sectionComplete(s, kernel)) done.push(s.id); });
  return done;
};

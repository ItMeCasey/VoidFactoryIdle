// Belts, splitters, auto-harvesters, monument ports and the terminal. All of them are scripted blocks with an inventory; items move by
// calling insert on the next block. `kernel` is the run state (pass a fake in tests).
// A module (lib/): loaded with require('lib/logistics').
const dirs = require('lib/dirs');
const events = require('lib/events');
const skills = require('lib/skills');
const nodes = require('data/nodes.json').nodes;
const monument = require('data/monument.json');
const AIR = 'minecraft:air';

// items a belt may carry per move: one, plus one per Belt Speed level, plus one per ten Logistics levels
exports.batch = function (kernel) { return 1 + (kernel ? kernel.upgradeLevel('belt_speed') + skills.extraBatch(kernel) : 0); };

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

// ---- belt shapes: a belt turns corners and joins a line by changing into one of its variant blocks (conveyor_belt, _f, _b, _bf, _cl, _cr) ----
function pathOf(id) { return String(id).split(':')[1] || ''; }
function isBelt(id) { return pathOf(id).indexOf('conveyor_belt') === 0; }
// whether the neighbor n sends its items toward the direction `toward` (the way from n to the block being looked at)
function feeds(n, toward) {
  if (!n) return false;
  const id = n.getBlockId(), f = dirs.facing(n);
  if (isBelt(id) || pathOf(id) === 'merger') return f === toward;
  if (pathOf(id) === 'splitter') return dirs.left(f) === toward || dirs.right(f) === toward;
  return false;
}
function accepts(n, myFacing) {
  if (!n) return false;
  const id = n.getBlockId();
  if (pathOf(id) === 'splitter') return true;
  return (isBelt(id) || pathOf(id) === 'merger') && dirs.facing(n) !== dirs.opposite(myFacing);   // not a belt facing straight at this one
}

// the block this belt should be: a curve when it is fed from one side and not from behind, otherwise straight, with no roller at an end
// that joins another belt (b: fed from behind, f: feeds a belt in front)
exports.beltShape = function (be) {
  const f = dirs.facing(be);
  const backFeeds = feeds(dirs.neighbor(be, dirs.opposite(f)), f);
  const leftFeeds = feeds(dirs.neighbor(be, dirs.left(f)), dirs.right(f));
  const rightFeeds = feeds(dirs.neighbor(be, dirs.right(f)), dirs.left(f));
  if (!backFeeds && leftFeeds && !rightFeeds) return 'conveyor_belt_cl';
  if (!backFeeds && rightFeeds && !leftFeeds) return 'conveyor_belt_cr';
  const suffix = (backFeeds ? 'b' : '') + (accepts(dirs.neighbor(be, f), f) ? 'f' : '');
  return 'conveyor_belt' + (suffix ? '_' + suffix : '');
};

// swaps the block for the shape it should be, keeping the item it carries; returns true when it changed
exports.reshape = function (be) {
  if (typeof Utils === 'undefined' || typeof be.getDimension !== 'function') return false;
  const want = 'voidfactoryidle:' + exports.beltShape(be);
  if (be.getBlockId() === want) return false;
  const item = be.getItemId(0), count = be.getCount(0);
  const dim = be.getDimension(), x = be.getX(), y = be.getY(), z = be.getZ();
  Utils.runCommand('execute in ' + dim + ' run setblock ' + x + ' ' + y + ' ' + z + ' ' + want + '[facing=' + dirs.facing(be) + ']');
  if (count > 0) {
    const fresh = Utils.blockEntity(dim, x, y, z);
    if (fresh) fresh.setItem(0, item, count);
  }
  return true;
};

exports.beltTick = function (be, kernel) {
  const moved = push(be, 0, dirs.facing(be), exports.batch(kernel));
  if (moved > 0) skills.moved(kernel, moved);
  if (isBelt(be.getBlockId())) exports.reshape(be);
  return moved;
};

// a splitter alternates between its left and its right; when one side is full it uses the other
exports.splitterTick = function (be, kernel) {
  const f = dirs.facing(be);
  const sides = [dirs.left(f), dirs.right(f)];
  const flip = be.getData('flip') === 1 ? 1 : 0;
  let moved = push(be, 0, sides[flip], exports.batch(kernel));
  if (moved === 0) moved = push(be, 0, sides[1 - flip], exports.batch(kernel));
  if (moved > 0) { be.setData('flip', 1 - flip); skills.moved(kernel, moved); }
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
// The tick counter restarts at 0 with every launch while a node keeps its time in the save, so a time further ahead than the node's own regrow time
// can only be left over from an earlier launch: the node is ready.
exports.nodeReady = function (nodeEntity, now) {
  const t = Number(nodeEntity.getData('readyAt'));
  if (nodeEntity.getData('readyAt') === null || nodeEntity.getData('readyAt') === undefined || isNaN(t)) return true;
  const id = exports.nodeIdOf(nodeEntity.getBlockId());
  const longest = id ? nodes[id].regenTicks : 0;
  return now >= t || t - now > longest + 40;
};
exports.nodeHarvested = function (nodeEntity, now, speedFactor) {
  const id = exports.nodeIdOf(nodeEntity.getBlockId());
  nodeEntity.setData('readyAt', now + Math.max(1, Math.round(nodes[id].regenTicks * (speedFactor || 1))));
};

// A node harvests itself when it is ready: what it makes goes into the first block next to it that takes it (a belt, a machine, the
// terminal, a monument port). With nothing next to it that takes the item, the Wireless Relay upgrade sells it on the spot; without that the
// node waits, ready, until something does. Returns how many items it made (0 when it did nothing).
exports.nodeTick = function (be, now, rnd, kernel) {
  const id = exports.nodeIdOf(be.getBlockId());
  if (!id || !exports.nodeReady(be, now)) return 0;
  const got = exports.roll(id, rnd);
  if (rnd() < skills.doubleChance(kernel)) got.count *= 2;   // Harvesting: a chance of a double yield
  let taken = 0;
  // forEach, not a for loop with continue: Rhino 1.7.15 stops such a loop after its first pass
  dirs.HORIZONTAL.forEach(d => {
    if (taken > 0) return;
    const next = dirs.neighbor(be, d);
    if (!next) return;
    const left = next.insert(got.id, got.count);
    if (left < got.count) taken = got.count - left;
  });
  if (taken === 0 && kernel && kernel.upgradeLevel('wireless_relay') > 0 && skills.sell(kernel, got.id, got.count) !== '0') taken = got.count;
  if (taken === 0) return 0;
  dirs.at(be, 'harvest', 0.7, 0.85 + 0.05 * (nodes[id].tier || 1));
  exports.nodeHarvested(be, now, skills.regenFactor(kernel));
  skills.harvested(kernel, nodes[id].tier || 1, taken);
  return taken;
};

// the terminal sells everything in its slots at once
exports.terminalTick = function (be, kernel, onSold) {
  let sold = 0;
  for (let i = 0; i < be.getSize(); i++) {
    let count = be.getCount(i);
    if (count <= 0) continue;
    if (skills.sell(kernel, be.getItemId(i), count) !== '0') { be.shrink(i, count); sold += count; }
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

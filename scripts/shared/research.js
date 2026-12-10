// Research: a tree of permanent upgrades bought with Research Points (RP). The Research Lab turns items into RP (data: research.json
// "sources"); RP and the finished research are kept through a Void Collapse (RP is the kernel counter `rp`, a finished research is the
// upgrade level `research_<id>` = 1). A node can need other research, can exclude another (a real choice), unlocks a shop entry, or adds to
// effects that the rest of the game sums up with research.sum(kernel, key). A module (lib/): loaded with require('lib/research').
const data = require('data/research.json');
const events = require('lib/events');

exports.nodes = data.nodes;
exports.branches = data.branches;
exports.byId = function (id) { return data.nodes.find(n => n.id === id) || null; };

function level(kernel, id) { return kernel && kernel.upgradeLevel ? kernel.upgradeLevel('research_' + id) : 0; }
exports.owned = function (kernel, id) { return level(kernel, id) > 0; };

// ---- effects, summed over the owned research and cached for one second (they are read by every machine tick) ----
let cache = { at: -1, sums: null, kernel: null };
exports.sum = function (kernel, key) {
  const now = global.vfTick;
  if (!(cache.kernel === kernel && cache.sums && now !== undefined && now - cache.at < 20 && now >= cache.at)) {
    const sums = {};
    data.nodes.forEach(n => {
      if (!n.effects || !exports.owned(kernel, n.id)) return;
      Object.keys(n.effects).forEach(k => { sums[k] = (sums[k] || 0) + n.effects[k]; });
    });
    cache = { at: now === undefined ? -1 : now, sums: sums, kernel: kernel };
  }
  return cache.sums[key] || 0;
};
exports.resetCache = function () { cache = { at: -1, sums: null, kernel: null }; };

// ---- buying ----
exports.points = function (kernel) { return kernel && kernel.counter ? Number(kernel.counter('rp')) : 0; };

// why a node cannot be bought now: 'owned', 'locked' (needs other research), 'excluded' (a rival was chosen), 'poor', or null when it can
exports.blocker = function (id, kernel) {
  const n = exports.byId(id);
  if (!n) return 'unknown';
  if (exports.owned(kernel, id)) return 'owned';
  if ((n.requires || []).some(r => !exports.owned(kernel, r))) return 'locked';
  if ((n.exclusive || []).some(r => exports.owned(kernel, r))) return 'excluded';
  if (exports.points(kernel) < n.cost) return 'poor';
  return null;
};

exports.buy = function (id, kernel) {
  if (exports.blocker(id, kernel) !== null) return false;
  const n = exports.byId(id);
  if (!kernel.trySpendCounter('rp', String(n.cost))) return false;
  kernel.setUpgradeLevel('research_' + id, 1);
  exports.resetCache();
  events.emit('researched', { id: id, name: n.name, cost: n.cost });
  return true;
};

// ---- the Research Lab: items in its slot become Research Points, a few per step ----
exports.sourceValue = function (itemId) { return data.sources[itemId] || 0; };
exports.sourceIds = function () { return Object.keys(data.sources); };

exports.labTick = function (be, kernel) {
  const count = be.getCount(0);
  if (count <= 0) return 0;
  const per = exports.sourceValue(be.getItemId(0));
  if (per <= 0) return 0;
  const take = Math.min(count, data.labBatch);
  kernel.addCounter('rp', String(take * per));
  be.shrink(0, take);
  return take * per;
};

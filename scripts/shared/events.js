// VoidFactoryEvents: what other scripts (another pack, a script in the game folder) can listen to.
//   VoidFactoryEvents.sold(e => ...)              e.item, e.count, e.coins (text, after the sell multiplier)
//   VoidFactoryEvents.purchased(e => ...)         e.id, e.cost (text), e.count (how many were bought in all)
//   VoidFactoryEvents.sectionCompleted(e => ...)  e.id (the monument section that just turned solid)
//   VoidFactoryEvents.collapsed(e => ...)         e.shards (awarded), e.earned (text, the run's lifetime Coins)
//   VoidFactoryEvents.masteryUp(e => ...)         e.item, e.level (an item's Mastery level, from how many of it were sold)
//   VoidFactoryEvents.researched(e => ...)        e.id, e.name, e.cost (RP) of the research just finished
//   VoidFactoryEvents.levelUp(e => ...)           e.skill (harvesting, refining, logistics or trading), e.level (the level just reached)
// The game scripts emit them where the run changes; a handler that throws is logged and the game carries on. Handlers are cleared when
// the game's server script reloads, so a reload never registers one twice. A module (lib/): loaded with require('lib/events').
const NAMES = ['sold', 'purchased', 'sectionCompleted', 'collapsed', 'levelUp', 'researched', 'masteryUp'];
const store = global.vfEventHandlers = global.vfEventHandlers || {};
NAMES.forEach(n => { if (!store[n]) store[n] = []; });

exports.names = NAMES;
exports.reset = function () { NAMES.forEach(n => { store[n] = []; }); };

// the object scripts call: VoidFactoryEvents.sold(handler)
exports.api = {};
NAMES.forEach(name => {
  exports.api[name] = function (handler) {
    if (typeof handler !== 'function') throw new Error('VoidFactoryEvents.' + name + ' needs a function');
    store[name].push(handler);
  };
});

exports.emit = function (name, payload) {
  (store[name] || []).slice().forEach(handler => {
    try { handler(payload); } catch (e) { console.log('Void Factory: a VoidFactoryEvents.' + name + ' handler failed: ' + e); }
  });
};

// kernel.sellItem with the event: returns the Coins credited as text ('0' when nothing sold)
exports.sellItem = function (kernel, item, count) {
  const coins = kernel.sellItem(item, count);
  if (coins !== '0') exports.emit('sold', { item: item, count: count, coins: String(coins) });
  return coins;
};

exports.buyEntry = function (kernel, id, cost, requires, repeatable) {
  const ok = kernel.buyEntry(id, cost, requires, repeatable);
  if (ok) exports.emit('purchased', { id: id, cost: String(cost), count: Number(kernel.purchases(id)) });
  return ok;
};

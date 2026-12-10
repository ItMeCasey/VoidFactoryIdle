// Skills (Melvor style): Harvesting, Refining, Logistics and Trading, levels 1 to 50. Experience comes from running the factory, so it grows
// while idle, and it is kept through a Void Collapse (it lives in the kernel's permanent counters as xp_<skill>). Data: data/skills.json.
// Everything takes a `kernel` argument (the VoidFactory global, or a fake in tests) and copes with a kernel that has no counters.
// A module (lib/): loaded with require('lib/skills').
const data = require('data/skills.json');
const events = require('lib/events');
const research = require('lib/research');

exports.data = data;
exports.names = Object.keys(data.skills);

// total experience needed to reach level n
function threshold(n) { return n <= 1 ? 0 : Math.round(data.xpBase * Math.pow(n - 1, data.xpExponent)); }
exports.threshold = threshold;

exports.levelForXp = function (xp) {
  let level = 1;
  while (level < data.maxLevel && xp >= threshold(level + 1)) level++;
  return level;
};

function counterId(skill) { return 'xp_' + skill; }
exports.xp = function (kernel, skill) { return kernel && kernel.counter ? Number(kernel.counter(counterId(skill))) : 0; };
exports.level = function (kernel, skill) { return exports.levelForXp(exports.xp(kernel, skill)); };

// how far through the current level, 0 to 1 (1 at the top level)
exports.progress = function (kernel, skill) {
  const xp = exports.xp(kernel, skill);
  const level = exports.levelForXp(xp);
  if (level >= data.maxLevel) return 1;
  const from = threshold(level), to = threshold(level + 1);
  return (xp - from) / (to - from);
};

// adds experience; fires VoidFactoryEvents.levelUp for every level gained
exports.addXp = function (kernel, skill, amount) {
  const gained = Math.floor(amount * (1 + research.sum(kernel, 'xpBp') / 10000));   // Apprenticeship adds to every skill
  if (!kernel || !kernel.addCounter || !(gained > 0)) return 0;
  const before = exports.level(kernel, skill);
  kernel.addCounter(counterId(skill), String(gained));
  const after = exports.level(kernel, skill);
  for (let l = before + 1; l <= after; l++) events.emit('levelUp', { skill: skill, level: l });
  return gained;
};

// ---- effects of the levels (level 1 gives no bonus) and of the research (lib/research.js) ----
function bonusLevels(kernel, skill) { return exports.level(kernel, skill) - 1; }

// the share of a node's regrow time that is left: 1 at level 1, never below the floor
exports.regenFactor = function (kernel) {
  const d = data.skills.harvesting;
  return Math.max(d.regenFloorBp / 10000, 1 - (bonusLevels(kernel, 'harvesting') * d.regenReductionBpPerLevel + research.sum(kernel, 'regenBp')) / 10000);
};
exports.doubleChance = function (kernel) { return bonusLevels(kernel, 'harvesting') * data.skills.harvesting.doubleChanceBpPerLevel / 10000; };
exports.machineSpeed = function (kernel) { return Math.max(0.1, 1 + (bonusLevels(kernel, 'refining') * data.skills.refining.speedBpPerLevel + research.sum(kernel, 'machineSpeedBp')) / 10000); };
exports.extraBatch = function (kernel) { return Math.floor(bonusLevels(kernel, 'logistics') / data.skills.logistics.extraBatchEveryLevels) + research.sum(kernel, 'beltBatch'); };
exports.sellBp = function (kernel) { return bonusLevels(kernel, 'trading') * data.skills.trading.sellBpPerLevel; };

// ---- experience sources ----
exports.harvested = function (kernel, tier, count) { exports.addXp(kernel, 'harvesting', count * tier * data.skills.harvesting.xpPerTierItem); };
exports.crafted = function (kernel, ticks) { exports.addXp(kernel, 'refining', data.skills.refining.xpBase + Math.floor(ticks / data.skills.refining.xpPerTicks)); };
exports.moved = function (kernel, count) { exports.addXp(kernel, 'logistics', count * data.skills.logistics.xpPerItem); };

// ---- item mastery: every item gets a level from how many have been sold, and each level pays a little more for that item ----
function masteryId(item) { return 'sold_' + item.split(':').pop(); }
exports.sold = function (kernel, item) { return kernel && kernel.counter ? Number(kernel.counter(masteryId(item))) : 0; };
exports.masteryLevel = function (kernel, item) {
  const m = data.mastery;
  return Math.min(m.maxLevel, Math.floor(Math.sqrt(exports.sold(kernel, item) / m.itemsPerLevelBase)));
};
exports.masteryBonusBp = function (kernel, item) { return exports.masteryLevel(kernel, item) * data.mastery.bpPerLevel; };

// kernel.sellItem with the sold event, the item's Mastery bonus and Trading experience: returns the Coins credited as text ('0' when nothing sold)
exports.sell = function (kernel, item, count) {
  const before = exports.masteryLevel(kernel, item);
  let coins = events.sellItem(kernel, item, count);
  if (coins === '0') return coins;
  const bonus = Math.floor(Number(coins) * before * data.mastery.bpPerLevel / 10000);
  if (bonus > 0 && kernel.addCoins && kernel.addCoins(String(bonus))) coins = String(Number(coins) + bonus);
  exports.addXp(kernel, 'trading', Math.max(1, Math.ceil(Number(coins) / data.skills.trading.coinsPerXp)));
  if (kernel.addCounter) {
    kernel.addCounter(masteryId(item), String(count));
    const after = exports.masteryLevel(kernel, item);
    for (let l = before + 1; l <= after; l++) events.emit('masteryUp', { item: item, level: l });
  }
  return coins;
};

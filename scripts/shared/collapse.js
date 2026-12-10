// Void Collapse and the Astral Shard upgrades. Shards come from the Coins earned in the run; upgrades are bought with shards and last
// across collapses. Data: data/upgrades.json and data/settings.json. A module (lib/): loaded with require('lib/collapse').
const upgrades = require('data/upgrades.json').upgrades;
const settings = require('data/settings.json');
const monument = require('data/monument.json');
const logistics = require('lib/logistics');
const events = require('lib/events');
const skills = require('lib/skills');
const research = require('lib/research');

// shards a collapse would give for these earnings: (earned / divisor) ^ exponent, rounded down, at least 1 once the run is finished
exports.shardsFor = function (totalEarned) {
  const e = Number(totalEarned) / settings.shards.divisorCoins;
  if (!(e > 0)) return 0;
  return Math.max(1, Math.floor(Math.pow(e, settings.shards.exponentBp / 10000)));
};

exports.finished = function (kernel) {
  return logistics.completedSections(kernel).length === monument.sections.length;
};

// level the next purchase of an upgrade would reach, or 0 when it is maxed
exports.nextLevel = function (id, kernel) {
  const u = upgrades[id];
  const lvl = kernel.upgradeLevel(id);
  return lvl >= u.maxLevel ? 0 : lvl + 1;
};
exports.costOf = function (id, kernel) {
  const next = exports.nextLevel(id, kernel);
  return next === 0 ? null : String(upgrades[id].shardCost[next - 1]);
};

// applies what the levels mean to the kernel: the sell multiplier is the Sell Multiplier upgrade plus the Trading skill plus sell research
exports.applyUpgrades = function (kernel) {
  const lvl = kernel.upgradeLevel('sell_multiplier');
  kernel.setSellMultiplierBp(10000 + lvl * upgrades.sell_multiplier.bonusBpPerLevel + skills.sellBp(kernel) + research.sum(kernel, 'sellBp'));
};

exports.buyUpgrade = function (id, kernel) {
  if (!upgrades[id]) return false;
  const cost = exports.costOf(id, kernel);
  if (cost === null || !kernel.trySpendShards(cost)) return false;
  kernel.setUpgradeLevel(id, kernel.upgradeLevel(id) + 1);
  exports.applyUpgrades(kernel);
  return true;
};

// collapse: only when every section is finished. Awards the shards and resets the run in the kernel (Coins, purchases, progress);
// the caller clears and rebuilds the world. Returns the shards awarded, or -1 when the run is not finished.
exports.collapse = function (kernel) {
  if (!exports.finished(kernel)) return -1;
  const earned = kernel.totalEarned();
  const shards = Math.floor(exports.shardsFor(earned) * (1 + research.sum(kernel, 'shardBp') / 10000));
  kernel.collapse(String(shards));
  exports.applyUpgrades(kernel);
  events.emit('collapsed', { shards: shards, earned: String(earned) });
  return shards;
};

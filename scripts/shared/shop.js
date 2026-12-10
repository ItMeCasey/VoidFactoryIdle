// The shop: data/shop.json lists what the Trade Terminal sells. A purchase takes Coins in the kernel, then gives the item to the player or
// runs the entry's effect. `host` supplies the parts that need the real game: give(player, itemId, count). A module (lib/).
const shop = require('data/shop.json').entries;
const expansion = require('lib/expansion');
const events = require('lib/events');
const research = require('lib/research');

exports.entries = shop;
exports.byId = function (id) { return shop.find(e => e.id === id) || null; };

// the price of an entry now (the platform tile gets dearer with every purchase)
exports.priceOf = function (entry, kernel) {
  if (entry.kind === 'expansion') {
    const base = expansion.cost(kernel.purchases('platform_tile'));
    const discount = research.sum(kernel, 'expansionDiscountBp');
    // the discount is skipped for prices beyond what a script number holds exactly, so the text stays a whole number
    return discount > 0 && Number(base) < 9e15 ? String(Math.floor(Number(base) * (10000 - discount) / 10000)) : base;
  }
  return String(entry.cost);
};

// an entry that needs research is locked until that research is finished
exports.unlocked = function (entry, kernel) { return !entry.requiresResearch || research.owned(kernel, entry.requiresResearch); };

exports.canBuy = function (entry, kernel) {
  if (!exports.unlocked(entry, kernel)) return false;
  if (entry.requires && kernel.purchases(entry.requires) <= 0) return false;
  if (!entry.repeatable && kernel.purchases(entry.id) > 0) return false;
  return kernel.hasCoins(exports.priceOf(entry, kernel));
};

// returns true when bought; the player gets the item for item entries
exports.buy = function (id, player, kernel, host) {
  const entry = exports.byId(id);
  if (!entry || !exports.unlocked(entry, kernel)) return false;
  const price = exports.priceOf(entry, kernel);
  if (!events.buyEntry(kernel, entry.id, price, entry.requires || '', !!entry.repeatable)) return false;
  if (entry.kind === 'item' && entry.gives && host && player) host.give(player, entry.gives.id, entry.gives.count);
  return true;
};

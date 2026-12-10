// The shop: data/shop.json lists what the Trade Terminal sells. A purchase takes Coins in the kernel, then gives the item to the player or
// runs the entry's effect. `host` supplies the parts that need the real game: give(player, itemId, count). A module (lib/).
const shop = require('data/shop.json').entries;
const expansion = require('lib/expansion');
const events = require('lib/events');

exports.entries = shop;
exports.byId = function (id) { return shop.find(e => e.id === id) || null; };

// the price of an entry now (the platform tile gets dearer with every purchase)
exports.priceOf = function (entry, kernel) {
  if (entry.kind === 'expansion') return expansion.cost(kernel.purchases('platform_tile'));
  return String(entry.cost);
};

exports.canBuy = function (entry, kernel) {
  if (entry.requires && kernel.purchases(entry.requires) <= 0) return false;
  if (!entry.repeatable && kernel.purchases(entry.id) > 0) return false;
  return kernel.hasCoins(exports.priceOf(entry, kernel));
};

// returns true when bought; the player gets the item for item entries
exports.buy = function (id, player, kernel, host) {
  const entry = exports.byId(id);
  if (!entry) return false;
  const price = exports.priceOf(entry, kernel);
  if (!events.buyEntry(kernel, entry.id, price, entry.requires || '', !!entry.repeatable)) return false;
  if (entry.kind === 'item' && entry.gives && host && player) host.give(player, entry.gives.id, entry.gives.count);
  return true;
};

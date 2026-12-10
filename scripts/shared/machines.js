// Machines (Crusher, Washer, Smelter, Infuser): inputs in the first slots, one output slot last. Recipes are in data/machines.json:
// input i of a recipe is read from slot i, the output goes to the last slot, and the output is pushed out of the machine's back into
// the next scripted block (a belt, a port, the terminal...) or, with the Wireless Relay upgrade and nothing behind it, sold at once.
// A module (lib/): loaded with require('lib/machines').
const machines = require('data/machines.json').machines;
const dirs = require('lib/dirs');
const skills = require('lib/skills');
const AIR = 'minecraft:air';
const STACK = 64;

function inputCount(m) {
  let n = 1;
  m.recipes.forEach(r => { if (r.in.length > n) n = r.in.length; });
  return n;
}

// where the input slots stand for a machine with n inputs (the output is at 116)
exports.inputXs = function (n) { return n === 1 ? [56] : n === 2 ? [45, 67] : [27, 49, 71]; };

// the slots of a machine for inventory({ slots }): one or two inputs that only take what a recipe needs there, and an output
exports.slots = function (machineId) {
  const m = machines[machineId];
  const n = inputCount(m);
  const xs = exports.inputXs(n);
  const slots = [];
  for (let i = 0; i < n; i++) {
    let accepts = [];
    m.recipes.forEach(r => { if (r.in.length > i && accepts.indexOf(r.in[i].id) < 0) accepts.push(r.in[i].id); });
    slots.push({ x: xs[i], y: 35, accepts: accepts });
  }
  slots.push({ x: 116, y: 35, output: true });
  return slots;
};

exports.inputCount = function (machineId) { return inputCount(machines[machineId]); };

function matches(be, recipe, outSlot) {
  for (let i = 0; i < recipe.in.length; i++) {
    if (be.getItemId(i) !== recipe.in[i].id || be.getCount(i) < recipe.in[i].count) return false;
  }
  const out = recipe.out[0];
  const have = be.getCount(outSlot);
  return have === 0 || (be.getItemId(outSlot) === out.id && have + out.count <= STACK);
}

// pushes the output slot out of the back; returns how many items left the machine
exports.eject = function (be, outSlot, kernel) {
  const count = be.getCount(outSlot);
  if (count <= 0) return 0;
  const id = be.getItemId(outSlot);
  const next = dirs.neighbor(be, dirs.opposite(dirs.facing(be)));
  if (next) {
    const left = next.insert(id, count);
    if (left < count) be.shrink(outSlot, count - left);
    return count - left;
  }
  if (kernel && kernel.upgradeLevel('wireless_relay') > 0) {
    skills.sell(kernel, id, count);
    be.shrink(outSlot, count);
    return count;
  }
  return 0;
};

// one tick of work: `dt` is the number of game ticks since the last call, `speed` a multiplier
exports.tick = function (be, machineId, dt, speed, kernel) {
  const m = machines[machineId];
  const outSlot = inputCount(m);
  exports.eject(be, outSlot, kernel);
  let r = -1;
  for (let i = 0; i < m.recipes.length; i++) {
    if (matches(be, m.recipes[i], outSlot)) { r = i; break; }
  }
  if (r < 0) {
    if (be.getValue('progress') !== 0) be.setValue('progress', 0);
    be.setValue('max', 0);
    be.setData('r', -1);
    return false;
  }
  const recipe = m.recipes[r];
  if (be.getData('r') !== r) { be.setData('r', r); be.setValue('progress', 0); }
  be.setValue('max', recipe.ticks);
  // fractions of a tick are kept, so a speed bonus of a few percent still adds up
  const exact = dt * (speed || 1) + (be.getData('acc') || 0);
  const step = Math.max(1, Math.floor(exact));
  be.setData('acc', exact >= 1 ? exact - step : 0);
  const progress = be.getValue('progress') + step;
  if (progress >= recipe.ticks) {
    for (let i = 0; i < recipe.in.length; i++) be.shrink(i, recipe.in[i].count);
    const out = recipe.out[0];
    be.setItem(outSlot, out.id, be.getCount(outSlot) + out.count);
    be.setValue('progress', 0);
    skills.crafted(kernel, recipe.ticks);
    exports.eject(be, outSlot, kernel);
    return true;
  }
  be.setValue('progress', progress);
  return false;
};

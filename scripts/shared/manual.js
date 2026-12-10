// Manual speed up: an idle game still lets the player push it along by hand. Right-click a node (empty hand) and its next harvest comes closer;
// crouch and right-click a machine that is working and it jumps ahead one second. Left-click stays for picking blocks up. A short cooldown
// per block keeps a held button from beating the factory outright. Numbers: data/settings.json "manual".
// A module (lib/): loaded with require('lib/manual').
const logistics = require('lib/logistics');
const nodes = require('data/nodes.json').nodes;
const machineData = require('data/machines.json').machines;
const settings = require('data/settings.json').manual;

function cooledDown(be, now) {
  const last = be.getData('clickAt');
  if (last !== null && last !== undefined && now >= last && now - last < settings.cooldownTicks) return false;
  be.setData('clickAt', now);
  return true;
}

// a click on a node: its timer runs ahead by a share of the regrow time (the node harvests on its next tick when that time has passed)
exports.clickNode = function (be, now, rnd, kernel) {
  const id = logistics.nodeIdOf(be.getBlockId());
  if (!id || !cooledDown(be, now)) return false;
  if (logistics.nodeReady(be, now)) return false;   // already due: it harvests on its next tick
  be.setData('readyAt', Number(be.getData('readyAt')) - Math.max(1, Math.round(nodes[id].regenTicks * settings.nodeShare)));
  return true;   // the node's own tick (twice a second) does the harvest once its time has come
};

// a click on a working machine: its recipe moves ahead, but never past the last tick (the machine's own tick finishes it and pays out)
exports.clickMachine = function (be, now) {
  const max = be.getValue('max');
  if (!max || max <= 0 || !cooledDown(be, now)) return false;
  const progress = be.getValue('progress');
  const next = Math.min(max - 1, progress + settings.machineTicks);
  if (next <= progress) return false;
  be.setValue('progress', next);
  return true;
};

exports.machineIds = function () { return Object.keys(machineData); };

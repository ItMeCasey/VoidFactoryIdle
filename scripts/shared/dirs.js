// Directions of scripted blocks. A block faces the way its front points (toward the player who placed it). Belts and splitters carry items
// the way their arrow points (forward, the same as the facing); machines and harvesters put their output out of the back.
// A module (lib/): loaded with require('lib/dirs').
const OFFSETS = { north: [0, 0, -1], south: [0, 0, 1], east: [1, 0, 0], west: [-1, 0, 0] };
const OPPOSITE = { north: 'south', south: 'north', east: 'west', west: 'east' };
const LEFT = { north: 'west', west: 'south', south: 'east', east: 'north' };
const RIGHT = { north: 'east', east: 'south', south: 'west', west: 'north' };

exports.OFFSETS = OFFSETS;
exports.HORIZONTAL = ['north', 'east', 'south', 'west'];
exports.facing = function (be) { return be.getFacing() || 'north'; };
exports.opposite = function (d) { return OPPOSITE[d]; };
exports.left = function (d) { return LEFT[d]; };
exports.right = function (d) { return RIGHT[d]; };
// the scripted block entity next to `be` in direction d, or null
exports.neighbor = function (be, d) { const o = OFFSETS[d]; return be.neighbor(o[0], o[1], o[2]); };

// sounds never break the game: a failing sound call is dropped, but the first failure of each kind is logged so a silent game can be diagnosed
const soundFailed = {};
function soundError(kind, e) {
  const key = kind + ':' + e;
  if (soundFailed[key]) return;
  soundFailed[key] = true;
  console.log('Void Factory: sound call ' + kind + ' failed: ' + e);
}
exports.at = function (be, sound, volume, pitch) {
  try { Utils.playSound(be.getDimension(), 'voidfactoryidle:' + sound, be.getX(), be.getY(), be.getZ(), volume, pitch || 1, 'block'); } catch (e) { soundError('at', e); }
};
exports.toPlayer = function (player, sound, volume, pitch) {
  try { Utils.playSoundTo(player, 'voidfactoryidle:' + sound, volume, pitch || 1, 'player'); } catch (e) { soundError('toPlayer', e); }
};
exports.world = function (sound, x, y, z, volume) {
  try { Utils.playSound('minecraft:overworld', 'voidfactoryidle:' + sound, x, y, z, volume, 1, 'master'); } catch (e) { soundError('world', e); }
};

// Platform expansion: every Platform Tile bought adds one 5 by 5 tile to the floor, in a spiral around the starter platform. The monument
// stands apart, so tiles that would touch its area are skipped. Tile k is always in the same place, so the floor can be rebuilt exactly.
// A module (lib/): loaded with require('lib/expansion').
const settings = require('data/settings.json');
const monument = require('data/monument.json');

const SIZE = settings.platform.startSize;           // a tile is as wide as the starter platform
const FLOOR_Y = 63;
const PLATFORM = 'voidfactoryidle:platform_tile';

// the spiral of tile positions (tile coordinates), starting with the starter platform at 0, 0
function spiral(count) {
  const out = [[0, 0]];
  let x = 0, z = 0, dx = 1, dz = 0, run = 1;
  while (out.length < count + 40) {
    for (let leg = 0; leg < 2; leg++) {
      for (let i = 0; i < run; i++) {
        x += dx; z += dz;
        out.push([x, z]);
      }
      let t = dx; dx = -dz; dz = t;   // turn (let: a const in a loop keeps its first value in Rhino)
    }
    run++;
  }
  return out;
}

// a tile touches the monument when its blocks come within one block of the monument's 11 by 11 footprint
function nearMonument(tx, tz) {
  const half = Math.floor(SIZE / 2);
  const cx = tx * SIZE, cz = tz * SIZE;
  const mx = monument.origin.dx, mz = monument.origin.dz;
  return cx + half >= mx - 6 && cx - half <= mx + 6 && cz + half >= mz - 6 && cz - half <= mz + 6;
}

// the centre block of the n-th bought tile (n = 1 is the first purchase), in blocks relative to the platform centre
exports.tileCentre = function (n) {
  const all = spiral(n + 60).filter((p, i) => i === 0 || !nearMonument(p[0], p[1]));
  const p = all[n];
  return { x: p[0] * SIZE, z: p[1] * SIZE };
};

exports.placeTile = function (world, n) {
  const c = exports.tileCentre(n);
  const half = Math.floor(SIZE / 2);
  world.fill(c.x - half, FLOOR_Y, c.z - half, c.x + half, FLOOR_Y, c.z + half, PLATFORM);
  return c;
};

// builds every tile from `from` (inclusive) up to `to` (inclusive)
exports.buildUpTo = function (world, from, to) {
  for (let n = from; n <= to; n++) exports.placeTile(world, n);
};

// what the next tile costs: the base cost grown by the growth rate for every tile bought, as a whole number text
exports.cost = function (bought) {
  const growth = settings.expansion.costGrowthBp / 10000;
  const n = Math.min(bought, 400);
  return String(Math.round(settings.expansion.baseCost * Math.pow(growth, n)));
};

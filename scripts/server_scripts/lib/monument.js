// Placing the monument: each section is a set of boxes, shown as ghost blocks until its quota is delivered and as solid blocks after.
// A module (lib/): it is loaded with require('lib/monument') and not run on its own. Data: data/monument.json (blueprint per section).
// NOT RUN YET. Uses level.fill, from the ModJS hooks merged on 2026-12-09.

const monument = require('data/monument.json');

function section(id) {
  const s = monument.sections.find(x => x.id === id);
  if (!s) throw 'Unknown monument section ' + id;
  return s;
}

// origin: { x, y, z } of the monument's foundation centre (the platform centre plus monument.origin); state: 'ghost' or 'solid'
exports.place = function (level, origin, id, state) {
  const bp = section(id).blueprint;
  const block = state === 'solid' ? bp.solid : bp.ghost;
  let changed = 0;
  bp.boxes.forEach(b => {
    changed += level.fill(origin.x + b[0], origin.y + b[1], origin.z + b[2], origin.x + b[3], origin.y + b[4], origin.z + b[5], block);
  });
  return changed;
};

// the whole monument for a state of progress: sections in `completed` solid, the rest ghost
exports.build = function (level, origin, completed) {
  let changed = 0;
  monument.sections.forEach(s => {
    changed += exports.place(level, origin, s.id, completed.indexOf(s.id) >= 0 ? 'solid' : 'ghost');
  });
  return changed;
};

// where the monument stands relative to the platform centre
exports.originFor = function (platformCentre) {
  return {
    x: platformCentre.x + monument.origin.dx,
    y: platformCentre.y + monument.origin.dy,
    z: platformCentre.z + monument.origin.dz
  };
};

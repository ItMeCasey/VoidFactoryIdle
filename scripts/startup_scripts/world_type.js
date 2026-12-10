// The "Void Factory" world type: an empty void overworld (and an empty Nether and End), chosen with level-type on a dedicated server
// or on the Create World screen. The starter platform and the monument are built by server_scripts/world.js on first load.
(function () {
  StartupEvents.worldTypes(event => {
    event.add('voidfactoryidle:void_factory', { name: 'Void Factory', overworld: 'void', nether: 'void', end: 'void' });
  });
})();

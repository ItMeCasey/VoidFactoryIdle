// Development only: when run/modjs/dev_client.json exists, takes screenshots of the main menu and two other screens a few seconds after the
// client starts, into run/screenshots, so the menus can be looked at without a person. Does nothing for players.
(function () {
  if (!JsonIO.exists('dev_client.json')) return;
  const J = name => Java.loadClass(name);
  let ticks = 0;
  let worldTicks = 0;
  ClientEvents.tick(() => {
    ticks++;
    try {
      const mc = J('net.minecraft.client.Minecraft').getInstance();
      // in a world (the client was started with --quickPlayMultiplayer): the hotbar, then the inventory screen
      if (mc.level !== null && mc.player !== null) {
        worldTicks++;
        if (worldTicks === 200) Client.screenshot('vf_hotbar.png');
        if (worldTicks === 210) mc.gui.setScreen(new (J('net.minecraft.client.gui.screens.inventory.InventoryScreen'))(mc.player));
        if (worldTicks === 290) { Client.screenshot('vf_inventory.png'); mc.gui.setScreen(null); }
        // look around from the spawn platform: four directions, a bit downward, then straight down
        const looks = [[0, 25], [90, 25], [180, 25], [270, 25], [0, 85]];
        for (let i = 0; i < looks.length; i++) {
          if (worldTicks === 320 + i * 30) mc.player.setYRot(looks[i][0]), mc.player.setXRot(looks[i][1]);
          if (worldTicks === 340 + i * 30) Client.screenshot('vf_look' + i + '.png');
        }
        if (worldTicks === 500) console.log('VF-SHOTS world done');
        return;
      }
      if (ticks === 140) Client.screenshot('vf_title.png');
      if (ticks === 150) mc.gui.setScreen(new (J('net.minecraft.client.gui.screens.worldselection.SelectWorldScreen'))(mc.gui.screen()));
      if (ticks === 230) Client.screenshot('vf_worlds.png');
      if (ticks === 240) mc.gui.setScreen(new (J('net.minecraft.client.gui.screens.options.OptionsScreen'))(mc.gui.screen(), mc.options));
      if (ticks === 320) Client.screenshot('vf_options.png');
      if (ticks === 330) mc.gui.setScreen(new (J('net.minecraft.client.gui.screens.options.AccessibilityOptionsScreen'))(mc.gui.screen(), mc.options));
      if (ticks === 410) { Client.screenshot('vf_access.png'); console.log('VF-SHOTS done'); }
    } catch (e) {
      if (ticks % 100 === 0) console.log('VF-SHOTS error ' + e);
    }
  });
})();

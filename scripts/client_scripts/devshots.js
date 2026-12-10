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
        // use the Trade Terminal two blocks away, the way a right click does, and look at its screen
        if (worldTicks === 520) {
          mc.player.setYRot(0); mc.player.setXRot(10);
          mc.gameMode.useItemOn(mc.player, J('net.minecraft.world.InteractionHand').MAIN_HAND,
            new (J('net.minecraft.world.phys.BlockHitResult'))(new (J('net.minecraft.world.phys.Vec3'))(0.5, 64.5, -1.5), J('net.minecraft.core.Direction').SOUTH,
              new (J('net.minecraft.core.BlockPos'))(0, 64, -2), false));
        }
        if (worldTicks === 600) Client.screenshot('vf_terminal.png');
        // hover the Crusher button: the game's own mouse position (not the operating system's cursor), then wait for the tooltip delay
        if (worldTicks >= 620 && worldTicks < 700 && worldTicks % 10 === 0) VoidFactoryClient.devMouse(550, 60);
        if (worldTicks === 720) Client.screenshot('vf_terminal_tip.png');
        // buy a Crusher through the game's own button handler (button 12 is the Crusher), then look at the screen again
        if (worldTicks === 730) mc.gameMode.handleInventoryButtonClick(mc.player.containerMenu.containerId, 12);
        if (worldTicks === 760) Client.screenshot('vf_terminal_bought.png');
        // close it and open the Crusher placed at 1 64 0
        if (worldTicks === 770) mc.gui.setScreen(null);
        if (worldTicks === 780) {
          mc.gameMode.useItemOn(mc.player, J('net.minecraft.world.InteractionHand').MAIN_HAND,
            new (J('net.minecraft.world.phys.BlockHitResult'))(new (J('net.minecraft.world.phys.Vec3'))(1.5, 65, 0.5), J('net.minecraft.core.Direction').UP,
              new (J('net.minecraft.core.BlockPos'))(1, 64, 0), false));
        }
        if (worldTicks === 840) Client.screenshot('vf_crusher.png');
        if (worldTicks === 850) console.log('VF-SHOTS world done');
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

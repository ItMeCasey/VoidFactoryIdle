// Development only: when run/modjs/dev_client.json exists, takes full-size frames of every screen and HUD element into run/screenshots
// (vf_*.png). Without a world (a plain client start) it shoots the menus; in a world (--quickPlayMultiplayer, see
// scripts/dev_client_shots.sh) it shoots the HUD, the inventory, the terminal, the Research Lab, the machines and the pause menu. Does nothing
// for players. The mouse is moved with VoidFactoryClient.devMouse (the game's own position, never the operating system's cursor).
(function () {
  if (!JsonIO.exists('dev_client.json')) return;
  const flags = JsonIO.read('dev_client.json') || {};
  const menuMode = !!flags.menu;   // a plain client start, no world: shoot the menus
  const newGameMode = !!flags.newgame;   // a plain client start: open New Game, create a world through it, shoot what it makes
  const J = name => Java.loadClass(name);
  const SCREENS = 'net.minecraft.client.gui.screens.';
  let menuTicks = 0, worldTicks = 0;

  function useBlock(mc, x, y, z) {
    mc.gameMode.useItemOn(mc.player, J('net.minecraft.world.InteractionHand').MAIN_HAND,
      new (J('net.minecraft.world.phys.BlockHitResult'))(new (J('net.minecraft.world.phys.Vec3'))(x + 0.5, y + 1, z + 0.5), J('net.minecraft.core.Direction').UP,
        new (J('net.minecraft.core.BlockPos'))(x, y, z), false));
  }
  // the panel's top left in GUI coordinates, for a panel of the given size centered on the screen
  function hover(mc, width, height, dx, dy) {
    const w = mc.getWindow();
    VoidFactoryClient.devMouse((w.getGuiScaledWidth() - width) / 2 + dx, (w.getGuiScaledHeight() - height) / 2 + dy);
  }

  // the world schedule: [tick, action]
  const TERMINAL = { w: 438, h: 240 }, LAB = { w: 418, h: 240 };
  const world = [
    [200, mc => Client.screenshot('vf_hud.png')],
    [210, mc => mc.gui.setScreen(new (J(SCREENS + 'inventory.InventoryScreen'))(mc.player))],
    [280, mc => Client.screenshot('vf_inventory.png')],
    [290, mc => mc.gui.setScreen(null)],
    [300, mc => { mc.player.setYRot(90); mc.player.setXRot(25); }],
    [320, mc => Client.screenshot('vf_world_platform.png')],
    [330, mc => { mc.player.setYRot(270); mc.player.setXRot(25); }],
    [350, mc => Client.screenshot('vf_world_monument.png')],
    [353, mc => { mc.player.setYRot(8); mc.player.setXRot(13); }],
    [358, mc => Client.screenshot('vf_belts.png')],
    [360, mc => { mc.player.setYRot(0); mc.player.setXRot(10); }],
    [370, mc => useBlock(mc, 0, 64, -2)],
    [440, mc => Client.screenshot('vf_terminal.png')],
    // hover the Crusher (column 3, row 1), then the locked Press (column 3, row 6)
    [450, mc => hover(mc, TERMINAL.w, TERMINAL.h, 8 + 2 * 106 + 50, 18 + 6)],
    [540, mc => Client.screenshot('vf_terminal_tooltip.png')],
    [550, mc => hover(mc, TERMINAL.w, TERMINAL.h, 8 + 2 * 106 + 50, 18 + 5 * 13 + 6)],
    [640, mc => Client.screenshot('vf_terminal_locked.png')],
    // buy a Crusher through the game's own button handler (button 16 is the Crusher: column 3, row 1)
    [650, mc => mc.gameMode.handleInventoryButtonClick(mc.player.containerMenu.containerId, 16)],
    [690, mc => Client.screenshot('vf_terminal_bought.png')],
    [700, mc => mc.gui.setScreen(null)],
    [710, mc => useBlock(mc, 0, 64, 1)],
    [780, mc => Client.screenshot('vf_lab.png')],
    [790, mc => hover(mc, LAB.w, LAB.h, 8 + 1 * 135 + 60, 18 + 6)],
    [870, mc => Client.screenshot('vf_lab_tooltip.png')],
    // buy Overclock I (button 4: the first automation node comes after the four industry nodes)
    [880, mc => mc.gameMode.handleInventoryButtonClick(mc.player.containerMenu.containerId, 4)],
    [920, mc => Client.screenshot('vf_lab_bought.png')],
    [930, mc => mc.gui.setScreen(null)],
    [940, mc => useBlock(mc, 1, 64, 0)],
    [1010, mc => Client.screenshot('vf_machine_crusher.png')],
    [1020, mc => mc.gui.setScreen(null)],
    [1030, mc => useBlock(mc, 2, 64, 1)],
    [1100, mc => Client.screenshot('vf_machine_assembler.png')],
    [1110, mc => mc.gui.setScreen(null)],
    [1120, mc => useBlock(mc, 1, 64, 1)],
    [1190, mc => Client.screenshot('vf_machine_alloy_furnace.png')],
    [1200, mc => mc.gui.setScreen(null)],
    [1205, mc => useBlock(mc, 2, 64, 0)],
    [1250, mc => Client.screenshot('vf_machine_centrifuge.png')],
    [1255, mc => mc.gui.setScreen(null)],
    [1260, mc => mc.pauseGame(false)],
    [1320, mc => Client.screenshot('vf_pause.png')],
    [1330, mc => mc.gui.setScreen(null)],
    [1340, mc => console.log('VF-SHOTS world done')]
  ];
  // the menu schedule
  const menu = [
    [140, mc => Client.screenshot('vf_title.png')],
    [150, mc => mc.gui.setScreen(new (J(SCREENS + 'worldselection.SelectWorldScreen'))(mc.gui.screen()))],
    [230, mc => Client.screenshot('vf_worlds.png')],
    [240, mc => mc.gui.setScreen(new (J(SCREENS + 'options.OptionsScreen'))(mc.gui.screen(), mc.options))],
    [320, mc => Client.screenshot('vf_options.png')],
    [330, mc => mc.gui.setScreen(new (J(SCREENS + 'options.AccessibilityOptionsScreen'))(mc.gui.screen(), mc.options))],
    [410, mc => { Client.screenshot('vf_access.png'); console.log('VF-SHOTS menu done'); }]
  ];

  // the New Game flow: the screen, then a world made through it, then the world
  const newGame = [
    [100, mc => VoidFactoryClient.newGame()],
    [160, mc => Client.screenshot('vf_newgame.png')],
    [170, mc => VoidFactoryClient.devCreateWorld('Test Factory')]
  ];
  const newWorld = [
    [260, mc => Client.screenshot('vf_newworld_hud.png')],
    [270, mc => { mc.player.setXRot(60); mc.player.setYRot(30); }],
    [300, mc => Client.screenshot('vf_newworld_platform.png')],
    [310, mc => console.log('VF-SHOTS newgame done')]
  ];

  ClientEvents.tick(() => {
    try {
      const mc = J('net.minecraft.client.Minecraft').getInstance();
      const inWorld = mc.level !== null && mc.player !== null;
      if (!inWorld && !menuMode && !newGameMode) return;   // still connecting
      const t = inWorld ? ++worldTicks : ++menuTicks;
      const list = inWorld ? (newGameMode ? newWorld : world) : (newGameMode ? newGame : menu);
      list.forEach(step => { if (step[0] === t) step[1](mc); });
    } catch (e) {
      console.log('VF-SHOTS error at ' + (worldTicks || menuTicks) + ': ' + e);
    }
  });
})();

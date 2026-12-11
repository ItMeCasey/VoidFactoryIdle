// Development only: when run/modjs/dev_client.json exists, takes full-size frames of every screen and HUD element into run/screenshots
// (vf_*.png). Without a world (a plain client start) it shoots the menus; in a world (--quickPlayMultiplayer, see
// scripts/dev_client_shots.sh) it shoots the HUD, the inventory, the terminal, the Research Lab, the machines and the pause menu. Does nothing
// for players. The mouse is moved with VoidFactoryClient.devMouse (the game's own position, never the operating system's cursor).
(function () {
  if (!JsonIO.exists('dev_client.json')) return;
  const flags = JsonIO.read('dev_client.json') || {};
  const menuMode = !!flags.menu || !!flags.guide;   // a plain client start, no world: shoot the menus
  const newGameMode = !!flags.newgame;   // a plain client start: open New Game, create a world through it, shoot what it makes
  const probeMode = !!flags.probe;   // join the dev server and report whether a player can break a machine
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
    [364, mc => Client.screenshot('vf_belts_b.png')],   // a few ticks later: the slats have moved
    // the machine showroom: three views along the row (the machines are working, so the parts are in motion)
    [361, mc => { mc.player.setYRot(115); mc.player.setXRot(8); }],
    [368, mc => Client.screenshot('vf_machines_left.png')],
    [370, mc => { mc.player.setYRot(151); mc.player.setXRot(8); }],
    [377, mc => Client.screenshot('vf_machines_mid.png')],
    [379, mc => { mc.player.setYRot(225); mc.player.setXRot(8); }],
    [386, mc => Client.screenshot('vf_machines_right.png')],
    [394, mc => Client.screenshot('vf_machines_right_b.png')],
    [420, mc => { mc.player.setYRot(0); mc.player.setXRot(10); }],
    [430, mc => useBlock(mc, 0, 64, -2)],
    [500, mc => Client.screenshot('vf_terminal.png')],
    // hover the Crusher (column 3, row 1), then the locked Press (column 3, row 6)
    [510, mc => hover(mc, TERMINAL.w, TERMINAL.h, 8 + 2 * 106 + 50, 18 + 6)],
    [600, mc => Client.screenshot('vf_terminal_tooltip.png')],
    [610, mc => hover(mc, TERMINAL.w, TERMINAL.h, 8 + 2 * 106 + 50, 18 + 5 * 13 + 6)],
    [700, mc => Client.screenshot('vf_terminal_locked.png')],
    // buy a Crusher through the game's own button handler (button 16 is the Crusher: column 3, row 1)
    [710, mc => mc.gameMode.handleInventoryButtonClick(mc.player.containerMenu.containerId, 16)],
    [750, mc => Client.screenshot('vf_terminal_bought.png')],
    [760, mc => mc.gui.setScreen(null)],
    [770, mc => useBlock(mc, 0, 64, 1)],
    [840, mc => Client.screenshot('vf_lab.png')],
    [850, mc => hover(mc, LAB.w, LAB.h, 8 + 1 * 135 + 60, 18 + 6)],
    [930, mc => Client.screenshot('vf_lab_tooltip.png')],
    // buy Overclock I (button 4: the first automation node comes after the four industry nodes)
    [940, mc => mc.gameMode.handleInventoryButtonClick(mc.player.containerMenu.containerId, 4)],
    [980, mc => Client.screenshot('vf_lab_bought.png')],
    [990, mc => mc.gui.setScreen(null)],
    [1000, mc => useBlock(mc, 1, 64, 0)],
    [1070, mc => Client.screenshot('vf_machine_crusher.png')],
    [1080, mc => mc.gui.setScreen(null)],
    [1090, mc => useBlock(mc, 2, 64, 1)],
    [1160, mc => Client.screenshot('vf_machine_assembler.png')],
    [1170, mc => mc.gui.setScreen(null)],
    [1180, mc => useBlock(mc, 1, 64, 1)],
    [1250, mc => Client.screenshot('vf_machine_alloy_furnace.png')],
    [1260, mc => mc.gui.setScreen(null)],
    [1265, mc => useBlock(mc, 2, 64, 0)],
    [1310, mc => Client.screenshot('vf_machine_centrifuge.png')],
    [1315, mc => mc.gui.setScreen(null)],
    [1320, mc => mc.pauseGame(false)],
    [1380, mc => Client.screenshot('vf_pause.png')],
    [1390, mc => mc.gui.setScreen(null)],
    [1400, mc => console.log('VF-SHOTS world done')]
  ];
  // the probe: what a survival player gets when holding the attack button on a machine (VF-PROBE lines in the log)
  function P() { console.log('VF-PROBE ' + Array.prototype.join.call(arguments, ' ')); }   // no rest parameters: Rhino 1.7.15
  function menuDump(mc, label) {
    const menu = mc.player.containerMenu;
    const n = menu.slots.size();
    const rows = [];
    for (let i = 0; i < n; i++) { const st = menu.slots.get(i).getItem(); if (!st.isEmpty()) rows.push(i + ':' + st.getItem() + 'x' + st.getCount()); }
    P(label, 'slots=' + n, rows.slice(0, 14).join(' '));
  }
  // every page of the guide, one frame each (the pages are numbered from 0 in the order of scripts/make_guide.py)
  const guideShots = [];
  [0, 1, 2, 3, 6, 8, 13, 14, 15, 17, 18, 19].forEach((page, i) => {
    guideShots.push([100 + i * 20, mc => VoidFactoryClient.openGuide(page)]);
    guideShots.push([112 + i * 20, mc => Client.screenshot('vf_guide_' + page + '.png')]);
  });
  guideShots.push([100 + 12 * 20 + 12, mc => console.log('VF-SHOTS guide done')]);
  const smelterProbe = [
    [100, mc => useBlock(mc, -6, 64, -6)],
    [140, mc => menuDump(mc, 'smelter open')],
    [150, mc => {
      const menu = mc.player.containerMenu;
      for (let i = 0; i < menu.slots.size(); i++) {
        const st = menu.slots.get(i).getItem();
        if (!st.isEmpty() && ('' + st.getItem()).indexOf('stone_dust') >= 0) {
          mc.gameMode.handleInventoryMouseClick(menu.containerId, i, 0, J('net.minecraft.world.inventory.ClickType').QUICK_MOVE, mc.player);
          P('shift-clicked slot ' + i + ' (stone dust)');
          return;
        }
      }
      P('no stone dust found');
    }],
    [170, mc => menuDump(mc, 'after shift-click stone dust')],
    [180, mc => {
      const menu = mc.player.containerMenu;
      for (let i = 0; i < menu.slots.size(); i++) {
        const st = menu.slots.get(i).getItem();
        if (!st.isEmpty() && ('' + st.getItem()).indexOf('sand_pile') >= 0) {
          mc.gameMode.handleInventoryMouseClick(menu.containerId, i, 0, J('net.minecraft.world.inventory.ClickType').QUICK_MOVE, mc.player);
          P('shift-clicked slot ' + i + ' (sand pile)');
          return;
        }
      }
    }],
    [200, mc => menuDump(mc, 'after shift-click sand')],
    [210, mc => P('done')]
  ];
  const probe = [
    [100, mc => {
      const ab = mc.player.getAbilities();
      console.log('VF-PROBE gamemode=' + mc.gameMode.getPlayerMode() + ' mayBuild=' + ab.mayBuild + ' instabuild=' + ab.instabuild);
      const pos = new (J('net.minecraft.core.BlockPos'))(0, 64, -1);
      const state = mc.level.getBlockState(pos);
      console.log('VF-PROBE block=' + state + ' destroySpeed=' + state.getDestroySpeed(mc.level, pos) + ' playerSpeed=' + mc.player.getDestroySpeed(state) + ' correctTool=' + mc.player.hasCorrectToolForDrops(state));
    }],
    [110, mc => {
      const pos = new (J('net.minecraft.core.BlockPos'))(0, 64, -1);
      console.log('VF-PROBE start=' + mc.gameMode.startDestroyBlock(pos, J('net.minecraft.core.Direction').UP));
    }]
  ];
  for (let i = 1; i <= 120; i++) {
    probe.push([110 + i, mc => mc.gameMode.continueDestroyBlock(new (J('net.minecraft.core.BlockPos'))(0, 64, -1), J('net.minecraft.core.Direction').UP)]);
  }
  probe.push([250, mc => console.log('VF-PROBE after 120 ticks: block=' + mc.level.getBlockState(new (J('net.minecraft.core.BlockPos'))(0, 64, -1)).toString())]);
  probe.push([260, mc => console.log('VF-PROBE done')]);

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
      const list = inWorld ? (flags.guide ? guideShots : probeMode ? (flags.smelter ? smelterProbe : probe) : newGameMode ? newWorld : world) : (newGameMode ? newGame : flags.guide ? guideShots : menu);
      list.forEach(step => { if (step[0] === t) step[1](mc); });
    } catch (e) {
      console.log('VF-SHOTS error at ' + (worldTicks || menuTicks) + ': ' + e);
    }
  });
})();

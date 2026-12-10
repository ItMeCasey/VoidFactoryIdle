// The main menu: our wallpaper and logo, and only these buttons: Continue, New Game, Load Game, Mods, Settings, Exit, and an accessibility icon. Every other screen that shows the panorama (world list, options, mods...) shows a version of the same wallpaper: the
// panorama faces and the menu backgrounds are replaced in assets/minecraft (see scripts/make_title_art.py).
(function () {
  // custom button chrome: idle and hover replace the game's button sprites everywhere (assets/minecraft/.../widget), pressed is ours
  const SPRITES = {
    idle: 'minecraft:widget/button',
    hover: 'minecraft:widget/button_highlighted',
    pressed: 'voidfactoryidle:widget/button_pressed'
  };

  ClientEvents.splashes(event => event.clear());

  ClientEvents.titleScreen(event => {
    event.background('voidfactoryidle:textures/gui/title.png');
    event.logo('voidfactoryidle:textures/gui/logo.png');
    event.showSplash(false);
    event.showVersion(false);
    event.buttonSprites(SPRITES);

    // the menu is a narrow column on the left: Continue and New Game share a line, Load Game and Exit have a line each, and Mods, Settings
    // and the accessibility icon share one. Continue loads the world played last (or opens New Game when there is none).
    const left = 12, top = 92, pitch = 22, height = 18, total = 150, half = 73, third = 62, icon = 18, gap = 4;
    const at = (x, row) => ({ anchor: 'topleft', x: x, y: top + row * pitch, height: height });
    event.button('Continue', () => VoidFactoryClient.continueGame(), Object.assign(at(left, 0), { width: half }));
    event.button('New Game', () => VoidFactoryClient.newGame(), Object.assign(at(left + half + gap, 0), { width: half }));
    event.button('Load Game', 'singleplayer', Object.assign(at(left, 1), { width: total }));
    event.button('Mods', 'mods', Object.assign(at(left, 2), { width: third }));
    event.button('Settings', 'options', Object.assign(at(left + third + gap, 2), { width: third }));
    event.button('', () => VoidFactoryClient.accessibility(), Object.assign(at(left + 2 * (third + gap), 2), {
      width: icon, icon: 'voidfactoryidle:textures/gui/accessibility.png', iconSide: 'center', iconSize: 14
    }));
    event.button('Exit', 'quit', Object.assign(at(left, 3), { width: total }));

    // the versions stacked in the lower left corner (Minecraft, NeoForge, ModJS), the game's own copyright line in the lower right
    String(VoidFactoryClient.versions()).split('\n').reverse().forEach((line, i) => {
      event.text(line, { anchor: 'bottomleft', x: 4, y: -4 - i * 11, color: 0xFF9AA6BC });
    });
    event.text(String(VoidFactoryClient.copyright()), { anchor: 'bottomright', x: -4, y: -4, color: 0xFF9AA6BC });
  });
})();

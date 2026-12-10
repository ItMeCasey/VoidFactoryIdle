// Screen chrome that has no place in this game: the game has no recipes, advancements or tutorial, so their toasts stay hidden, and so do the system toasts (such as the unsigned chat warning).
// (The hotbar, the inventory screen and the font are the Java UiShell and the resource pack; see PLAN.md phase 9.)
(function () {
  try {
    Client.hideToasts('tutorial', 'recipe', 'advancement', 'system');
    Client.disableTutorial();
    // a Void Factory world comes from a modded world type, which the game would ask about ("experimental settings, continue?"): ModJS answers yes
    Client.skipExperimentalWarning();
  } catch (e) {
    console.log('Void Factory: could not hide the vanilla toasts: ' + e);
  }
  // any toast that still gets through (such as the unsigned chat warning on a LAN server) is hidden as it appears
  ClientEvents.toast(e => e.hide());
})();

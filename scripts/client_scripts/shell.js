// Screen chrome that has no place in this game: the game has no recipes, advancements or tutorial, so their toasts stay hidden.
// (The hotbar, the inventory screen and the font are the Java UiShell and the resource pack; see PLAN.md phase 9.)
(function () {
  try {
    Client.hideToasts('tutorial', 'recipe', 'advancement');
    Client.disableTutorial();
  } catch (e) {
    console.log('Void Factory: could not hide the vanilla toasts: ' + e);
  }
})();

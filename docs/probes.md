# Phase 0: ModJS capability probes

Date: 2026-12-09. Method: **static**, read from the ModJS source (version in `C:\Users\casey\Desktop\Minecraft Projects\ModJS`,
26.2 NeoForge) by a read-only agent. Nothing was run, so behavior marked "inferred" or "unverified" needs a runtime check. Paths
below are relative to the ModJS repo; `common/` is `common/src/main/java/com/itmecasey/modjs/` and `nf/` is
`neoforge-26.2/src/main/java/com/itmecasey/modjs/`.

## Results

| Probe | Result | What works today | What is missing |
|---|---|---|---|
| P1 pack inside a mod jar | **NO** (hack possible) | Assets and data under our own namespace load from our jar like any mod's. | ModJS has one script root, `gamedir/modjs` (`ScriptManager.java:29`, `nf/ModJS.java:61`). Workaround today: our mod orders itself before ModJS and copies its bundled `modjs/` folder into the game directory first. Real fix: `ScriptManager.addRoot(Path)` with multi-root loops in `ScriptManager.reload`, `DataBuilder`, `UnifyFile`, and `require`. |
| P2 live screen text | **PARTLY** | Buttons can call `Network.sendToServer`; server to client works through `NetworkEvents.dataReceived`. Live text works with `Overlay.text(id, {surface:'screen'})` on custom screens. | Block `.screen(...)` text is static; only bars are live. Fix: draw the "screen" overlay surface in `ScriptContainerScreen`, and let `text` take a function or a synced reference. |
| P3 ticking blocks reaching neighbors | **PARTLY** | `onTick(interval, fn)` exists. | `Utils.blockEntity` returns `BlockEntityJS` with no `insert`, `getData` or `setData`; a tick handler has no dimension or neighbor accessor; no tick staggering or budget (every block with the same interval fires on the same tick, one Rhino call each). Fix: `getDimension()`, `neighbor(dx,dy,dz)`, `insert`, `getData`/`setData` on both entity types, and position-hash staggering. |
| P4 item overlays for belts | **PARTLY** | Caps are script settable (`Overlay.world.maxElements`, `maxDistance`), animation tweens per frame. | Each item draw builds a new `ItemStack` and render state every frame, and `collect()` re-sorts all elements every frame; `forBlock` templates refresh at most once per second. Fine for dozens of items, unproven for hundreds. Fix: cache render state per item, keep a sorted list. Needs a runtime frame-time test. |
| P5 ghost and shaped blocks | **PARTLY** | Custom model JSON works (`model('ns:block/x')`); `hardness(-1)` works. | No `noOcclusion`, `noCollision`, shape, or render type options. Whether `render_type: translucent` in a custom model is honored on 26.2 is unverified. Fix: `noOcclusion()`, `noCollision()`, `shape([boxes])`, `renderType()` in `BlockBuilderJS` plus `ContentRegistry`/`ScriptBlocks`. |
| P6 zero vanilla | **PARTLY** | (a) `event.remove({mod:'minecraft'})` removes all vanilla recipes. (d) `removeSpawn` and cancellable `checkSpawn` work. | (b) Loot: **corrected: YES.** `ServerEvents.lootDrops(e => { if (e.tableMatches('minecraft:*')) e.clear(); })` clears every vanilla roll (the first read missed this event). (c) Creative tabs: **NO**, `modifyCreativeTab` can only add. Fix: `remove(id)` and `removeAll()`. |
| P7 void world | **PARTLY** | A `worldTypes` entry with `overworld:'void'` replaces the overworld; `addType` overrides top-level keys (fixed time works); `setworldspawn` through `Utils.runCommand`. | Sky and weather need `addTypeRaw` (shallow override), and whether 26.2 nested them under an `attributes` object is unchecked. `LevelJS.setBlock` is one block per call; no `fill` or `forceLoad`. Fix: `fill(...)` and `forceLoad(chunkX, chunkZ, bool)` on `LevelJS`. |
| P8 hand harvesting | **YES, one gap** | `BlockEvents.leftClicked` and `rightClicked` are delivered and cancellable, including on a hardness -1 block (inferred from the event wiring, runtime check still needed). | A per-block cooldown has nowhere to live: `event.blockEntity` has no `getData`/`setData` (same fix as P3). |
| P9 big numbers | **NO safe path** | Rhino 1.7.15 passes a Java `Long` as a `Number`. | Script arithmetic uses doubles, so precision is lost above 2^53; network payloads are JSON doubles; scripted block `values` are 32 bit. Decision: scripts never hold raw totals. They pass decimal strings and call Java helpers (`VoidFactory.addCoins("123...")`); screens receive display strings. |

Extra findings:

- **Global with events (A):** besides the reflection bridge BarelyQuesting uses, ModJS has a native route. `EventGroups.all()` is a
  mutable static map and `Bindings.java:18-19` installs every group in it as a global. Registering
  `new EventGroup("VoidFactoryEvents", ScriptType.SERVER)` before scripts load gives scripts `VoidFactoryEvents.sold(handler)` with
  `once`, `priority` and id filters, and `EventGroups.clear(type)` resets handlers on reload. That is the design for the kernel's events.
- **Sounds (B):** custom `sounds.json` and `.ogg` files import like any asset, and `Utils.playSound` takes custom ids.
- **Fonts (B):** font JSON and textures import, but no overlay or screen text accepts a font option. Fix: a `font` option applied with
  `Style.withFont` in `OverlayText`, `OverlayCanvas`, `GuiOverlayCanvas`, `WorldOverlayHook.Canvas.text`.
- **Inventory screen (B):** only the title screen can be swapped, and scripted screens have no slots. Fix: `ClientEvents.screenOpening`
  with `replaceWith('name')` and a slot-capable scripted screen.
- **Hotbar and HUD (B):** only F1 hides the vanilla HUD. Fix: `ClientEvents.hideHud([...])` using `RenderGuiLayerEvent.Pre`.

## What this changes in the plan

1. **Every probe needs a small ModJS addition**, except P8 (one shared addition with P3). The additions are general and also help
   other packs. They live in ModJS, not in this mod, and need your go-ahead because ModJS is its own project.
2. **The additions, as one list for ModJS** (each independent):
   1. Multi-root script packs (`addRoot`) so a mod jar can bundle scripts.
   2. Scripted block entity access: `getDimension`, `neighbor`, `insert`, `getData`, `setData` on both entity types; tick staggering.
   3. Block builder options: `noOcclusion`, `noCollision`, `shape`, `renderType`.
   4. Live text in block screens (draw the screen overlay surface; function or synced text).
   5. `LevelJS.fill` and `LevelJS.forceLoad`.
   6. `LootEventJS.clearAll(namespace)` and `ModifyTabEventJS.remove`/`removeAll`.
   7. Overlay item draw caching and a cached sorted position list.
   8. `font` option on text.
   9. `ClientEvents.screenOpening` with `replaceWith`, slot-capable scripted screens, and `ClientEvents.hideHud`.
3. **This mod's kernel** registers an `EventGroup` for `VoidFactoryEvents` and exposes 64 bit values as decimal strings with Java
   arithmetic helpers (P9).
4. Until multi-root packs exist, the bundled scripts use the copy-into-`modjs/` workaround, which is enough to start phases 1 to 4.

## Still needs a runtime check

| Item | Why it cannot be settled by reading |
|---|---|
| P3 cost of 2,000 belts and 200 machines | Rhino call cost per tick |
| P4 frame time with 500 overlay items | Per-frame render cost |
| P5 `render_type: translucent` in a custom model | Needs the 26.2 model loader |
| P7 26.2 dimension type fields for sky and weather | JSON schema changed in 26.x; check against the game's own generated data |
| P8 left click on a hardness -1 block | Needs a real server and client |

A runtime check needs a dev server run, which needs the Minecraft EULA accepted in the run folder. That acceptance is yours to give.

## ModJS changes made (2026-12-09)

Branch `voidfactory-hooks` of the ModJS repo, worktree `C:\Users\casey\.claude\worktrees\ModJS\voidfactory-hooks`, commit `e9807dc`.
Not merged, not pushed, no version bump. The NeoForge 26.2 build compiles and all 322 ModJS unit tests pass (9 are new). Nothing was run
in a game.

| From the list | Done | Where |
|---|---|---|
| 1 Multi-root script packs | Yes | shared code (`ScriptManager.addRoot`, `DataBuilder`) |
| 2 Block entity access | Yes: `getDimension`, `neighbor`, `insert`, `getData`, `setData`, `getValue`, `setValue`, `isScripted`, `.stagger(true)` | shared interface with defaults, implemented on NeoForge 26.2 |
| 3 Block builder options | Yes: `noOcclusion`, `noCollision`, `shape`, `renderType` | NeoForge 26.2 (the `render_type` in generated models is shared) |
| 5 `fill` and `forceLoad` | Yes | `fill` shared; `forceLoad` NeoForge 26.2 |
| 6 Creative tab `remove` and `removeAll` | Yes (loot `clearAll` was not needed) | NeoForge 26.2 |
| 4 Live text in block screens | Not done: the shop uses a custom screen, where live text already works | later if machines need it |
| 7 Overlay item caching | Not done: wait for the P4 frame-time measurement | after runtime probes |
| 8 Font option | Not done | Phase 9 |
| 9 Screen replacement, `hideHud` | Not done | Phase 9 |

Other ModJS builds (Forge 26.2, 26.1.2, 1.21.1, 1.20.1, 26.3) get the shared parts but not the NeoForge 26.2 parts until ported. The
changes are additive, with default methods where a shared interface grew.

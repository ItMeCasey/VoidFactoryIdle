# Playtest list

Casey's notes from playing the 2026.12.1 dev build. Fixed in the files means the game must restart to load it.

## Open
- See-through faces: a node next to a machine or the terminal shows a hole where its side should be. Cause: machine, terminal, lab and port blocks hid their neighbors' faces although their models are not full cubes. Fixed in the files (`noOcclusion` on those 12 blocks in `scripts/data/blocks.json`); needs a restart to check.
- No manual speed up. Fixed and self tested: right-click a node (empty hand) to bring its harvest closer, crouch and right-click a working machine to push its recipe ahead one second; 4 tick cooldown per block (`scripts/shared/manual.js`, numbers in `settings.json`). The first version errored on nodes (script block entity calls from a click event); nodes now only move their timer and harvest on their own tick.
- Placed blocks would not break. A survival probe client (`dev_client_shots.sh probe`) breaks a node in about 2 seconds, so breaking works; nodes, the terminal and the lab were unbreakable by design before, and machines took ~4.5 s. Now nodes, machines, terminal, lab and port are hardness 1.5 (about 2 s, so a tap speeds up and a hold picks up), belts 0.1. Platform tiles and the monument stay unbreakable. Still to confirm by hand.
- No sound. Cause found: the isolated test launcher writes soundCategory_master:0.0 into run/options.txt, so the game ran at zero master volume after every test run. dev_client_shots.sh now restores it afterward. Fix for a running game: Options, Music and Sounds, raise Master Volume. Sounds added: node harvest, machine finish, a whir while working, manual clicks, louder sell and buy.
- Z-fighting on top of the smelter (chimney top shared a plane with its lip). Fixed in the model generator; every other coplanar same-facing face pair in the machine models is now lifted 0.04 px by scripts/make_machine_models.py. Needs a restart to see.
- Belt texture animation replaced with real moving slats (straight, curved, splitter, merger). Needs a restart; not yet seen in the game.

# Playtest list

Casey's notes from playing the 2026.12.1 dev build. Fixed in the files means the game must restart to load it.

## Open
- See-through faces: a node next to a machine or the terminal shows a hole where its side should be. Cause: machine, terminal, lab and port blocks hid their neighbors' faces although their models are not full cubes. Fixed in the files (`noOcclusion` on those 12 blocks in `scripts/data/blocks.json`); needs a restart to check.
- No manual speed up. Fixed and self tested: left-click (tap) a node to bring its harvest closer, left-click a working machine to push its recipe ahead one second; 4 tick cooldown per block (`scripts/shared/manual.js`, numbers in `settings.json`). The first version errored on nodes (script block entity calls from a click event); nodes now only move their timer and harvest on their own tick.
- Placed blocks would not break. A survival probe client (`dev_client_shots.sh probe`) breaks a node in about 2 seconds, so breaking works; nodes, the terminal and the lab were unbreakable by design before, and machines took ~4.5 s. Now nodes, machines, terminal, lab and port are hardness 1.5 (about 2 s, so a tap speeds up and a hold picks up), belts 0.1. Platform tiles and the monument stay unbreakable. Still to confirm by hand.
- No sound. The files and sounds.json were fine, and the server calls do not fail. Only selling, buying and the collapse ever played one (and `be.getDimension` is missing on test fakes only). Added: node harvest, machine finish, a whir while working, manual clicks, louder sell and buy. Possible cause of total silence: the isolated test launcher mutes the java audio session; the session of the running game was unmuted by hand. Not heard by me.

# Playtest list

Casey's notes from playing the 2026.12.1 dev build. Fixed in the files means the game must restart to load it.

## Open
- See-through faces: a node next to a machine or the terminal shows a hole where its side should be. Cause: machine, terminal, lab and port blocks hid their neighbors' faces although their models are not full cubes. Fixed in the files (`noOcclusion` on those 12 blocks in `scripts/data/blocks.json`); needs a restart to check.
- No manual speed up. Fixed in the files and self tested: left-click a node to bring its harvest closer, left-click a working machine to push its recipe ahead one second; 4 tick cooldown per block (`scripts/shared/manual.js`, numbers in `settings.json`). Needs a restart to feel.
- Placed blocks cannot be picked up (machines, belts, terminal...). Investigate: hardness, drops, tool requirement, or something in the script blocking breaks.
- No sound. The files and sounds.json were fine, but only selling, buying and collapse played one, quietly. Now: node harvest, machine finish, a whir while a machine works, louder sell and buy, a click on manual pushes (two new sounds, machine and whir). Not heard by me; needs a restart.

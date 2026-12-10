# Playtest list

Casey's notes from playing the 2026.12.1 dev build. Fixed in the files means the game must restart to load it.

## Open
- See-through faces: a node next to a machine or the terminal shows a hole where its side should be. Cause: machine, terminal, lab and port blocks hid their neighbors' faces although their models are not full cubes. Fixed in the files (`noOcclusion` on those 12 blocks in `scripts/data/blocks.json`); needs a restart to check.

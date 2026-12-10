"""Draws the 18 item icons (16x16, transparent background) in code, so they share one palette and light direction.
Run: python art/build_items.py   (needs Pillow). Writes art/items/<id>.png."""
from pathlib import Path
from PIL import Image

OUT = Path(__file__).parent / "items"
OUT.mkdir(exist_ok=True)

def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

CHUNK = [
    "................",
    "................",
    ".....ooooo......",
    "....ohhhhmo.....",
    "...ohhmmmmmo....",
    "..ohhmmmmmmmo...",
    "..ohmmmmmmmmso..",
    ".ohmmmmmmmmmmso.",
    ".ohmmmmmmmmmmso.",
    ".ohmmmmmmmmmsso.",
    "..ohmmmmmmmsso..",
    "..oommmmmmsso...",
    "...ooommmssso...",
    ".....ooooooo....",
    "................",
    "................",
]
PILE = [
    "................",
    "................",
    "................",
    "................",
    ".......oo.......",
    "......ohhmo.....",
    ".....ohhmmmo....",
    "....ohhmmmmmo...",
    "...ohhmmmmmmso..",
    "..ohhmmmmmmmmso.",
    ".ohhmmmmmmmmmmso",
    ".ohmmmmmmmmmmsso",
    ".oommmmmmmmsssso",
    "..ooosssssssooo.",
    "................",
    "................",
]
SHARD = [
    "................",
    ".......oo.......",
    "......ohho......",
    ".....ohhhmo.....",
    ".....ohhmmo.....",
    "....ohhhmmmo....",
    "....ohhmmmmo....",
    "...ohhmmmmmmo...",
    "...ohmmmmmmso...",
    "...ohmmmmmsso...",
    "....ommmmsso....",
    "....oommmsso....",
    ".....ooossso....",
    ".......oooo.....",
    "................",
    "................",
]
PLATE = [
    "................",
    "................",
    "................",
    "..oooooooooooo..",
    ".ohhhhhhhhhhhmo.",
    ".ohmmmmmmmmmmso.",
    ".ohmmmmmmmmmmso.",
    ".ohmmmmmmmmmmso.",
    ".ohmmmmmmmmmmso.",
    ".ohmmmmmmmmmsso.",
    ".osssssssssssso.",
    "..oooooooooooo..",
    "................",
    "................",
    "................",
    "................",
]
BRICK = [
    "................",
    "................",
    "..oooooooooooo..",
    ".ohhhhhhhhhhhmo.",
    ".ohmmmmsmmmmmso.",
    ".ohmmmmsmmmmmso.",
    ".osssssssssssso.",
    ".ohmmsmmmmmmmso.",
    ".ohmmsmmmmmmmso.",
    ".ohmmsmmmmmmsso.",
    ".osssssssssssso.",
    "..oooooooooooo..",
    "................",
    "................",
    "................",
    "................",
]
LENS = [
    "................",
    "................",
    "......oooo......",
    "....oohhhhoo....",
    "...ohhhmmmmmo...",
    "..ohhhmmmmmmmo..",
    "..ohhmmmmmmmso..",
    "..ohmmmmmmmmso..",
    "..ohmmmmmmmsso..",
    "..ommmmmmmssso..",
    "...ommmmmsssso..",
    "....ooommssoo...",
    "......oooooo....",
    "................",
    "................",
    "................",
]

def draw(grid, ramp, speckles=(), name=""):
    o, h, m, s, a = (rgb(c) for c in ramp)
    colors = {"o": o, "h": h, "m": m, "s": s}
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(grid):
        assert len(row) == 16, (name, y, len(row))
        for x, ch in enumerate(row):
            if ch in colors:
                img.putpixel((x, y), colors[ch])
    for (x, y) in speckles:
        if img.getpixel((x, y))[3] and grid[y][x] in "mhs":
            img.putpixel((x, y), a)
    img.save(OUT / f"{name}.png")

P = "voidfactoryidle_"  # files are named by item id without the namespace
def item(name, grid, ramp, speck=()):
    draw(grid, ramp, speck, name)

item("rubble", CHUNK, ("#231d36", "#8798a8", "#5b6b7d", "#3f4a5a", "#c9d4dc"), [(6, 5), (9, 8), (5, 9), (10, 6)])
item("iron_chunk", CHUNK, ("#231d36", "#5b6b7d", "#3f4a5a", "#2b3440", "#c4642a"), [(5, 6), (9, 5), (8, 9), (11, 8), (4, 9)])
item("copper_chunk", CHUNK, ("#231d36", "#5b6b7d", "#3f4a5a", "#2b3440", "#b07a45"), [(5, 5), (7, 7), (9, 9), (11, 6), (6, 10)])
item("crystal_shard", SHARD, ("#14111f", "#8ff0f4", "#35b6c4", "#1f7a8c", "#c9d4dc"), [(6, 4), (7, 7)])
item("sand_pile", PILE, ("#b07a45", "#f7e4a8", "#f0d487", "#cfa95c", "#e2c070"), [(6, 8), (9, 9), (11, 10), (4, 10)])
item("ember_dust", PILE, ("#7a3b1e", "#ffd77a", "#f2a03d", "#c4642a", "#ffd77a"), [(7, 7), (9, 9), (5, 10), (11, 11)])
item("stone_dust", PILE, ("#3f4a5a", "#c9d4dc", "#8798a8", "#5b6b7d", "#c9d4dc"), [(7, 8), (10, 10), (5, 11)])
item("iron_dust", PILE, ("#2b3440", "#8798a8", "#5b6b7d", "#3f4a5a", "#c4642a"), [(7, 8), (10, 10), (5, 11)])
item("copper_dust", PILE, ("#7a3b1e", "#f2a03d", "#c4642a", "#8b5a2b", "#35b6c4"), [(7, 8), (10, 10), (5, 11)])
item("crystal_dust", PILE, ("#1f7a8c", "#c9d4dc", "#8ff0f4", "#35b6c4", "#ffffff"), [(7, 8), (10, 10), (5, 11)])
item("clean_iron_dust", PILE, ("#3f4a5a", "#c9d4dc", "#8798a8", "#5b6b7d", "#8ff0f4"), [(7, 8), (10, 10), (5, 11), (9, 6)])
item("clean_copper_dust", PILE, ("#7a3b1e", "#ffd77a", "#f2a03d", "#c4642a", "#8ff0f4"), [(7, 8), (10, 10), (5, 11), (9, 6)])
item("refined_stone", BRICK, ("#3f4a5a", "#c9d4dc", "#8798a8", "#5b6b7d", "#c9d4dc"))
item("iron_plate", PLATE, ("#231d36", "#c9d4dc", "#8798a8", "#5b6b7d", "#c9d4dc"), [(3, 5), (12, 5), (3, 9), (12, 9)])
item("copper_plate", PLATE, ("#7a3b1e", "#ffd77a", "#f2a03d", "#8b5a2b", "#ffd77a"), [(3, 5), (12, 5), (3, 9), (12, 9)])
item("lens", LENS, ("#1f7a8c", "#ffffff", "#8ff0f4", "#35b6c4", "#ffffff"), [(5, 4), (6, 5)])
item("ember_crystal", SHARD, ("#7a3b1e", "#ffd77a", "#f2a03d", "#c4642a", "#ffffff"), [(6, 4), (7, 7)])
item("ember_alloy", PLATE, ("#14111f", "#c4642a", "#7a3b1e", "#342b4f", "#ffd77a"), [(4, 6), (6, 7), (8, 6), (10, 8), (7, 9), (11, 6)])
print(len(list(OUT.glob("*.png"))), "icons")

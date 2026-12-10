"""Builds the candidate block textures in art/blocks/ from the generated drafts plus faces drawn exactly here.
Run: python art/build_blocks.py   (needs Pillow). Sources: draft1/ and draft2/ (PixelLab output), everything else is drawn in code."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
OUT = HERE / "blocks"
OUT.mkdir(exist_ok=True)

def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

DARK = rgb("#231d36"); BELT = rgb("#2b3440"); BELT_D = rgb("#1f2530"); RAIL = rgb("#8798a8"); RAIL_L = rgb("#c9d4dc"); RAIL_D = rgb("#5b6b7d")
YEL = rgb("#ffd77a"); AMB = rgb("#f2a03d"); TEAL = rgb("#35b6c4"); TEAL_D = rgb("#1f7a8c")

def copy(src, name):
    Image.open(HERE / src).convert("RGBA").save(OUT / f"{name}.png")

# generated faces we keep
copy("draft1/tile_1.png", "stone_node")
copy("draft1/tile_3.png", "iron_node")
copy("draft1/tile_4.png", "copper_node")
copy("draft1/tile_5.png", "crystal_node")
copy("draft1/tile_6.png", "ember_node")
copy("draft1/tile_9.png", "monument_foundation")
copy("draft1/tile_10.png", "monument_pillar_side")
copy("draft1/tile_11.png", "monument_core")
copy("draft1/tile_14.png", "machine_top")
copy("draft1/tile_15.png", "void_edge")
copy("draft2/tile_4.png", "trade_terminal_front")
copy("draft2/tile_8.png", "trade_terminal_side")
copy("draft2/tile_12.png", "auto_harvester_front")
copy("draft2/tile_13.png", "monument_port_front")
copy("draft2/tile_14.png", "crusher_front")
copy("draft2/tile_15.png", "smelter_front")
copy("draft3/tile_2.png", "washer_front")
copy("draft3/tile_6.png", "infuser_front")
copy("draft3/tile_10.png", "monument_conduit_ring")

# platform tile: draft panel seams plus a teal circuit trace
im = Image.open(HERE / "draft2/tile_0.png").convert("RGBA")
for x in range(2, 7):
    im.putpixel((x, 5), TEAL_D)
for y in range(5, 8):
    im.putpixel((6, y), TEAL_D)
im.putpixel((6, 8), TEAL); im.putpixel((2, 5), TEAL)
for x in range(10, 14):
    im.putpixel((x, 11), TEAL_D)
im.putpixel((13, 11), TEAL)
im.save(OUT / "platform_tile.png")

# machine casing: plates and four bolts
im = Image.open(HERE / "draft2/tile_9.png").convert("RGBA")
for (x, y) in [(2, 2), (13, 2), (2, 13), (13, 13)]:
    im.putpixel((x, y), DARK); im.putpixel((x - 1 if x > 8 else x + 1, y - 1 if y > 8 else y + 1), RAIL_L)
im.save(OUT / "machine_casing.png")

# sand: soft ripples in three tans
S1, S2, S3, S4 = rgb("#f0d487"), rgb("#e2c070"), rgb("#cfa95c"), rgb("#f7e4a8")
im = Image.new("RGBA", (16, 16), S1)
for y0 in (2, 6, 10, 14):
    for x in range(16):
        off = [0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1, 1, 0, 0][x]
        y = y0 + off
        if 0 <= y < 16:
            im.putpixel((x, y), S2)
        if 0 <= y + 1 < 16 and x % 2 == 0:
            im.putpixel((x, y + 1), S4)
for (x, y) in [(3, 4), (11, 8), (6, 12), (13, 1), (1, 9), (9, 15)]:
    im.putpixel((x, y), S3)
im.save(OUT / "sand_node.png")

# belts
def belt_base():
    t = Image.new("RGBA", (16, 16), BELT)
    for y in range(0, 16, 4):
        for x in range(2, 14):
            t.putpixel((x, y), BELT_D)
    for y in range(16):
        for x in (0, 1):
            t.putpixel((x, y), RAIL_L if x == 0 else RAIL)
        for x in (14, 15):
            t.putpixel((x, y), RAIL if x == 14 else RAIL_D)
    return t

def line(t, a, b, c):
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n if n else x0); y = round(y0 + (y1 - y0) * i / n if n else y0)
        if 2 <= x <= 13:
            t.putpixel((x, y), c)

def chevron(t, cx, top, c=YEL, shade=AMB):
    rows = [(0,), (-1, 0, 1), (-2, -1, 1, 2), (-3, -2, 2, 3)]
    for i, offs in enumerate(rows):
        for o in offs:
            x = cx + o
            if 2 <= x <= 13:
                t.putpixel((x, top + i), c if i < 2 else shade)

belt = belt_base()
chevron(belt, 8, 1); chevron(belt, 8, 9)
belt.save(OUT / "conveyor_belt_top.png")

# splitter: one lane in, two out left and right
sp = belt_base()
for y in range(8, 15):
    sp.putpixel((7, y), YEL); sp.putpixel((8, y), YEL)
for i in range(5):
    sp.putpixel((7 - i, 7 - i), YEL); sp.putpixel((8 + i, 7 - i), YEL)
    sp.putpixel((7 - i, 8 - i), AMB); sp.putpixel((8 + i, 8 - i), AMB)
for (x, y) in [(2, 3), (3, 3), (2, 4), (13, 3), (12, 3), (13, 4), (2, 2), (13, 2)]:
    sp.putpixel((x, y), YEL)
sp.save(OUT / "splitter_top.png")

# merger: two lanes in, one out
mg = belt_base()
for y in range(1, 8):
    mg.putpixel((7, y), YEL); mg.putpixel((8, y), YEL)
for i in range(5):
    mg.putpixel((7 - i, 8 + i), YEL); mg.putpixel((8 + i, 8 + i), YEL)
    mg.putpixel((7 - i, 9 + i) if 9 + i < 16 else (7 - i, 15), AMB); mg.putpixel((8 + i, 9 + i) if 9 + i < 16 else (8 + i, 15), AMB)
chevron(mg, 8, 0)
mg.save(OUT / "merger_top.png")

print(sorted(p.name for p in OUT.iterdir()))

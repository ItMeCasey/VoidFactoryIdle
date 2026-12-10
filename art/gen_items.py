"""Item icons built from construction rules of real item art: big silhouettes that fill the 16x16 canvas, a light from the top left,
hard facets with a bright 1px edge on the lit side and a dark rim on the shadow side, dithered noise inside faces, and clusters of
chunks. Original art, drawn procedurally with fixed seeds. Run: python art/gen_items.py  ->  art/items3/<id>.png"""
import random
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).parent / "items3"
OUT.mkdir(exist_ok=True)

def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

R = {  # 7 shades each, hue shifts toward warm in the lights and cool in the darks
    "iron": ["#2a2418", "#4a4332", "#6f6650", "#9a8b72", "#c8b496", "#e8d4b8", "#fbeede"],
    "rock": ["#14131c", "#2a2b38", "#454859", "#626676", "#868b99", "#aeb2bd", "#d6d9e0"],
    "copper": ["#2c1410", "#5e2a1c", "#8f4326", "#c0602f", "#e5845a", "#f6a88a", "#ffd9c2"],
    "verd": ["#0e2a26", "#17493f", "#237a62", "#37a987", "#6fd3ad", "#a8ecd0", "#dcfff0"],
    "cyan": ["#0a2431", "#0f4a5e", "#1b7d93", "#2fb3c6", "#66dcea", "#a6f3f8", "#eaffff"],
    "sand": ["#5e4a2a", "#8c7140", "#b8995a", "#d8bd78", "#ecd898", "#f7eab8", "#fffbe0"],
    "ember": ["#2e0e06", "#6e220c", "#b04014", "#e0681c", "#f79a2e", "#ffcf58", "#fff3b0"],
    "steel": ["#1a2030", "#34405a", "#56647f", "#7e8da6", "#a8b6cc", "#d0dae8", "#f4f8fc"],
    "violet": ["#160d2c", "#2f1d5c", "#4d2fa0", "#7050d8", "#9c7cff", "#c6b0ff", "#eee6ff"],
    "stone": ["#1c1c22", "#34353d", "#51535e", "#747783", "#9a9da9", "#c0c3cc", "#e4e6ec"],
}

def new():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))

def inside(img, x, y):
    return 0 <= x < 16 and 0 <= y < 16 and img.getpixel((x, y))[3] > 0

def mask_from(draw_fn):
    m = Image.new("L", (16, 16), 0)
    draw_fn(ImageDraw.Draw(m))
    return {(x, y) for y in range(16) for x in range(16) if m.getpixel((x, y)) > 0}

def depth_map(mask):
    depth = {}
    frontier = [p for p in mask if any((p[0] + dx, p[1] + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for p in frontier:
        depth[p] = 1
    d = 1
    while frontier:
        d += 1
        nxt = []
        for (x, y) in frontier:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q in mask and q not in depth:
                    depth[q] = d
                    nxt.append(q)
        frontier = nxt
    return depth

def lit_lump(mask, ramp, seed, contrast=1.0, noise=0.14, accents=(), chunk_ramp=None, chunks=0):
    """Shades a mask as a rounded lump lit from the top left, with rim light and rim shadow, dither noise and optional light chunks."""
    rnd = random.Random(seed)
    colors = [rgb(c) for c in R[ramp]]
    depth = depth_map(mask)
    img = new()
    def dep(x, y):
        return depth.get((x, y), 0)
    for (x, y) in mask:
        gx = (dep(x + 1, y) - dep(x - 1, y)) / 2.0
        gy = (dep(x, y + 1) - dep(x, y - 1)) / 2.0
        light = -(gx * -0.7 + gy * -0.7)  # surface facing the top left is lighter
        b = 0.5 + 0.32 * light * contrast + 0.06 * min(dep(x, y), 3) + rnd.uniform(-noise, noise)
        idx = max(0, min(6, int(b * 7)))
        img.putpixel((x, y), colors[idx])
    # rim: shadow side dark, lit side bright
    for (x, y) in mask:
        left, up = (x - 1, y) not in mask, (x, y - 1) not in mask
        right, down = (x + 1, y) not in mask, (x, y + 1) not in mask
        if right or down:
            img.putpixel((x, y), colors[0 if (right and down) or rnd.random() < 0.6 else 1])
        elif left or up:
            img.putpixel((x, y), colors[min(6, 4 + (1 if rnd.random() < 0.5 else 0))])
    # light chunks: 2 to 4 pixel clusters brighter than the body, like the lumps in raw ores
    cr = [rgb(c) for c in R[chunk_ramp or ramp]]
    inner = [p for p in mask if depth[p] >= 2]
    for _ in range(chunks):
        if not inner:
            break
        cx, cy = rnd.choice(inner)
        cells = {(cx, cy)}
        for _ in range(rnd.randint(2, 4)):
            ox, oy = rnd.choice(list(cells))
            n = (ox + rnd.choice((-1, 0, 1)), oy + rnd.choice((0, 1)))
            if n in mask and depth[n] >= 2:
                cells.add(n)
        for (x, y) in cells:
            lit = (x - 1, y) not in cells or (x, y - 1) not in cells
            shade = 5 if lit else 4
            if (x + 1, y) not in cells or (x, y + 1) not in cells:
                shade = 3
            img.putpixel((x, y), cr[shade])
    for (x, y, c) in accents:
        if (x, y) in mask:
            img.putpixel((x, y), rgb(c))
    return img

def save(img, name):
    img.save(OUT / f"{name}.png")

def ellipses(*es):
    def f(d):
        for (x0, y0, x1, y1) in es:
            d.ellipse([x0, y0, x1, y1], fill=255)
    return mask_from(f)

def bar(ramp, top_h=5, thick=4, length=13, slope=0.2, rivets=False, glow=None, seed=1):
    """A three quarter view bar: light top face, mid front face, dark end, bright edge on top, dark rim below."""
    rnd = random.Random(seed)
    c = [rgb(x) for x in R[ramp]]
    img = new()
    x0 = 1
    base_y = 14 - thick  # bottom of the top face at the left end
    def y_at(x, off):
        return base_y - top_h + off - (x - x0) * slope
    # top face: parallelogram sloping up to the right
    for x in range(x0, x0 + length):
        ytop = int(round(y_at(x, 0)))
        ybot = int(round(y_at(x, top_h)))
        for y in range(ytop, ybot + 1):
            if 0 <= y < 16 and x < 16:
                t = (y - ytop) / max(1, ybot - ytop)
                shade = 6 if t < 0.34 else 5 if t < 0.8 else 4
                if rnd.random() < 0.12:
                    shade -= 1
                img.putpixel((x, y), c[shade])
        for k in range(thick):  # front face below the top face
            y = ybot + 1 + k
            if 0 <= y < 16 and x < 16:
                img.putpixel((x, y), c[3 if k < thick - 1 else 2] if rnd.random() > 0.1 else c[2])
    # right end face
    xe = x0 + length
    for k in range(top_h + thick):
        y = int(round(y_at(xe - 1, 0))) + k + 1
        if 0 <= y < 16 and xe < 16:
            img.putpixel((xe, y), c[2 if k < top_h else 1])
    # bright edge along the top of the top face, dark rim along the bottom and the end
    for (x, y) in [(x, y) for y in range(16) for x in range(16) if inside(img, x, y)]:
        if not inside(img, x, y - 1):
            img.putpixel((x, y), c[6] if rnd.random() > 0.15 else c[5])
        if not inside(img, x, y + 1) or not inside(img, x + 1, y):
            img.putpixel((x, y), c[0] if rnd.random() > 0.35 else c[1])
    if glow:
        g = [rgb(x) for x in R[glow]]
        for (x, y) in [(x, y) for y in range(16) for x in range(16) if inside(img, x, y)]:
            if rnd.random() < 0.14 and img.getpixel((x, y)) not in (c[0], c[1]):
                img.putpixel((x, y), g[rnd.choice((3, 4, 5))])
    return img


import math

def gem(ramp, polygon, cx, cy, seed, wedges=8, table=0.42, stretch=(1.0, 1.0), sparkle=True):
    """Faceted gem: wedge facets around the centre, a bright table in the middle, lit from the top left, dark rim."""
    rnd = random.Random(seed)
    c = [rgb(x) for x in R[ramp]]
    mask = mask_from(lambda d: d.polygon(polygon, fill=255))
    img = new()
    depth = depth_map(mask)
    maxr = max(math.hypot((x - cx) / stretch[0], (y - cy) / stretch[1]) for (x, y) in mask) or 1
    for (x, y) in mask:
        dx, dy = (x - cx) / stretch[0], (y - cy) / stretch[1]
        r = math.hypot(dx, dy) / maxr
        ang = math.atan2(dy, dx)
        wedge = int(((ang + math.pi) / (2 * math.pi)) * wedges) % wedges
        facing = math.cos((wedge + 0.5) * 2 * math.pi / wedges - math.pi - math.radians(225 - 180))
        base = 3.2 + 1.9 * facing
        if r < table:
            base = 5.3 + 0.6 * facing
        base += rnd.uniform(-0.35, 0.35)
        img.putpixel((x, y), c[max(1, min(6, int(round(base))))])
    for (x, y) in mask:
        right, down = (x + 1, y) not in mask, (x, y + 1) not in mask
        left, up = (x - 1, y) not in mask, (x, y - 1) not in mask
        if right or down:
            img.putpixel((x, y), c[0 if (right and down) else 1])
        elif left or up:
            img.putpixel((x, y), c[5])
    if sparkle:
        inner = sorted((p for p in mask if depth[p] >= 2), key=lambda p: p[0] + p[1])
        if inner:
            x, y = inner[0]
            img.putpixel((x, y), c[6])
            if (x + 1, y) in mask and depth[(x + 1, y)] >= 2:
                img.putpixel((x + 1, y), c[6])
    return img

def heap(ramp, seed, peak_x, height, half_w, base_y=14, grains=4, contrast=1.25, chunks=2, chunk_ramp=None, sparks=0):
    rnd = random.Random(seed)
    m = set()
    top = base_y - height + 1
    for y in range(top, base_y + 1):
        t = (y - top) / max(1, height - 1)
        hw = half_w * (t ** 0.75)
        l = peak_x - hw * (0.85 + rnd.uniform(-0.1, 0.25))
        r = peak_x + hw * (0.85 + rnd.uniform(-0.1, 0.25))
        for x in range(int(round(l)), int(round(r)) + 1):
            if 0 <= x < 16:
                m.add((x, y))
    img = lit_lump(m, ramp, seed, contrast=contrast, noise=0.2, chunks=chunks, chunk_ramp=chunk_ramp)
    c = [rgb(x) for x in R[chunk_ramp or ramp]]
    for _ in range(grains):
        gx = rnd.choice([x for x in range(1, 15)])
        gy = base_y + rnd.choice((0, 1)) if rnd.random() < 0.5 else base_y - 1
        if 0 <= gy < 16 and (gx, gy) not in m and not inside(img, gx, gy):
            img.putpixel((gx, gy), c[rnd.choice((3, 4))])
    for _ in range(sparks):
        pts = [p for p in m if p[1] < base_y - 2]
        if pts:
            x, y = rnd.choice(pts)
            img.putpixel((x, y), c[6])
    return img

# --- raw: big lit lumps --------------------------------------------------------------------------
save(lit_lump(ellipses((1, 3, 10, 12), (6, 5, 14, 13), (4, 8, 12, 14)), "iron", 11, chunks=3), "iron_chunk")
cu = lit_lump(ellipses((1, 4, 9, 13), (6, 2, 15, 11), (3, 9, 13, 14)), "copper", 5, chunks=3, chunk_ramp="copper")
vm = ellipses((1, 9, 5, 14), (10, 9, 15, 13))
vimg = lit_lump(vm, "verd", 7, chunks=0)
for p in vm:
    cu.putpixel(p, vimg.getpixel(p)) if inside(cu, *p) and random.Random(p[0] * 31 + p[1]).random() < 0.8 else None
save(cu, "copper_chunk")
save(lit_lump(ellipses((1, 6, 9, 14), (6, 2, 14, 11), (4, 8, 14, 14)), "rock", 33, contrast=1.3, noise=0.2, chunks=5), "rubble")

# --- bars ----------------------------------------------------------------------------------------
save(bar("steel", seed=3), "iron_plate")
save(bar("copper", seed=4), "copper_plate")
save(bar("stone", seed=6), "refined_stone")
save(bar("violet", seed=8, glow="ember"), "ember_alloy")

# --- gems ----------------------------------------------------------------------------------------
save(gem("cyan", [(8, 1), (13, 3), (14, 8), (12, 13), (8, 14), (3, 12), (2, 7), (4, 3)], 8, 7.5, 2, wedges=8, table=0.4), "lens")
save(gem("ember", [(5, 2), (11, 2), (14, 6), (13, 10), (8, 14), (3, 10), (2, 6)], 8, 7.5, 5, wedges=6, table=0.45), "ember_crystal")
save(gem("cyan", [(11, 1), (15, 1), (15, 5), (6, 14), (2, 14), (1, 10)], 8, 7.5, 9, wedges=6, table=0.3, stretch=(1.6, 0.7)), "crystal_shard")

# --- heaps: each its own silhouette -------------------------------------------------------------
save(heap("sand", 1, 8, 10, 7, grains=5, chunks=3), "sand_pile")
save(heap("ember", 2, 7, 11, 7, grains=3, chunks=4, sparks=3), "ember_dust")
save(heap("stone", 3, 9, 9, 7, grains=4, chunks=3), "stone_dust")
save(heap("rock", 4, 6, 10, 7, grains=4, chunks=3, chunk_ramp="copper"), "iron_dust")
save(heap("copper", 5, 8, 10, 7, grains=5, chunks=3), "copper_dust")
save(heap("cyan", 6, 8, 11, 6, grains=4, chunks=3), "crystal_dust")
save(heap("steel", 7, 7, 9, 7, grains=5, chunks=3, sparks=2), "clean_iron_dust")
save(heap("ember", 8, 9, 10, 7, grains=4, chunks=4, sparks=2), "clean_copper_dust")

print(len(list(OUT.glob("*.png"))), "icons")

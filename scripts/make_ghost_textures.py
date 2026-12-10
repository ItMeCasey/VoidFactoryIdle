#!/usr/bin/env python3
"""Makes the translucent ghost textures of the monument blocks from the solid ones: the same pattern, tinted pale blue, about 45% opaque,
with a brighter edge so the shape of a ghost block reads against the void. Run: python scripts/make_ghost_textures.py (needs Pillow)."""
from pathlib import Path
from PIL import Image

TEX = Path(__file__).resolve().parent / "assets" / "voidfactoryidle" / "textures" / "block"
SOURCES = {
    "ghost_foundation": "monument_foundation",
    "ghost_pillar_side": "monument_pillar_side",
    "ghost_conduit_ring": "monument_conduit_ring",
    "ghost_core": "monument_core",
}
TINT = (143, 214, 255)
EDGE = (190, 235, 255)

def ghost(src):
    im = Image.open(src).convert("RGBA")
    out = Image.new("RGBA", im.size)
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            lum = (r * 299 + g * 587 + b * 114) / 1000
            # keep the pattern (light and dark pixels), pull the colour toward the ghost tint
            mix = lambda c, t: int(c * 0.35 + t * 0.65)
            shade = 0.30 + 0.95 * (lum / 255)
            col = tuple(min(255, int(mix(c, t) * shade + 20)) for c, t in zip((r, g, b), TINT))
            alpha = int(60 + 150 * (lum / 255))
            if x in (0, im.width - 1) or y in (0, im.height - 1):
                col, alpha = EDGE, 200
            out.putpixel((x, y), col + (alpha,))
    return out

for name, source in SOURCES.items():
    ghost(TEX / f"{source}.png").save(TEX / f"{name}.png")
print("made", len(SOURCES), "ghost textures in", TEX)

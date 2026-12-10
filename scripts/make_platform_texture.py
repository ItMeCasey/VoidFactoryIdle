#!/usr/bin/env python3
"""Draws the platform tile: a clean checkered laboratory floor. Four 8x8 squares in two light tones, a thin groove between squares and nothing
else. The checker continues across neighboring tiles (the pattern is 16x16, edges grooved on the
right and bottom only), so a platform reads as one large clean floor.

Run: python scripts/make_platform_texture.py   (writes assets/voidfactoryidle/textures/block/platform_tile.png)
"""
import sys
from pathlib import Path

from PIL import Image

LIGHT = (228, 234, 242)
MID = (206, 214, 226)
GROOVE = (150, 162, 182)


def tile():
    im = Image.new("RGBA", (16, 16))
    px = im.load()
    for y in range(16):
        for x in range(16):
            quad = (x // 8) + (y // 8)
            base = LIGHT if quad % 2 == 0 else MID
            lx, ly = x % 8, y % 8
            col = GROOVE if (lx == 7 or ly == 7) else base   # a thin groove at the right and bottom of every square
            px[x, y] = col + (255,)
    return im


def main():
    out = Path(__file__).resolve().parent / "assets/voidfactoryidle/textures/block/platform_tile.png" if len(sys.argv) < 2 else Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    tile().save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()

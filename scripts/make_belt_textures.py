#!/usr/bin/env python3
"""Draws the conveyor belt textures (the model itself is built in Blockbench, art/conveyor_belt.bbmodel):

  conveyor_belt_plain.png             the belt surface (static); the movement is real: slats drawn by MachineRenderer travel along it
  belt_slat.png                       the texture of those slats
  belt_frame.png                      steel frame and rails
  belt_roller.png                     the rollers at both ends
  splitter_top.png, merger_top.png    kept as they are (static junction symbols)
  belt_surface_f0.png (art/)          frame 0, used while modeling in Blockbench

Run: python scripts/make_belt_textures.py
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
DIR = ROOT / "assets/voidfactoryidle/textures/block"
ART = ROOT.parent / "art"

RUBBER = (26, 30, 42)
TREAD = (44, 50, 70)
TREAD_HI = (62, 70, 94)
AMBER = (242, 160, 61)
AMBER_D = (178, 110, 40)


def surface_frame(shift):
    """One 16x16 frame of the belt, everything moved `shift` pixels toward the top (wrapping)."""
    base = Image.new("RGBA", (16, 16), RUBBER + (255,))
    px = base.load()
    for y in range(16):
        for x in range(16):
            if y % 4 == 0:
                px[x, y] = TREAD_HI + (255,)
            elif y % 4 == 1:
                px[x, y] = TREAD + (255,)
    # amber chevrons pointing up, one every 8 pixels, centered
    for top in (1, 9):
        for i in range(4):
            for dx, col in ((-i, AMBER), (i, AMBER)):
                x = 8 + dx
                y = top + i
                if 0 <= x < 16 and 0 <= y < 16:
                    px[x, y] = col + (255,)
                    if i < 3 and 0 <= y + 1 < 16:
                        px[x, y + 1] = AMBER_D + (255,)
    out = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            out.putpixel((x, y), base.getpixel((x, (y + shift) % 16)))
    return out


def curve_frame(k):
    """The belt turning a quarter circle: the ring between radius 2 and 14 around the top left corner, entering at the left edge and
    leaving at the top edge. Treads are spokes that travel around the ring (a quarter turn of a spoke spacing every 4 frames)."""
    import math
    im = Image.new("RGBA", (16, 16))
    px = im.load()
    for y in range(16):
        for x in range(16):
            cx, cy = x + 0.5, y + 0.5
            r = math.hypot(cx, cy)
            theta = math.degrees(math.atan2(cy, cx))   # 90 at the entry edge, 0 at the exit edge
            if r < 2.0:
                px[x, y] = (54, 60, 80, 255)
            elif r > 14.0:
                px[x, y] = (70, 78, 98, 255)
                if x in (15,) or y in (15,):
                    px[x, y] = (96, 106, 130, 255)
            else:
                phase = (theta - 5.625 * k) % 22.5
                index = int((theta - 5.625 * k) // 22.5)
                col = RUBBER
                if phase < 5.0:
                    col = TREAD_HI
                elif phase < 10.0:
                    col = TREAD
                if 6.5 <= r < 9.5 and phase < 5.0 and index % 2 == 0:
                    col = AMBER
                elif 6.5 <= r < 9.5 and phase < 10.0 and index % 2 == 0:
                    col = AMBER_D
                px[x, y] = col + (255,)
    return im


def frame():
    im = Image.new("RGBA", (16, 16), (70, 78, 98, 255))
    px = im.load()
    for y in range(16):
        for x in range(16):
            if y in (0, 15) or x in (0, 15):
                px[x, y] = (96, 106, 130, 255)
            elif y in (1, 14):
                px[x, y] = (54, 60, 80, 255)
    for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13)):
        px[x, y] = (150, 160, 182, 255)
        px[x + (1 if x < 8 else -1), y] = (36, 40, 56, 255)
    return im


def roller():
    im = Image.new("RGBA", (16, 16), (120, 130, 154, 255))
    px = im.load()
    for y in range(16):
        for x in range(16):
            band = x % 4
            px[x, y] = ((168, 178, 200, 255), (132, 142, 166, 255), (96, 106, 130, 255), (72, 80, 102, 255))[band]
    for y in range(16):
        px[0, y] = (60, 66, 86, 255)
        px[15, y] = (60, 66, 86, 255)
    return im


def plain():
    """The belt surface under the moving slats: dark rubber with faint lane lines (it does not move; the slats are real moving parts)."""
    im = Image.new("RGBA", (16, 16), RUBBER + (255,))
    px = im.load()
    for y in range(16):
        for x in range(16):
            if x in (0, 15):
                px[x, y] = TREAD + (255,)
            elif (x + y) % 8 == 0:
                px[x, y] = (32, 37, 52, 255)
    return im


def slat():
    """One slat of the belt (a thin steel bar with an amber top stripe), drawn by MachineRenderer as a moving part."""
    im = Image.new("RGBA", (16, 16), TREAD_HI + (255,))
    px = im.load()
    for y in range(16):
        for x in range(16):
            if y in (6, 7, 8, 9):
                px[x, y] = AMBER + (255,) if y in (7, 8) else AMBER_D + (255,)
            elif y in (0, 15):
                px[x, y] = TREAD + (255,)
    return im


def main():
    ART.mkdir(exist_ok=True)
    for old in ("conveyor_belt_top.png", "conveyor_belt_top.png.mcmeta", "conveyor_belt_curve_l.png", "conveyor_belt_curve_l.png.mcmeta",
                "conveyor_belt_curve_r.png", "conveyor_belt_curve_r.png.mcmeta"):
        (DIR / old).unlink(missing_ok=True)   # the texture animation is gone: the belts move through real parts now
    plain().save(DIR / "conveyor_belt_plain.png")
    slat().save(DIR / "belt_slat.png")
    plain().save(ART / "belt_surface.png")
    frame().save(DIR / "belt_frame.png")
    roller().save(DIR / "belt_roller.png")
    frame().save(ART / "belt_frame.png")
    roller().save(ART / "belt_roller.png")
    print("wrote the belt textures: the plain surface, the slat, the frame and the roller")


if __name__ == "__main__":
    main()

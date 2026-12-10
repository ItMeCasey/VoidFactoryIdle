#!/usr/bin/env python3
"""Draws the small texture set the machine models are built from (the models are built in Blockbench and written by make_machine_models.py):

  mach_steel, mach_dark, mach_brass, mach_rubber, mach_hazard     solid materials with a faint brushed grain and a darker edge
  mach_amber, mach_teal, mach_violet                              glowing parts (hot metal, energy, void)
  mach_glass                                                      a pale blue glass panel

Run: python scripts/make_machine_textures.py
"""
import random
from pathlib import Path

from PIL import Image

DIR = Path(__file__).resolve().parent / "assets/voidfactoryidle/textures/block"
ART = Path(__file__).resolve().parent.parent / "art"

MATERIALS = {
    "mach_steel": (128, 138, 158),
    "mach_dark": (50, 56, 74),
    "mach_brass": (192, 150, 72),
    "mach_rubber": (28, 30, 40),
    "mach_amber": (244, 164, 66),
    "mach_teal": (70, 196, 208),
    "mach_violet": (146, 100, 255),
    "mach_glass": (170, 208, 226),
}


def shade(col, k):
    return tuple(max(0, min(255, int(c * k))) for c in col)


def solid(name, base):
    rnd = random.Random(name)
    im = Image.new("RGBA", (16, 16))
    px = im.load()
    glow = name in ("mach_amber", "mach_teal", "mach_violet")
    for y in range(16):
        for x in range(16):
            k = 1.0 + (rnd.random() - 0.5) * 0.06 + (0.05 if y % 4 == 0 else 0.0)   # a faint grain
            if glow:
                d = max(abs(x - 7.5), abs(y - 7.5)) / 8.0
                k = 1.25 - 0.45 * d                                                   # bright in the middle, dimmer at the edge
            elif x in (0, 15) or y in (0, 15):
                k *= 0.82                                                             # a darker edge
            px[x, y] = shade(base, k) + (255,)
    return im


def hazard():
    im = Image.new("RGBA", (16, 16))
    px = im.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = ((236, 190, 50, 255) if ((x + y) // 4) % 2 == 0 else (34, 36, 46, 255))
    return im


def main():
    ART.mkdir(exist_ok=True)
    for name, base in MATERIALS.items():
        im = solid(name, base)
        im.save(DIR / f"{name}.png")
        im.save(ART / f"{name}.png")
    h = hazard()
    h.save(DIR / "mach_hazard.png")
    h.save(ART / "mach_hazard.png")
    print("wrote", len(MATERIALS) + 1, "machine material textures")


if __name__ == "__main__":
    main()

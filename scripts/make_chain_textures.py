#!/usr/bin/env python3
"""Draws the block textures of the production-chain expansion (docs/depth.md), in the style of the existing ones:

  carbon_node, tin_node, silver_node, void_node    the existing node patterns recolored by brightness
  alloy_furnace_front, press_front, assembler_front, void_reactor_front, research_lab_front    drawn on the machine casing

Run: python scripts/make_chain_textures.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

DIR = Path(__file__).resolve().parent / "assets/voidfactoryidle/textures/block"


def load(name):
    return Image.open(DIR / f"{name}.png").convert("RGBA")


def lum(p):
    return (p[0] * 0.3 + p[1] * 0.59 + p[2] * 0.11) / 255.0


def ramp(t, stops):
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            k = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3))
    return stops[-1][1]


def recolor(src, stops, gain=1.0):
    out = Image.new("RGBA", src.size)
    for y in range(src.height):
        for x in range(src.width):
            p = src.getpixel((x, y))
            out.putpixel((x, y), ramp(lum(p) * gain, stops) + (255,))
    return out


NODES = {
    # name: (pattern to recolor, brightness ramp from background to the brightest speck)
    "carbon_node": ("iron_node", [(0.0, (14, 14, 20)), (0.15, (22, 22, 30)), (0.4, (58, 60, 74)), (0.75, (96, 100, 120)), (1.0, (150, 156, 176))]),
    "tin_node": ("iron_node", [(0.0, (22, 26, 34)), (0.15, (34, 40, 52)), (0.4, (120, 134, 150)), (0.75, (190, 202, 214)), (1.0, (240, 246, 250))]),
    "silver_node": ("copper_node", [(0.0, (22, 26, 36)), (0.2, (36, 42, 58)), (0.45, (120, 140, 176)), (0.75, (200, 214, 240)), (1.0, (255, 255, 255))]),
    "aether_node": ("crystal_node", [(0.0, (14, 24, 34)), (0.2, (24, 44, 62)), (0.45, (90, 170, 210)), (0.75, (170, 236, 255)), (1.0, (255, 250, 220))]),
    "void_node": ("crystal_node", [(0.0, (10, 6, 22)), (0.2, (24, 12, 52)), (0.45, (92, 40, 190)), (0.75, (170, 96, 255)), (1.0, (240, 200, 255))]),
}


def px(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c + (255,))


def rect(im, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(im, x, y, c)


DARK = (16, 13, 28)
PANEL = (30, 26, 48)
STEEL = (140, 150, 168)
STEEL_D = (84, 92, 112)
AMBER = (242, 160, 61)
TEAL = (53, 182, 196)
VIOLET = (138, 92, 255)


def alloy_furnace():
    im = load("machine_casing")
    rect(im, 2, 3, 13, 11, DARK)
    rect(im, 3, 4, 7, 10, (150, 70, 20))
    rect(im, 4, 5, 6, 9, AMBER)
    px(im, 5, 7, (255, 230, 150))
    rect(im, 9, 4, 12, 10, (70, 80, 100))
    rect(im, 9, 5, 11, 9, (200, 214, 236))
    px(im, 10, 7, (255, 255, 255))
    for x in range(3, 13, 2):
        px(im, x, 13, DARK)
        px(im, x, 12, STEEL_D)
    return im


def press():
    im = load("machine_casing")
    rect(im, 2, 2, 13, 5, STEEL)
    rect(im, 2, 5, 13, 5, STEEL_D)
    rect(im, 7, 6, 8, 9, (200, 206, 216))
    rect(im, 3, 10, 12, 13, DARK)
    rect(im, 4, 10, 11, 10, STEEL_D)
    for x in (3, 12):
        px(im, x, 3, (210, 216, 226))
    px(im, 6, 12, AMBER)
    px(im, 9, 12, AMBER)
    return im


def assembler():
    im = load("machine_casing")
    rect(im, 2, 2, 13, 13, PANEL)
    for gy in (4, 7, 10):
        for gx in (4, 7, 10):
            rect(im, gx, gy, gx + 1, gy + 1, TEAL if (gx + gy) % 3 else (120, 220, 230))
    rect(im, 2, 2, 13, 2, STEEL_D)
    rect(im, 2, 13, 13, 13, STEEL_D)
    px(im, 13, 7, AMBER)
    px(im, 2, 7, AMBER)
    return im


def void_reactor():
    im = load("machine_casing")
    rect(im, 2, 2, 13, 13, DARK)
    cx, cy = 7.5, 7.5
    for y in range(16):
        for x in range(16):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if 3.4 <= d <= 5.2:
                px(im, x, y, VIOLET if d < 4.5 else (96, 60, 190))
            elif d < 3.4:
                px(im, x, y, (26, 14, 52))
    rect(im, 7, 7, 8, 8, (235, 200, 255))
    for (x, y) in ((4, 4), (11, 4), (4, 11), (11, 11)):
        px(im, x, y, (170, 96, 255))
    return im


def centrifuge():
    im = load("machine_casing")
    rect(im, 2, 2, 13, 13, DARK)
    cx, cy = 7.5, 7.5
    for y in range(16):
        for x in range(16):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if 4.6 <= d <= 5.6:
                px(im, x, y, STEEL)
            elif d < 4.6:
                px(im, x, y, (30, 34, 52))
    for (x, y) in ((7, 4), (8, 4), (7, 11), (8, 11), (4, 7), (4, 8), (11, 7), (11, 8)):
        px(im, x, y, AMBER)
    rect(im, 7, 7, 8, 8, (210, 220, 236))
    return im


def research_lab():
    im = load("machine_casing")
    rect(im, 2, 3, 13, 11, DARK)
    rect(im, 3, 4, 12, 10, (14, 40, 52))
    pts = [(3, 9), (5, 7), (7, 8), (9, 5), (12, 5)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(steps + 1):
            px(im, x0 + (x1 - x0) * s // max(steps, 1), y0 + (y1 - y0) * s // max(steps, 1), TEAL)
    rect(im, 3, 12, 12, 13, STEEL_D)
    px(im, 12, 12, (255, 230, 150))
    return im


def main():
    for name, (source, stops) in NODES.items():
        recolor(load(source), stops).save(DIR / f"{name}.png")
    for name, draw in (("alloy_furnace_front", alloy_furnace), ("press_front", press), ("assembler_front", assembler),
                       ("void_reactor_front", void_reactor), ("research_lab_front", research_lab), ("centrifuge_front", centrifuge)):
        draw().save(DIR / f"{name}.png")
    print("wrote", len(NODES), "node textures and 6 machine fronts")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Draws the main menu wallpaper and everything that must match it, from scratch (no photos, no vanilla art):

  textures/gui/title.png                      1920x1080 wallpaper (a 480x270 pixel scene, magnified 4x)
  textures/gui/logo.png                       the game logo for the title screen
  minecraft/textures/gui/title/background/    the six panorama faces, cut from the same scene, so every screen over the panorama matches
  minecraft/textures/gui/*background*.png     the tiled menu and list backgrounds
  minecraft/textures/gui/*separator.png       the header and footer lines of the menu screens

Run: python scripts/make_title_art.py   (needs numpy and Pillow). Fixed seeds, so the result is always the same."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parent / "assets"
OURS = ASSETS / "voidfactoryidle" / "textures" / "gui"
VANILLA = ASSETS / "minecraft" / "textures" / "gui"
W, H = 480, 270

def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)

RAMPS = {
    "void": [hexc(c) for c in ("#07050f", "#0e0a1c", "#161029", "#1f1638", "#2b1f4d", "#3a2a66")],
    "violet": [hexc(c) for c in ("#1c1033", "#3a2468", "#5b3ca8", "#7d57e0", "#a283ff", "#c7b3ff", "#ece4ff")],
    "teal": [hexc(c) for c in ("#0a2431", "#0f4a5e", "#1b7d93", "#2fb3c6", "#66dcea", "#a6f3f8", "#eaffff")],
    "amber": [hexc(c) for c in ("#2e0e06", "#6e220c", "#b04014", "#e0681c", "#f79a2e", "#ffcf58", "#fff3b0")],
    "steel": [hexc(c) for c in ("#12151f", "#242b3d", "#3d4961", "#5a6985", "#7e8da6", "#a8b6cc", "#d8e1ee")],
}
rng = np.random.default_rng(20261210)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16.0

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = np.zeros((h, w, 3), dtype=np.float32)

    def fill_rect(self, x, y, w, h, color, alpha=1.0):
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        if x0 >= x1 or y0 >= y1:
            return
        self.px[y0:y1, x0:x1] = self.px[y0:y1, x0:x1] * (1 - alpha) + color * alpha

    def poly(self, points, color, alpha=1.0):
        m = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(m).polygon([(int(round(x)), int(round(y))) for x, y in points], fill=255)
        mask = np.asarray(m) > 0
        self.px[mask] = self.px[mask] * (1 - alpha) + np.asarray(color, dtype=np.float32) * alpha
        return mask

    def line(self, p0, p1, color, alpha=1.0):
        m = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(m).line([(int(round(p0[0])), int(round(p0[1]))), (int(round(p1[0])), int(round(p1[1])))], fill=255, width=1)
        mask = np.asarray(m) > 0
        self.px[mask] = self.px[mask] * (1 - alpha) + np.asarray(color, dtype=np.float32) * alpha

    def dot(self, x, y, color, alpha=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y, x] = self.px[y, x] * (1 - alpha) + color * alpha

    def glow(self, cx, cy, radius, color, strength=1.0, squash=1.0):
        ys, xs = np.mgrid[0:self.h, 0:self.w]
        d = np.sqrt(((xs - cx) / radius) ** 2 + ((ys - cy) / (radius * squash)) ** 2)
        a = np.clip(1 - d, 0, 1) ** 2 * strength
        self.px += a[..., None] * color

    def to_image(self):
        return Image.fromarray(np.clip(self.px, 0, 255).astype(np.uint8), "RGB")

def noise_field(w, h, scale, octaves=4, seed=0):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), dtype=np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        gw, gh = max(2, w // max(1, int(scale / (2 ** o)))) + 2, max(2, h // max(1, int(scale / (2 ** o)))) + 2
        g = r.random((gh, gw)).astype(np.float32)
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(img, dtype=np.float32) / 255 * amp
        total += amp
        amp *= 0.5
    return out / total

def sky(c):
    top, mid, low = RAMPS["void"][0], RAMPS["void"][3], RAMPS["violet"][1]
    for y in range(c.h):
        t = y / (c.h - 1)
        col = top * (1 - min(1, t * 1.6)) + mid * min(1, t * 1.6) if t < 0.62 else mid * (1 - (t - 0.62) / 0.38) + low * ((t - 0.62) / 0.38)
        c.px[y, :] = col
    # nebula: violet and teal clouds, banded and dithered so it reads as pixel art
    n1 = noise_field(c.w, c.h, 90, 5, 1)
    n2 = noise_field(c.w, c.h, 70, 5, 2)
    for field, ramp, shift in ((n1, "violet", 0.0), (n2, "teal", 0.1)):
        v = np.clip((field - (0.50 + shift)) * 3.2, 0, 1)
        levels = 4
        q = np.floor(v * levels + np.tile(BAYER, (c.h // 4 + 1, c.w // 4 + 1))[:c.h, :c.w] * 0.9) / levels
        q = np.clip(q, 0, 1)
        col = RAMPS[ramp][1] * 0.55 + RAMPS[ramp][2] * 0.45
        c.px += q[..., None] * col * (0.55 if ramp == "violet" else 0.35)
    # stars
    for _ in range(260):
        x, y = int(rng.integers(0, c.w)), int(rng.integers(0, int(c.h * 0.78)))
        b = rng.random()
        col = hexc("#ffffff") if b > 0.8 else hexc("#c7b3ff") if b > 0.5 else hexc("#8a93a0")
        c.dot(x, y, col, 0.35 + 0.6 * b)
    for _ in range(11):
        x, y = int(rng.integers(8, c.w - 8)), int(rng.integers(6, int(c.h * 0.55)))
        col = hexc("#e6ffff")
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            c.dot(x + dx, y + dy, col, 0.9 if (dx, dy) == (0, 0) else 0.45)

def island(c, cx, cy, w, depth, ramp_a, ramp_b, haze):
    """A far floating island: a flat top and a jagged underside, tinted toward the sky by haze."""
    col = RAMPS["void"][2] * (1 - haze) + RAMPS["violet"][1] * haze
    lit = RAMPS["violet"][2] * (1 - haze * 0.6) + RAMPS["violet"][3] * haze * 0.6
    top = cy
    for x in range(cx - w // 2, cx + w // 2):
        t = abs((x - cx) / (w / 2))
        d = int(depth * (1 - t ** 1.7) * (0.65 + 0.35 * rng.random()))
        for y in range(top, top + max(1, d)):
            c.dot(x, y, col)
        c.dot(x, top, lit)
    for _ in range(3):
        lx = int(rng.integers(cx - w // 3, cx + w // 3))
        c.dot(lx, top - 1, RAMPS["amber"][4], 0.9)

def shaded_block(c, x, y, w, h, ramp, noise=0.12, seed=0):
    r = np.random.default_rng(seed)
    base = RAMPS[ramp]
    for yy in range(h):
        for xx in range(w):
            shade = 3
            if yy == 0 or xx == 0:
                shade = 5 if ramp != "void" else 4
            elif yy == h - 1 or xx == w - 1:
                shade = 1
            elif yy == 1 or xx == 1:
                shade = 4
            elif yy == h - 2 or xx == w - 2:
                shade = 2
            if r.random() < noise and shade == 3:
                shade += int(r.choice((-1, 1)))
            c.dot(x + xx, y + yy, base[max(0, min(len(base) - 1, shade))])

def window(c, x, y, w, h, ramp, glow_strength=0.0):
    for yy in range(h):
        for xx in range(w):
            lum = 3 + (1 if yy < h // 2 else 0) + (1 if xx < 2 else 0)
            c.dot(x + xx, y + yy, RAMPS[ramp][min(6, lum)])
    c.fill_rect(x - 1, y - 1, w + 2, 1, RAMPS["steel"][0])
    c.fill_rect(x - 1, y + h, w + 2, 1, RAMPS["steel"][0])
    c.fill_rect(x - 1, y - 1, 1, h + 2, RAMPS["steel"][0])
    c.fill_rect(x + w, y - 1, 1, h + 2, RAMPS["steel"][0])
    if glow_strength:
        c.glow(x + w / 2, y + h / 2, w * 2.4, RAMPS[ramp][4], glow_strength, 0.8)

def machine(c, x, ground, w, h, kind, seed):
    y = ground - h
    shaded_block(c, x, y, w, h, "steel", 0.16, seed)
    c.fill_rect(x + 2, y + 2, w - 4, 1, RAMPS["steel"][1])
    c.fill_rect(x, y - 2, w, 2, RAMPS["steel"][4])          # top plate
    c.fill_rect(x, y - 2, w, 1, RAMPS["steel"][6])
    cx = x + w // 2
    if kind == "crusher":
        for i in range(4):
            c.fill_rect(x + 4 + i * 4, y + h // 2 - 2, 3, 5, RAMPS["steel"][0])
            c.fill_rect(x + 5 + i * 4, y + h // 2 - 2, 1, 2, RAMPS["steel"][5])
    elif kind == "smelter":
        window(c, cx - 4, y + 5, 9, 8, "amber", 0.75)
        c.fill_rect(cx - 2, y + 9, 5, 3, RAMPS["amber"][6])
    elif kind == "washer":
        window(c, cx - 5, y + 4, 11, 11, "teal", 0.5)
        c.fill_rect(cx - 4, y + 8, 9, 1, RAMPS["teal"][6])
    elif kind == "infuser":
        window(c, cx - 4, y + 3, 9, 13, "violet", 0.8)
        c.fill_rect(cx - 1, y + 5, 3, 9, RAMPS["violet"][6])
        c.fill_rect(x + 3, y + h - 5, w - 6, 2, RAMPS["amber"][4])
    elif kind == "harvester":
        c.fill_rect(cx - 1, y + 3, 3, 10, RAMPS["teal"][4])
        c.fill_rect(cx - 5, y + 10, 11, 2, RAMPS["teal"][3])
        c.fill_rect(cx - 5, y + 10, 2, 5, RAMPS["teal"][3])
        c.fill_rect(cx + 4, y + 10, 2, 5, RAMPS["teal"][3])
    elif kind == "terminal":
        window(c, x + 4, y + 4, w - 8, h - 14, "amber", 0.4)
        c.fill_rect(x + 6, y + 6, w - 12, 1, RAMPS["amber"][5])
        c.fill_rect(cx - 2, y + h - 7, 2, 2, RAMPS["steel"][6])
        c.fill_rect(cx + 2, y + h - 7, 2, 2, RAMPS["steel"][6])

def node(c, x, ground, kind, seed):
    r = np.random.default_rng(seed)
    s = 16
    y = ground - s
    shaded_block(c, x, y, s, s, "void" if kind in ("ember", "iron", "crystal") else "steel", 0.3, seed)
    spec = {"stone": ("steel", 5), "iron": ("amber", 4), "copper": ("amber", 5), "crystal": ("teal", 5), "ember": ("amber", 5)}[kind]
    n = 9 if kind != "stone" else 14
    for _ in range(n):
        px, py = x + 2 + int(r.integers(0, s - 4)), y + 2 + int(r.integers(0, s - 4))
        c.dot(px, py, RAMPS[spec[0]][spec[1]])
        if kind in ("crystal", "copper"):
            c.dot(px, py - 1, RAMPS[spec[0]][spec[1] - 1])
    if kind in ("crystal", "ember"):
        c.glow(x + s / 2, y + s / 2, 18, RAMPS[spec[0]][4], 0.5, 0.9)

def belt(c, x0, x1, y, seed, items=()):
    c.fill_rect(x0, y, x1 - x0, 4, RAMPS["steel"][0])
    c.fill_rect(x0, y, x1 - x0, 1, RAMPS["steel"][4])
    c.fill_rect(x0, y + 3, x1 - x0, 1, RAMPS["steel"][2])
    for ax in range(x0 + 3, x1 - 3, 8):
        c.dot(ax, y + 1, RAMPS["amber"][5])
        c.dot(ax + 1, y + 2, RAMPS["amber"][4])
        c.dot(ax, y + 2, RAMPS["amber"][4])
    for ix, ramp in items:
        c.fill_rect(ix, y - 3, 3, 3, RAMPS[ramp][4])
        c.fill_rect(ix, y - 3, 3, 1, RAMPS[ramp][6])
        c.fill_rect(ix, y - 1, 3, 1, RAMPS[ramp][2])

def deck(c, x0, x1, y):
    """The platform: a slab of steel tiles with teal circuit lines, a lit top edge, a shadowed underside and a few drifting fragments."""
    thick = 7
    for x in range(x0, x1):
        for k in range(thick):
            shade = 4 if k == 0 else 2 if k < thick - 2 else 1
            col = RAMPS["steel"][shade]
            if (x - x0) % 24 == 0 and 0 < k < thick - 1:
                col = RAMPS["steel"][0]
            c.dot(x, y + k, col)
        c.dot(x, y, RAMPS["steel"][5])
    for cx in range(x0 + 6, x1 - 6, 24):
        c.fill_rect(cx, y + 3, 10, 1, RAMPS["teal"][2])
        c.dot(cx + 10, y + 3, RAMPS["teal"][5])
    # an underside that frays into the void
    for x in range(x0, x1):
        d = int(3 + 6 * (noise_hash(x) ** 2))
        for k in range(d):
            c.dot(x, y + thick + k, RAMPS["steel"][1] * (1 - k / (d + 1)) + RAMPS["void"][2] * (k / (d + 1)))
    c.glow((x0 + x1) / 2, y + thick + 8, (x1 - x0) * 0.55, RAMPS["teal"][1], 0.22, 0.18)

def noise_hash(i):
    return (math.sin(i * 12.9898) * 43758.5453) % 1.0

def fragment(c, x, y, w, ramp="steel"):
    shaded_block(c, x, y, w, max(3, w // 3), ramp, 0.1, x + y)
    c.fill_rect(x + 1, y + 1, w - 2, 1, RAMPS["teal"][2])

def monument(c, cx, ground):
    """The ghost monument: a foundation slab, four pillars, a conduit ring and the core, drawn as glowing outlines over a faint fill."""
    ghost = RAMPS["teal"]
    def ghost_rect(x, y, w, h, fill=0.16):
        c.fill_rect(x, y, w, h, ghost[3], fill)
        c.fill_rect(x, y, w, 1, ghost[5], 0.9)
        c.fill_rect(x, y + h - 1, w, 1, ghost[3], 0.6)
        c.fill_rect(x, y, 1, h, ghost[4], 0.75)
        c.fill_rect(x + w - 1, y, 1, h, ghost[3], 0.5)
    core_y = ground - 52
    c.glow(cx, core_y, 130, RAMPS["violet"][3], 0.55, 1.0)
    c.glow(cx, core_y, 60, RAMPS["violet"][5], 0.7, 1.0)
    # beam into the sky
    for x in range(cx - 7, cx + 8):
        a = max(0.0, 1 - abs(x - cx) / 8) ** 2
        c.px[0:core_y, x] += (RAMPS["violet"][4] * 0.5 * a)[None, :] * np.linspace(0.05, 0.5, core_y)[:, None]
    ghost_rect(cx - 36, ground, 72, 6, 0.22)                         # foundation
    for px in (cx - 30, cx + 24, cx - 30 + 9, cx + 24 - 9):          # four pillars
        ghost_rect(px, ground - 62, 6, 62, 0.18)
    # ring: a pixel circle on top of the pillars
    ring_y = ground - 76
    for a in range(0, 360, 2):
        x = int(cx + 33 * math.cos(math.radians(a)))
        y = int(ring_y + 7 * math.sin(math.radians(a)))
        c.dot(x, y, ghost[5], 0.95)
        c.dot(x, y + 1, ghost[3], 0.5)
    ghost_rect(cx - 36, ring_y - 2, 72, 3, 0.10)
    # the core: a bright cube
    shaded_block(c, cx - 8, core_y - 8, 16, 16, "violet", 0.1, 5)
    c.fill_rect(cx - 5, core_y - 5, 10, 10, RAMPS["violet"][5], 0.85)
    c.fill_rect(cx - 2, core_y - 2, 4, 4, RAMPS["violet"][6])
    c.glow(cx, core_y, 20, hexc("#ffffff"), 0.6, 1.0)

def scene(w=W, h=H):
    c = Canvas(w, h)
    sky(c)
    c.glow(w * 0.90, h * 0.58, 150, RAMPS["violet"][2], 0.5, 0.7)
    c.glow(w * 0.20, h * 0.80, 170, RAMPS["teal"][1], 0.55, 0.5)
    # far islands, hazy
    for cx, cy, iw, d, haze in ((60, 70, 70, 18, 0.7), (180, 52, 52, 14, 0.75), (300, 66, 80, 20, 0.7), (410, 40, 46, 12, 0.8), (130, 100, 34, 9, 0.6), (440, 108, 38, 10, 0.6)):
        island(c, cx, cy, iw, d, "violet", "violet", haze)
    # monument, right
    ground = 196
    monument(c, 430, ground)
    # the factory deck: nodes and the first machines on the left, a long belt through the calm centre, the rest on the right
    deck(c, 10, 474, ground)
    gy = ground
    node(c, 18, gy, "stone", 1)
    node(c, 36, gy, "iron", 8)
    machine(c, 56, gy, 14, 14, "harvester", 2)
    belt(c, 70, 88, gy - 8, 1, [(74, "steel")])
    machine(c, 88, gy, 24, 22, "crusher", 3)
    belt(c, 112, 128, gy - 8, 2, [(118, "steel")])
    machine(c, 128, gy, 24, 26, "washer", 4)
    belt(c, 152, 168, gy - 8, 3, [(158, "teal")])
    machine(c, 168, gy, 26, 24, "smelter", 5)
    belt(c, 194, 302, gy - 8, 4, [(200, "steel"), (226, "amber"), (252, "steel"), (280, "amber")])
    machine(c, 302, gy, 26, 30, "infuser", 6)
    belt(c, 328, 342, gy - 8, 5, [(332, "violet")])
    machine(c, 342, gy, 24, 28, "terminal", 7)
    node(c, 372, gy, "copper", 9)
    node(c, 390, gy, "crystal", 10)
    # drifting fragments of platform
    for fx, fy, fw in ((20, 214, 22), (66, 232, 14), (150, 228, 18), (240, 240, 12), (320, 226, 24), (400, 242, 16), (462, 222, 10), (370, 254, 12)):
        fragment(c, fx, fy, fw)
    # a gentle vignette, and a calm darker band in the middle where the menu buttons go
    ys, xs = np.mgrid[0:h, 0:w]
    v = 1 - 0.55 * np.clip(((xs - w / 2) / (w * 0.62)) ** 2 + ((ys - h / 2) / (h * 0.66)) ** 2, 0, 1)
    c.px *= v[..., None]
    band = np.exp(-(((xs - w / 2) / 62) ** 2)) * 0.22
    c.px *= (1 - band)[..., None]
    return c


# ---- isometric scene -----------------------------------------------------------------------------------------------
HW, HH, BH = 14, 7, 14          # half tile width, half tile height, pixels per unit of height

class Iso:
    def __init__(self, c, ox, oy):
        self.c, self.ox, self.oy = c, ox, oy

    def p(self, x, y, z=0.0):
        return (self.ox + (x - y) * HW, self.oy + (x + y) * HH - z * BH)

    def face_pts(self, face, x0, y0, z0, w, d, h, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
        """A rectangle on one visible face of a box (u across, v up, both 0 to 1), as screen points."""
        if face == "left":     # the face towards +y, running along x
            a = lambda u, v: self.p(x0 + w * u, y0 + d, z0 + h * v)
        elif face == "right":  # the face towards +x, running along y
            a = lambda u, v: self.p(x0 + w, y0 + d * (1 - u), z0 + h * v)
        else:                  # top
            a = lambda u, v: self.p(x0 + w * u, y0 + d * v, z0 + h)
        return [a(u0, v0), a(u1, v0), a(u1, v1), a(u0, v1)]

    def box(self, x0, y0, z0, w, d, h, ramp, noise=0.14, seed=0, top_ramp=None):
        c, r = self.c, np.random.default_rng(seed)
        R_, T = RAMPS[ramp], RAMPS[top_ramp or ramp]
        zt = z0 + h
        top = [self.p(x0, y0, zt), self.p(x0 + w, y0, zt), self.p(x0 + w, y0 + d, zt), self.p(x0, y0 + d, zt)]
        left = [self.p(x0, y0 + d, zt), self.p(x0 + w, y0 + d, zt), self.p(x0 + w, y0 + d, z0), self.p(x0, y0 + d, z0)]
        right = [self.p(x0 + w, y0, zt), self.p(x0 + w, y0 + d, zt), self.p(x0 + w, y0 + d, z0), self.p(x0 + w, y0, z0)]
        for pts, shade in ((left, 3), (right, 2), (top, 5 if len(T) > 5 else 4)):
            col = (T if pts is top else R_)[min(shade, len(R_) - 1)]
            mask = c.poly(pts, col)
            ys, xs = np.nonzero(mask)
            for yy, xx in zip(ys, xs):
                if r.random() < noise:
                    c.px[yy, xx] = c.px[yy, xx] * (0.86 if r.random() < 0.6 else 1.14)
        # lit edges along the top, dark edges along the bottom and the shadow side
        c.line(top[0], top[1], T[min(6, len(T) - 1)]); c.line(top[0], top[3], T[min(6, len(T) - 1)])
        c.line(top[3], top[2], T[min(5, len(T) - 1)]); c.line(top[1], top[2], R_[1])
        c.line(left[3], left[2], R_[0]); c.line(right[3], right[2], R_[0]); c.line(left[0], left[3], R_[4] if len(R_) > 4 else R_[3])
        c.line(right[1], right[2], R_[0])

    def window(self, face, x0, y0, z0, w, d, h, u0, u1, v0, v1, ramp, glow=0.0):
        pts = self.face_pts(face, x0, y0, z0, w, d, h, u0, u1, v0, v1)
        self.c.poly(pts, RAMPS[ramp][3])
        inner = self.face_pts(face, x0, y0, z0, w, d, h, u0 + (u1 - u0) * 0.12, u1 - (u1 - u0) * 0.12, v0 + (v1 - v0) * 0.12, v1 - (v1 - v0) * 0.12)
        self.c.poly(inner, RAMPS[ramp][5])
        for i in range(4):
            self.c.line(pts[i], pts[(i + 1) % 4], RAMPS["steel"][0])
        if glow:
            cx = sum(q[0] for q in pts) / 4; cy = sum(q[1] for q in pts) / 4
            self.c.glow(cx, cy, 26, RAMPS[ramp][4], glow, 0.85)

def iso_platform(iso, nx, ny):
    c = iso.c
    thick = 0.55
    # sides: two steel faces with plate seams, then an underside that frays into the void
    left = [iso.p(0, ny, 0), iso.p(nx, ny, 0), iso.p(nx, ny, -thick), iso.p(0, ny, -thick)]
    right = [iso.p(nx, 0, 0), iso.p(nx, ny, 0), iso.p(nx, ny, -thick), iso.p(nx, 0, -thick)]
    c.poly(left, RAMPS["steel"][2]); c.poly(right, RAMPS["steel"][1])
    for i in range(1, nx):
        a, b = iso.p(i, ny, 0), iso.p(i, ny, -thick); c.line(a, b, RAMPS["steel"][0])
    for j in range(1, ny):
        a, b = iso.p(nx, j, 0), iso.p(nx, j, -thick); c.line(a, b, RAMPS["steel"][0])
    c.line(iso.p(0, ny, 0), iso.p(nx, ny, 0), RAMPS["steel"][4]); c.line(iso.p(nx, ny, 0), iso.p(nx, 0, 0), RAMPS["steel"][3])
    c.line(iso.p(0, ny, -thick), iso.p(nx, ny, -thick), RAMPS["steel"][0]); c.line(iso.p(nx, ny, -thick), iso.p(nx, 0, -thick), RAMPS["steel"][0])
    # frayed underside
    for i in range(nx * 14):
        t = i / (nx * 14); x, y = iso.p(t * nx, ny, -thick)
        for k in range(int(3 + 9 * noise_hash(i) ** 2)):
            c.dot(int(x), int(y) + 1 + k, RAMPS["steel"][1] * (1 - k / 12) + RAMPS["void"][2] * (k / 12))
    for j in range(ny * 14):
        t = j / (ny * 14); x, y = iso.p(nx, ny - t * ny, -thick)
        for k in range(int(3 + 8 * noise_hash(j + 99) ** 2)):
            c.dot(int(x), int(y) + 1 + k, RAMPS["steel"][0] * (1 - k / 12) + RAMPS["void"][2] * (k / 12))
    # the top: tiles with a seam each, a teal circuit line on some of them
    for i in range(nx):
        for j in range(ny):
            shade = 3 + ((i + j) % 2)
            c.poly([iso.p(i, j, 0), iso.p(i + 1, j, 0), iso.p(i + 1, j + 1, 0), iso.p(i, j + 1, 0)], RAMPS["steel"][shade] * 0.8)
            c.line(iso.p(i, j, 0), iso.p(i + 1, j, 0), RAMPS["steel"][4], 0.7)
            c.line(iso.p(i, j, 0), iso.p(i, j + 1, 0), RAMPS["steel"][4], 0.7)
            if (i * 3 + j * 5) % 4 == 0:
                c.line(iso.p(i + 0.2, j + 0.5, 0), iso.p(i + 0.8, j + 0.5, 0), RAMPS["teal"][3], 0.8)
                c.dot(*[int(v) for v in iso.p(i + 0.8, j + 0.5, 0)], RAMPS["teal"][6])

def iso_belt(iso, x0, x1, y, items):
    c = iso.c
    w = 0.5
    iso.box(x0, y, 0, x1 - x0, w, 0.12, "steel", 0.05, 7)
    xs = x0 + 0.3
    while xs < x1 - 0.2:
        a = iso.p(xs, y + w / 2, 0.13); b = iso.p(xs + 0.18, y + w / 2 - 0.12, 0.13); d = iso.p(xs + 0.18, y + w / 2 + 0.12, 0.13)
        c.poly([a, b, (b[0] + 1, b[1]), (a[0] + 2, a[1]), (d[0] + 1, d[1]), d], RAMPS["amber"][4])
        xs += 0.55
    for ix, ramp in items:
        iso.box(ix, y + 0.12, 0.12, 0.26, 0.26, 0.26, ramp, 0.0, int(ix * 10))

def iso_monument(iso, ox, oy, z):
    """The ghost monument on its own small floating slab: a foundation, four pillars, a ring and the glowing core."""
    c = iso.c
    ghost = RAMPS["teal"]
    def ghost_box(x0, y0, z0, w, d, h, fill=0.20):
        zt = z0 + h
        for pts, a in (([iso.p(x0, y0 + d, zt), iso.p(x0 + w, y0 + d, zt), iso.p(x0 + w, y0 + d, z0), iso.p(x0, y0 + d, z0)], fill),
                       ([iso.p(x0 + w, y0, zt), iso.p(x0 + w, y0 + d, zt), iso.p(x0 + w, y0 + d, z0), iso.p(x0 + w, y0, z0)], fill * 0.7),
                       ([iso.p(x0, y0, zt), iso.p(x0 + w, y0, zt), iso.p(x0 + w, y0 + d, zt), iso.p(x0, y0 + d, zt)], fill * 1.4)):
            c.poly(pts, ghost[3], a)
        t = [iso.p(x0, y0, zt), iso.p(x0 + w, y0, zt), iso.p(x0 + w, y0 + d, zt), iso.p(x0, y0 + d, zt)]
        b = [iso.p(x0, y0, z0), iso.p(x0 + w, y0, z0), iso.p(x0 + w, y0 + d, z0), iso.p(x0, y0 + d, z0)]
        for i in range(4):
            c.line(t[i], t[(i + 1) % 4], ghost[5], 0.9)
        for i in (1, 2, 3):
            c.line(t[i], b[i], ghost[4], 0.7)
        c.line(b[2], b[1], ghost[3], 0.6); c.line(b[2], b[3], ghost[3], 0.6)
    sub = Iso(c, iso.ox, iso.oy)
    cx, cy = ox + 2.5, oy + 2.5
    core = sub.p(cx, cy, z + 2.4)
    c.glow(core[0], core[1], 120, RAMPS["violet"][3], 0.6, 1.0)
    c.glow(core[0], core[1], 54, RAMPS["violet"][5], 0.7, 1.0)
    for x in range(max(0, int(core[0]) - 7), min(c.w, int(core[0]) + 8)):
        a = max(0.0, 1 - abs(x - core[0]) / 8) ** 2
        c.px[0:int(core[1]), x] += (RAMPS["violet"][4] * 0.5 * a)[None, :] * np.linspace(0.05, 0.5, int(core[1]))[:, None]
    # the slab it floats on
    sub.box(ox, oy, z - 0.35, 5, 5, 0.35, "steel", 0.1, 21)
    ghost_box(ox + 0.3, oy + 0.3, z, 4.4, 4.4, 0.18, 0.28)                       # foundation
    for px, py in ((0.45, 0.45), (3.95, 0.45), (0.45, 3.95), (3.95, 3.95)):      # pillars
        ghost_box(ox + px, oy + py, z + 0.18, 0.6, 0.6, 3.0, 0.2)
    # the conduit ring: an iso circle above the pillars
    ring = sub.p(cx, cy, z + 3.35)
    for a in range(0, 360, 3):
        rx, ry = 2.2 * math.cos(math.radians(a)), 2.2 * math.sin(math.radians(a))
        x, y = sub.p(cx + rx, cy + ry, z + 3.35)
        c.dot(int(x), int(y), ghost[5], 0.95); c.dot(int(x), int(y) + 1, ghost[3], 0.5)
    # the core
    sub.box(cx - 0.35, cy - 0.35, z + 2.05, 0.7, 0.7, 0.7, "violet", 0.1, 5)
    c.glow(core[0], core[1] + 4, 16, hexc("#ffffff"), 0.7, 1.0)

def scene_iso(w=W, h=H, island=True):
    """The home wallpaper (island=True): the platform with its machines, the ghost monument and drifting tiles. With island=False it is
    only the space behind them, used for every other screen."""
    c = Canvas(w, h)
    sky(c)
    c.glow(w * 0.62, h * 0.62, 170, RAMPS["violet"][2], 0.45, 0.7)
    c.glow(w * 0.2, h * 0.9, 170, RAMPS["teal"][1], 0.5, 0.5)
    if not island:
        ys, xs = np.mgrid[0:h, 0:w]
        v = 1 - 0.5 * np.clip(((xs - w / 2) / (w * 0.75)) ** 2 + ((ys - h / 2) / (h * 0.75)) ** 2, 0, 1)
        c.px *= v[..., None]
        return c
    iso = Iso(c, 306, 104)
    nx, ny = 10, 6
    # the monument floats beyond the back right corner of the platform
    iso_monument(iso, 4.0, -6.2, 1.6)
    c.glow(*iso.p(nx / 2, ny / 2, 0.4), 160, RAMPS["teal"][1], 0.35, 0.45)
    iso_platform(iso, nx, ny)

    def ore_dots(x0, y0, size, ramp, idx, seed):
        r = np.random.default_rng(seed)
        for _ in range(7):
            c.dot(*[int(v) for v in iso.p(x0 + 0.15 + r.random() * (size - 0.3), y0 + 0.15 + r.random() * (size - 0.3), size)], RAMPS[ramp][idx])

    # back row: a stone node, an iron node, the harvester, then the crusher, washer and smelter
    iso.box(0.4, 0.5, 0, 1.0, 1.0, 1.0, "steel", 0.3, 1);  ore_dots(0.4, 0.5, 1.0, "steel", 6, 1)
    iso.box(1.8, 0.5, 0, 1.0, 1.0, 1.0, "void", 0.3, 2, top_ramp="steel");  ore_dots(1.8, 0.5, 1.0, "amber", 4, 2)
    iso.box(3.3, 0.6, 0, 0.9, 0.9, 0.8, "steel", 0.15, 3)
    iso.box(3.55, 0.85, 0.8, 0.4, 0.4, 0.5, "teal", 0.1, 4)
    iso.box(4.7, 0.5, 0, 1.2, 1.2, 1.2, "steel", 0.16, 5)                         # crusher
    for u in (0.25, 0.42, 0.59):
        iso.c.poly(iso.face_pts("right", 4.7, 0.5, 0, 1.2, 1.2, 1.2, u, u + 0.08, 0.35, 0.62), RAMPS["steel"][0])
    iso.box(6.4, 0.45, 0, 1.3, 1.3, 1.5, "steel", 0.16, 6)                        # washer
    iso.window("left", 6.4, 0.45, 0, 1.3, 1.3, 1.5, 0.18, 0.82, 0.3, 0.8, "teal", 0.55)
    iso.window("right", 6.4, 0.45, 0, 1.3, 1.3, 1.5, 0.25, 0.75, 0.4, 0.7, "teal")
    iso.box(8.1, 0.5, 0, 1.3, 1.2, 1.3, "steel", 0.16, 7)                         # smelter
    iso.window("left", 8.1, 0.5, 0, 1.3, 1.2, 1.3, 0.22, 0.78, 0.25, 0.7, "amber", 0.9)
    iso.window("right", 8.1, 0.5, 0, 1.3, 1.2, 1.3, 0.3, 0.7, 0.3, 0.6, "amber", 0.5)
    # middle row: a copper and a crystal node, the infuser, the terminal
    iso.box(0.4, 2.6, 0, 1.0, 1.0, 1.0, "steel", 0.3, 8);  ore_dots(0.4, 2.6, 1.0, "amber", 3, 8)
    iso.box(1.8, 2.6, 0, 1.0, 1.0, 1.0, "void", 0.3, 9, top_ramp="steel");  ore_dots(1.8, 2.6, 1.0, "teal", 5, 9)
    iso.box(3.6, 2.5, 0, 1.4, 1.4, 1.8, "steel", 0.16, 10)                        # infuser
    iso.window("left", 3.6, 2.5, 0, 1.4, 1.4, 1.8, 0.25, 0.75, 0.2, 0.85, "violet", 0.95)
    iso.window("right", 3.6, 2.5, 0, 1.4, 1.4, 1.8, 0.3, 0.7, 0.3, 0.75, "violet", 0.5)
    iso.box(6.0, 2.6, 0, 1.4, 1.2, 1.5, "steel", 0.16, 11)                        # terminal
    iso.window("left", 6.0, 2.6, 0, 1.4, 1.2, 1.5, 0.15, 0.85, 0.35, 0.85, "amber", 0.6)
    iso.window("right", 6.0, 2.6, 0, 1.2, 1.2, 1.5, 0.2, 0.8, 0.45, 0.75, "amber", 0.3)
    # the belt runs along the open front edge, so nothing hides it
    iso_belt(iso, 0.3, 9.7, 4.7, [(1.3, "steel"), (2.7, "steel"), (4.1, "teal"), (5.6, "amber"), (7.0, "violet"), (8.4, "steel")])
    # drifting platform fragments
    for fx, fy, fw in ((40, 205, 30), (130, 240, 20), (230, 246, 26), (350, 248, 22), (440, 222, 28), (60, 150, 14)):
        sub = Iso(c, fx, fy)
        sub.box(0, 0, 0, 1.0, 1.0, 0.22, "steel", 0.1, fx)
        c.line(sub.p(0.2, 0.5, 0.22), sub.p(0.8, 0.5, 0.22), RAMPS["teal"][3], 0.9)
    ys, xs = np.mgrid[0:h, 0:w]
    v = 1 - 0.6 * np.clip(((xs - w * 0.62) / (w * 0.7)) ** 2 + ((ys - h / 2) / (h * 0.7)) ** 2, 0, 1)
    c.px *= v[..., None]
    left = np.exp(-(((xs - 60) / 90) ** 2)) * 0.3          # a calm, darker column on the left where the menu goes
    c.px *= (1 - left)[..., None]
    return c

GLYPHS = {
    "V": ["10001"] * 5 + ["01010", "00100"],
    "O": ["01110"] + ["10001"] * 5 + ["01110"],
    "I": ["11111"] + ["00100"] * 5 + ["11111"],
    "D": ["11110"] + ["10001"] * 5 + ["11110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "A": ["01110"] + ["10001"] * 2 + ["11111"] + ["10001"] * 3,
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "T": ["11111"] + ["00100"] * 6,
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "Y": ["10001", "10001", "01010"] + ["00100"] * 4,
    "L": ["10000"] * 6 + ["11111"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    " ": ["00000"] * 7,
}

def text_mask(text, scale, spacing=1):
    cols = sum(5 + spacing for _ in text) - spacing
    m = np.zeros((7 * scale, cols * scale), dtype=bool)
    x = 0
    for ch in text:
        g = GLYPHS[ch]
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == "1":
                    m[gy * scale:(gy + 1) * scale, (x + gx) * scale:(x + gx + 1) * scale] = True
        x += 5 + spacing
    return m

def paint_text(img, mask, ox, oy, ramp, outline=(28, 15, 6), shadow=(58, 36, 104)):
    h, w = mask.shape
    ys, xs = np.nonzero(mask)
    # drop shadow, then outline, then the lettering with a top-to-bottom ramp and a bright top edge
    for dx, dy in ((2, 2), (3, 3)):
        for y, x in zip(ys, xs):
            img.putpixel((ox + x + dx, oy + y + dy), shadow + (255,))
    for y, x in zip(ys, xs):
        for ddx in (-1, 0, 1):
            for ddy in (-1, 0, 1):
                px, py = ox + x + ddx, oy + y + ddy
                if 0 <= px < img.width and 0 <= py < img.height and not (0 <= y + ddy < h and 0 <= x + ddx < w and mask[y + ddy, x + ddx]):
                    img.putpixel((px, py), outline + (255,))
    for y, x in zip(ys, xs):
        t = y / max(1, h - 1)
        idx = 6 if t < 0.12 else 5 if t < 0.38 else 4 if t < 0.62 else 3 if t < 0.85 else 2
        col = tuple(int(v) for v in RAMPS[ramp][idx])
        if y > 0 and not mask[y - 1, x]:
            col = tuple(int(v) for v in RAMPS[ramp][6])
        img.putpixel((ox + x, oy + y), col + (255,))

def save_logo():
    img = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
    m1 = text_mask("VOID FACTORY", 3)
    paint_text(img, m1, (256 - m1.shape[1]) // 2 - 2, 8, "amber")
    m2 = text_mask("IDLE", 2, 2)
    ox = (256 - m2.shape[1]) // 2
    paint_text(img, m2, ox, 40, "teal", outline=(6, 24, 32), shadow=(20, 12, 51))
    for lx in range(24, ox - 8):
        img.putpixel((lx, 47), tuple(int(v) for v in RAMPS["teal"][3]) + (255,))
        img.putpixel((256 - lx, 47), tuple(int(v) for v in RAMPS["teal"][3]) + (255,))
        img.putpixel((lx, 48), tuple(int(v) for v in RAMPS["teal"][1]) + (255,))
        img.putpixel((256 - lx, 48), tuple(int(v) for v in RAMPS["teal"][1]) + (255,))
    img.save(OURS / "logo.png")

def tile_la(size, base, spread, alpha, seed):
    r = np.random.default_rng(seed)
    out = Image.new("LA", size)
    for y in range(size[1]):
        for x in range(size[0]):
            v = int(np.clip(base + r.integers(-spread, spread + 1), 0, 255))
            out.putpixel((x, y), (v, alpha))
    return out

def save_menu_textures():
    VANILLA.mkdir(parents=True, exist_ok=True)
    tile_la((16, 16), 8, 3, 105, 1).save(VANILLA / "menu_background.png")
    tile_la((16, 16), 10, 4, 175, 2).save(VANILLA / "menu_list_background.png")
    tile_la((16, 16), 18, 4, 150, 3).save(VANILLA / "inworld_menu_background.png")
    tile_la((16, 16), 8, 3, 120, 4).save(VANILLA / "inworld_menu_list_background.png")
    tile_la((16, 16), 26, 4, 235, 5).save(VANILLA / "tab_header_background.png")
    for name, top_teal in (("header_separator", False), ("inworld_header_separator", False), ("footer_separator", True), ("inworld_footer_separator", True)):
        sep = Image.new("LA", (32, 2))
        for x in range(32):
            bright, dark = (150, 220), (30, 255)
            sep.putpixel((x, 0), bright if top_teal else dark)
            sep.putpixel((x, 1), dark if top_teal else bright)
        sep.save(VANILLA / f"{name}.png")

def button_sprite(state, w=200, h=20):
    """A square glass button: idle is dark violet with a violet edge, hover brightens with a teal edge and a glow along the bottom,
    pressed sinks (darker, shadow along the top, edge in dark teal) and disabled fades out."""
    cols = {
        "idle": dict(top="#2a1f48", bot="#171129", edge="#4a3f6b", hi="#3a2a66", lo="#0e0a1c", glow=None),
        "hover": dict(top="#3a2c66", bot="#221a40", edge="#35b6c4", hi="#66dcea", lo="#1b7d93", glow="#1b7d93"),
        "pressed": dict(top="#0b0817", bot="#1a1330", edge="#1b7d93", hi="#07050f", lo="#2b1f4d", glow=None),
        "disabled": dict(top="#16131f", bot="#110f19", edge="#2b2a3a", hi="#1b1928", lo="#0c0b12", glow=None),
    }[state]
    c = {k: (tuple(int(hexc(v)[i]) for i in range(3)) if v else None) for k, v in cols.items()}
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    def inside(x, y):
        return True          # square corners
    for y in range(h):
        for x in range(w):
            if not inside(x, y):
                continue
            t = y / (h - 1)
            col = tuple(int(c["top"][i] * (1 - t) + c["bot"][i] * t) for i in range(3))
            edge = x == 0 or y == 0 or x == w - 1 or y == h - 1 or not inside(x - 1, y) or not inside(x + 1, y) or not inside(x, y - 1) or not inside(x, y + 1)
            if edge:
                col = c["edge"]
            elif y == 1:
                col = c["hi"]
            elif state == "pressed" and y == 2:
                col = tuple(int((a + b) / 2) for a, b in zip(c["hi"], col))
            elif y == h - 2:
                col = c["glow"] if c["glow"] else c["lo"]
            img.putpixel((x, y), col + (255 if state != "disabled" else 200,))
    return img

def save_button_sprites():
    border = 5
    meta = '{"gui": {"scaling": {"type": "nine_slice", "width": 200, "height": 20, "border": %d}}}\n' % border
    widget = VANILLA / "sprites" / "widget"
    widget.mkdir(parents=True, exist_ok=True)
    for name, state in (("button", "idle"), ("button_highlighted", "hover"), ("button_disabled", "disabled")):
        button_sprite(state).save(widget / f"{name}.png")
        (widget / f"{name}.png.mcmeta").write_text(meta, encoding="utf-8")
    ours = ASSETS / "voidfactoryidle" / "textures" / "gui" / "sprites" / "widget"
    ours.mkdir(parents=True, exist_ok=True)
    for name, state in (("button_pressed", "pressed"),):
        button_sprite(state).save(ours / f"{name}.png")
        (ours / f"{name}.png.mcmeta").write_text(meta, encoding="utf-8")

def flat_sprite(w, h, fill_top, fill_bot, edge, hi=None, rounded=False):
    """A flat glass panel for sliders, text fields, tabs and scrollbars: a vertical fill, a one pixel edge and an optional top highlight."""
    ft, fb, ed = (tuple(int(v) for v in hexc(x)) for x in (fill_top, fill_bot, edge))
    hc = tuple(int(v) for v in hexc(hi)) if hi else None
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            t = y / max(1, h - 1)
            col = tuple(int(ft[i] * (1 - t) + fb[i] * t) for i in range(3))
            if x == 0 or y == 0 or x == w - 1 or y == h - 1:
                col = ed
            elif hc and y == 1:
                col = hc
            if rounded and ((x == 0 or x == w - 1) and (y == 0 or y == h - 1)):
                continue
            img.putpixel((x, y), col + (255,))
    return img

def save_widget_sprites():
    widget = VANILLA / "sprites" / "widget"
    widget.mkdir(parents=True, exist_ok=True)
    def put(name, img, border):
        img.save(widget / f"{name}.png")
        b = json.dumps(border)
        (widget / f"{name}.png.mcmeta").write_text('{"gui": {"scaling": {"type": "nine_slice", "width": %d, "height": %d, "border": %s}}}\n' % (img.width, img.height, b), encoding="utf-8")
    put("slider", flat_sprite(200, 20, "#0b0817", "#171129", "#2b1f4d"), 1)
    put("slider_highlighted", flat_sprite(200, 20, "#0f0b1f", "#1d1636", "#1b7d93"), 1)
    put("slider_handle", flat_sprite(8, 20, "#5b3ca8", "#3a2468", "#a283ff", "#7d57e0"), {"left": 2, "top": 2, "right": 2, "bottom": 3})
    put("slider_handle_highlighted", flat_sprite(8, 20, "#66dcea", "#1b7d93", "#eaffff", "#a6f3f8"), {"left": 2, "top": 2, "right": 2, "bottom": 3})
    put("text_field", flat_sprite(200, 20, "#07050f", "#0e0a1c", "#3a2a66"), 1)
    put("text_field_highlighted", flat_sprite(200, 20, "#0b0817", "#14102a", "#35b6c4"), 1)
    put("scroller", flat_sprite(6, 32, "#5b3ca8", "#3a2468", "#a283ff"), 1)
    put("scroller_background", flat_sprite(6, 32, "#07050f", "#0e0a1c", "#1f1638"), 1)
    tab = {"left": 2, "top": 2, "right": 2, "bottom": 0}
    put("tab", flat_sprite(130, 24, "#171129", "#0e0a1c", "#2b1f4d"), tab)
    put("tab_highlighted", flat_sprite(130, 24, "#221a40", "#161029", "#4a3f6b"), tab)
    put("tab_selected", flat_sprite(130, 24, "#33265c", "#221a40", "#35b6c4", "#66dcea"), tab)
    put("tab_selected_highlighted", flat_sprite(130, 24, "#3a2c66", "#271e48", "#66dcea", "#a6f3f8"), tab)

def save_panorama(wall):
    out = VANILLA / "title" / "background"
    out.mkdir(parents=True, exist_ok=True)
    base = np.asarray(wall)
    def face(arr):
        return Image.fromarray(arr).resize((1024, 1024), Image.NEAREST)
    centre = base[:, 105:375]
    faces = [
        face(centre),                                  # front: the wallpaper's middle
        face(base[:, 210:480]),                        # right: its right side
        face(np.ascontiguousarray(centre[:, ::-1])),   # back: the middle mirrored
        face(base[:, 0:270]),                          # left: its left side
    ]
    top = Canvas(270, 270)
    sky(top)
    top.glow(135, 135, 120, RAMPS["violet"][2], 0.6)
    bottom = Canvas(270, 270)
    bottom.px[:] = RAMPS["void"][1]
    bottom.glow(135, 135, 150, RAMPS["teal"][1], 0.5)
    faces += [face(np.asarray(top.to_image())), face(np.asarray(bottom.to_image()))]
    for i, f in enumerate(faces):
        f.save(out / f"panorama_{i}.png")
    Image.new("LA", (1, 1), (0, 0)).save(out / "panorama_overlay.png")

def save_icons():
    """The accessibility icon for the main menu button: the universal access figure, 16x16, light on transparent."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    light, edge = (216, 225, 238, 255), (122, 135, 166, 255)
    d.ellipse([6, 0, 9, 3], fill=light)                       # head
    d.rectangle([2, 5, 13, 6], fill=light)                    # arms
    d.rectangle([7, 7, 8, 10], fill=light)                    # body
    d.line([(7, 11), (4, 15)], fill=light, width=2)           # legs
    d.line([(8, 11), (11, 15)], fill=light, width=2)
    for x in range(16):                                       # a darker underside so it reads on light and dark buttons
        for y in range(15, 0, -1):
            if img.getpixel((x, y))[3] and not img.getpixel((x, y + 1 if y < 15 else y))[3] and y < 15:
                img.putpixel((x, y + 1), edge)
    img.save(OURS / "accessibility.png")

def save_all():
    OURS.mkdir(parents=True, exist_ok=True)
    wall = scene_iso().to_image()
    wall.resize((W * 4, H * 4), Image.NEAREST).save(OURS / "title.png")
    space = scene_iso(island=False).to_image()
    space.resize((W * 4, H * 4), Image.NEAREST).save(OURS / "background.png")
    save_logo()
    save_icons()
    save_menu_textures()
    save_button_sprites()
    save_widget_sprites()
    save_panorama(space)

if __name__ == "__main__":
    save_all()
    print("wrote the wallpaper, logo, panorama and menu textures under", ASSETS)

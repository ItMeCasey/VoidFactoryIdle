#!/usr/bin/env python3
"""Draws the Void Factory: Idle branding with the game's own pixel font and palette (nothing from Minecraft's textures):

  branding/icon/icon_<size>.png     the project icon, 32 x 32 pixel art scaled up without smoothing
  branding/banners/banner.png       the top of the CurseForge description (1600 x 300)
  branding/banners/h_<name>.png     section headers for the description (1600 x 92)
  branding/banners/features.png     gallery image 1 (1920 x 1080)
  branding/banners/ingame.png       gallery image 2: real frames from the game (1920 x 1080)
  branding/banners/social.png       the GitHub social preview (1280 x 640)

Run from the repository root:  python branding/source/make_branding.py
The in-game frames are in branding/gallery/ (taken with the dev client, see scripts/client_scripts/devshots.js).
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
FONT_SHEET = ROOT / "scripts/assets/voidfactoryidle/textures/font/void.png"
TITLE = ROOT / "scripts/assets/voidfactoryidle/textures/gui/title.png"
LOGO = ROOT / "scripts/assets/voidfactoryidle/textures/gui/logo.png"
GALLERY = ROOT / "branding/gallery"
OUT = ROOT / "branding"

NIGHT = (16, 13, 28)
NIGHT2 = (28, 24, 48)
EDGE = (47, 43, 69)
AMBER = (242, 160, 61)
AMBER_LIGHT = (255, 214, 140)
VIOLET = (138, 92, 255)
TEAL = (53, 182, 196)
TEXT = (232, 236, 242)
MUTED = (135, 152, 168)


# ---- the game's own font, rendered at any whole-number scale ----------------------------------------------------------------
_sheet = Image.open(FONT_SHEET).convert("RGBA")


def _glyph(ch):
    index = ord(ch) - 32
    if index < 0 or index >= 96:
        index = ord("?") - 32
    ox, oy = (index % 16) * 8, (index // 16) * 8
    cell = _sheet.crop((ox, oy, ox + 8, oy + 8))
    box = cell.getbbox()
    return cell, (box[2] if box else 0)


def pix_text(text, scale, color=TEXT, shadow=None):
    """The text as an RGBA image; `scale` is the size of one font pixel."""
    advances, x = [], 0
    for ch in text:
        cell, right = _glyph(ch)
        step = 4 if ch == " " else right + 1
        advances.append((cell, x))
        x += step
    base = Image.new("RGBA", (max(x, 1), 9), (0, 0, 0, 0))
    for cell, ox in advances:
        base.alpha_composite(cell, (ox, 0))
    tint = Image.new("RGBA", base.size, color + (255,))
    colored = Image.new("RGBA", base.size, (0, 0, 0, 0))
    colored.paste(tint, mask=base.getchannel("A"))
    big = colored.resize((base.width * scale, base.height * scale), Image.NEAREST)
    if shadow:
        sh = Image.new("RGBA", (big.width + scale, big.height + scale), (0, 0, 0, 0))
        dark = Image.new("RGBA", base.size, shadow + (255,))
        shaded = Image.new("RGBA", base.size, (0, 0, 0, 0))
        shaded.paste(dark, mask=base.getchannel("A"))
        sh.alpha_composite(shaded.resize(big.size, Image.NEAREST), (scale, scale))
        sh.alpha_composite(big, (0, 0))
        return sh
    return big


# ---- the icon ---------------------------------------------------------------------------------------------------------------
def draw_icon():
    """64 x 64 pixel art in the style of the home wallpaper: a dithered violet and blue nebula with sparkle stars, and the starter platform
    (checkered slab) floating in it with a machine and a void orb."""
    import numpy as np
    N = 64
    rng = np.random.default_rng(11)

    def noise(cells, seed):
        r = np.random.default_rng(seed).random((cells, cells)).astype("float32")
        img = Image.fromarray((r * 255).astype("uint8")).resize((N, N), Image.BICUBIC)
        return np.asarray(img, dtype="float32") / 255

    n = 0.6 * noise(4, 3) + 0.4 * noise(8, 5)
    n = (n - n.min()) / (n.max() - n.min())
    yy = np.linspace(0, 1, N)[:, None]
    field = np.clip(0.55 * n + 0.45 * yy ** 1.3, 0, 1)
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
    thresh = np.tile(bayer, (N // 4, N // 4))
    ramp = [(10, 8, 22), (22, 16, 48), (38, 26, 88), (62, 44, 140), (86, 66, 180)]
    level = np.clip(((field * (len(ramp) - 1)) + thresh - 0.5), 0, len(ramp) - 1).astype(int)
    blue = noise(5, 9) > 0.62
    im = Image.new("RGBA", (N, N))
    px = im.load()
    for y in range(N):
        for x in range(N):
            c = ramp[level[y, x]]
            if blue[y, x] and level[y, x] >= 2:
                c = (c[0] - 14, c[1] + 6, c[2] + 14)
            px[x, y] = tuple(max(0, min(255, v)) for v in c) + (255,)
    # stars: dots plus a few four point sparkles
    for _ in range(16):
        x, y = int(rng.integers(1, N - 1)), int(rng.integers(1, 26))
        px[x, y] = (200, 205, 235, 255)
    for x, y in ((8, 9), (52, 6), (57, 30), (6, 40)):
        px[x, y] = (255, 255, 255, 255)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            px[x + dx, y + dy] = (150, 150, 215, 255)
    d = ImageDraw.Draw(im)
    cx, cy, hw, hh, th = 32, 38, 23, 11, 6
    top = [(cx, cy - hh), (cx + hw, cy), (cx, cy + hh), (cx - hw, cy)]
    left = [(cx - hw, cy), (cx, cy + hh), (cx, cy + hh + th), (cx - hw, cy + th)]
    right = [(cx + hw, cy), (cx, cy + hh), (cx, cy + hh + th), (cx + hw, cy + th)]
    # a soft shadow-glow under the slab
    d.polygon([(cx - 14, cy + hh + th), (cx + 14, cy + hh + th), (cx, cy + hh + th + 7)], fill=(24, 24, 48, 255))
    d.polygon(left, fill=(44, 50, 78, 255))
    d.polygon(right, fill=(32, 36, 60, 255))
    d.polygon(top, fill=(150, 160, 190, 255))
    # 2 x 2 checker on the top face: iso grid of 2 tiles per side
    for i in range(2):
        for j in range(2):
            def pt(u, v):
                return (cx + (u - v) * hw / 2, cy - hh + (u + v) * hh / 2)
            shade = (112, 122, 158, 255) if (i + j) % 2 else (170, 180, 208, 255)
            d.polygon([pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)], fill=shade)
    d.polygon(top, outline=TEAL + (255,))
    d.line([(cx - hw, cy), (cx - hw, cy + th)], fill=(70, 80, 120, 255))
    # the machine: an iso block with an amber window
    mx, my, mw, mh, mt = 32, 31, 7, 3, 8
    mtop = [(mx, my - mh), (mx + mw, my), (mx, my + mh), (mx - mw, my)]
    d.polygon([(mx - mw, my), (mx, my + mh), (mx, my + mh + mt), (mx - mw, my + mt)], fill=(78, 86, 118, 255))
    d.polygon([(mx + mw, my), (mx, my + mh), (mx, my + mh + mt), (mx + mw, my + mt)], fill=(58, 64, 94, 255))
    d.polygon(mtop, fill=(128, 138, 172, 255))
    d.polygon([(mx - 5, my + 3), (mx - 2, my + 4), (mx - 2, my + 8), (mx - 5, my + 7)], fill=AMBER + (255,))
    px[mx - 4, my + 5] = AMBER_LIGHT + (255,)
    # the void orb floating above, with a glow
    ox, oy = 44, 14
    for r, col in ((7, (50, 34, 110, 255)), (5, (90, 60, 190, 255))):
        d.ellipse((ox - r, oy - r, ox + r, oy + r), fill=col)
    d.ellipse((ox - 3, oy - 3, ox + 3, oy + 3), fill=VIOLET + (255,))
    d.ellipse((ox - 1, oy - 1, ox + 1, oy + 1), fill=(20, 14, 44, 255))
    px[ox - 2, oy - 3] = (210, 190, 255, 255)
    return im


def save_icons():
    icon = draw_icon()
    (OUT / "icon").mkdir(parents=True, exist_ok=True)
    for size in (64, 128, 256, 512, 1024):
        icon.resize((size, size), Image.NEAREST).save(OUT / "icon" / f"icon_{size}.png")
    return icon


# ---- backgrounds and pieces ---------------------------------------------------------------------------------------------------
def backdrop(w, h, seed=3):
    random.seed(seed)
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line((0, y, w, y), fill=tuple(int(NIGHT[i] * (1 - t) + NIGHT2[i] * t) for i in range(3)) + (255,))
    for _ in range(max(12, w * h // 9000)):
        x, y = random.randrange(w), random.randrange(h)
        c = random.choice([(120, 128, 170), (90, 98, 140), VIOLET])
        d.rectangle((x, y, x + 1, y + 1), fill=c + (255,))
    return im


def framed(img, edge=EDGE, pad=4):
    out = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), edge + (255,))
    out.alpha_composite(img.convert("RGBA"), (pad, pad))
    return out


def header(label, icon):
    w, h = 1600, 92
    im = backdrop(w, h, seed=len(label))
    ImageDraw.Draw(im).rectangle((0, 0, w, 3), fill=AMBER + (255,))
    small = icon.resize((60, 60), Image.NEAREST).convert("RGBA")
    im.alpha_composite(small, (32, 17))
    title = pix_text(label, 6, TEXT, shadow=(0, 0, 0))
    im.alpha_composite(title, (118, (h - title.height) // 2 + 2))
    return im.convert("RGB")


def logo_image(scale):
    logo = Image.open(LOGO).convert("RGBA")
    return logo.resize((logo.width * scale, logo.height * scale), Image.NEAREST)


def banner(icon):
    w, h = 1600, 300
    im = backdrop(w, h, seed=11)
    ImageDraw.Draw(im).rectangle((0, 0, w, 4), fill=AMBER + (255,))
    big = icon.resize((200, 200), Image.NEAREST).convert("RGBA")
    title = pix_text("Void Factory: Idle", 10, TEXT, shadow=(0, 0, 0))
    tag = pix_text("An idle factory game in an empty void", 3, MUTED)
    total = big.width + 44 + max(title.width, tag.width)
    x = (w - total) // 2
    im.alpha_composite(big, (x, 50))
    im.alpha_composite(title, (x + big.width + 44, 70))
    im.alpha_composite(tag, (x + big.width + 44, 70 + title.height + 24))
    return im.convert("RGB")


def card(im, x, y, w, h, head, lines, accent):
    d = ImageDraw.Draw(im)
    d.rectangle((x, y, x + w, y + h), fill=EDGE + (255,))
    d.rectangle((x + 3, y + 3, x + w - 3, y + h - 3), fill=(24, 20, 38, 255))
    d.rectangle((x + 3, y + 3, x + w - 3, y + 9), fill=accent + (255,))
    head_img = pix_text(head, 5, TEXT, shadow=(0, 0, 0))
    im.alpha_composite(head_img, (x + 28, y + 36))
    for i, line in enumerate(lines):
        im.alpha_composite(pix_text(line, 3, MUTED), (x + 28, y + 36 + head_img.height + 26 + i * 40))


def features(icon):
    w, h = 1920, 1080
    wall = Image.open(TITLE).convert("RGB").resize((w, h)).filter(ImageFilter.GaussianBlur(6))
    im = Image.blend(wall, Image.new("RGB", (w, h), NIGHT), 0.55).convert("RGBA")
    logo = logo_image(6)
    im.alpha_composite(logo, ((w - logo.width) // 2, 80))
    tag = pix_text("No crafting. Harvest, sell, automate, rebuild.", 4, MUTED)
    im.alpha_composite(tag, ((w - tag.width) // 2, 80 + logo.height + 30))
    cw, ch, gap = 540, 420, 60
    left = (w - (3 * cw + 2 * gap)) // 2
    top = 560
    card(im, left, top, cw, ch, "Idle", ["Nodes harvest on their", "own and feed the belt,", "machine or terminal next", "to them. Coins flow at once."], AMBER)
    card(im, left + cw + gap, top, cw, ch, "Build", ["Eleven machines with moving", "parts, belts that turn and", "join, long chains from ore", "to singularity cores."], TEAL)
    card(im, left + 2 * (cw + gap), top, cw, ch, "Grow", ["Research, four skills and", "item mastery keep every run", "climbing. Rebuild the", "monument, then collapse."], VIOLET)
    return im.convert("RGB")


def fit(path, w, h, crop_bottom=0.0):
    shot = Image.open(GALLERY / path).convert("RGBA")
    if crop_bottom:
        # Drops the bottom strip, which holds the game and loader version lines on the main menu.
        shot = shot.crop((0, 0, shot.width, int(shot.height * (1 - crop_bottom))))
    scale = min(w / shot.width, h / shot.height)
    return shot.resize((int(shot.width * scale), int(shot.height * scale)), Image.LANCZOS)


def panel(im, name, box, caption, crop_bottom=0.0):
    x, y, w, h = box
    shot = framed(fit(name, w, h, crop_bottom))
    im.alpha_composite(shot, (x, y))
    im.alpha_composite(pix_text(caption, 3, MUTED), (x, y + shot.height + 12))


def ingame():
    w, h = 1920, 1080
    im = backdrop(w, h, seed=21)
    ImageDraw.Draw(im).rectangle((0, 0, w, 4), fill=AMBER + (255,))
    im.alpha_composite(pix_text("Seen in the game", 5, TEXT, shadow=(0, 0, 0)), (60, 40))
    panel(im, "machines_mid.png", (60, 130, 1100, 620), "Machines with moving parts, all working")
    panel(im, "belts.png", (1190, 130, 670, 377), "Belts that turn corners and join into lines")
    panel(im, "terminal.png", (1190, 560, 670, 377), "The Trade Terminal shop")
    return im.convert("RGB")


def ingame2():
    w, h = 1920, 1080
    im = backdrop(w, h, seed=33)
    ImageDraw.Draw(im).rectangle((0, 0, w, 4), fill=TEAL + (255,))
    im.alpha_composite(pix_text("Research, skills and mastery", 5, TEXT, shadow=(0, 0, 0)), (60, 40))
    panel(im, "lab.png", (60, 130, 1100, 620), "The Research Lab: three branches of upgrades")
    panel(im, "newworld.png", (1190, 130, 670, 377), "A new game: skills and income on the HUD")
    menu = (GALLERY / "title.png").exists()
    panel(im, "title.png" if menu else "hud.png", (1190, 560, 670, 377), "The main menu", crop_bottom=0.14 if menu else 0.0)
    return im.convert("RGB")


def social(icon):
    w, h = 1280, 640
    wall = Image.open(TITLE).convert("RGB").resize((w, h)).filter(ImageFilter.GaussianBlur(3))
    im = Image.blend(wall, Image.new("RGB", (w, h), NIGHT), 0.45).convert("RGBA")
    logo = logo_image(5)
    im.alpha_composite(logo, ((w - logo.width) // 2, 190))
    tag = pix_text("An idle factory game for Minecraft", 3, MUTED)
    im.alpha_composite(tag, ((w - tag.width) // 2, 190 + logo.height + 28))
    return im.convert("RGB")


def main():
    icon = save_icons()
    banners = OUT / "banners"
    banners.mkdir(parents=True, exist_ok=True)
    banner(icon).save(banners / "banner.png")
    for name, label in (("features", "Features"), ("how", "How it plays"), ("players", "For players"), ("modders", "For modders"), ("faq", "FAQ")):
        header(label, icon).save(banners / f"h_{name}.png")
    features(icon).save(banners / "features.png")
    ingame().save(banners / "ingame.png")
    ingame2().save(banners / "ingame2.png")
    social(icon).save(banners / "social.png")
    print("wrote the icon sizes and", len(list(banners.glob("*.png"))), "banner images")


if __name__ == "__main__":
    main()

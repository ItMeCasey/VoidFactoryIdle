#!/usr/bin/env python3
"""Draws the game's own 5x7 pixel font (every glyph is defined below, nothing is copied from the game's font) and writes:

  scripts/assets/voidfactoryidle/textures/font/void.png   the glyph sheet, 16 x 6 cells of 8 x 8 pixels (codes 32 to 127)
  scripts/assets/minecraft/font/default.json              makes it the game's default font (the game's Unicode font stays as a fallback
                                                          for characters outside ASCII, such as accented letters in player names)

Run: python scripts/make_font.py
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
FONT_PNG = ROOT / "assets/voidfactoryidle/textures/font/void.png"
FONT_JSON = ROOT / "assets/minecraft/font/default.json"

# Each glyph: rows of a 5 pixel wide picture as hex numbers (bit 4 is the left pixel). Seven rows for most; letters with a tail
# (g j p q y) have eight and draw one row lower.
GLYPHS = {
    "!": "04 04 04 04 04 00 04", '"': "0A 0A 0A 00 00 00 00", "#": "0A 0A 1F 0A 1F 0A 0A", "$": "04 0F 14 0E 05 1E 04",
    "%": "18 19 02 04 08 13 03", "&": "0C 12 14 08 15 12 0D", "'": "0C 04 08 00 00 00 00", "(": "02 04 08 08 08 04 02",
    ")": "08 04 02 02 02 04 08", "*": "00 04 15 0E 15 04 00", "+": "00 04 04 1F 04 04 00", ",": "00 00 00 00 0C 04 08",
    "-": "00 00 00 1F 00 00 00", ".": "00 00 00 00 00 0C 0C", "/": "00 01 02 04 08 10 00",
    "0": "0E 11 13 15 19 11 0E", "1": "04 0C 04 04 04 04 0E", "2": "0E 11 01 02 04 08 1F", "3": "1F 02 04 02 01 11 0E",
    "4": "02 06 0A 12 1F 02 02", "5": "1F 10 1E 01 01 11 0E", "6": "06 08 10 1E 11 11 0E", "7": "1F 01 02 04 08 08 08",
    "8": "0E 11 11 0E 11 11 0E", "9": "0E 11 11 0F 01 02 0C", ":": "00 0C 0C 00 0C 0C 00", ";": "00 0C 0C 00 0C 04 08",
    "<": "02 04 08 10 08 04 02", "=": "00 00 1F 00 1F 00 00", ">": "08 04 02 01 02 04 08", "?": "0E 11 01 02 04 00 04",
    "@": "0E 11 01 0D 15 15 0E",
    "A": "0E 11 11 1F 11 11 11", "B": "1E 11 11 1E 11 11 1E", "C": "0E 11 10 10 10 11 0E", "D": "1C 12 11 11 11 12 1C",
    "E": "1F 10 10 1E 10 10 1F", "F": "1F 10 10 1E 10 10 10", "G": "0E 11 10 17 11 11 0F", "H": "11 11 11 1F 11 11 11",
    "I": "0E 04 04 04 04 04 0E", "J": "07 02 02 02 02 12 0C", "K": "11 12 14 18 14 12 11", "L": "10 10 10 10 10 10 1F",
    "M": "11 1B 15 15 11 11 11", "N": "11 11 19 15 13 11 11", "O": "0E 11 11 11 11 11 0E", "P": "1E 11 11 1E 10 10 10",
    "Q": "0E 11 11 11 15 12 0D", "R": "1E 11 11 1E 14 12 11", "S": "0F 10 10 0E 01 01 1E", "T": "1F 04 04 04 04 04 04",
    "U": "11 11 11 11 11 11 0E", "V": "11 11 11 11 11 0A 04", "W": "11 11 11 15 15 15 0A", "X": "11 11 0A 04 0A 11 11",
    "Y": "11 11 11 0A 04 04 04", "Z": "1F 01 02 04 08 10 1F",
    "[": "0E 08 08 08 08 08 0E", "\\": "00 10 08 04 02 01 00", "]": "0E 02 02 02 02 02 0E", "^": "04 0A 11 00 00 00 00",
    "_": "00 00 00 00 00 00 1F", "`": "08 04 02 00 00 00 00",
    "a": "00 00 0E 01 0F 11 0F", "b": "10 10 16 19 11 11 1E", "c": "00 00 0E 10 10 11 0E", "d": "01 01 0D 13 11 11 0F",
    "e": "00 00 0E 11 1F 10 0E", "f": "06 09 08 1C 08 08 08", "g": "00 00 0F 11 11 0F 01 0E", "h": "10 10 16 19 11 11 11",
    "i": "04 00 0C 04 04 04 0E", "j": "02 00 06 02 02 02 12 0C", "k": "10 10 12 14 18 14 12", "l": "0C 04 04 04 04 04 0E",
    "m": "00 00 1A 15 15 11 11", "n": "00 00 16 19 11 11 11", "o": "00 00 0E 11 11 11 0E", "p": "00 00 1E 11 11 1E 10 10",
    "q": "00 00 0F 11 11 0F 01 01", "r": "00 00 16 19 10 10 10", "s": "00 00 0F 10 0E 01 1E", "t": "08 08 1C 08 08 09 06",
    "u": "00 00 11 11 11 13 0D", "v": "00 00 11 11 11 0A 04", "w": "00 00 11 11 15 15 0A", "x": "00 00 11 0A 04 0A 11",
    "y": "00 00 11 11 11 0F 01 0E", "z": "00 00 1F 02 04 08 1F",
    "{": "02 04 04 08 04 04 02", "|": "04 04 04 04 04 04 04", "}": "08 04 04 02 04 04 08", "~": "00 00 08 15 02 00 00",
}

COLUMNS = 16
CELL = 8


def main():
    rows = 6  # codes 32 to 127
    image = Image.new("RGBA", (COLUMNS * CELL, rows * CELL), (0, 0, 0, 0))
    for code in range(32, 127):
        ch = chr(code)
        if ch not in GLYPHS:
            continue
        index = code - 32
        ox, oy = (index % COLUMNS) * CELL, (index // COLUMNS) * CELL
        for y, row in enumerate(GLYPHS[ch].split()):
            bits = int(row, 16)
            for x in range(5):
                if bits & (1 << (4 - x)):
                    image.putpixel((ox + x, oy + y), (255, 255, 255, 255))
    FONT_PNG.parent.mkdir(parents=True, exist_ok=True)
    image.save(FONT_PNG)

    # the sheet's rows as text: the first cell (the space) is blank, so it is written as \u0000 like the game's own sheets do
    chars = []
    for r in range(rows):
        line = ""
        for c in range(COLUMNS):
            code = 32 + r * COLUMNS + c
            line += "\u0000" if code in (32, 127) else chr(code)
        chars.append(line)
    font = {
        "providers": [
            {"type": "space", "advances": {" ": 4, "​": 0}},
            {"type": "bitmap", "file": "voidfactoryidle:font/void.png", "ascent": 7, "height": 8, "chars": chars},
            {"type": "reference", "id": "minecraft:include/unifont"},
        ]
    }
    FONT_JSON.parent.mkdir(parents=True, exist_ok=True)
    FONT_JSON.write_text(json.dumps(font, indent=2) + "\n", encoding="utf-8")
    print("wrote", FONT_PNG.relative_to(ROOT.parent), "and", FONT_JSON.relative_to(ROOT.parent), "with", len(GLYPHS), "glyphs")
    missing = [chr(c) for c in range(33, 127) if chr(c) not in GLYPHS]
    if missing:
        raise SystemExit(f"missing glyphs: {missing}")


if __name__ == "__main__":
    main()

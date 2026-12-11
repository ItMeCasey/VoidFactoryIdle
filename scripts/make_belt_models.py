#!/usr/bin/env python3
"""Writes the block models of the conveyor system into scripts/assets/voidfactoryidle/models/block/.

The designs were built in Blockbench (art/conveyor_belt.bbmodel for the straight belt, art/conveyor_belt_curve.bbmodel for the curve with
its outer corner cut away); this script writes the same cubes for every variant so the variants stay in step:

  conveyor_belt, _f, _b, _bf   straight belt; _b means a belt feeds it from behind (no roller at the back), _f means it feeds a belt in front
                               (no roller at the front)
  conveyor_belt_cl, _cr        curve for a belt fed from its left or right side instead of from behind (the outer corner is cut in a
                               stepped quarter circle)
  splitter                     T shape: input from behind, an output arm on each side
  merger                       cross shape: input arms left, right and behind, one exit in front

Every model is for a block facing north (output toward -z); the block state rotates it. Belt surfaces are one plain texture; the movement is real (slat parts drawn by MachineRenderer, see
machine_parts.json). Run: python scripts/make_belt_models.py
"""
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "assets/voidfactoryidle/models/block"
NS = "voidfactoryidle:block/"


def snap(value):
    return round(value * 2) / 2


def face(uv, texture, rotation=0):
    f = {"uv": uv, "texture": texture}
    if rotation:
        f["rotation"] = rotation
    return f


def box(name, frm, to, texture, up_uv=None, up_rotation=0, side_uv=None):
    """A cube with every face on one texture; the top can have its own UV and rotation."""
    w, h, d = to[0] - frm[0], to[1] - frm[1], to[2] - frm[2]
    return {
        "name": name, "from": frm, "to": to,
        "faces": {
            "north": face([0, 0, w, h], texture), "south": face([0, 0, w, h], texture),
            "east": face([0, 0, d, h], texture), "west": face([0, 0, d, h], texture),
            "up": face(up_uv or [frm[0], frm[2], to[0], to[2]], texture, up_rotation),
            "down": face([frm[0], frm[2], to[0], to[2]], texture),
        },
    }


def model(surface, elements):
    return {
        "credit": "Made with Blockbench; written by scripts/make_belt_models.py",
        "parent": "minecraft:block/block",
        "textures": {"particle": NS + "belt_frame", "0": NS + surface, "1": NS + "belt_frame", "2": NS + "belt_roller"},
        "elements": elements,
    }


# ---- straight belts ----
def straight(front_roller, back_roller):
    els = [
        box("base", [0, 0, 0], [16, 3, 16], "#1"),
        box("rail_left", [0, 3, 0], [2, 6, 16], "#1"),
        box("rail_right", [14, 3, 0], [16, 6, 16], "#1"),
        box("belt", [2, 3, 0], [14, 5, 16], "#0", up_uv=[2, 0, 14, 16]),
    ]
    if front_roller:
        els.append(box("roller_front", [2.05, 3.2, 0.2], [13.95, 5.6, 2.2], "#2", up_uv=[0, 0, 11.9, 2]))
    if back_roller:
        els.append(box("roller_back", [2.05, 3.2, 13.8], [13.95, 5.6, 15.8], "#2", up_uv=[0, 0, 11.9, 2]))
    return els


# ---- curve: base, rails and the belt in 2 pixel bands that follow a quarter circle around the top left corner ----
def curve_left():
    els = []
    for i in range(8):
        z0, z1 = 2 * i, 2 * i + 2
        zm = z0 + 1
        outer = snap(math.sqrt(max(0, 256 - zm * zm)))
        inner = snap(math.sqrt(max(0, 196 - zm * zm))) if zm < 14 else 0
        els.append(box(f"base_{i}", [0, 0, z0], [outer, 3, z1], "#1"))
        if outer > inner:
            els.append(box(f"rail_{i}", [inner, 3, z0], [outer, 6, z1], "#1"))
        if inner > 0:
            els.append(box(f"belt_{i}", [0, 3, z0], [inner, 5, z1], "#0", up_uv=[0, z0, inner, z1]))
    els.append(box("hub", [0, 5, 0], [2, 6, 2], "#1"))
    return els


def mirrored(elements):
    """The same cubes flipped left to right (for the right hand curve, whose texture is the mirrored picture)."""
    out = []
    for e in elements:
        m = json.loads(json.dumps(e))
        m["from"][0], m["to"][0] = 16 - e["to"][0], 16 - e["from"][0]
        up = e["faces"]["up"]["uv"]
        m["faces"]["up"]["uv"] = [16 - up[2], up[1], 16 - up[0], up[3]]
        out.append(m)
    return out


# ---- splitter and merger ----
def arm(name, frm, to, rotation, uv):
    return box(name, frm, to, "#0", up_uv=uv, up_rotation=rotation)


def splitter():
    return [
        box("base", [0, 0, 0], [16, 3, 16], "#1"),
        box("rail_north", [0, 3, 0], [16, 6, 2], "#1"),
        box("post_sw", [0, 3, 14], [2, 6, 16], "#1"),
        box("post_se", [14, 3, 14], [16, 6, 16], "#1"),
        arm("stem", [5, 3, 8], [11, 5, 16], 0, [5, 0, 11, 8]),
        arm("arm_west", [0, 3, 5], [5, 5, 11], 90, [5, 0, 11, 5]),
        arm("arm_east", [11, 3, 5], [16, 5, 11], 270, [5, 0, 11, 5]),
        box("hub", [5, 3, 5], [11, 6, 8], "#2", up_uv=[0, 0, 6, 3]),
    ]


def merger():
    return [
        box("base", [0, 0, 0], [16, 3, 16], "#1"),
        box("post_nw", [0, 3, 0], [2, 6, 2], "#1"),
        box("post_ne", [14, 3, 0], [16, 6, 2], "#1"),
        box("post_sw", [0, 3, 14], [2, 6, 16], "#1"),
        box("post_se", [14, 3, 14], [16, 6, 16], "#1"),
        arm("stem", [5, 3, 8], [11, 5, 16], 0, [5, 0, 11, 8]),
        arm("exit", [5, 3, 0], [11, 5, 5], 0, [5, 0, 11, 5]),
        arm("arm_west", [0, 3, 5], [5, 5, 11], 270, [5, 0, 11, 5]),
        arm("arm_east", [11, 3, 5], [16, 5, 11], 90, [5, 0, 11, 5]),
        box("hub", [5, 3, 5], [11, 6, 8], "#2", up_uv=[0, 0, 6, 3]),
    ]


# ---- the moving slats (parts, drawn over the belts by MachineRenderer): thin bars centered in the block, built facing north ----
def slat_model(elements):
    return {
        "credit": "Made with Blockbench; written by scripts/make_belt_models.py",
        "parent": "minecraft:block/block",
        "textures": {"particle": NS + "belt_slat", "0": NS + "belt_slat"},
        "elements": elements,
    }


def slat_box(x1, x2, z1, z2, name="slat"):
    el = box(name, [x1, 5, z1], [x2, 5.8, z2], "#0")
    return el


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    parts = {
        "belt_slat_12": slat_model([slat_box(2.5, 13.5, 7.4, 8.6)]),
        "belt_slat_6": slat_model([slat_box(5.5, 10.5, 7.4, 8.6)]),
        "belt_slat_curve_l": slat_model([slat_box(1.5, 12.5, 0, 1.2)]),
        "belt_slat_curve_r": slat_model([slat_box(3.5, 14.5, 0, 1.2)]),
    }
    for name, data in parts.items():
        (OUT / f"{name}.json").write_text(json.dumps(data, indent=2) + chr(10), encoding="utf-8")
    files = {
        "conveyor_belt": model("conveyor_belt_plain", straight(True, True)),
        "conveyor_belt_f": model("conveyor_belt_plain", straight(False, True)),
        "conveyor_belt_b": model("conveyor_belt_plain", straight(True, False)),
        "conveyor_belt_bf": model("conveyor_belt_plain", straight(False, False)),
        "conveyor_belt_cl": model("conveyor_belt_plain", curve_left()),
        "conveyor_belt_cr": model("conveyor_belt_plain", mirrored(curve_left())),
        "splitter": model("conveyor_belt_plain", splitter()),
        "merger": model("conveyor_belt_plain", merger()),
    }
    for name, data in files.items():
        (OUT / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print("wrote", len(files), "belt models and", len(parts), "slat parts")


if __name__ == "__main__":
    main()

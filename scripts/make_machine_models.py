#!/usr/bin/env python3
"""Writes the machine block models into scripts/assets/voidfactoryidle/models/block/.

Each machine is a unique body (built in Blockbench, art/<machine>_body.bbmodel) plus moving parts, each its own model on a hidden "part" block
(art/<machine>_<part>.bbmodel). The renderer (MachineRenderer.java) draws the parts over the body using scripts/assets/voidfactoryidle/
machine_parts.json. All models are built facing north (the front is at -z); the block state turns them.

Run: python scripts/make_machine_models.py
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "assets/voidfactoryidle/models/block"
NS = "voidfactoryidle:block/"
TEXTURES = ["mach_steel", "mach_dark", "mach_brass", "mach_rubber", "mach_hazard", "mach_amber", "mach_teal", "mach_violet", "mach_glass"]
KEY = {name: str(i) for i, name in enumerate(TEXTURES)}


def cube(name, frm, to, texture, rot=None):
    """A cube on one of the material textures; every face maps the texture at its own size. rot = (axis, angle, origin) turns the cube."""
    w, h, d = to[0] - frm[0], to[1] - frm[1], to[2] - frm[2]
    t = "#" + KEY[texture]
    c = {"name": name, "from": frm, "to": to, "faces": {
        "north": {"uv": [0, 0, w, h], "texture": t}, "south": {"uv": [0, 0, w, h], "texture": t},
        "east": {"uv": [0, 0, d, h], "texture": t}, "west": {"uv": [0, 0, d, h], "texture": t},
        "up": {"uv": [0, 0, w, d], "texture": t}, "down": {"uv": [0, 0, w, d], "texture": t}}}
    if rot:
        c["rotation"] = {"angle": rot[1], "axis": rot[0], "origin": rot[2]}
    return c


def roll(name, axis, c, length, s, texture):
    """A round-looking roller or shaft: a square bar plus the same bar turned 45 degrees, centered on c, running along `axis`."""
    half = length / 2
    if axis == "x":
        frm, to = [c[0] - half, c[1] - s, c[2] - s], [c[0] + half, c[1] + s, c[2] + s]
    elif axis == "y":
        frm, to = [c[0] - s, c[1] - half, c[2] - s], [c[0] + s, c[1] + half, c[2] + s]
    else:
        frm, to = [c[0] - s, c[1] - s, c[2] - half], [c[0] + s, c[1] + s, c[2] + half]
    return [cube(name + "_a", frm, to, texture), cube(name + "_b", frm, to, texture, (axis, 45, c))]


def ring(name, axis, c, r, t, texture):
    """A square ring around `axis` (half size r, bar thickness t), centered on c."""
    th = t / 2
    if axis == "x":
        return [cube(name + "_1", [c[0] - th, c[1] - r, c[2] - r], [c[0] + th, c[1] - r + t, c[2] + r], texture),
                cube(name + "_2", [c[0] - th, c[1] + r - t, c[2] - r], [c[0] + th, c[1] + r, c[2] + r], texture),
                cube(name + "_3", [c[0] - th, c[1] - r, c[2] - r], [c[0] + th, c[1] + r, c[2] - r + t], texture),
                cube(name + "_4", [c[0] - th, c[1] - r, c[2] + r - t], [c[0] + th, c[1] + r, c[2] + r], texture)]
    if axis == "z":
        return [cube(name + "_1", [c[0] - r, c[1] - r, c[2] - th], [c[0] + r, c[1] - r + t, c[2] + th], texture),
                cube(name + "_2", [c[0] - r, c[1] + r - t, c[2] - th], [c[0] + r, c[1] + r, c[2] + th], texture),
                cube(name + "_3", [c[0] - r, c[1] - r, c[2] - th], [c[0] - r + t, c[1] + r, c[2] + th], texture),
                cube(name + "_4", [c[0] + r - t, c[1] - r, c[2] - th], [c[0] + r, c[1] + r, c[2] + th], texture)]
    return [cube(name + "_1", [c[0] - r, c[1] - th, c[2] - r], [c[0] + r, c[1] + th, c[2] - r + t], texture),
            cube(name + "_2", [c[0] - r, c[1] - th, c[2] + r - t], [c[0] + r, c[1] + th, c[2] + r], texture),
            cube(name + "_3", [c[0] - r, c[1] - th, c[2] - r], [c[0] - r + t, c[1] + th, c[2] + r], texture),
            cube(name + "_4", [c[0] + r - t, c[1] - th, c[2] - r], [c[0] + r, c[1] + th, c[2] + r], texture)]


def boxes(texture, rows):
    return [cube(n, f, t, texture) for n, f, t in rows]


def lid(name, y0, y1, hole):
    """A flat frame around a square opening (hole = [x0, z0, x1, z1])."""
    x0, z0, x1, z1 = hole
    return [cube(name + "_n", [0, y0, 0], [16, y1, z0], "mach_steel"), cube(name + "_s", [0, y0, z1], [16, y1, 16], "mach_steel"),
            cube(name + "_w", [0, y0, z0], [x0, y1, z1], "mach_steel"), cube(name + "_e", [x1, y0, z0], [16, y1, z1], "mach_steel")]


def model(elements):
    used = sorted({e["faces"]["up"]["texture"][1:] for e in elements})
    names = {v: k for k, v in KEY.items()}
    textures = {"particle": NS + "mach_steel"}
    for key in used:
        textures[key] = NS + names[key]
    return {"credit": "Made with Blockbench; written by scripts/make_machine_models.py", "parent": "minecraft:block/block", "textures": textures, "elements": elements}


# ---- Centrifuge: a cabinet with a front window and an open lid; the drum is the moving part ----
def centrifuge_body():
    els = boxes("mach_steel", [("base", [0, 0, 0], [16, 2, 16]), ("post_nw", [0, 2, 0], [2, 14, 2]), ("post_ne", [14, 2, 0], [16, 14, 2]),
             ("post_sw", [0, 2, 14], [2, 14, 16]), ("post_se", [14, 2, 14], [16, 14, 16]), ("side_w", [0, 2, 2], [2, 14, 14]),
             ("side_e", [14, 2, 2], [16, 14, 14]), ("back", [2, 2, 14], [14, 14, 16]), ("front_lower", [2, 3, 0], [14, 5, 2]),
             ("front_upper", [2, 11, 0], [14, 14, 2])])
    els += lid("lid", 14, 16, [4, 4, 12, 12])
    els += [cube("floor", [2, 2, 2], [14, 3, 14], "mach_dark"), cube("window_bar_low", [2, 5, 0], [14, 6, 1], "mach_dark"),
            cube("window_bar_high", [2, 10, 0], [14, 11, 1], "mach_dark"), cube("stripe", [2, 2, 0], [14, 3, 2], "mach_hazard"),
            cube("lamp", [11, 3.2, -0.5], [13, 4.8, 0], "mach_teal")]
    return els


def centrifuge_drum():
    return [cube("hub", [6, 3, 6], [10, 13, 10], "mach_steel"), cube("disc_top", [4.5, 11, 4.5], [11.5, 12, 11.5], "mach_dark"),
            cube("disc_bottom", [4.5, 4, 4.5], [11.5, 5, 11.5], "mach_dark"), cube("arm", [3.5, 7, 7], [12.5, 9, 9], "mach_brass"),
            cube("weight_west", [2.2, 6.5, 6.5], [3.7, 9.5, 9.5], "mach_amber"), cube("weight_east", [12.3, 6.5, 6.5], [13.8, 9.5, 9.5], "mach_amber")]


# ---- Crusher: a hopper on top, a front window onto two counter-turning toothed rollers ----
def crusher_body():
    els = boxes("mach_steel", [("base", [0, 0, 0], [16, 2, 16]), ("back", [0, 2, 14], [16, 12, 16]), ("side_w", [0, 2, 2], [2, 12, 14]),
             ("side_e", [14, 2, 2], [16, 12, 14]), ("front_lower", [0, 3, 0], [16, 5, 2]), ("front_upper", [0, 10, 0], [16, 12, 2]),
             ("front_post_w", [0, 5, 0], [2, 10, 2]), ("front_post_e", [14, 5, 0], [16, 10, 2])])
    els += lid("hopper_low", 12, 13, [3, 3, 13, 13]) + lid("hopper_high", 13, 15, [2, 2, 14, 14])
    els += [cube("hopper_lip", [1, 15, 1], [15, 16, 3], "mach_dark"), cube("hopper_lip_s", [1, 15, 13], [15, 16, 15], "mach_dark"),
            cube("hopper_lip_w", [1, 15, 3], [3, 16, 13], "mach_dark"), cube("hopper_lip_e", [13, 15, 3], [15, 16, 13], "mach_dark"),
            cube("floor", [2, 2, 2], [14, 3, 14], "mach_dark"), cube("stripe", [0, 2, 0], [16, 3, 2], "mach_hazard"),
            cube("motor", [3, 2, 11], [13, 9, 14], "mach_dark"), cube("lamp", [12, 3.4, -0.5], [14.5, 4.6, 0], "mach_amber")]
    return els


def crusher_roller(z):
    c = [8, 7.5, z]
    return roll("roller", "x", c, 11.5, 1.9, "mach_steel") + [cube("tooth_a", [2.5, 9.0, z - 0.6], [13.5, 10.0, z + 0.6], "mach_brass"),
                                                             cube("tooth_b", [2.5, 5.0, z - 0.6], [13.5, 6.0, z + 0.6], "mach_brass"),
                                                             cube("tooth_c", [2.5, 6.9, z + 1.9], [13.5, 8.1, z + 2.9], "mach_brass"),
                                                             cube("tooth_d", [2.5, 6.9, z - 2.9], [13.5, 8.1, z - 1.9], "mach_brass")]


# ---- Washer: a round tub with water in it and a paddle that churns it ----
def washer_body():
    els = boxes("mach_dark", [("base", [0, 0, 0], [16, 2, 16]), ("front_housing", [0, 2, 0], [16, 6, 3])])
    els += boxes("mach_steel", [("tub_n", [4, 2, 3], [12, 13, 4]), ("tub_s", [4, 2, 12], [12, 13, 13]), ("tub_w", [3, 2, 4], [4, 13, 12]),
             ("tub_e", [12, 2, 4], [13, 13, 12]), ("tub_rim_n", [3, 13, 3], [13, 14, 4.5]), ("tub_rim_s", [3, 13, 11.5], [13, 14, 13]),
             ("tub_rim_w", [3, 13, 4.5], [4.5, 14, 11.5]), ("tub_rim_e", [11.5, 13, 4.5], [13, 14, 11.5]),
             ("pipe", [12, 8, 13], [14.5, 11, 16]), ("leg_w", [0, 2, 3], [3, 10, 13]), ("leg_e", [13, 2, 3], [16, 10, 13])])
    els += [cube("water", [4, 10, 4], [12, 11, 12], "mach_teal"), cube("dial", [11, 3, -0.5], [14, 5, 0], "mach_brass"),
            cube("lamp", [2, 3.3, -0.5], [4, 4.7, 0], "mach_teal"), cube("tub_floor", [4, 2, 4], [12, 3, 12], "mach_dark")]
    return els


def washer_paddle():
    return roll("shaft", "y", [8, 8, 8], 11, 0.9, "mach_steel") + [cube("blade_x", [4, 8.5, 7.2], [12, 10.5, 8.8], "mach_brass"),
                                                                     cube("blade_z", [7.2, 8.5, 4], [8.8, 10.5, 12], "mach_brass"),
                                                                     cube("tip_a", [3.4, 8.2, 7.0], [4.6, 10.8, 9.0], "mach_amber"),
                                                                     cube("tip_b", [11.4, 8.2, 7.0], [12.6, 10.8, 9.0], "mach_amber")]


# ---- Smelter: a furnace with a glowing door, a chimney and a bellows that pumps ----
def smelter_body():
    els = boxes("mach_dark", [("base", [0, 0, 0], [16, 2, 16]), ("chimney", [9.5, 11, 9.5], [13.5, 15.4, 13.5]), ("door_frame_l", [3, 3, 0], [4, 9, 1.5]),
             ("door_frame_r", [12, 3, 0], [13, 9, 1.5]), ("door_frame_t", [3, 8, 0], [13, 9, 1.5]), ("door_frame_b", [3, 3, 0], [13, 4, 1.5]),
             ("bellows_housing", [14, 3, 4], [16, 8, 12])])
    els += boxes("mach_steel", [("body", [1, 2, 1], [14, 11, 15]), ("lip_n", [9, 15, 9], [14, 16, 9.8]), ("lip_s", [9, 15, 13.2], [14, 16, 14]), ("lip_w", [9, 15, 9.8], [9.8, 16, 13.2]), ("lip_e", [13.2, 15, 9.8], [14, 16, 13.2]), ("top", [0, 11, 0], [15, 12, 16]),
             ("pipe", [5, 11, 12], [8, 13, 14]), ("pipe_up", [5, 13, 12], [7, 16, 14])])
    els += [cube("door_glow", [4, 4, 0.2], [12, 8, 1.2], "mach_amber"), cube("vent_l", [2, 6, -0.4], [3, 9, 0.2], "mach_dark"),
            cube("stripe", [1, 2, 0], [14, 3, 1], "mach_hazard"), cube("lamp", [5, 9.8, -0.4], [7, 10.8, 0.2], "mach_teal")]
    return els


def smelter_bellows():
    return [cube("plate", [14.6, 4, 5], [16.6, 7, 11], "mach_brass"), cube("rod", [14.2, 5, 7.2], [14.8, 6, 8.8], "mach_steel")]


def smelter_glow():
    return [cube("embers", [5, 4.4, 1.2], [11, 6.4, 3.8], "mach_amber"), cube("spark", [6.5, 6.4, 2], [9.5, 7.2, 3], "mach_amber")]


# ---- Infuser: coil pillars around a pedestal, a floating crystal and an orbiting ring ----
def infuser_body():
    els = boxes("mach_dark", [("base", [0, 0, 0], [16, 3, 16]), ("pedestal", [5.5, 3, 5.5], [10.5, 6, 10.5]), ("pedestal_top", [4.5, 6, 4.5], [11.5, 7, 11.5])])
    for name, x, z in (("nw", 0.5, 0.5), ("ne", 11.5, 0.5), ("sw", 0.5, 11.5), ("se", 11.5, 11.5)):
        els += [cube("pillar_" + name, [x, 3, z], [x + 4, 13, z + 4], "mach_steel"), cube("coil_" + name, [x - 0.4, 5, z - 0.4], [x + 4.4, 6, z + 4.4], "mach_brass"),
                cube("coil2_" + name, [x - 0.4, 8, z - 0.4], [x + 4.4, 9, z + 4.4], "mach_brass"), cube("cap_" + name, [x - 0.4, 13, z - 0.4], [x + 4.4, 14, z + 4.4], "mach_dark")]
    els += [cube("lamp", [7, 3.4, -0.4], [9, 4.6, 0.2], "mach_violet")]
    return els


def infuser_crystal():
    return [cube("gem_a", [6.5, 7.5, 6.5], [9.5, 11.5, 9.5], "mach_teal"), cube("gem_b", [6.5, 7.5, 6.5], [9.5, 11.5, 9.5], "mach_teal", ("y", 45, [8, 9.5, 8])),
            cube("tip_top", [7.3, 11.5, 7.3], [8.7, 13, 8.7], "mach_violet"), cube("tip_bottom", [7.3, 6, 7.3], [8.7, 7.5, 8.7], "mach_violet")]


def infuser_ring():
    return ring("orbit", "y", [8, 9.5, 8], 5.2, 0.9, "mach_brass") + [cube("bead", [12.4, 9.0, 7.5], [13.8, 10.4, 8.5], "mach_violet")]


# ---- Alloy furnace: two crucibles and a mold; a stirrer turns in one pot and a ladle swings over the mold ----
def alloy_body():
    els = boxes("mach_dark", [("base", [0, 0, 0], [16, 2, 16]), ("mold", [4, 2, 1], [12, 4, 6]), ("front_wall", [2, 2, 0], [14, 3, 1])])
    els += boxes("mach_steel", [("back", [0, 2, 14], [16, 12, 16]), ("side_w", [0, 2, 2], [2, 10, 14]), ("side_e", [14, 2, 2], [16, 10, 14]),
             ("pot_l", [2, 2, 8], [7, 9, 14]), ("pot_r", [9, 2, 8], [14, 9, 14]), ("rim_l", [1.5, 9, 7.5], [7.5, 10, 14.5]),
             ("rim_r", [8.5, 9, 7.5], [14.5, 10, 14.5]), ("hood", [0, 12, 8], [16, 13, 16])])
    els += [cube("melt_l", [2.8, 8.4, 8.8], [6.2, 9.2, 13.2], "mach_amber"), cube("melt_r", [9.8, 8.4, 8.8], [13.2, 9.2, 13.2], "mach_teal"),
            cube("channel_l", [4.5, 4, 6], [6, 5, 8], "mach_brass"), cube("channel_r", [10, 4, 6], [11.5, 5, 8], "mach_brass"),
            cube("stripe", [2, 2, 0], [14, 3, 0.6], "mach_hazard"), cube("lamp", [7.5, 3.5, -0.4], [8.5, 4.8, 0.2], "mach_amber")]
    return els


def alloy_stirrer():
    return roll("rod", "y", [4.5, 9, 11], 8, 0.5, "mach_brass") + [cube("paddle_x", [2.8, 5, 10.5], [6.2, 6, 11.5], "mach_steel"),
                                                                    cube("paddle_z", [4, 5, 9.3], [5, 6, 12.7], "mach_steel")]


def alloy_ladle():
    return [cube("arm", [7.4, 9, 2.5], [8.6, 10, 8.5], "mach_steel"), cube("cup", [6.6, 7.6, 1.2], [9.4, 9, 3.6], "mach_dark"),
            cube("handle", [7.6, 10, 8], [8.4, 12.5, 9], "mach_brass"), cube("drip", [7.4, 7.2, 1.8], [8.6, 7.8, 3], "mach_amber")]


# ---- Press: a frame with a hydraulic cylinder; the piston head hammers down onto an anvil ----
def press_body():
    els = boxes("mach_dark", [("base", [0, 0, 0], [16, 3, 16]), ("anvil_base", [3, 3, 3], [13, 4, 13])])
    els += boxes("mach_steel", [("post_nw", [0, 3, 0], [3, 16, 3]), ("post_ne", [13, 3, 0], [16, 16, 3]), ("post_sw", [0, 3, 13], [3, 16, 16]),
             ("post_se", [13, 3, 13], [16, 16, 16]), ("anvil", [4, 4, 4], [12, 5, 12]), ("beam_n", [3, 13, 0], [13, 16, 3]),
             ("beam_s", [3, 13, 13], [13, 16, 16]), ("beam_w", [0, 13, 3], [3, 16, 13]), ("beam_e", [13, 13, 3], [16, 16, 13]),
             ("cylinder", [4.5, 11, 4.5], [11.5, 16, 11.5])])
    els += [cube("cyl_band", [4, 12.5, 4], [12, 13.5, 12], "mach_brass"), cube("stripe_w", [0, 3, 3], [0.6, 4, 13], "mach_hazard"),
            cube("stripe_e", [15.4, 3, 3], [16, 4, 13], "mach_hazard"), cube("gauge", [6.5, 7, -0.4], [9.5, 10, 0.2], "mach_dark"),
            cube("gauge_glow", [7.2, 7.8, -0.5], [8.8, 9.2, -0.2], "mach_teal")]
    return els


def press_piston():
    return [cube("rod", [7, 9.5, 7], [9, 12, 9], "mach_brass"), cube("head", [4.5, 8, 4.5], [11.5, 9.5, 11.5], "mach_steel"),
            cube("head_stripe", [4.4, 8, 4.4], [11.6, 8.5, 11.6], "mach_hazard")]


# ---- Assembler: a bench with a turntable, and a robot arm on a gantry that swings over it ----
def assembler_body():
    els = boxes("mach_steel", [("base", [0, 0, 0], [16, 3, 16]), ("post_l", [0, 3, 12], [2, 15, 14]), ("post_r", [14, 3, 12], [16, 15, 14]),
             ("beam", [0, 13, 12], [16, 15, 14]), ("table_leg_a", [3, 3, 3], [5, 5, 5]), ("table_leg_b", [11, 3, 3], [13, 5, 5])])
    els += boxes("mach_dark", [("table", [3, 3, 3], [13, 5, 13]), ("rail", [0, 3, 0], [16, 4, 2]), ("track", [7, 12, 2], [9, 13, 12]), ("hood_back", [2, 5, 14], [14, 13, 16])])
    els += [cube("slot_a", [4.5, 5, 9.5], [6.5, 5.3, 11.5], "mach_teal"), cube("slot_b", [7, 5, 9.5], [9, 5.3, 11.5], "mach_teal"),
            cube("slot_c", [9.5, 5, 9.5], [11.5, 5.3, 11.5], "mach_teal"), cube("lamp", [1, 3.6, -0.4], [3, 4.6, 0.2], "mach_amber"),
            cube("lamp2", [13, 3.6, -0.4], [15, 4.6, 0.2], "mach_teal")]
    return els


def assembler_turntable():
    return [cube("disc", [4.5, 5.3, 3.8], [9.5, 6.3, 8.8], "mach_brass"), cube("marker", [8.6, 6.3, 5.4], [9.6, 7.4, 7.2], "mach_amber")]


def assembler_arm():
    return [cube("shoulder", [6.8, 10, 11.8], [9.2, 13, 14.2], "mach_dark"), cube("upper", [7.3, 10.6, 5.5], [8.7, 12.2, 12.5], "mach_steel"),
            cube("forearm", [7.4, 7.2, 4.4], [8.6, 10.8, 5.9], "mach_steel"), cube("wrist", [6.7, 6.4, 3.6], [9.3, 7.6, 6.2], "mach_dark"),
            cube("finger_l", [6.7, 4.6, 3.6], [7.6, 6.4, 5.0], "mach_brass"), cube("finger_r", [8.4, 4.6, 3.6], [9.3, 6.4, 5.0], "mach_brass")]


# ---- Void reactor: four pylons around a core; the core and two rings turn on different axes ----
def reactor_body():
    els = boxes("mach_dark", [("base", [0, 0, 0], [16, 3, 16]), ("cap_n", [0, 13, 0], [16, 16, 3]), ("cap_s", [0, 13, 13], [16, 16, 16]),
             ("cap_w", [0, 13, 3], [3, 16, 13]), ("cap_e", [13, 13, 3], [16, 16, 13])])
    els += boxes("mach_steel", [("pylon_nw", [0, 3, 0], [3, 13, 3]), ("pylon_ne", [13, 3, 0], [16, 13, 3]), ("pylon_sw", [0, 3, 13], [3, 13, 16]),
             ("pylon_se", [13, 3, 13], [16, 13, 16]), ("plinth", [5, 3, 5], [11, 5, 11])])
    els += [cube("vein_nw", [0.8, 4, -0.2], [2.2, 12, 0.4], "mach_violet"), cube("vein_ne", [13.8, 4, -0.2], [15.2, 12, 0.4], "mach_violet"),
            cube("vein_sw", [0.8, 4, 15.6], [2.2, 12, 16.2], "mach_violet"), cube("vein_se", [13.8, 4, 15.6], [15.2, 12, 16.2], "mach_violet"),
            cube("lamp", [7, 3.6, -0.4], [9, 4.8, 0.2], "mach_violet")]
    return els


def reactor_core():
    return [cube("core", [6, 6, 6], [10, 10, 10], "mach_violet"), cube("core_b", [6, 6, 6], [10, 10, 10], "mach_violet", ("y", 45, [8, 8, 8])),
            cube("core_c", [6.5, 6.5, 6.5], [9.5, 9.5, 9.5], "mach_teal", ("x", 45, [8, 8, 8]))]


def reactor_ring_a():
    return ring("ring_a", "x", [8, 8, 8], 4.6, 0.9, "mach_steel") + [cube("node_a", [7.4, 11.6, 7.4], [8.6, 13.4, 8.6], "mach_violet")]


def reactor_ring_b():
    return ring("ring_b", "z", [8, 8, 8], 3.6, 0.8, "mach_brass") + [cube("node_b", [11.2, 7.4, 7.4], [12.6, 8.6, 8.6], "mach_teal")]


# ---- Research lab: a console with a screen; a hologram ring and a data cube float above it ----
def lab_body():
    els = boxes("mach_dark", [("base", [0, 0, 0], [16, 3, 16]), ("desk", [0, 3, 6], [16, 7, 16]), ("keyboard", [2, 7, 7], [14, 8, 11]),
             ("screen_frame", [1, 7, 13], [15, 15, 15]), ("screen_stand", [6, 7, 11], [10, 11, 13])])
    els += [cube("screen", [2, 8, 12.4], [14, 14, 13], "mach_teal"), cube("key_row", [3, 8, 7.6], [13, 8.4, 8.6], "mach_steel"),
            cube("key_row2", [3, 8, 9.2], [13, 8.4, 10.2], "mach_steel"), cube("pad_l", [0.5, 3, 1], [3.5, 5, 5], "mach_steel"),
            cube("pad_r", [12.5, 3, 1], [15.5, 5, 5], "mach_steel"), cube("lamp", [7, 3.4, 5.6], [9, 4.6, 6.2], "mach_amber"),
            cube("emitter", [5.5, 7, 2], [10.5, 8, 6], "mach_steel"), cube("emitter_glow", [6.5, 8, 3], [9.5, 8.4, 5], "mach_teal")]
    return els


def lab_ring():
    return ring("holo", "y", [8, 11.5, 4], 3.2, 0.8, "mach_teal")


def lab_cube():
    return [cube("data", [7, 10.5, 3], [9, 12.5, 5], "mach_amber"), cube("data_b", [7, 10.5, 3], [9, 12.5, 5], "mach_amber", ("y", 45, [8, 11.5, 4]))]


# ---- Trade terminal: a kiosk with a glowing screen and a coin that spins on top ----
def terminal_body():
    els = boxes("mach_steel", [("base", [1, 0, 1], [15, 2, 15]), ("pillar", [3, 2, 3], [13, 10, 13]), ("collar", [2, 10, 2], [14, 11, 14])])
    els += boxes("mach_dark", [("monitor", [1, 11, 3], [15, 16, 13]), ("slot", [5, 4, 2.4], [11, 5.2, 3]), ("tray", [4, 2, 0.5], [12, 3, 3])])
    els += [cube("screen", [2.5, 12, 2.5], [13.5, 15, 3], "mach_amber"), cube("screen_line", [4, 13.2, 2.4], [12, 13.8, 2.6], "mach_dark"),
            cube("stripe", [3, 2, 2.4], [13, 3, 3], "mach_hazard"), cube("lamp_l", [1.5, 8, 2.8], [3, 9.4, 3.2], "mach_teal"),
            cube("lamp_r", [13, 8, 2.8], [14.5, 9.4, 3.2], "mach_teal")]
    return els


def terminal_coin():
    return roll("coin", "z", [8, 18, 8], 1.2, 2.2, "mach_brass") + [cube("coin_mark", [7.4, 17.4, 6.9], [8.6, 18.6, 9.1], "mach_amber")]


MODELS = {
    "centrifuge": centrifuge_body, "centrifuge_drum": centrifuge_drum,
    "crusher": crusher_body, "crusher_roller_a": lambda: crusher_roller(5.5), "crusher_roller_b": lambda: crusher_roller(10.5),
    "washer": washer_body, "washer_paddle": washer_paddle,
    "smelter": smelter_body, "smelter_bellows": smelter_bellows, "smelter_glow": smelter_glow,
    "infuser": infuser_body, "infuser_crystal": infuser_crystal, "infuser_ring": infuser_ring,
    "alloy_furnace": alloy_body, "alloy_stirrer": alloy_stirrer, "alloy_ladle": alloy_ladle,
    "press": press_body, "press_piston": press_piston,
    "assembler": assembler_body, "assembler_turntable": assembler_turntable, "assembler_arm": assembler_arm,
    "void_reactor": reactor_body, "void_reactor_core": reactor_core, "void_reactor_ring_a": reactor_ring_a, "void_reactor_ring_b": reactor_ring_b,
    "research_lab": lab_body, "research_lab_ring": lab_ring, "research_lab_cube": lab_cube,
    "trade_terminal": terminal_body, "trade_terminal_coin": terminal_coin,
}


def separate(elements, lift=0.04):
    """Stops z-fighting: when a later cube has a face in the same plane as an earlier cube's face, facing the same way and overlapping it, the
    later cube's face moves out a hair (so stripes, lips and rims sit just proud of the wall they are drawn on)."""
    axes = ((1, 2), (0, 2), (0, 1))
    for j in range(len(elements)):
        for i in range(j):
            a, b = elements[i], elements[j]
            for ax, (u, v) in enumerate(axes):
                for side in ("from", "to"):
                    if abs(a[side][ax] - b[side][ax]) > 1e-6:
                        continue
                    ou = min(a["to"][u], b["to"][u]) - max(a["from"][u], b["from"][u])
                    ov = min(a["to"][v], b["to"][v]) - max(a["from"][v], b["from"][v])
                    if ou > 0.01 and ov > 0.01:
                        b[side][ax] += lift if side == "to" else -lift
    return elements


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, build in MODELS.items():
        (OUT / f"{name}.json").write_text(json.dumps(model(separate(build())), indent=2) + "\n", encoding="utf-8")
    print("wrote", len(MODELS), "machine models")


if __name__ == "__main__":
    main()

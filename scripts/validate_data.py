#!/usr/bin/env python3
"""Checks the game's JSON data. Run from anywhere: python scripts/validate_data.py

Enforces the zero-vanilla rule (every id is in the voidfactoryidle namespace), that every item a recipe, node, quota or price names is
declared in items.json, that numbers are sane, and that the sell-value data map matches items.json. Prints one line per problem and
exits 1 when there is any."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "scripts" / "data"
SELL_MAP = ROOT / "common" / "src" / "main" / "resources" / "data" / "voidfactoryidle" / "data_maps" / "item" / "sell_values.json"
NS = "voidfactoryidle:"

problems = []


def bad(where, message):
    problems.append(f"{where}: {message}")


def load(name):
    path = DATA / name
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        bad(name, "file is missing")
    except json.JSONDecodeError as e:
        bad(name, f"not valid JSON ({e})")
    return {}


def positive_int(where, value, minimum=1):
    if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
        bad(where, f"must be a whole number of at least {minimum}, got {value!r}")


UNIFY_KINDS = {"ingot", "nugget", "dust", "plate", "gear", "rod", "wire", "coin", "gem", "raw", "storage_block", "ore", "crushed", "clump", "shard", "dirty_dust"}
UNIFY_BUILTIN = {"iron", "gold", "copper", "tin", "zinc", "lead", "silver", "steel", "bronze", "brass", "diamond", "emerald", "lapis", "ruby", "sapphire"}
items_file = load("items.json")
material_names = set(items_file.get("colors", {})) | UNIFY_BUILTIN
items = items_file.get("items", [])
item_ids = {}
for i, item in enumerate(items):
    where = f"items.json[{i}]"
    item_id = item.get("id", "")
    if not item_id.startswith(NS):
        bad(where, f"id {item_id!r} is not in the {NS} namespace (zero vanilla)")
    if item_id in item_ids:
        bad(where, f"duplicate id {item_id}")
    item_ids[item_id] = item
    positive_int(f"{where}.value", item.get("value"), 1)
    art = item.get("art", {})
    if art.get("kind") not in UNIFY_KINDS:
        bad(where, f"art.kind {art.get('kind')!r} is not a Unify kind {sorted(UNIFY_KINDS)}")
    if not art.get("material") or art.get("material") not in material_names:
        bad(where, f"art.material {art.get('material')!r} needs a base color in items.json colors (or a Unify built-in)")
    if not item.get("name"):
        bad(where, "missing name")


def need_item(where, item_id):
    if item_id not in item_ids:
        bad(where, f"item {item_id!r} is not declared in items.json" + ("" if item_id.startswith(NS) else " and is not in our namespace (zero vanilla)"))


def stacks(where, entries):
    if not entries:
        bad(where, "needs at least one item")
    for j, entry in enumerate(entries or []):
        need_item(f"{where}[{j}]", entry.get("id", ""))
        positive_int(f"{where}[{j}].count", entry.get("count"))


machines = load("machines.json").get("machines", {})
produced = set()
consumed = set()
for mid, machine in machines.items():
    if not machine.get("name"):
        bad(f"machines.json.{mid}", "missing name")
    for j, recipe in enumerate(machine.get("recipes", [])):
        where = f"machines.json.{mid}.recipes[{j}]"
        stacks(where + ".in", recipe.get("in"))
        stacks(where + ".out", recipe.get("out"))
        positive_int(where + ".ticks", recipe.get("ticks"))
        consumed.update(e.get("id") for e in recipe.get("in", []))
        produced.update(e.get("id") for e in recipe.get("out", []))
        in_value = sum(item_ids.get(e.get("id"), {}).get("value", 0) * e.get("count", 0) for e in recipe.get("in", []))
        out_value = sum(item_ids.get(e.get("id"), {}).get("value", 0) * e.get("count", 0) for e in recipe.get("out", []))
        if out_value <= in_value:
            bad(where, f"output is worth {out_value} but the inputs are worth {in_value}; processing must add value")

nodes = load("nodes.json").get("nodes", {})
for nid, node in nodes.items():
    where = f"nodes.json.{nid}"
    positive_int(where + ".regenTicks", node.get("regenTicks"))
    positive_int(where + ".tier", node.get("tier"))
    for j, y in enumerate(node.get("yield", [])):
        need_item(f"{where}.yield[{j}]", y.get("id", ""))
        positive_int(f"{where}.yield[{j}].count", y.get("count"))
        positive_int(f"{where}.yield[{j}].weight", y.get("weight"))
        produced.add(y.get("id"))
    if not node.get("yield"):
        bad(where, "yield is empty")

monument = load("monument.json")
section_ids = set()
for j, section in enumerate(monument.get("sections", [])):
    where = f"monument.json.sections[{j}]"
    if section.get("id") in section_ids:
        bad(where, f"duplicate section {section.get('id')}")
    section_ids.add(section.get("id"))
    stacks(where + ".quota", section.get("quota"))
    for entry in section.get("quota", []):
        if entry.get("id") not in produced:
            bad(where, f"quota item {entry.get('id')} is not produced by any node or machine, so it can never be delivered")
    unlock = section.get("unlocksMachine")
    if unlock is not None and unlock not in machines:
        bad(where, f"unlocksMachine {unlock!r} is not a machine in machines.json")

for uid, upgrade in load("upgrades.json").get("upgrades", {}).items():
    where = f"upgrades.json.{uid}"
    positive_int(where + ".maxLevel", upgrade.get("maxLevel"))
    costs = upgrade.get("shardCost", [])
    if len(costs) != upgrade.get("maxLevel"):
        bad(where, f"shardCost has {len(costs)} entries but maxLevel is {upgrade.get('maxLevel')}")
    for j, cost in enumerate(costs):
        positive_int(f"{where}.shardCost[{j}]", cost)
    if costs != sorted(costs):
        bad(where, "shardCost must not decrease with level")

settings = load("settings.json")
positive_int("settings.json.platform.startSize", settings.get("platform", {}).get("startSize"))
if not 0 <= settings.get("fallPenaltyPercent", -1) <= 100:
    bad("settings.json.fallPenaltyPercent", "must be 0 to 100")

# the Java data map has to price exactly the items declared here
try:
    values = json.loads(SELL_MAP.read_text(encoding="utf-8")).get("values", {})
except (FileNotFoundError, json.JSONDecodeError) as e:
    values = {}
    bad(str(SELL_MAP.relative_to(ROOT)), f"cannot read ({e})")
for item_id, entry in values.items():
    if not item_id.startswith(NS):
        bad("sell_values.json", f"{item_id!r} is not in our namespace (zero vanilla)")
    elif item_id not in item_ids:
        bad("sell_values.json", f"{item_id} is not in items.json")
    elif entry.get("coins") != item_ids[item_id]["value"]:
        bad("sell_values.json", f"{item_id} sells for {entry.get('coins')} but items.json says {item_ids[item_id]['value']}")
for item_id in item_ids:
    if item_id not in values:
        bad("sell_values.json", f"{item_id} has no sell value")

# blocks: our namespace only, and every texture file exists
TEX = ROOT / "scripts" / "assets" / "voidfactoryidle" / "textures" / "block"
MODELS = {"cube_all", "cube", "cube_column", "cube_bottom_top", "orientable"}
blocks = load("blocks.json").get("blocks", [])
block_ids = set()
for i, block in enumerate(blocks):
    where = f"blocks.json[{i}]"
    bid = block.get("id", "")
    if not bid.startswith(NS):
        bad(where, f"id {bid!r} is not in the {NS} namespace (zero vanilla)")
    if bid in block_ids:
        bad(where, f"duplicate id {bid}")
    block_ids.add(bid)
    if block.get("model") not in MODELS:
        bad(where, f"model {block.get('model')!r} is not one of {sorted(MODELS)}")
    if block.get("kind") == "ghost":
        if block.get("renderType") != "translucent" or not block.get("noOcclusion") or not block.get("noCollision"):
            bad(where, "a ghost block must be translucent, noOcclusion and noCollision")
        solid = bid.replace("ghost_", "monument_")
        if solid not in {b.get("id") for b in blocks}:
            bad(where, f"ghost block {bid} has no solid counterpart {solid}")
    for face, ref in block.get("textures", {}).items():
        if not ref.startswith(NS + "block/"):
            bad(where, f"texture {face}={ref!r} is not in our namespace (zero vanilla)")
        elif not (TEX / (ref[len(NS + "block/"):] + ".png")).is_file():
            bad(where, f"texture file for {ref} is missing in {TEX.relative_to(ROOT)}")
for need in list(nodes) + list(machines):
    if NS + need not in block_ids:
        bad("blocks.json", f"node or machine {need} has no block entry")

# monument blueprints: boxes are whole, ordered, inside the footprint, and no two sections claim the same block
claimed = {}
for j, section in enumerate(monument.get("sections", [])):
    where = f"monument.json.sections[{j}].blueprint"
    blueprint = section.get("blueprint", {})
    for key in ("ghost", "solid"):
        if blueprint.get(key) not in block_ids:
            bad(where, f"{key} block {blueprint.get(key)!r} is not in blocks.json")
    for k, box in enumerate(blueprint.get("boxes", [])):
        if len(box) != 6 or not all(isinstance(n, int) for n in box) or box[0] > box[3] or box[1] > box[4] or box[2] > box[5]:
            bad(f"{where}.boxes[{k}]", f"needs six whole numbers x1 y1 z1 x2 y2 z2 with the first corner not above the second, got {box}")
            continue
        if min(box[0], box[2]) < -5 or max(box[3], box[5]) > 5 or box[1] < 0 or box[4] > 12:
            bad(f"{where}.boxes[{k}]", f"is outside the 11 by 11 footprint and 13 block height: {box}")
        for x in range(box[0], box[3] + 1):
            for y in range(box[1], box[4] + 1):
                for z in range(box[2], box[5] + 1):
                    other = claimed.setdefault((x, y, z), section.get("id"))
                    if other != section.get("id"):
                        bad(f"{where}.boxes[{k}]", f"block {(x, y, z)} is also in section {other}")
    if not blueprint.get("boxes"):
        bad(where, "needs at least one box")


# shop: every entry is bought with a positive price, requires a real earlier entry, and gives something that exists
shop = load("shop.json").get("entries", [])
shop_ids = [x.get("id") for x in shop]
for i, entry in enumerate(shop):
    where = f"shop.json[{i}]"
    if shop_ids.count(entry.get("id")) > 1:
        bad(where, f"duplicate entry {entry.get('id')}")
    positive_int(where + ".cost", entry.get("cost"))
    if entry.get("requires") and entry["requires"] not in shop_ids[:i]:
        bad(where, f"requires {entry['requires']!r}, which must be an earlier entry")
    gives = entry.get("gives")
    if entry.get("kind") == "item":
        if not gives or gives.get("id") not in block_ids | set(item_ids):
            bad(where, f"gives {gives!r}, which is not a block or item of ours")
        else:
            positive_int(where + ".gives.count", gives.get("count"))
    if entry.get("kind") == "monument" and entry.get("id", "").replace("monument_", "") not in {s.get("id") for s in monument.get("sections", [])}:
        bad(where, "a monument entry must match a monument section id")
for s in monument.get("sections", []):
    if "monument_" + s.get("id") not in shop_ids:
        bad("shop.json", f"monument section {s.get('id')} cannot be unlocked: no shop entry monument_{s.get('id')}")
for placed in list(nodes) + list(machines) + ["conveyor_belt", "splitter", "merger", "monument_port"]:
    if not any(x.get("gives", {}).get("id") == NS + placed for x in shop):
        bad("shop.json", f"{placed} is never sold, and nothing else gives it, so a player can never get one")

# every item a recipe asks for must be obtainable: a node's yield or another recipe's output
obtainable = {y.get("id") for n in nodes.values() for y in n.get("yield", [])}
for mach in machines.values():
    for recipe in mach.get("recipes", []):
        for out in recipe.get("out", []):
            obtainable.add(out.get("id"))
for mid, mach in machines.items():
    for ri, recipe in enumerate(mach.get("recipes", [])):
        for entry in recipe.get("in", []):
            if entry.get("id") not in obtainable:
                bad(f"machines.json[{mid}].recipes[{ri}]", f"input {entry.get('id')} cannot be made or harvested")
for sec in monument.get("sections", []):
    for q in sec.get("quota", []):
        if q.get("id") not in obtainable:
            bad(f"monument.json[{sec.get('id')}]", f"quota item {q.get('id')} cannot be made or harvested")

# research.json: a tree that is consistent with the shop, the items and itself
research = load("research.json")
EFFECT_KEYS = {"machineSpeedBp", "sellBp", "beltBatch", "regenBp", "expansionDiscountBp", "shardBp", "xpBp"}
rnodes = research.get("nodes", [])
rids = [n.get("id") for n in rnodes]
if len(set(rids)) != len(rids):
    bad("research.json", "node ids must be unique")
block_names = {b.get("id", "").split(":")[-1] for b in blocks}
for n in rnodes:
    where = f"research.json[{n.get('id')}]"
    positive_int(where + ".cost", n.get("cost"), 1)
    if n.get("branch") not in research.get("branches", []):
        bad(where, f"branch {n.get('branch')!r} is not one of the branches")
    for ref in n.get("requires", []) + n.get("exclusive", []):
        if ref not in rids:
            bad(where, f"refers to unknown research {ref}")
    for other in n.get("exclusive", []):
        match = next((m for m in rnodes if m.get("id") == other), None)
        if match is not None and n.get("id") not in match.get("exclusive", []):
            bad(where, f"excludes {other}, which does not exclude it back")
    for key in n.get("effects", {}):
        if key not in EFFECT_KEYS:
            bad(where, f"unknown effect {key}")
    if not n.get("effects") and not n.get("unlocks"):
        bad(where, "does nothing: it needs effects or something to unlock")
    if n.get("icon") not in block_names and NS + n.get("icon", "") not in item_ids:
        bad(where, f"icon {n.get('icon')!r} is not a block or an item")
    if n.get("unlocks"):
        entry = next((e for e in shop if e.get("id") == n["unlocks"]), None)
        if entry is None or entry.get("requiresResearch") != n["id"]:
            bad(where, f"unlocks {n['unlocks']}, which the shop does not gate behind it")
for e in shop:
    if e.get("requiresResearch") and e["requiresResearch"] not in rids:
        bad(f"shop.json[{e.get('id')}]", "requiresResearch names unknown research")
for item in research.get("sources", {}):
    if item not in item_ids:
        bad("research.json.sources", f"{item} is not an item")
for branch in research.get("branches", []):
    count = sum(1 for n in rnodes if n.get("branch") == branch)
    if count > 8:
        bad("research.json", f"branch {branch} has {count} nodes; the lab screen fits 8")
# no cycles: walk each node's requirements
def reach(node_id, seen=()):
    if node_id in seen:
        bad("research.json", f"requirement cycle through {node_id}")
        return
    match = next((m for m in rnodes if m.get("id") == node_id), None)
    for r in (match or {}).get("requires", []):
        reach(r, seen + (node_id,))
for n in rnodes:
    reach(n.get("id"))

if problems:
    print("\n".join(problems))
    print(f"{len(problems)} problem(s)")
    sys.exit(1)
print(f"data ok: {len(item_ids)} items, {len(block_ids)} blocks, {len(machines)} machines, {len(nodes)} nodes, {len(section_ids)} monument sections")

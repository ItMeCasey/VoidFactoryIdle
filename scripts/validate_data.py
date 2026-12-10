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
    for face, ref in block.get("textures", {}).items():
        if not ref.startswith(NS + "block/"):
            bad(where, f"texture {face}={ref!r} is not in our namespace (zero vanilla)")
        elif not (TEX / (ref[len(NS + "block/"):] + ".png")).is_file():
            bad(where, f"texture file for {ref} is missing in {TEX.relative_to(ROOT)}")
for need in list(nodes) + list(machines):
    if NS + need not in block_ids:
        bad("blocks.json", f"node or machine {need} has no block entry")

if problems:
    print("\n".join(problems))
    print(f"{len(problems)} problem(s)")
    sys.exit(1)
print(f"data ok: {len(item_ids)} items, {len(block_ids)} blocks, {len(machines)} machines, {len(nodes)} nodes, {len(section_ids)} monument sections")

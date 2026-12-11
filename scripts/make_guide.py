#!/usr/bin/env python3
"""Writes scripts/assets/voidfactoryidle/guide.json, the content of the in-game Guide screen (GuideScreen.java), from the game's own data
files, so the guide never disagrees with the game. Run: python scripts/make_guide.py"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "assets" / "voidfactoryidle" / "guide.json"
NS = "voidfactoryidle:"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


items = load("items.json")["items"]
nodes = load("nodes.json")["nodes"]
machines = load("machines.json")["machines"]
research = load("research.json")
skills = load("skills.json")
upgrades = load("upgrades.json")["upgrades"]
monument = load("monument.json")
shop = load("shop.json")["entries"]
settings = load("settings.json")
names = {i["id"]: i["name"] for i in items}
research_names = {n["id"]: n["name"] for n in research["nodes"]}
shop_names = {e["id"]: e["name"] for e in shop}


def n(x):
    return f"{int(x):,}"


def item_name(item_id):
    return names.get(item_id) or item_id.split(":")[-1].replace("_", " ").title()


def pct(bp):
    value = bp / 100
    return f"{value:g}%"


def secs(ticks):
    return f"{ticks / 20:g} s"


def head(text):
    return {"t": "head", "text": text}


def text(value):
    return {"t": "text", "text": value}


def row(icon, value):
    return {"t": "item", "icon": icon, "text": value}


GAP = {"t": "gap"}
pages = []


def page(pid, title, icon, rows):
    pages.append({"id": pid, "title": title, "icon": NS + icon, "rows": rows})


m = settings["manual"]
# ---- overview and controls ----
page("overview", "How the game works", "trade_terminal", [
    head("The loop"),
    text("Nodes harvest by themselves and hand what they make to the block next to them: a belt, a machine, the Trade Terminal or a Monument Input Port."),
    text("Machines turn items into better items. Everything that goes into the Trade Terminal is sold for Coins."),
    text("Coins buy more nodes, machines, belts and platform tiles in the terminal's shop."),
    GAP,
    head("The goal"),
    text("Finish the Monument by delivering the items each of its four sections asks for. Then a Void Collapse resets the run and pays Astral Shards, which buy permanent upgrades."),
    text("Research, skills and item mastery are kept through a collapse, so every run starts stronger."),
    GAP,
    head("Pages in this guide"),
    text("Controls, belts and ports, every node, every machine with its recipes, the Research Lab, skills, mastery and selling, the Monument, Void Collapse and upgrades, the shop and every item."),
])
page("controls", "Controls", "conveyor_belt", [
    head("Pushing the factory by hand"),
    text(f"Right-click a node with an empty hand: its next harvest comes {pct(m['nodeShare'] * 10000)} closer."),
    text(f"Crouch and right-click a machine that is working: its recipe jumps ahead {m['machineTicks'] / 20:g} second. A plain right-click opens the machine instead."),
    text(f"Each block takes one push every {m['cooldownTicks'] / 20:g} seconds."),
    GAP,
    head("Picking blocks up"),
    text("Hold left-click on a node, machine, belt, splitter, merger, Trade Terminal, Research Lab or Monument Input Port for about two seconds and it drops as an item. Platform tiles and the Monument cannot be picked up."),
    GAP,
    head("Screens"),
    text("Right-click the Trade Terminal to open the shop. It sells everything in its slots at once."),
    text("Right-click a machine to see its slots and progress. You can put items in by hand and take the product out."),
    text("Right-click the Research Lab to spend Research Points. Open this guide from the inventory screen."),
])
page("logistics", "Belts and ports", "splitter", [
    head("Which way things flow"),
    text("A block faces the way its front points, toward the player who placed it. A machine's front has its door, window or lamp."),
    text("Machines and ports take items from any side: belts, nodes and other machines hand items over."),
    text("A machine puts its product out of its back, the side opposite its front. Whatever is directly behind it takes the product first: a belt, a port, the Trade Terminal or another machine."),
    text("If nothing behind it takes the product, any belt at its sides or front takes it, unless that belt points into the machine."),
    text("A node hands its harvest to the first block beside it that takes it."),
    GAP,
    head("Belts"),
    text("A belt carries items one block in the direction it points. A belt fed from its side turns into a curve by itself, and belts in a line connect."),
    row("conveyor_belt", "Conveyor Belt: carries items forward."),
    row("splitter", "Splitter: takes items from behind and alternates between its left and right output. When one side is full it uses the other."),
    row("merger", "Merger: joins items from its left, right and back into one exit in front."),
    row("monument_port", "Monument Input Port: items delivered here count toward the open Monument section."),
    GAP,
    head("Moving more"),
    text("Each belt step moves more items with the Wider Belts and Air Belts research, one extra item per 10 Logistics levels, and the Belt Speed upgrade."),
    text("With the Wireless Relay upgrade, output that nothing takes is sold on the spot."),
])

# ---- nodes ----
rows = [text("A node harvests by itself. A harvest picks one item from its table, and the node then regrows. Harvesting skill levels shorten the regrow and add a chance of a double yield.")]
for node_id, node in nodes.items():
    total = sum(y["weight"] for y in node["yield"])
    parts = ", ".join(f"{item_name(y['id'])} {y['weight'] * 100 / total:g}%" if len(node["yield"]) > 1 else item_name(y["id"]) for y in node["yield"])
    rows.append(row(node_id, f"{node['name']} (tier {node['tier']}, regrows in {secs(node['regenTicks'])}): {parts}"))
page("nodes", "Nodes", "stone_node", rows)


# ---- machines ----
def unlock_text(machine_id):
    for entry in shop:
        if entry["id"] == machine_id:
            line = f"Costs {n(entry['cost'])} Coins in the shop."
            if entry.get("requires"):
                line += f" Needs {shop_names.get(entry['requires'], entry['requires'])} bought first."
            if entry.get("requiresResearch"):
                line += f" Needs the {research_names.get(entry['requiresResearch'], entry['requiresResearch'])} research."
            return line
    return ""


machine_notes = {
    "crusher": "Breaks raw items into dust.",
    "washer": "Cleans dust. Only clean dust can be smelted into plates.",
    "smelter": "Smelts clean dust into plates, stone dust into refined stone, sand into lenses and slag back into refined stone.",
    "infuser": "Combines crystal and ember into crystals and alloys.",
    "alloy_furnace": "Melts two plates together into an alloy.",
    "press": "Presses plates and ingots into gears, sheets and beams.",
    "assembler": "Builds parts from three inputs: machine cores, circuits and data chips.",
    "void_reactor": "Turns void and ember products into void cores and singularity cores.",
    "centrifuge": "Splits dust into a product and a byproduct.",
}
for machine_id, machine in machines.items():
    rows = [text(machine_notes.get(machine_id, "")), text(unlock_text(machine_id)),
            text("Machines run faster with Refining levels and the Overclock research. Inputs go in from any side; the product leaves out of the back."), GAP, head("Recipes")]
    for recipe in machine["recipes"]:
        rows.append({"t": "recipe", "in": [{"id": i["id"], "count": i["count"], "name": item_name(i["id"])} for i in recipe["in"]],
                     "out": [{"id": o["id"], "count": o["count"], "name": item_name(o["id"])} for o in recipe["out"]], "secs": secs(recipe["ticks"])})
    page(machine_id, machine["name"], machine_id, [r for r in rows if r.get("text", "x")])

# ---- research ----
rows = [text(f"The Research Lab turns items into Research Points (RP), {research['labBatch']} items at a time. Research is kept through a Void Collapse."), GAP, head("Points per item")]
for source, points in research["sources"].items():
    rows.append(row(source.split(":")[1], f"{item_name(source)}: {points} RP"))
for branch in research["branches"]:
    rows.append(GAP)
    rows.append(head({"industry": "Industry: unlocks machines", "automation": "Automation: speed and belts", "economy": "Economy: selling, tiles, shards"}[branch]))
    for node in research["nodes"]:
        if node["branch"] != branch:
            continue
        extra = ""
        if node.get("requires"):
            extra += " Needs " + ", ".join(research_names[r] for r in node["requires"]) + "."
        if node.get("exclusive"):
            extra += " Excludes " + ", ".join(research_names[r] for r in node["exclusive"]) + "."
        rows.append(row(node["icon"], f"{node['name']} ({n(node['cost'])} RP): {node['tip']}{extra}"))
page("research", "Research Lab", "research_lab", rows)

# ---- skills ----
s = skills["skills"]
page("skills", "Skills", "lens", [
    text(f"Four skills run from level 1 to {skills['maxLevel']}. They gain experience while the factory runs, even while you are away from it, and they are kept through a Void Collapse. Total experience for level n is {skills['xpBase']} x (n - 1) ^ {skills['xpExponent']}."),
    GAP,
    head("Harvesting"),
    text(f"Experience: {s['harvesting']['xpPerTierItem']} per harvested item, times the node's tier. Each level shortens node regrow by {pct(s['harvesting']['regenReductionBpPerLevel'])} (down to {pct(s['harvesting']['regenFloorBp'])} of the base time) and adds {pct(s['harvesting']['doubleChanceBpPerLevel'])} chance of a double yield."),
    head("Refining"),
    text(f"Experience: {s['refining']['xpBase']} per finished recipe plus 1 per {s['refining']['xpPerTicks']} ticks of its work time. Each level makes machines {pct(s['refining']['speedBpPerLevel'])} faster."),
    head("Logistics"),
    text(f"Experience: {s['logistics']['xpPerItem']} per item a belt moves. Every {s['logistics']['extraBatchEveryLevels']} levels belts carry one more item per step."),
    head("Trading"),
    text(f"Experience: 1 per {s['trading']['coinsPerXp']} Coins earned. Each level adds {pct(s['trading']['sellBpPerLevel'])} to everything you sell."),
])
mastery = skills["mastery"]
page("mastery", "Mastery and selling", "trade_terminal", [
    head("Selling"),
    text("The Trade Terminal sells every item in its slots for the item's value (see the Items page). The price is multiplied by the Trading skill, Economy research, the Sell Multiplier upgrade and the item's mastery."),
    GAP,
    head("Item mastery"),
    text(f"Every item has its own mastery. Level n needs {mastery['itemsPerLevelBase']} x n x n of that item sold, up to level {mastery['maxLevel']}. Each level pays {pct(mastery['bpPerLevel'])} more for that item. Mastery is kept through a Void Collapse; the four most sold items show on the screen."),
])

# ---- monument and collapse ----
rows = [text("The ghost Monument stands east of the platform. Buy a section in the shop, then deliver its items to a Monument Input Port. When every item of a section is complete, the section turns solid and may unlock a machine."), GAP]
for section in monument["sections"]:
    rows.append(head(section["name"] + (f" (unlocks the {section['unlocksMachine'].replace('_', ' ').title()})" if section.get("unlocksMachine") else "")))
    for quota in section["quota"]:
        rows.append(row(quota["id"].split(":")[1], f"{n(quota['count'])} {item_name(quota['id'])}"))
page("monument", "Monument", "monument_core", rows)
shard = settings["shards"]
rows = [text(f"When every Monument section is complete, right-click the Void Harvester that appears in the middle of the platform. The run resets and you receive Astral Shards: the square root of (total Coins earned / {n(shard['divisorCoins'])}), rounded down, at least 1. The Void Insight research adds 10%."),
        text("Reset: Coins, purchases, built platform tiles, machines, nodes and the Monument. Kept: Astral Shards and their upgrades, research, skills and item mastery."), GAP, head("Astral Shard upgrades")]
for upgrade in upgrades.values():
    extra = {"Belt Speed": "Belts carry more items per step.", "Sell Multiplier": f"Everything sells for {pct(10000)} more per level.", "Wireless Relay": "Output that nothing takes is sold on the spot.", "Harder Monument": "Monument quotas grow, so a run pays more."}.get(upgrade["name"], "")
    costs = ", ".join(str(c) for c in upgrade["shardCost"])
    rows.append(text(f"{upgrade['name']} (up to level {upgrade['maxLevel']}): {extra} Costs {costs} Shards."))
page("collapse", "Void Collapse and upgrades", "void_shard", rows)

# ---- shop and items ----
rows = [text("What the Trade Terminal sells, with its price in Coins. Entries with a requirement are locked until it is met.")]
for entry in shop:
    line = f"{entry['name']}: {n(entry['cost'])} Coins"
    if entry.get("requires"):
        line += f", needs {shop_names.get(entry['requires'], entry['requires'])}"
    if entry.get("requiresResearch"):
        line += f", needs {research_names.get(entry['requiresResearch'], entry['requiresResearch'])}"
    if entry["id"] == "platform_tile":
        line = "Platform Tile: " + n(entry["cost"]) + " Coins, rising with every tile you add"
    icon = (entry.get("gives", {}).get("id") or ("voidfactoryidle:platform_tile" if entry["id"] == "platform_tile" else "voidfactoryidle:monument_foundation")).split(":")[1]
    rows.append(row(icon, line))
page("shop", "Shop", "platform_tile", rows)
rows = [text("Every item and what it sells for, before any bonus.")]
for item in items:
    rows.append(row(item["id"].split(":")[1], f"{item['name']}: {n(item['value'])} Coins"))
page("items", "Items", "iron_plate", rows)

OUT.write_text(json.dumps({"pages": pages}, indent=1) + "\n", encoding="utf-8")
print("wrote", len(pages), "guide pages,", sum(len(p["rows"]) for p in pages), "rows")

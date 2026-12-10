#!/usr/bin/env python3
"""Copies scripts/data/*.json next to each script folder, so require('data/items.json') works in startup, server and client scripts.
scripts/data is the only source; the copies are ignored by git. Run: python scripts/sync_data.py"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for folder in ("startup_scripts", "server_scripts", "client_scripts"):
    target = ROOT / folder / "data"
    target.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "data").glob("*.json"):
        shutil.copy(f, target / f.name)
for folder in ("startup_scripts", "server_scripts", "client_scripts"):
    lib = ROOT / folder / "lib"
    lib.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "shared").glob("*.js"):
        shutil.copy(f, lib / f.name)
print("synced", len(list((ROOT / "data").glob("*.json"))), "data files into 3 script folders")

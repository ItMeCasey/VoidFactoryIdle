#!/usr/bin/env python3
"""Uploads the built Void Factory: Idle jar to CurseForge (NeoForge 26.2).

Usage:
  publish_curseforge.py --jar PATH --version 2026.12.1 --changelog-file notes.md [--release-type beta] [--dry-run]

The upload token is read from CURSEFORGE_TOKEN and the project id from CURSEFORGE_PROJECT_ID; neither is ever printed. The mod needs
ModJS, so the upload lists it as a required dependency. Only the Python standard library is used.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

API = "https://minecraft.curseforge.com/api"
GAME_VERSIONS = ["26.2", "NeoForge", "Client", "Server", "Java 25"]
REQUIRED_DEPENDENCY = "modjs"   # the CurseForge slug of ModJS


def request(url, data=None, headers=None):
    token = os.environ.get("CURSEFORGE_TOKEN", "")
    if not token:
        sys.exit("CURSEFORGE_TOKEN is not set")
    req = urllib.request.Request(url, data=data, headers={"X-Api-Token": token, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        sys.exit(f"CurseForge answered {error.code} for {url}: {error.read().decode('utf-8', 'replace')[:500]}")


def resolve(versions, name):
    matches = [v for v in versions if v["name"] == name]
    if not matches:
        sys.exit(f"CurseForge has no game version named '{name}'")
    return matches[0]["id"]


def multipart(fields, path, name):
    boundary = uuid.uuid4().hex
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\nContent-Type: application/json\r\n\r\n{value}\r\n'.encode()
             for key, value in fields.items()]
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: application/java-archive\r\n\r\n'.encode())
    parts.append(path.read_bytes())
    parts.append(f"\r\n--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--jar", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--changelog-file", type=Path, required=True)
    parser.add_argument("--release-type", default="beta", choices=("alpha", "beta", "release"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not args.jar.is_file() or args.version not in args.jar.name:
        sys.exit(f"{args.jar} is not the jar for version {args.version}")
    name = f"voidfactoryidle-neoforge-mc26.2-{args.version}.jar"
    project = os.environ.get("CURSEFORGE_PROJECT_ID", "")
    if not project.isdigit():
        sys.exit("CURSEFORGE_PROJECT_ID is not set to the CurseForge project number")
    versions = request(f"{API}/game/versions")
    ids = [resolve(versions, n) for n in GAME_VERSIONS]
    print(f"Void Factory: Idle {args.version} (NeoForge 26.2): {name} ({args.jar.stat().st_size // 1024} KiB) game version ids {ids}, {args.release_type}")
    if args.dry_run:
        print("dry run: nothing uploaded")
        return
    metadata = json.dumps({
        "changelog": args.changelog_file.read_text(encoding="utf-8"),
        "changelogType": "markdown",
        "displayName": f"Void Factory: Idle {args.version} (NeoForge 26.2)",
        "gameVersions": ids,
        "releaseType": args.release_type,
        "relations": {"projects": [{"slug": REQUIRED_DEPENDENCY, "type": "requiredDependency"}]},
    })
    body, content_type = multipart({"metadata": metadata}, args.jar, name)
    result = request(f"{API}/projects/{project}/upload-file", data=body, headers={"Content-Type": content_type})
    print(f"uploaded {name} as file id {result.get('id')}")


if __name__ == "__main__":
    main()

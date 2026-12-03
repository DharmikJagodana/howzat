#!/usr/bin/env python3
"""Builds openpeon.json so Howzat also works as a PeonPing / CESP sound pack.

Run after you add or replace clips:  python3 tools/build-openpeon.py [pack-name]
"""
import hashlib, json, pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent
pack = sys.argv[1] if len(sys.argv) > 1 else "default"
pack_dir = root / "sounds" / pack

# Howzat folder -> CESP category
categories = {
    "start": "session.start",
    "done": "task.complete",
    "error": "task.error",
    "waiting": "input.required",
    "rain": "resource.limit",
}

# Nice labels from lines.txt where we have them; otherwise the file name.
labels = {}
for row in (root / "tools" / "lines.txt").read_text().splitlines():
    if row.startswith("#") or not row.strip():
        continue
    parts = row.split("|")
    labels[(parts[0], parts[1])] = parts[2]

manifest = {
    "cesp_version": "1.0",
    "name": "howzat_cricket" if pack == "default" else f"howzat_{pack}".lower().replace(" ", "_"),
    "display_name": "Howzat! Cricket Commentary" + ("" if pack == "default" else f" ({pack})"),
    "version": json.loads((root / ".claude-plugin" / "plugin.json").read_text())["version"],
    "description": "SIX when the task is done, OUT when it breaks, APPEAL when it needs you.",
    "author": {"name": "Dharmik Jagodana", "github": "DharmikJagodana"},
    "license": "MIT",
    "language": "en",
    "homepage": "https://github.com/DharmikJagodana/howzat",
    "tags": ["cricket", "sports", "commentary", "india", "funny"],
    "icon": ".claude-plugin/icon.png",
    "categories": {},
}

for folder, category in categories.items():
    sounds = []
    for f in sorted((pack_dir / folder).glob("*.wav")) + sorted((pack_dir / folder).glob("*.mp3")):
        if f.stat().st_size > 1_000_000:
            print(f"warning: {f.relative_to(root)} is over 1 MB (PeonPing's per-file limit)")
        sounds.append({
            "file": f.relative_to(root).as_posix(),
            "label": labels.get((folder, f.stem), f.stem.replace("-", " ").title()),
            "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
        })
    if sounds:
        manifest["categories"][category] = {"sounds": sounds}

(root / "openpeon.json").write_text(json.dumps(manifest, indent=2) + "\n")
total = sum(len(c["sounds"]) for c in manifest["categories"].values())
print(f"wrote openpeon.json: {total} sounds in {len(manifest['categories'])} categories")

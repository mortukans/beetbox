#!/usr/bin/env python3
"""Checks App/Resources/Sound: every file of loops.json is there, has the promised length and channels, and the data for the
pictures is complete. Reads the CAF headers itself, so no audio tools are needed.   usage: python3 tools/check_sound.py"""
import json
import pathlib
import re
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOUND = ROOT / "App/Resources/Sound"
ROLES = ["beet", "peas", "carrot", "onion", "corn", "aubergine", "chili", "mushroom"]
problems = []


def caf(path):
    """Sample rate, format, channels and number of valid frames of a CAF file."""
    data = path.read_bytes()
    assert data[:4] == b"caff", "no CAF file"
    at, rate, kind, channels, frames, found = 8, 0, "", 0, None, set()
    while at + 12 <= len(data):
        name, size = data[at:at + 4].decode("latin1"), struct.unpack(">q", data[at + 4:at + 12])[0]
        body = at + 12
        found.add(name)
        if name == "desc":
            rate, kind = struct.unpack(">d", data[body:body + 8])[0], data[body + 8:body + 12].decode("latin1")
            _, packet_bytes, packet_frames, channels, _ = struct.unpack(">5I", data[body + 12:body + 32])
        elif name == "pakt":
            frames = struct.unpack(">q", data[body + 8:body + 16])[0]
        elif name == "data" and frames is None and kind == "lpcm":
            frames = (size - 4) // packet_bytes if size > 0 else (len(data) - body - 4) // packet_bytes
        if size < 0:
            break
        at = body + size
    return rate, kind.strip(), channels, frames


catalog = json.loads((SOUND / "loops.json").read_text())
code = "\n".join(f.read_text() for f in (ROOT / "App").rglob("*.swift"))
total = 0
for garden in catalog["gardens"]:
    want = garden["samples_per_loop"]
    if want % 16:
        problems.append(f"{garden['id']}: a beat is not a whole number of samples")
    seen = {(loop["character"], loop["variation"]) for loop in garden["loops"]}
    if seen != {(role, number) for role in ROLES for number in (1, 2, 3)}:
        problems.append(f"{garden['id']}: loops missing or extra {sorted(seen)}")
    items = [(loop["file"], loop["channels"]) for loop in garden["loops"]] + [(garden["fx"][name], 2) for name in ("build", "drop")]
    for name, channels in items:
        path = SOUND / name
        if not path.exists():
            problems.append(f"missing {name}")
            continue
        rate, kind, found, frames = caf(path)
        total += path.stat().st_size
        if (rate, found, frames) != (catalog["sample_rate"], channels, want):
            problems.append(f"{name}: {rate} Hz, {found} channels, {frames} frames instead of {want}")
    for loop in garden["loops"]:
        if len(loop["energy64"]) != 64 or not all(0 <= x <= 1 for x in loop["energy64"]):
            problems.append(f"{loop['id']}: energy64")
        if not loop["mouth"] or not loop["hits"]:
            problems.append(f"{loop['id']}: no mouth or no hits")
        if any(m["shape"] not in ("a", "o", "m", "smile") for m in loop["mouth"]):
            problems.append(f"{loop['id']}: unknown mouth shape")
        if loop["character"] == "peas" and any(h.get("who") not in (0, 1, 2) for h in loop["hits"]):
            problems.append(f"{loop['id']}: a hit without a head")
sounds = {sound["id"] for sound in catalog["ui"]}
for sound in catalog["ui"]:
    if not (SOUND / sound["file"]).exists():
        problems.append(f"missing {sound['file']}")
    else:
        total += (SOUND / sound["file"]).stat().st_size
used = set(re.findall(r'(?:playSound|engineSound|[^a-zA-Z]sound)\("(\w+)"', code)) | set(re.findall(r'"(pull|unpull)"', code))
problems += [f"the code plays {name!r}, which is not in loops.json" for name in used - sounds]
print("\n".join(problems))
print(f"{len(catalog['gardens'])} gardens, {len(sounds)} short sounds, {total / 1e6:.1f} MB, {len(problems)} problems")
sys.exit(1 if problems else 0)

#!/usr/bin/env python3
"""Copies the sounds that the app needs into App/Resources/Sound.
usage: python3 tools/import_sound.py [../audio]"""
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parent / "audio"
TARGET = ROOT / "App/Resources/Sound"

catalog = json.loads((SOURCE / "loops.json").read_text())
files = [loop["file"] for garden in catalog["gardens"] for loop in garden["loops"]]
files += [garden["fx"][name] for garden in catalog["gardens"] for name in ("build", "drop")]
files += [sound["file"] for sound in catalog["ui"]]
shutil.rmtree(TARGET, ignore_errors=True)
for name in files:
    (TARGET / name).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(SOURCE / name, TARGET / name)
# One line per loop would be nicer to read, but the file is only for the app: no spaces, half the size.
(TARGET / "loops.json").write_text(json.dumps(catalog, separators=(",", ":"), ensure_ascii=False))
size = sum(f.stat().st_size for f in TARGET.rglob("*") if f.is_file()) / 1e6
print(f"{len(files)} sounds, {size:.1f} MB")

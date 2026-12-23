#!/usr/bin/env python3
"""Builds App/Resources/Assets.xcassets, rig.json, stage.json and the fonts from the design folder.
usage: python3 tools/import_assets.py [../design]      (needs Pillow)
Run again after the artwork changes. The catalog is written from scratch every time.
"""
import json
import pathlib
import shutil
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
DESIGN = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parent / "design"
SOURCE = DESIGN / "assets"
RESOURCES = ROOT / "App/Resources"
CATALOG = RESOURCES / "Assets.xcassets"
INFO = {"info": {"author": "xcode", "version": 1}}

# name: (light, dark). One value means the colour never changes.
COLORS = {
    "canvas": ("#FFF6E6", "#15183A"), "surface": ("#FFFFFF", "#232858"), "sunken": ("#F5E6CB", "#1B1F4B"), "line": ("#EBD7B5", "#343A72"),
    "ink": ("#3B2320", "#FFF6E6"), "inkSoft": ("#7A5A50", "#C3BEE4"), "beet": ("#B0184F", "#E8467F"), "beetShade": ("#7C0E37", "#A62457"),
    "onBeet": ("#FFFFFF", "#FFFFFF"), "link": ("#B0184F", "#FF8DB2"), "leaf": ("#23804A", "#7BD095"), "sprout": ("#B6E36A",), "corn": ("#FFC933",),
    "carrot": ("#FF7A1A",), "soil": ("#3B2320",), "night": ("#1B1F4B",), "dusk": ("#6A5ACD",), "cream": ("#FFF6E6",),
    "launch": ("#1B1F4B",), "AccentColor": ("#B0184F", "#FF8DB2"),
}
# In the design folder, but not on any screen of the app.
SKIP = {"packet_back", "empty_diary", "error_garden", "add", "back", "globe", "info", "rename", "stop", "variation", "warning"}


def write(folder, contents):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "Contents.json").write_text(json.dumps(contents, indent=2) + "\n")


def color_entry(value, dark=False):
    red, green, blue = (value[i:i + 2] for i in (1, 3, 5))
    entry = {"idiom": "universal", "color": {"color-space": "srgb", "components": {
        "red": f"0x{red}", "green": f"0x{green}", "blue": f"0x{blue}", "alpha": "1.000"}}}
    if dark:
        entry["appearances"] = [{"appearance": "luminosity", "value": "dark"}]
    return entry


def image_set(group, name, file, scale=None, template=False, vector=False):
    """scale None: one file for all, the views give the size in points."""
    folder = CATALOG / group / f"{name}.imageset"
    folder.mkdir(parents=True, exist_ok=True)
    target = f"{name}{file.suffix}"
    shutil.copy(file, folder / target)
    entry = {"filename": target, "idiom": "universal"}
    images = [entry]
    if scale:
        entry["scale"] = scale
        images = [{"idiom": "universal", "scale": s} for s in ("1x", "2x", "3x") if s != scale] + [entry]
    properties = {}
    if template:
        properties["template-rendering-intent"] = "template"
    if vector:
        properties["preserves-vector-representation"] = True
    write(folder, {"images": images, **INFO, **({"properties": properties} if properties else {})})


def main():
    shutil.rmtree(CATALOG, ignore_errors=True)
    write(CATALOG, INFO)
    for name, values in COLORS.items():
        entries = [color_entry(values[0])] + ([color_entry(values[1], dark=True)] if len(values) > 1 else [])
        write(CATALOG / "Colors" / f"{name}.colorset", {"colors": entries, **INFO})
    write(CATALOG / "Colors", INFO)

    count = 0
    for file in sorted(SOURCE.rglob("*.png")):
        folder = file.relative_to(SOURCE).parts[0]
        name = file.stem.split("@")[0]
        if folder in ("icons", "src") or name.startswith("AppIcon") or name in SKIP or "alternative" in str(file):
            continue
        group = {"characters": "Characters", "backgrounds": "Scenes", "particles": "Particles"}.get(folder, "Pictures")
        image_set(group, name, file)
        count += 1
    for file in sorted((SOURCE / "icons").glob("*.svg")):
        if file.stem in SKIP:
            continue
        image_set("Icons", file.stem, file, template=True, vector=True)
        count += 1
    for group in ("Characters", "Scenes", "Particles", "Pictures", "Icons"):
        write(CATALOG / group, INFO)

    icon = CATALOG / "AppIcon.appiconset"
    images = []
    for suffix, look in (("", None), ("-dark", "dark"), ("-tinted", "tinted")):
        name = f"AppIcon-1024{suffix}.png"
        icon.mkdir(parents=True, exist_ok=True)
        Image.open(SOURCE / name).convert("RGB").save(icon / name)
        entry = {"filename": name, "idiom": "universal", "platform": "ios", "size": "1024x1024"}
        if look:
            entry["appearances"] = [{"appearance": "luminosity", "value": look}]
        images.append(entry)
    write(icon, {"images": images, **INFO})

    for name in ("rig.json", "stage.json"):
        (RESOURCES / name).write_text(json.dumps(json.loads((SOURCE / name).read_text()), separators=(",", ":")))
    (RESOURCES / "Fonts").mkdir(exist_ok=True)
    for file in (DESIGN / "fonts").glob("*.ttf"):
        shutil.copy(file, RESOURCES / "Fonts")
    size = sum(f.stat().st_size for f in CATALOG.rglob("*") if f.is_file()) / 1e6
    print(f"{count} images, {len(COLORS)} colours, {size:.1f} MB")


if __name__ == "__main__":
    main()

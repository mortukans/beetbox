#!/usr/bin/env python3
"""Every picture, colour and font that the Swift sources, rig.json and stage.json name must be in the project, and nothing
may lie around unused.   usage: python3 tools/check_assets.py"""
import itertools
import json
import pathlib
import re
import sys

from swift_literals import literals

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESOURCES = ROOT / "App/Resources"
CATALOG = RESOURCES / "Assets.xcassets"
ROLES = ["beet", "pea", "carrot", "onion", "corn", "aubergine", "chili", "mushroom"]
GARDENS = ["morning", "night", "greenhouse"]
COMBOS = [f"{g}_{n}" for g in GARDENS for n in (1, 2, 3)]
# Values that an interpolation in a picture name can take.
VALUES = {"role.rawValue": ROLES, "$0.rawValue": ROLES, "seed.role.rawValue": ROLES, "garden.rawValue": GARDENS, "result.garden.rawValue": GARDENS,
          "item.mix.garden.rawValue": GARDENS, "id": COMBOS, "combo.id": COMBOS}
CALLS = {("Image", None), ("Icon", None), ("UIImage", "named"), ("RoundButton", "icon"), ("RoundIcon", "icon"), ("ButtonLabel", "icon"),
         ("BenefitRow", "icon"), ("GardenBadge", "icon"), ("MenuAction", "icon"), ("SettingsLine", "icon"), ("SettingsSwitch", "icon"),
         ("line", "icon"), ("MessageView", "picture"), ("ArtPicture", None)}


def names_in(node):
    """All values of "image" keys, however deep."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "image" and isinstance(value, str) and node.get("frame", True):
                yield value
            else:
                yield from names_in(value)
    elif isinstance(node, list):
        for value in node:
            yield from names_in(value)


def main():
    images = {p.stem for p in CATALOG.rglob("*.imageset")}
    colors = {p.stem for p in CATALOG.rglob("*.colorset")}
    used_images, used_colors, problems = {}, {}, []
    everything = set()
    for file in sorted((ROOT / "App").rglob("*.swift")):
        for item in literals(file.read_text()):
            where = f"{file.relative_to(ROOT)}:{item.line}"
            if not item.holes:
                everything.add(item.text)
            if item.callee in ("Color", "UIColor") and item.label in (None, "named"):
                used_colors[item.text] = where
            elif (item.callee.split(".")[-1], item.label) in CALLS:
                unknown = [hole for hole in item.holes if hole not in VALUES]
                if unknown:
                    problems.append(f"cannot expand {unknown} at {where}")
                    continue
                parts = item.text.split("\x00")
                for choice in itertools.product(*(VALUES[hole] for hole in item.holes)):
                    used_images[parts[0] + "".join(value + rest for value, rest in zip(choice, parts[1:]))] = where
    for name in ("rig.json", "stage.json"):
        for image in names_in(json.loads((RESOURCES / name).read_text())):
            used_images[image] = name
    rig = json.loads((RESOURCES / "rig.json").read_text())
    for role, garden in itertools.product(ROLES, GARDENS):
        outfit = rig["characters"].get(role, {}).get("gardens", {}).get(garden)
        if not outfit:
            problems.append(f"rig.json: no {role} for {garden}")
            continue
        ids = {layer["id"] for layer in outfit["layers"]}
        for layer in outfit["layers"] + outfit["faces"]:
            if layer.get("parent") and layer["parent"] not in ids:
                problems.append(f"rig.json: {garden} {role} {layer['id']} hangs on unknown {layer['parent']}")
    for folder in CATALOG.rglob("*.*set"):
        contents = json.loads((folder / "Contents.json").read_text())
        for image in contents.get("images", []):
            if "filename" in image and not (folder / image["filename"]).exists():
                problems.append(f"{folder.name} lacks {image['filename']}")
    problems += [f"image {name} is not in the catalog ({where})" for name, where in sorted(used_images.items()) if name not in images]
    problems += [f"colour {name} is not in the catalog ({where})" for name, where in used_colors.items() if name not in colors]
    unused = sorted(name for name in images - set(used_images) if name not in everything)
    problems += [f"image {name} is never used" for name in unused]
    problems += [f"colour {name} is never used" for name in sorted(colors - set(used_colors) - {"AccentColor", "launch"})]
    project = (ROOT / "project.yml").read_text()
    for font in (RESOURCES / "Fonts").glob("*.ttf"):
        if font.name not in project:
            problems.append(f"font {font.name} is not in UIAppFonts")
    print("\n".join(problems))
    print(f"{len(used_images)} images and {len(used_colors)} colours used, {len(images)} and {len(colors)} in the catalog, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

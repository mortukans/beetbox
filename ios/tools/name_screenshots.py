#!/usr/bin/env python3
"""Gives exported test attachments the names they were saved under in the UI test.
usage: name_screenshots.py <folder with manifest.json from `xcresulttool export attachments`>
"""
import json
import pathlib
import re
import sys

folder = pathlib.Path(sys.argv[1])
count = 0
for test in json.loads((folder / "manifest.json").read_text()):
    for item in test.get("attachments", []):
        source = folder / item["exportedFileName"]
        # "06_garage_0_1A2B....png" -> "06_garage.png"
        name = re.sub(r"_\d+_[0-9A-Fa-f-]{36}(?=\.png$)", "", item.get("suggestedHumanReadableName", source.name))
        if source.exists() and name.endswith(".png"):
            source.rename(folder / name)
            count += 1
print(f"{count} screenshots in {folder}")

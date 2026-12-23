#!/usr/bin/env python3
"""Proves that every text in the Swift sources exists in every language of the string catalog.
usage: python3 tools/check_strings.py [--keys]
 1. extracts all localisation keys (String(localized:), Text, Button, Label, titles, LocalizedStringKey parameters)
 2. each key must be in Localizable.xcstrings, translated in every language, with the plural forms the language needs
 3. format specifiers of source and translation must match; catalog keys nobody uses are reported
 4. literals that look like prose but are not localised are reported
 5. InfoPlist.xcstrings must cover every usage description of project.yml
"""
import json
import pathlib
import re
import sys

from swift_literals import literals

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANGUAGES = ["de", "fr", "es", "lv", "pl", "pt-BR"]
PLURALS = {"en": {"one", "other"}, "lv": {"zero", "one", "other"}, "de": {"one", "other"}, "fr": {"one", "other"},
           "es": {"one", "other"}, "pl": {"one", "few", "many", "other"}, "pt-BR": {"one", "other"}}

# Interpolations that are Int in the sources. Everything else is a String by convention: format numbers first.
INTEGERS = {"days", "spots", "found", "count", "length.rawValue", "hole + 1", "voice + 1", "plant.voice + 1", "app.library.items.count + 1"}

# Calls whose unlabelled argument at the given positions is a LocalizedStringKey.
KEY_POSITIONS = {"Text": {0}, "Button": {0}, "Label": {0}, "TextField": {0}, "Picker": {0}, "alert": {0}, "confirmationDialog": {0}}
# Calls whose labelled argument is a LocalizedStringKey.
KEY_LABELS = {("ButtonLabel", "title"), ("RoundButton", "label"), ("PageTitle", "title"), ("MessageView", "title"), ("MessageView", "message"),
              ("MessageView", "button"), ("StageMessage", "title"), ("StageMessage", "text"), ("StageMessage", "button"), ("HintBubble", "text"),
              ("BenefitRow", "text"), ("PlanRow", "title"), ("PlanRow", "price"), ("PlanRow", "note"), ("MenuAction", "title"),
              ("GardenBadge", "text"), ("SettingsGroup", "title"), ("SettingsLine", "title"), ("SettingsSwitch", "title"), ("ProCard", "title"),
              ("ProCard", "text"), ("ShareButton", "title"), ("line", "title"), ("Notice", "title"), ("String", "localized")}
# Keys with a number that names something instead of counting it: no plural forms.
FIXED_NUMBER = {"Empty hole %lld", "Tune %lld of 3", "%@ on tune %lld", "%@ %lld", "%lld s", "%lld of 8 free", "%lld of 9 pages found"}
# Prose that must not be translated.
FIXED = {"Beetbox", "Sound", "Songs", "Films"}


def is_key(item):
    if item.label:
        return (item.callee.split(".")[-1], item.label) in KEY_LABELS
    if item.position in KEY_POSITIONS.get(item.callee, ()):
        return True
    return item.callee == "{" and item.in_key_block and re.search(r"(return|\?|:)\s*$", item.tail) is not None


def key_of(item):
    parts = item.text.replace("%", "%%").split("\x00") if item.holes else [item.text]
    out = parts[0]
    for hole, rest in zip(item.holes, parts[1:]):
        out += ("%lld" if hole in INTEGERS else "%@") + rest
    return out


def specifiers(text):
    found = []
    for index, kind in re.findall(r"%(?:(\d+)\$)?(@|lld|lf)", text.replace("%%", "")):
        found.append((int(index) if index else len(found) + 1, kind))
    return sorted(found)


def values(localization):
    if "substitutions" in localization:
        # Put each plural form back into its sentence, with the position of the number.
        whole = localization["stringUnit"]["value"]
        ((name, part),) = localization["substitutions"].items()
        number = f"%{part['argNum']}$lld"
        return {form: whole.replace(f"%#@{name}@", unit["stringUnit"]["value"]).replace("%arg", number)
                for form, unit in part["variations"]["plural"].items()}
    if "stringUnit" in localization:
        return {"": localization["stringUnit"]["value"]}
    return {name: unit["stringUnit"]["value"] for name, unit in localization["variations"]["plural"].items()}


def looks_like_prose(item):
    text = item.text.replace("\x00", "")
    return bool(re.search(r"[a-z]{2,} [a-z]{2,}|^[A-Z][a-z]{2,}", text))


def main():
    problems, used = [], {}
    for file in sorted((ROOT / "App").rglob("*.swift")):
        if file.name in ("LaunchOptions.swift", "DebugScreens.swift"):
            continue
        for item in literals(file.read_text()):
            where = f"{file.relative_to(ROOT)}:{item.line}"
            if is_key(item):
                if item.text.strip():
                    used.setdefault(key_of(item), where)
            elif looks_like_prose(item) and item.text not in FIXED and item.label not in ("verbatim", "systemName", "systemImage") \
                    and item.callee not in ("Color", "UIColor", "UIFont") and "case" != item.tail.split()[-1:][0:1]:
                print(f"note  not localised  {where}: {item.text!r}")
    if "--keys" in sys.argv:
        print("\n".join(sorted(used)))
        return 0

    catalog = json.loads((ROOT / "App/Resources/Localizable.xcstrings").read_text())["strings"]
    for key, where in sorted(used.items()):
        if key not in catalog:
            problems.append(f"missing key {key!r} ({where})")
            continue
        entry = catalog[key].get("localizations", {})
        needs_plural = "%lld" in key and key not in FIXED_NUMBER
        for language in (["en"] if needs_plural else []) + LANGUAGES:  # the English source text is the key itself
            if language not in entry:
                problems.append(f"{language} is missing for {key!r}")
                continue
            texts = values(entry[language])
            if needs_plural and set(texts) != PLURALS[language]:
                problems.append(f"{language} plural forms {sorted(texts)} for {key!r}")
            for form, text in texts.items():
                if not text.strip():
                    problems.append(f"{language} is empty for {key!r}")
                # "One day" may leave the number out, nothing else may.
                missing = [s for s in specifiers(key) if s not in specifiers(text)]
                extra = [s for s in specifiers(text) if s not in specifiers(key)]
                if extra or (missing and not (form in ("one", "zero") and all(kind == "lld" for _, kind in missing))):
                    problems.append(f"{language} {form} specifiers of {text!r} do not match {key!r}")
    unused = sorted(set(catalog) - set(used))
    problems += [f"unused key {key!r}" for key in unused]

    info = json.loads((ROOT / "App/Resources/InfoPlist.xcstrings").read_text())["strings"]
    for name in re.findall(r"^\s+(NS\w+UsageDescription):", (ROOT / "project.yml").read_text(), re.M):
        for language in LANGUAGES:
            if language not in info.get(name, {}).get("localizations", {}):
                problems.append(f"InfoPlist {name} is missing {language}")

    print("\n".join(problems))
    print(f"{len(used)} keys used, {len(catalog)} in the catalog, {len(LANGUAGES)} translations each, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

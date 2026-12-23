#!/usr/bin/env python3
"""Builds Localizable.xcstrings and InfoPlist.xcstrings from strings_1.txt, strings_2.txt and strings_plural.txt.
usage: python3 tools/build_strings.py
Columns are separated by " ¦ ". Edit the text files, not the catalogs, then run tools/check_strings.py.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "App/Resources"
LANGUAGES = ["de", "fr", "es", "lv", "pl", "pt-BR"]
FORMS = {"en": ["one", "other"], "lv": ["zero", "one", "other"], "de": ["one", "other"], "fr": ["one", "other"],
         "es": ["one", "other"], "pl": ["one", "few", "many", "other"], "pt-BR": ["one", "other"]}

INFO = {
    "NSPhotoLibraryAddUsageDescription": (
        "Beetbox saves the films of your garden to your photo library when you ask for it.",
        "Beetbox sichert die Filme aus deinem Garten in deinen Fotos, wenn du das möchtest.",
        "Beetbox enregistre les films de votre jardin dans vos photos quand vous le demandez.",
        "Beetbox guarda los vídeos de tu jardín en tus fotos cuando se lo pides.",
        "Beetbox saglabā tava dārza filmas fotoattēlu bibliotēkā, kad to lūdz.",
        "Beetbox zapisuje filmy z twojego ogrodu w zdjęciach, gdy o to poprosisz.",
        "O Beetbox salva os vídeos do seu jardim nas suas fotos quando você pede."),
    "NSUserTrackingUsageDescription": (
        "This lets Google show ads that fit you better. Beetbox works the same if you say no.",
        "Damit kann Google passendere Werbung zeigen. Beetbox funktioniert genauso, wenn du ablehnst.",
        "Google peut ainsi afficher des pubs plus adaptées. Beetbox fonctionne pareil si vous refusez.",
        "Así Google puede mostrar anuncios más adecuados. Beetbox funciona igual si dices que no.",
        "Tas ļauj Google rādīt tev piemērotākas reklāmas. Beetbox darbojas tāpat, ja atbildi ar nē.",
        "Dzięki temu Google pokaże lepiej dopasowane reklamy. Beetbox działa tak samo, jeśli odmówisz.",
        "Assim o Google mostra anúncios mais adequados. O Beetbox funciona igual se você disser não."),
}


def unit(value):
    return {"stringUnit": {"state": "translated", "value": value}}


def rows(name, width):
    for number, line in enumerate((HERE / name).read_text().splitlines(), 1):
        if not line.strip() or line.startswith("# "):
            continue
        cells = [cell.strip() for cell in line.split(" ¦ ")]
        assert len(cells) == width, f"{name}:{number} has {len(cells)} columns instead of {width}: {line[:60]}"
        yield cells


def plural(key, language, text):
    """One number: the whole sentence varies. More arguments: only the part in braces does, as a substitution."""
    before, forms, after = re.fullmatch(r"(.*?)\{(.*)\}(.*)", text).groups()
    parts = forms.split("|")
    assert len(parts) == len(FORMS[language]), f"{language} needs {len(FORMS[language])} forms: {text}"
    kinds = re.findall(r"%(@|lld)", key)
    if kinds == ["lld"]:
        whole = {name: unit((before + part + after).replace("%arg", "%lld")) for name, part in zip(FORMS[language], parts)}
        return {"variations": {"plural": whole}}
    return {**unit(f"{before}%#@count@{after}"),
            "substitutions": {"count": {"argNum": kinds.index("lld") + 1, "formatSpecifier": "lld", "variations": {
                "plural": {name: unit(part) for name, part in zip(FORMS[language], parts)}}}}}


def main():
    strings = {}
    for name in ("strings_1.txt", "strings_2.txt"):
        for key, *texts in rows(name, 1 + len(LANGUAGES)):
            assert key not in strings, f"twice: {key}"
            strings[key] = {"localizations": {language: unit(text) for language, text in zip(LANGUAGES, texts)}}
    for key, *texts in rows("strings_plural.txt", 2 + len(LANGUAGES)):
        strings[key] = {"localizations": {language: plural(key, language, text)
                                          for language, text in zip(["en"] + LANGUAGES, texts)}}
    write("Localizable.xcstrings", strings)
    info = {"CFBundleDisplayName": {"shouldTranslate": False, "localizations": {"en": unit("Beetbox")}}}
    for key, texts in INFO.items():
        info[key] = {"localizations": {language: unit(text) for language, text in zip(["en"] + LANGUAGES, texts)}}
    write("InfoPlist.xcstrings", info)
    print(f"{len(strings)} strings in {len(LANGUAGES) + 1} languages")


def write(name, strings):
    document = {"sourceLanguage": "en", "strings": dict(sorted(strings.items())), "version": "1.0"}
    (OUT / name).write_text(json.dumps(document, ensure_ascii=False, indent=2, separators=(",", " : ")) + "\n")


if __name__ == "__main__":
    main()

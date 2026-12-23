"""Validate the published interactive guide translations with the standard library.

Run python tools/check_guide_languages.py from the repository root.
check_assembly.py separately checks the original zh-TW lessons against the CAD.
"""
import json
from pathlib import Path
import re
import sys


SITE = Path(__file__).resolve().parents[1] / "site"
LOCALES = "zh-TW en hi es fr ar bn ru pt id ja".split()
MODES = "assembly part hardware service lead lens wrist".split()
STEP_TEXT = {"title", "chapter", "parts", "actions", "check"}
PLACEHOLDER = re.compile(r"\{[^{}]*\}")


def require(condition, path, message):
    if not condition:
        raise ValueError(f"{path}: {message}")


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, key, "duplicate JSON key")
        result[key] = value
    return result


def read(path):
    try:
        return json.loads((SITE / path).read_bytes(), object_pairs_hook=unique_pairs)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def keys(obj, expected, path):
    require(isinstance(obj, dict), path, "expected an object")
    missing = sorted(set(expected) - obj.keys())
    extra = sorted(obj.keys() - set(expected))
    require(not missing and not extra, path, f"missing {missing}, extra {extra}")


def compare(reference, actual, path):
    """Only nonempty text can vary. Preserve placeholders, keys and array lengths."""
    require(type(actual) is type(reference), path, f"expected {type(reference).__name__}")
    if isinstance(reference, dict):
        keys(actual, reference, path)
        for key, value in reference.items():
            compare(value, actual[key], f"{path}.{key}")
    elif isinstance(reference, list):
        require(len(actual) == len(reference), path, f"expected {len(reference)} entries")
        for i, (src, dst) in enumerate(zip(reference, actual)):
            compare(src, dst, f"{path}[{i}]")
    else:
        require(isinstance(actual, str) and actual.strip(), path, "expected nonempty text")
        tokens = sorted(PLACEHOLDER.findall(reference))
        require(sorted(PLACEHOLDER.findall(actual)) == tokens, path, f"expected placeholders {tokens}")


def check_dictionary(name):
    path = f"i18n/{name}.json"
    data = read(path)
    keys(data, LOCALES, path)
    en = data["en"]
    require(isinstance(en, dict) and en, path, "missing English reference strings")
    if name == "camera":
        keys(en, MODES, f"{path}.en")
        for mode in MODES:
            loc = f"{path}.en.{mode}"
            keys(en[mode], "tab title desc facts tip help slider".split(), loc)
            facts = en[mode]["facts"]
            require(isinstance(facts, list) and len(facts) == 6, loc, "expected six fact strings")
    elif name == "start":
        require(len(en) == 51, path, "expected 51 landing page strings")
        require(isinstance(en.get("offset"), str) and en["offset"].count("{value}") == 1,
                path, "offset must contain one {value} placeholder")
    for locale in LOCALES:
        compare(en, data[locale], f"{path}.{locale}")
    print(f"{name}: {len(en)} keys in each of {len(data)} languages")


def check_lessons():
    folder = "assembly/assets"
    en = read(f"{folder}/en.json")
    keys(en, ("L", "F", "routes"), "en.json")
    keys(en["routes"], ("L", "F"), "en.json.routes")
    for locale in LOCALES:
        if locale == "zh-TW":
            continue
        file = f"{folder}/{locale}.json"
        data = read(file)
        keys(data, en, file)
        compare(en["routes"], data["routes"], f"{file}.routes")
        for arm in ("L", "F"):
            steps = data[arm]
            count = len(en[arm])
            require(isinstance(steps, list) and len(steps) == count,
                    f"{file}.{arm}", f"expected {count} steps")
            for i, (src, dst) in enumerate(zip(en[arm], steps)):
                path = f"{file}.{arm}[{i}]"
                keys(dst, src, path)
                for key, value in src.items():
                    field = f"{path}.{key}"
                    if key in STEP_TEXT:
                        compare(value, dst[key], field)
                    else:
                        require(dst[key] == value, field, "technical data differs from en.json")
    print(f"Assembly: {len(en['L'])} leader steps, {len(en['F'])} follower steps "
          f"and cable routes checked against English in {len(LOCALES) - 2} translations")


def main():
    for name in ("controls", "camera", "start"):
        check_dictionary(name)
    check_lessons()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))

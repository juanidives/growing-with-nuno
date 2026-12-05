"""Validate book specs against templates/book_spec.schema.json and check that canon YAML parses.

Usage: .venv/Scripts/python scripts/validate_specs.py [Bnn ...]
Exit code 1 if anything fails.
"""
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
BOOKS = ROOT / "content" / "books"


def check_spec(path, validator):
    book = path.parent.name
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"invalid JSON: {e}"]
    problems = [
        f"{'/'.join(map(str, e.path)) or '(root)'}: {e.message}"
        for e in sorted(validator.iter_errors(spec), key=lambda e: [str(p) for p in e.path])
    ]
    if isinstance(spec, dict) and spec.get("id") and book != f"{spec['id']}-{spec.get('slug', '')}":
        problems.append(f"folder {book} does not match id and slug")
    return problems


def main(ids):
    schema = json.loads((ROOT / "templates" / "book_spec.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    failures = 0

    specs = sorted(BOOKS.glob("B*/book_spec.json"))
    if ids:
        specs = [p for p in specs if p.parent.name.split("-")[0] in ids]
        found = {p.parent.name.split("-")[0] for p in specs}
        for missing in sorted(set(ids) - found):
            print(f"FAIL {missing}: no book_spec.json")
            failures += 1

    for path in specs:
        book = path.parent.name
        problems = check_spec(path, validator)
        for p in problems:
            print(f"FAIL {book}: {p}")
        failures += len(problems)
        if not problems:
            print(f"ok   {book}")

    for path in sorted((ROOT / "content" / "canon").rglob("*.yaml")):
        name = path.relative_to(ROOT).as_posix()
        try:
            yaml.safe_load(path.read_text(encoding="utf-8"))
            print(f"ok   {name}")
        except yaml.YAMLError as e:
            print(f"FAIL {name}: {e}")
            failures += 1

    print(f"failures: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

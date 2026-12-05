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


def main(ids):
    schema = json.loads((ROOT / "templates" / "book_spec.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    failures = 0

    specs = sorted(BOOKS.glob("B*/book_spec.json"))
    if ids:
        specs = [p for p in specs if p.parent.name.split("-")[0] in ids]
    for path in specs:
        book = path.parent.name
        try:
            spec = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"FAIL {book}: invalid JSON: {e}")
            failures += 1
            continue
        errors = sorted(validator.iter_errors(spec), key=lambda e: list(e.path))
        if spec.get("id") and not book.startswith(spec["id"] + "-" + spec.get("slug", "")):
            errors.append(f"folder {book} does not match id and slug")
        for e in errors:
            where = "/".join(map(str, e.path)) if hasattr(e, "path") else ""
            print(f"FAIL {book}: {where or '(root)'}: {getattr(e, 'message', e)}")
        failures += len(errors)
        if not errors:
            print(f"ok   {book}")

    for path in sorted((ROOT / "content" / "canon").rglob("*.yaml")):
        try:
            yaml.safe_load(path.read_text(encoding="utf-8"))
            print(f"ok   {path.relative_to(ROOT).as_posix()}")
        except yaml.YAMLError as e:
            print(f"FAIL {path.relative_to(ROOT).as_posix()}: {e}")
            failures += 1

    print(f"failures: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

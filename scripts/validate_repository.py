#!/usr/bin/env python3
"""Stdlib-only repository bootstrap validator."""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import NoReturn

FieldCheck = Callable[[object], bool]
READ_ERRORS = (OSError, ValueError, InvalidOperation, RecursionError)

SCHEMA_KEYS = {
    "$schema",
    "title",
    "type",
    "additionalProperties",
    "properties",
    "required",
}
ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = {
    "crosswalk-row": "crosswalk_row.schema.json",
    "framework-source": "framework_source.schema.json",
}
REQUIRED = [
    *(f"fixtures/{name}/valid-minimal.json" for name in EXAMPLES),
    "README.md",
    "CONSTITUTION.md",
    "AGENTS.md",
    "hummbl.repo.yaml",
    "docs/research/admission.md",
    "docs/architecture/consolidation-plan.md",
    "_receipts/bootstrap.jsonl",
]


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def check_required() -> list[str]:
    return [f"missing required file: {p}" for p in REQUIRED if not (ROOT / p).is_file()]


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def reject_constant(_token: str) -> NoReturn:
    raise ValueError("non-finite number")


def decode(text: str) -> object:
    # Compare confidence at its written precision, including near 0 and 1.
    return json.loads(
        text,
        object_pairs_hook=unique_object,
        parse_constant=reject_constant,
        parse_float=Decimal,
    )


def field_check(rule: object) -> FieldCheck:
    """Support only the field constraints used by the two engine schemas."""
    if not isinstance(rule, dict) or any(isinstance(v, bool) for v in rule.values()):
        raise ValueError("unsupported field constraint")
    if rule == {"type": ["string", "null"]}:
        return lambda v: v is None or isinstance(v, str)
    if rule == {"type": "string"}:
        return lambda v: isinstance(v, str)
    if rule == {"type": "string", "minLength": 1}:
        # Examples additionally require non-whitespace text.
        return lambda v: isinstance(v, str) and bool(v.strip())
    if rule.keys() == {"type", "enum"}:
        choices = rule["enum"]
        if (
            rule["type"] == "string"
            and isinstance(choices, list)
            and choices
            and all(isinstance(c, str) and c.strip() for c in choices)
            and len(set(choices)) == len(choices)
        ):
            return lambda v: v in choices
    if rule == {"type": "number", "minimum": 0, "maximum": 1}:
        # JSON booleans are not numbers, even though bool subclasses int.
        return lambda v: type(v) in (int, Decimal) and 0 <= v <= 1
    raise ValueError("unsupported field constraint")


def load_checks(path: Path) -> tuple[list[str], dict[str, FieldCheck]]:
    schema = decode(path.read_text(encoding="utf-8"))
    if (
        not isinstance(schema, dict)
        or schema.keys() != SCHEMA_KEYS
        or not isinstance(schema["title"], str)
        or schema["$schema"] != "https://json-schema.org/draft/2020-12/schema"
        or schema["type"] != "object"
        or schema["additionalProperties"] is not False
        or not isinstance(schema["properties"], dict)
        or not isinstance(schema["required"], list)
        or not schema["required"]
        or not all(
            isinstance(k, str) and k in schema["properties"] for k in schema["required"]
        )
        or len(set(schema["required"])) != len(schema["required"])
    ):
        raise ValueError("unsupported object schema")
    return schema["required"], {
        name: field_check(rule) for name, rule in schema["properties"].items()
    }


def check_example(
    value: object, required: list[str], checks: dict[str, FieldCheck]
) -> list[str]:
    if not isinstance(value, dict):
        return ["expected a JSON object"]
    errors = [f"missing {name}" for name in required if name not in value]
    if value.keys() - checks.keys():
        errors.append("unexpected field")
    for name, check in checks.items():
        if name in value and not check(value[name]):
            errors.append(f"invalid {name}")
    return errors


def check_examples() -> list[str]:
    failures = []
    for directory, filename in EXAMPLES.items():
        path = ROOT / "schemas" / filename
        try:
            required, checks = load_checks(path)
        except READ_ERRORS:
            failures.append(f"unreadable or unsupported schema: {rel(path)}")
            continue
        for sample in sorted((ROOT / "fixtures" / directory).rglob("*.json")):
            try:
                value = decode(sample.read_text(encoding="utf-8"))
            except READ_ERRORS:
                failures.append(f"invalid JSON: {rel(sample)}")
                continue
            for error in check_example(value, required, checks):
                failures.append(f"{rel(sample)}: {error}")
    return failures


def check_jsonl() -> list[str]:
    failures: list[str] = []
    for path in sorted(ROOT.rglob("*.jsonl")):
        if ".git" in path.parts:
            continue
        try:
            with path.open("rb") as rows:
                for lineno, line in enumerate(rows, 1):
                    if not line.strip():
                        continue
                    try:
                        decode(line.decode("utf-8"))
                    except READ_ERRORS:
                        failures.append(f"invalid JSONL: {rel(path)}:{lineno}")
        except OSError:
            failures.append(f"unreadable JSONL: {rel(path)}")
    return failures


def main() -> int:
    failures = [*check_required(), *check_examples(), *check_jsonl()]
    if failures:
        for failure in failures:
            print(f"FAIL {failure}", file=sys.stderr)
        return 1
    print("repository bootstrap validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

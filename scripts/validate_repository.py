#!/usr/bin/env python3
"""Stdlib-only repository bootstrap validator."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = [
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


def check_jsonl() -> list[str]:
    failures: list[str] = []
    for path in sorted(ROOT.rglob("*.jsonl")):
        if ".git" in path.parts:
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                json.loads(line)
            except json.JSONDecodeError as exc:
                failures.append(f"invalid JSONL: {rel(path)}:{lineno}: {exc}")
    return failures


def main() -> int:
    failures = [*check_required(), *check_jsonl()]
    if failures:
        for failure in failures:
            print(f"FAIL {failure}", file=sys.stderr)
        return 1
    print("repository bootstrap validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

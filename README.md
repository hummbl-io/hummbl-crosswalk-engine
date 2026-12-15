# hummbl-crosswalk-engine

Governed engine for mapping external frameworks to HUMMBL primitives with source authority, mapping rationale, gap/conflict handling, and receipts.

## Purpose

This repo exists to generalize the framework-to-primitive crosswalk pattern.

It focuses on:

- source authority capture
- mapping row schemas
- primitive alignment
- gap and conflict handling
- confidence/claim boundaries
- receipt-backed crosswalk generation

## Non-purpose

This repo is not:

- the corpus of all crosswalk outputs
- a replacement for `hummbl-framework-crosswalks`
- a source of unverified compliance claims
- a secrets store

## Current status

```yaml
phase: -1-admission
status: incubating
canonicality: candidate
visibility: private
```

## First validation

```bash
python scripts/validate_repository.py
```

## License

Apache License 2.0 — see [LICENSE](LICENSE).

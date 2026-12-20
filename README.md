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
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

Both commands use only the Python 3.11+ standard library. The validator
checks required files, parses nonblank JSONL lines and checks every
`*.json` example under `fixtures/crosswalk-row/` and
`fixtures/framework-source/` against the corresponding engine schema.
Each directory must contain `valid-minimal.json`. Keep examples synthetic.
Use temporary files in tests for cases that should fail.

The checker supports the two current flat object schemas. It rejects
unsupported constraints, duplicate JSON keys, non-finite numbers and
whitespace-only required text. It preserves the engine's mapping vocabulary
and rejects extra fields, including research packet markers.

A passing example demonstrates structure only. Source authority, receipt
links, rights and promotion still require separate review. The
[promotion proposal](docs/architecture/research-packet-promotion-contract.md)
records the differences with the candidate corpus. These checks never
translate or publish rows.

## License

Apache-2.0. See [LICENSE](LICENSE).

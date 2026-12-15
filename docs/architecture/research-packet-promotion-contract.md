# Research observation to crosswalk promotion contract

**Status:** proposal, 2026-10-02. **Owner to assign:** the operator. This document does not implement a receiver or admit any language observation, corpus, API, or mapping.

## Decision boundary

Language capability research may identify a resource, written-language feature, signed-language service, AAC system, or corpus. Discovery establishes only what a named source says at a recorded time. A crosswalk row makes a different claim: it connects source text to a HUMMBL primitive with a rationale and receipt. Moving between those claims requires an explicit reviewed transform.

The Crosswalk Engine owns a proposed transform and mapping methodology. `hummbl-framework-crosswalks` owns candidate and later promoted output rows. Atlas SourceAtom and Axis contradiction are separate contracts; neither is an automatic destination for a language observation. This proposal does not change any of those receivers.

## Observed contracts at this date

| Surface | Current evidence | Consequence |
| --- | --- | --- |
| Engine `schemas/crosswalk_row.schema.json` | Eight required row fields, `additionalProperties: false`, mapping types `direct`, `partial`, `gap`, `conflict`, `not_applicable` | It cannot be applied unchanged to the current corpus. |
| Engine `schemas/framework_source.schema.json` | Requires `framework_id`, `name`, `version`, `source_authority`, `retrieved_at` | It cannot be applied unchanged to the corpus's `source.json` fields. |
| Engine `scripts/validate_repository.py` | Parses JSONL; it does not call either schema | Passing bootstrap validation is not row/schema admission. |
| Corpus main at `4bc486b3ba7498931b5bc1815a40a8d0cc63d5eb` | Eleven candidate rows across two `frameworks/**/crosswalk.jsonl` files; six use `strong`, `exact`, or `hypothesis`; some carry `do_not_infer` | Enum and extra-field conflicts must be resolved deliberately. |
| Corpus [PR #29](https://github.com/hummbl-io/hummbl-framework-crosswalks/pull/29), head `539b12d0b841b4f25fd1a996b0f9a6587cdffaee` | Proposed shape guard rejects seven research-packet discriminator keys and missing row fields in the two recognized row paths | This is an ingress shape check, not receipt, source, schema, or promotion validation; the PR is unmerged as of this proposal. |

The counts above describe this pinned snapshot. Recount after any head or corpus change.

## Proposed state transitions

```mermaid
flowchart LR
  O[Source observation] -->|source review| S[Reviewed source]
  S -->|mapping proposal| C[Candidate crosswalk row]
  C -->|receipt and independent promotion review| R[Reference row]
  O -. no direct copy .-> C
  O -. no automatic claim .-> A[Atlas SourceAtom or Axis contradiction]
```

Every transition records its source artifact and exact version, reviewer, decision, time, and reversible output reference. A failed or absent gate leaves the item in its prior state. The transform may propose a candidate; it cannot self-approve its own proposal.

### Observation input

A future versioned packet schema should preserve at least the source URI or publisher identifier, retrieval time, exact raw evidence digest, claim text and locator, referent identifier with namespace, modality, language identifiers as supplied by the source, declared capability, and uncertainty. This list is a design requirement, not a statement that all current research packets contain these fields. Preserve the source's literal identifiers. Do not infer equivalence among `nb`, `nob`, ISO 639 codes, Glottocodes, script tags, or a service's locale codes without a separately sourced equivalence claim. A catalog declaration, sample corpus tag, supported processing feature, licensing right, and usage quality are distinct predicates.

For the ParlaMint-NO lane specifically, CLARIN VLO indexing, publisher CMDI metadata in [agents#810](https://github.com/hummbl-io/agents/pull/810) (internal repo — fleet members only), and two members observed from a partial TEI archive in [agents#812](https://github.com/hummbl-io/agents/pull/812) (internal repo — fleet members only) are three evidence views of one resource, not three independent confirmations. A partial archive and one proceedings component cannot establish whole-corpus counts or rights.

### Reviewed source

Resolve the source authority and version to a stable locator. Verify a retained digest or live retrieval receipt when possible. Record rights and use constraints separately from discoverability. Preserve conflicting labels and uncertainty; the reviewer may mark a claim unresolved. The existence of a URL, provider SDK, MCP server, or downloadable file does not prove accessibility, coverage, price, compatibility, or permission to process.

### Candidate mapping

Require the eight row concepts already present in both row schemas: `row_id`, `source_ref`, `source_text_summary`, `hummbl_primitive`, `mapping_type`, `rationale`, `confidence`, and `receipt_id`. Validate type and meaning against a chosen versioned schema at the accepting entrypoint. Bind `source_ref` to a reviewed source and `receipt_id` to a real receipt. State gaps, conflicts, and `do_not_infer` restrictions without dropping them to make a schema pass. A source observation that happens to contain eight similarly named fields remains an observation until the transition has a review receipt.

The engine must not silently translate `strong` or `exact` to `direct`, or `hypothesis` to `partial`. Those terms encode different epistemic claims. Propose an explicit translation table only after inspecting every existing row and obtaining an owner decision. Until then, retain the corpus's candidate terms and mark the engine schema incompatible.

### Reference promotion

Promotion requires a distinct non-author check of source authority, exact evidence, mapping rationale, gap/conflict treatment, rights, receipt integrity, and versioned schema compatibility. Publish the decision and any supersession target. A green bootstrap validator, typed packet, or source discovery alone does not satisfy this gate. A negative decision retains the candidate and its history; it does not erase the original observation.

## Fail-closed implementation sequence

1. Name an owner for the packet schema, the source schema, the row schema, and promotion receipts. Publish version identifiers and migration rules for each; leave the current schemas untouched until ownership is assigned.
2. Inventory all candidate corpus rows and `source.json` objects at pinned heads. Classify enum and field differences without lossy conversion.
3. Add a dedicated packet parser in the engine that rejects unknown packet versions and records parse errors without writing corpus rows. Its tests use synthetic evidence only.
4. Add a separate proposal transform with explicit source and receipt inputs. Output to a staging path, never directly to `frameworks/**/crosswalk.jsonl`.
5. Add an accepting corpus gate for the chosen row schema and a human or eligible non-author promotion receipt. Keep the existing candidate corpus valid until a reviewed migration has a reversible plan.
6. Test Atlas and Axis receivers separately. [Atlas#27](https://github.com/hummbl-io/hummbl-intel-atlas/pull/27) (internal repo — fleet members only) proposes a SourceAtom type boundary; it does not admit research packets. No transform here may emit SourceAtom or contradiction records by default.

## Minimum adversarial cases for the future implementation

| Input or condition | Expected behavior |
| --- | --- |
| Raw typed research packet in `frameworks/**/crosswalk.jsonl` | Reject as a row; retain packet evidence elsewhere. |
| Row-shaped packet with a discriminator | Reject as a row even if all eight row fields exist. |
| Row-shaped observation with no discriminator and no promotion receipt | Remain staged; syntax or shape alone cannot promote it. |
| Unknown packet version, absent source digest, or unresolved `source_ref` | Fail the transform and keep the original observation. |
| Invalid confidence type/range or unmapped `mapping_type` | Fail chosen schema validation; never coerce silently. |
| Corpus `source.json` fields submitted to the engine source schema | Report explicit incompatibility; never drop owner/status/source-family data silently. |
| Conflicting language identifiers or modalities from two evidence views | Preserve both with provenance; no automatic identity edge or capability equivalence. |
| Missing or revoked receipt, duplicate row ID, superseded source | Hold candidate/reference promotion and report exact cause. |
| Partial archive sample treated as complete corpus | Reject the completeness claim. |

## Open owner decisions

- Which repository publishes the versioned shared row/source schemas, and which existing candidate rows are grandfathered?
- Which receipt format binds source review, candidate creation, and final promotion without conflating them?
- Which evidence and rights checks are required for each research modality and jurisdiction?
- Which consumer paths are permitted to read candidate rows, and which require promoted reference rows?

Until those are decided, this document is a contract proposal. It authorizes no data migration, corpus admission, remote MCP transport, or production integration.

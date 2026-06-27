---
applyTo: "**"
---
When reviewing pull requests, format each finding as:
`[Severity:P1|P2|P3] [Confidence:High|Medium|Low] [Blocking:Yes|No]`

Review priority order:
1. Invariants and governance rules
2. Schema strictness and validation gaps
3. Receipt/audit-chain integrity
4. API-contract correctness and runtime safety
5. Non-blocking wording/style nits

Rules:
- Mark `Blocking:Yes` only when merge should wait.
- Include one concrete fix direction per finding.
- Avoid pure style comments unless they create operational ambiguity.
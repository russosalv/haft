Reality-check a recorded decision against current code and runtime. When its
evidence or validity semantics are current, inspect a known FPF SourceID or
UnitID with `haft_query(action="fpf", mode="inspect", identifier="...")`, or
use `mode="concern"` with the exact evidence question and inspect the direct
pattern body. Query is retrieval, not evidence or a verdict; do not route
through a shadow pattern catalog.

1. Locate the DecisionRecord with `haft_query(action="status")` or compact
   `haft_query(action="search", query=...)` discovery.
2. Recover the selected full record with
   `haft_query(action="related", artifact_ref="<dec-...>")`. Read its
   `structured_data` claims/predictions: what was supposed to be true by now,
   with which observable, threshold, and planned `verify_after` evidence check?
   Search hit/miss is not evidence that predictions exist or are absent. Do not
   use raw SQLite while kernel exact recovery is available.
3. Gather evidence — run tests, measure, inspect code. Design-time claims
   are not run-time evidence; label which is which.
4. Attach evidence via the native `haft_decision` tool:

```json
{
  "action": "evidence",
  "artifact_ref": "<dec-...>",
  "evidence_content": "<what was checked and what it showed>",
  "evidence_type": "<test|measurement|incident|review>",
  "evidence_verdict": "<supports|refutes|weakens>",
  "carrier_ref": "<file:line, test name, or URL>"
}
```

5. If the decision weakened or reality moved: surface it and suggest
   `haft_refresh` (waive / deprecate / reopen) — mutation only
   on explicit operator instruction.
6. Drift on touched files: re-baseline via
   `haft_decision(action="baseline")` or surface the drift inline. Never
   silently proceed past it.

## Replacement after verification

Evidence attachment and `haft_decision(action="measure", ...)` remain legitimate
verification writes. A failed verdict is not replacement authority. After any
measure, re-read the exact old DecisionRecord's actual current state. If it is
terminal or otherwise noncurrent, stop and report its exact ID, status, and any
known successor ID; create no new record and attempt no workaround.

For a direct, explicit operator request to replace a still-current decision,
route through `h-decide`'s “Replacing an existing decision” procedure: resolve
the old record, create the replacement first through `decision.decide` (or
recover an existing successor), validate its exact new ID, then manually run
`haft decision supersede <old-id> --new <returned-new-id> --reason "<specific reason>" --json`.
Follow that procedure's rejected-create, uncertain-output recovery, current-state,
and independent terminal/current plus `supersedes` lineage checks. Never retry
creation blindly or select a successor by recency. A terminal old record with a
missing expected link is partial state: report exact IDs, no mutation.
The separate MCP supersede handler is blocked by dispatch with
`operator_confirmation_required`; it is not the manual CLI route.

---
name: h-verify
description: Verify that a recorded DecisionRecord or claim still holds by comparing its baseline and predictions with current code, tests, measurements, or incidents. Keep design-time claims distinct from runtime evidence.
---

# h-verify — Evidence against reality

When an FPF evidence or validity distinction is material, inspect a known
SourceID/UnitID with `haft_query(action="fpf", mode="inspect",
identifier="...")`, or query the exact concern and inspect the direct pattern
body. Retrieval is not evidence or a verdict.

Recover the exact record and its claims, thresholds, validity window, and
planned evidence. Gather current evidence, state context transfer and expiry,
and attach it with `haft_decision(action="evidence", ...)`. Surface weakened,
refuted, stale, or drifted claims honestly. Any rebaseline, supersede,
deprecate, or reopen mutation requires explicit operator action.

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

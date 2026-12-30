# Decision supersession routing validation

Bounded source fix based on `74b9e6c`, branch
`fix/decision-supersession-order`. No CLI behavior or migration changes.

The canonical entry point is `internal/cli/skill/h-decide/SKILL.md`, embedded
by `internal/cli/commands.go` into `allSkills`; standard host adapters derive
from that bundle. Pi embeds its separate skill and prompt through
`packages/haft-pi/embed.go`. All three now describe create once, validate the
returned ID, then manually link the exact records. Explicit operator scope,
fail-closed authority, and link-only recovery remain required.

## Commands and results (2026-12-30)

- `git branch --show-current`: `fix/decision-supersession-order`.
- `git rev-parse --short HEAD` before edits: `74b9e6c`; initial worktree clean.
- `sha256sum /home/russosalv/Dev/haft-fixture-20261229.M6uLrJ/haft`:
  `80223b4f3601c8ed5f6617ace2ab6360b207c96eab4ef8052089138fa6950638`.
- Pinned released binary `decision supersede --help`, `init --help`,
  `serve --help`, and `interface decision.decide --json`: exit 0. Supersede
  requires existing current records and a reason; it has no MCP alias.
- `python3 scripts/test-decision-supersession.py`: exit 0, static canonical/Pi
  ordering, authority, failure recovery, and procedure parity assertions pass.
- `python3 -u scripts/test-decision-supersession.py /home/russosalv/Dev/haft-fixture-20261229.M6uLrJ/haft`:
  released fixture passes. It uses a new disposable git repository, isolated
  HOME/XDG directories and environment, core-only init, and fixture-local stdio
  MCP read-only exact lookups/listing. It never connects to live MCP.
  Valid creation and linking exit 0; invalid creation, missing successor,
  missing old record, same successor, unknown successor, empty reason,
  repeated link, and noncurrent successor requests exit 1. Failed creation
  leaves old unchanged; failed linking preserves the exact new record. Exact
  old terminal status, successor current status, `supersedes` lineage, unchanged
  records on repeat, and exactly two DecisionRecords are checked. The final
  successful run returned old `dec-20261230-6c9f5629` and successor
  `dec-20261230-62e8d902`; these existed only in the removed temp fixture.
- `go test ./internal/cli -run 'TestDecisionSupersessionRoutingCarriers|TestCurrentStandardSkillProjectionsDeriveFromOneExactBundle|TestCurrentPiCondensedParityDeclaresExactSourceAndLossBoundary' -count=1`:
  exit 127, `go: command not found`. Native generation/regression tests are
  provided for CI; no claim that they ran here.
- `git diff --check`: exit 0.

## Evidence limits and release constraints

The released-binary fixture tests the existing CLI contract, not a rebuilt
candidate. Static assertions test the edited carriers; CI must compile and run
the native tests against this change before claiming candidate readiness.
No installation, network access, package changes, source-checkout `.haft`
access, other project records, real user-home writes, or live MCP are needed.

Only a local scoped commit is authorized. No push, tag, or release was run.
The release candidate script requires exact semver, full candidate/main SHAs,
and candidate equality to current origin/main; its public-carrier check reads
tracked governance carriers and archives them. Those release checks were not
run under this task's prohibition on source `.haft` access. This branch and the
fixture results are not release approval or installed candidate evidence.

## Follow-up correction on d5895f1 (2026-12-30)

The earlier “no MCP alias” wording means no MCP alias for the manual CLI
command. A separate refresh supersede handler exists; the binding inventory
and dispatch tests establish that MCP dispatch rejects it with
`operator_confirmation_required` before invoking the handler. No runtime code
is changed here.

Canonical and Pi replacement sections now have exact text parity for each of
h-decide and h-verify. Verification retains evidence and measure writes, but
requires a fresh exact-state read after measure and stops if old is noncurrent.
Creation recovery distinguishes explicit rejection without creation from
uncertain output or partial mutation. Uncertainty requires supported read-only
identity recovery within reviewed scope, never recency matching or blind retry.
Terminal/current state and successor-to-old lineage are independently checked;
terminal old with missing expected link is reported without mutation.

The focused native suite is run offline using the supplied local Go toolchain
and predownloaded module cache. The requested .git build-cache environment
became read-only on a subsequent invocation; the rerun uses isolated /tmp
GOCACHE, GOPATH, HOME and XDG_CONFIG_HOME instead. GOROOT and GOMODCACHE remain
the supplied .git paths, with GOTOOLCHAIN=local and GOPROXY=off.

Regression assertions exercise carrier procedure text and generated adapter
parity, not an autonomous agent executing uncertain network responses. The
released fixture exercises real CLI state transitions in disposable storage;
it is not a rebuilt-candidate runtime or release-readiness test. Historical
results above are preserved and do not describe the follow-up's native result.

Follow-up results:
- Requested focused `go test -p 2 ./internal/cli -run` selection (supersede,
  no-MCP-alias, host-routed protocol, routing, and dispatch binding rejection),
  `-count=1`: PASS with temporary writable caches/home (3.435s).
- Pinned released fixture: PASS, exact old `dec-20261230-c7c2d9e7` and successor
  `dec-20261230-83020815`, independently recovered terminal/current status and
  lineage; rejection safety and no duplicate records verified. These IDs existed
  only inside the deleted disposable fixture repository.
- Static canonical/Pi h-decide and h-verify procedure parity: PASS.
- `git diff --check`: PASS.

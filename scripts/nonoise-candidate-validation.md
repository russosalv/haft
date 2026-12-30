# NONoise build-only candidate CI validation

Prepared on `ci/nonoise2-release-candidate`, starting at
`d5895f1d28de1c9e34f8538ce95fdc27921ef788`, for version
`v9.1.1-nonoise.2`. The original preparation performed no native build. No push, tag, release,
network request, or global installation was performed in this hardening pass.
Later local evidence is recorded separately below.

The push-only workflow builds the exact event SHA, records its full SHA in
`source.json`, and embeds its eight-character prefix using the existing release
ldflags. It uses the requested standard public runners: `ubuntu-latest` for
linux/amd64, `ubuntu-24.04-arm` for linux/arm64, and `macos-latest` for
darwin/arm64. Runner architecture, host Go architecture, Go 1.25.8, and CGO=1
are checked. Only `data/FPF` is initialized; checkout does not recurse into
submodules or persist credentials. Actions match the repository's existing
checkout/setup-go v6 and upload/download-artifact v4 usage.

Each job downloads its architecture archive and checksums from the public
`russosalv/haft` release `v9.1.1-nonoise.1` with unauthenticated HTTPS. Exactly
one matching checksum row and the actual SHA256 must validate before extraction.
Only its `runtimes` sidecar is copied into candidate packaging. The prior CLI
is extracted separately solely for the disposable upgrade fixture. Archive
extraction rejects absolute/traversal paths and links, and checks executable
permissions on the sidecar. Candidate archives contain root `haft`, `runtimes`,
`README.md`, `LICENSE`, and `CHANGELOG.md`.

Native CI smoke executes the extracted candidate and checks version and source
commit. Fresh and prior-version repositories have isolated HOME/XDG directories
and Git configuration. Both install local Claude and Codex integrations; both
installed h-decide skill projections must describe creation before linking; installed
h-verify projections must retain create-first recovery and the MCP binding guard.
The prior-version repository creates one synthetic decision, then candidate
`init` must preserve the exact decision bytes and record count. The shared
supersession fixture checks creation, missing/invalid successor failures,
replacement creation, exact supersedes lineage/status, and retry without a
third record. The existing released fixture retains its original pinned digest
as its default; only the candidate caller supplies an explicit digest after
checking candidate version/source identity. No duplicate CLI response parser
was introduced. Source fix `75ecba4` is incorporated locally as `da8a978`,
including all canonical/Pi h-decide and h-verify recovery fixes.

Each matrix artifact contains one archive and its actual SHA256 row. The
aggregate job requires exactly the three NONoise archive names, verifies all
three individual checksum rows against the downloaded bytes, then uploads one
bundle containing the archives, `checksums.txt`, and source metadata. All jobs
have only `contents: read`; no release command, secret, paid runner, paid API,
manual dispatch, or default-branch change is included.

## Locally verified, offline (2026-12-30)

- `python3 scripts/test-nonoise-candidate.py`: seven tests pass. Checks missing,
  duplicate, malformed and incorrect checksum rows; exact manifest assets;
  tampering and extra/missing archives; safe extraction; sidecar-only copying;
  optimization rejection in both smoke scripts; the unchanged `.1` fixed pin;
  and workflow event/permission boundaries with Go tests preceding build. Archives here are synthetic test
  bytes, not built Haft artifacts.
- PyYAML BaseLoader parses the workflow; push branch, read-only permissions,
  three-entry matrix, and manifest dependency assertions pass.
- `python3 scripts/test-decision-supersession.py`: source carrier parity passes.
- Python compilation succeeds; AST inspection confirms the released fixture's
  original digest and pinned default remain unchanged.
- `git diff --check`: passes before commit.

## Original preparation limitations (historical)

At original preparation, Go was unavailable on this worktree's PATH. No native build, prior release download/checksum,
actual candidate archive extraction, native CLI smoke, upgrade preservation,
runner execution, or GitHub artifact transfer has run. The offline checks do
not establish installed candidate readiness or release authority. CI failures
must be resolved before relying on its bundle. Native source tests passed in the
source-fix worktree as recorded in `decision-supersession-validation.md`; they
have not been rerun locally against this integrated candidate. Candidate build
and runtime validation will be performed independently.

## Local integration checks

The workflow still triggers only on pushes to `ci/nonoise2-release-candidate`,
uses three native runners, checks out the exact event SHA, and produces only
artifacts with read-only permissions. Each native job now runs uncached targeted
Go routing, manual binding, MCP rejection, CLI supersession, and adapter parity
tests before building that same source SHA. Both Python smoke modules fail
closed under optimized Python. Safe extraction, prior `.1` upgrade preservation,
full exact-ID terminal/current lineage checks, and all manifest checks remain.
Report-only local home paths were replaced with `<fixture-directory>`.

Offline unit tests, canonical/Pi static parity, YAML structure validation,
`bash -n` for every workflow shell block, Python compilation, and whitespace
checks pass. No local network request, global configuration change, or live
project-memory mutation was used for this integration.

## Final scoped integration and hardening (2026-12-30)

Maintenance recommendation-only fix `af67510` was cherry-picked locally as
`588bf4c`. It replaces blocked MCP supersede suggestions with the operator-request-only
h-decide create-first procedure; its focused regression is now run before the
native build on every matrix entry. No runtime binding semantics changed.

Both jobs install Python 3.12 with `actions/setup-python@v6`, including the
aggregate job. The standard runner labels remain exactly `ubuntu-latest`,
`ubuntu-24.04-arm`, and `macos-latest`; no larger or paid runner label was added.
Availability and billing were not queried remotely during this offline pass.
Packaging sets `COPYFILE_DISABLE=1` for tar on macOS. Both smoke fixtures resolve
temporary roots, and package extraction resolves its target, collapsing macOS
`/var` aliases before CLI project-root checks. Strict archive member validation
is unchanged. The operator supplied independent prior ARM64 Linux/Darwin evidence:
checksums verified, eight regular/directory members, actual sidecar present,
no links. This pass did not download or independently recheck those archives.

The upgrade smoke reuses the supported exact-ID read-only
`haft_query(action="related", artifact_ref=<old ID>)` parser from the existing
fixture. It validates the old DecisionRecord's exact ID, kind, current status,
fixture title and problem content before candidate init, then requires equality
of the entire returned ledger record after init, alongside unchanged Markdown
bytes and count. No volatile fields are excluded. The shared stdio reader now
uses raw bounded reads with a retained newline buffer and monotonic deadline,
avoiding text-buffer/select disagreement without adding a protocol surface.
The fresh fixture retains actual create/reject/link/retry checks and exactly
two records; the released `.1` default SHA256 pin is unchanged.

The operator reported a preliminary real Linux build of `5c7d3acc` passing
old/fresh init and the fixture. The strengthened scripts were also exercised
locally against that existing binary, with isolated disposable HOME/XDG and
repositories. That binary predates the maintenance cherry-pick and final
hardening commit: its runtime results are not final-SHA readiness evidence.
The final candidate still requires native matrix builds, macOS execution,
archive smoke, and artifact-transfer evidence at its exact source SHA.

Offline checks in this pass: eight candidate unit tests (including a synthetic
stdio peer for buffered notifications and partial responses), canonical/Pi static
routing parity, workflow YAML structure, every shell block's `bash -n`, Python
compilation, unchanged fixed pin, and `git diff --check`. The exact targeted
maintenance Go test passed against this integrated source using the supplied
Go 1.25.8 toolchain and predownloaded sibling module cache, isolated temporary
build cache, `GOTOOLCHAIN=local`, `GOPROXY=off`, and `GOSUMDB=off`.
No real project `.haft`, user configuration, credentials, or remote writes were
used. This is build-only candidate preparation, with no tag or release authority.

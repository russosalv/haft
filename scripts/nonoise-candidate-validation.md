# NONoise build-only candidate CI validation

Prepared on `ci/nonoise2-release-candidate`, starting at
`d5895f1d28de1c9e34f8538ce95fdc27921ef788`, for version
`v9.1.1-nonoise.2`. No push, tag, release, network request, global installation,
or native candidate build was performed locally.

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

## Evidence still required from CI

Go is unavailable on this worktree's PATH. No native build, prior release download/checksum,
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

---
signature_version: 2
task_id: HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001
kind: corrective
status: promoted
date: '2026-12-19'
module: install, cli, release
objective: Correct the seven accepted stable-update findings with compatible safe
  extraction, trusted release acquisition, bounded streaming, explicit modes, and
  public-boundary regression tests.
scope_summary: Correct DEV-006B-001 through DEV-006B-007; preserve Python 3.11 support,
  enforce approved artifact and extracted-content limits, and retain shared update
  recovery.
keywords:
- checksum
- corrective-cycle
- dev-mode
- release
- rollback
- safe-extraction
- size-limits
- stable-update
origin_task: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-STABLE-UPDATE-006B.md
replacement_task: null
accepted_findings:
- dev-006b-001
- dev-006b-002
- dev-006b-003
- dev-006b-004
- dev-006b-005
- dev-006b-006
- dev-006b-007
result_summary: Operator approved promotion with all current review findings accepted
  as unresolved residuals, not corrected; stable update corrective implementation
  remains subject to those documented limitations.
verification_summary: 'Architect uv run pytest exited 0: 1865 passed, 71 skipped,
  2 warnings; implementer focused tests 101 passed, 1 skipped; Ruff, mypy, and git
  diff --check reported passed. Python 3.11 extraction probe was function-level; live
  Harpia release unverified. Reviewer and CLI gate had no findings assessments without
  MCP receipts; three participant reports persisted.'
source_path: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-STABLE-UPDATE-006B.md
---

# Corrective task: Stable update mode

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-INSTALL-STABLE-UPDATE-006B
    origin_task: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-STABLE-UPDATE-006B.md
    accepted_findings:
      - DEV-006B-001
      - DEV-006B-002
      - DEV-006B-003
      - DEV-006B-004
      - DEV-006B-005
      - DEV-006B-006
      - DEV-006B-007
```

## Status and authorization

- Status: active. On 2026-12-19 the operator requested this corrective cycle
  for all seven consolidated findings, approved the detailed technical plan,
  and approved the size limits below.
- Origin task archived with `promote_task` outcome `created`, status
  `deprecated`; its task and findings are preserved under `.harpia/tasks/past/`.
- Correct only the seven accepted findings; no automatic promotion.

## Objective and approved technical plan

Correct stable-default and explicit development updates while preserving one
shared candidate verification, promotion, backup, rollback, and cleanup lifecycle.

### DEV-006B-001: Gitless stable sources

- Pass an explicit source mode, for example `Literal["stable", "dev"]`, to
  the shared source update boundary. Require Git metadata for dev, not stable.
  Keep project-name and operational package/resource marker validation and
  overlap checks for both modes.
- A real synthetic gitless release archive must reach candidate promotion through
  `Updater.update_stable`; do not mock away extraction or source validation.

### DEV-006B-002: Safe Python 3.11 extraction

- Keep the declared Python `>=3.11,<3.16` support contract. Do not require
  `extractall(filter=...)`, upgrade the Python floor, add an archive library, or
  use fully-trusted extraction. Python documentation states the filter was added
  in 3.11.4; local `python3.11` is 3.11.0rc1 and lacks the keyword.
- Use standard-library `tarfile.open` and `extractfile`; validate all members
  before writing: exactly one tag-matching `harpia-framework-<tag>` root,
  relative paths, no `..`, regular files and directories only, no symbolic or
  hard links, devices, FIFOs, duplicate normalized paths, file/directory
  collisions, or entries outside the root. Reject unsafe input, never silently
  skip it.
- Extract only into a new temporary directory; copy regular-file content
  explicitly, without restoring archive owner, group, privileged permissions,
  or unnecessary metadata. Preserve build-relevant permissions as appropriate.
  Convert archive and ordinary I/O failures into bounded `UpdateError`; clean
  temporary material on success and failure.
- Download artifact as a stream into the temporary directory while hashing;
  enforce limits on bytes actually read, independently of Content-Length.

### DEV-006B-003: Release origin and redirects

- Use already-declared `httpx` with explicit injection of a test transport or
  client; do not use a production `HARPIA_RELEASE_API_URL` environment override.
  Production metadata endpoint is exactly
  `https://api.github.com/repos/kerestes/Harpia/releases/latest`, resolved once.
- Strictly validate each initial asset URL structurally: HTTPS,
  `github.com`, no userinfo, expected repository and exact path
  `/kerestes/Harpia/releases/download/<tag>/<asset>`, and exact expected name.
  Reject URL confusion such as query/fragment or unexpected port.
- Handle redirects manually, inspecting every target before requesting it.
  Permit HTTPS only, no credentials or unexpected port, and only
  `github.com` or `release-assets.githubusercontent.com`; reject all other
  targets, HTTPS-to-HTTP transitions, loops, and exhausted redirect bounds.
  Do not log full redirect URLs or signed query strings.
- Read-only evidence: on 2026-12-19 an actual GitHub release asset for the
  public `cli/cli` project returned a 302 to HTTPS host
  `release-assets.githubusercontent.com`. The Harpia historical tag's
  auto-generated source tar redirects to `codeload.github.com`, but that is not
  a published Harpia release asset and is not included in the allowlist. Harpia
  `releases/latest` returned 404; no live Harpia asset was available to verify
  the redirect policy. Treat availability of other legitimate GitHub asset
  hosts as an explicit limitation, not a verified interoperability claim.
- SHA256SUMS from the same origin detects inconsistency/corruption and does not
  independently authenticate a compromised origin.

### DEV-006B-004: Checksum parsing and approved size limits

- Read checksum metadata as ASCII; reject malformed encoding, anything other
  than one nonblank line, invalid 64-hex digest, or filename mismatch. Support
  the existing sha256sum text and `*` binary filename forms. Convert malformed
  input to sanitized `UpdateError`, exit 1, no traceback, no candidate.
- Enforce maximum compressed artifact size **3,567,815 bytes** on actual
  streaming bytes. Enforce maximum **13,546,703 bytes** summed regular-file
  content using both declared sizes before extraction and actual bytes copied.
  Reject excess before candidate creation; clean temporary material.
- Reference: GitHub's auto-generated `V0.1.1-jev.tar.gz` measured 1,427,126
  bytes, and its regular files totaled 5,418,681 bytes; limits are 2.5 times
  those numbers, the latter rounded up. This historical prerelease is solely a
  sizing reference, never a fallback or eligible stable version.

### DEV-006B-005: Public-boundary regression evidence

- Hermetic tests use isolated temporary HOME/XDG/managed roots and synthetic
  HTTP; no live network or user installation. Exercise actual CLI/main,
  resolver, extraction, source validation, and shared lifecycle while replacing
  only external network and runner/venv boundaries as needed.
- Stable success: latest consulted once, correct tag-named assets, no current
  directory or installed-version selection, gitless archive, candidate and
  promotion, unrelated managed files unchanged, temporary cleanup.
- Dev: synthetic real Git repo and worktree, exact cwd equals Git root and
  `resolve_local_instance` root, correct project name, modifications permitted;
  reject parent/home, nested directory, wrong name, missing/invalid/mismatched
  project metadata. Dev makes no release lookup. Do not assert no network for
  dependency installation.
- Failures: malformed metadata/checksum, checksum mismatch, unsafe archives,
  limits just below/at/above boundary, redirects and redirect loops, temporary
  cleanup, candidate failure, final-check rollback, rollback-failure reporting,
  and preservation of old environment and unrelated managed files.
- Test CLI bare mode and `--dev` forwarding and mode-specific output explicitly.

### DEV-006B-006: No silent fallback

- Remove `getattr(..., "update_stable", ...)` and the fallback to `Path.cwd()`
  in bare mode. Call the stable path directly, fail closed for absent capability.
  Preserve the legacy direct `Updater.update(repository_root, managed_root)`
  API and do not silently select a mode from ambient state.

### DEV-006B-007: Mode-specific success output

- Stable success must report the actual resolved release tag and not advise
  `harpia dev setup`. Development success may retain its existing hint; never
  invent a release tag for dev.

## Scope and non-goals

- Included: only the seven accepted findings, their listed tests and approved
  artifact/extraction limits.
- Excluded: installer, remote bootstrap, release publication workflow, arbitrary
  releases/branches, update locks, durable journals, MCP tools, automatic
  `dev setup`, user documentation beyond command help, and unrelated changes.
- Preserve `pyproject.toml`, `uv.lock`, and the declared interpreter floor;
  `httpx` already exists. No extra production dependency.
- No version comparison against current local installation and no hardcoded
  release tag in stable selection. An unavailable or invalid `latest` fails
  closed without fallback to an older or prerelease tag.

## Permitted files

- `src/harpia/install/updater.py`
- `src/harpia/adapters/cli/commands/install_lifecycle.py`
- `tests/test_install_update.py`
- `tests/test_install_update_stable.py`
- `tests/test_cli.py`
- Relevant new focused test files under `tests/` if required.

No other application, packaging, lockfile, release workflow, or documentation
files may be changed without operator approval. Context is reserved for final
context-reviewer handoff.

## Acceptance criteria

- [ ] Bare update resolves exactly one latest eligible stable GitHub Release,
  validates origin and tag-bound assets, and successfully updates from a gitless
  synthetic release without consulting cwd or installed version.
- [ ] Explicit `--dev` uses exactly the current real Git root and the exact
  kernel-resolved project base, with `project.name == "harpia-framework"`;
  worktrees and local modifications are accepted and no release lookup occurs.
- [ ] Stable/dev share candidate verification, promotion, backup, rollback, and
  cleanup, retaining all managed path, overlap, and provenance checks.
- [ ] Extraction enforces the restricted tar contract above on Python 3.11
  without `extractall(filter=...)` or fully-trusted extraction.
- [ ] Download and extraction enforce their approved byte limits, including
  missing/incorrect Content-Length and actual bytes copied.
- [ ] Every redirect is validated before requesting it; all unsupported hosts,
  schemes, malformed identities, invalid assets, checksums, and archive members
  fail closed before candidate creation.
- [ ] Malformed checksum bytes return a bounded stderr error and exit 1 without
  traceback or managed mutation.
- [ ] Bare update has no cwd fallback; CLI mode dispatch and stable-tag/dev-only
  success messages are covered through public boundaries.
- [ ] Hermetic tests cover the paths listed above, cleanup on success/failure,
  shared rollback, and preserve test isolation from real user state.
- [ ] Focused tests, explicitly available 3.11 extraction evidence, lint,
  typing, diff checks, and architect-owned full suite pass; disclose unavailable
  Python versions and lack of a live Harpia release separately.

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_install_update.py tests/test_install_update_stable.py tests/test_cli.py`
- Run an isolated extraction compatibility probe against `python3.11` if
  available; record exact command, interpreter version, exit status, and
  whether it exercises production extraction or a simulation. Do not install
  dependencies or use network to obtain an interpreter without authority.
- `uv run ruff check .`; `uv run mypy`; `git diff --check`.
- Do not run `uv run pytest` for the whole repository.

### Architect full-suite gate

- `uv run pytest` once after perimeter evidence and before reviews. Record exact
  exit, duration, skips and warnings. Failure blocks review progression.
- After a passing suite freeze application/test files. Reviews do not rerun
  repository suites; supplemental tests only in isolated
  `/tmp/opencode/HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001/`.
- Application/test changes after the pass invalidate this evidence.

## Optional gate selection

- Available registered/configured candidates: `security-reviewer`,
  `qa-regression-reviewer`, `cli-reviewer`.
- Harpia MCP selector result: `selected`; answers are `yes` for
  `security-reviewer`, `qa-regression-reviewer`, and `cli-reviewer`.
- Three suggested gates require operator choice under the canonical
  two-gate rule. The operator chose to execute all three.
- Mandatory independent reviewer pair and final context-reviewer are separate.

## Agents, reviewers, and context

- Implementer: `backend-developer`.
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports isolated.
- Launch-time `resolve_reviewer_models` reported OpenCode, `distinct` semantics,
  no materialized drift: reviewer `openai/gpt-5.6-luna` and reviewer-2
  `mimo/mimo-v2.6-pro`, both source `installation`, materialized `matched`.
  The operator explicitly requested these assignments; harness model lookup
  lists both as active. Launch parameters are requested, not attested;
  no model-family diversity is claimed.
- Context reviewer: final handoff following operator disposition, before
  promotion.

## Worktree plan

Not parallelized. Continue in the exact current instance. Do not create or
delete worktrees or branches, commit, push, or edit unrelated worktrees.

## Risks and evidence limitations

- No accessible live Harpia stable release: real Harpia asset redirect and
  clean-machine interoperability remain unverified.
- Release metadata and checksum share a trust origin; they do not prove
  independent authenticity. Existing bounded local rollback is not a
  concurrency transaction.
- Corrective cycle started after original task archival and final context
  handoff; previous green suite did not establish working stable behavior.

## Completion evidence

- Signed corrective task receipt: `created`, same exact instance as origin.
- Implementer reports perimeter command
  `uv run pytest tests/test_install_update.py tests/test_install_update_stable.py tests/test_cli.py -rs`:
  101 passed, 1 skipped (no globally configured harness); `uv run ruff check .`,
  `uv run mypy`, and `git diff --check` passed.
- Implementer reports a Python `3.11.0rc1` isolated probe (exit 0) that compiled
  the `_extract_release` function body obtained from production source with
  stdlib dependencies injected; it accepted a safe archive and rejected
  traversal. This did not import the full production module or exercise the
  full update lifecycle, and does not establish a complete version matrix.
- TDD evidence limitation: initial new checksum/extraction tests failed on
  missing interfaces rather than reproducing the old behavior; they are not
  behavioral RED evidence. Other reported targeted RED/GREEN evidence covered
  gitless source, fallback, non-ASCII tags, and signed redirect log redaction.
- Architect full-suite gate: `uv run pytest`, exit 0; 1865 passed, 71 skipped,
  2 FastMCP deprecation warnings. Pytest reported 482.39 seconds; shell elapsed
  calculation reported 474 seconds. Skips are not passes.
- Application and test files are frozen following the suite; reviewers and
  gates may only inspect and run authorized isolated supplemental probes.
- `cli-reviewer` returned an independent assessment of no confirmed findings but
  did not submit an MCP participant batch; no CLI participant receipt exists.
  The operator was informed; this is not a persisted review submission.
- `reviewer` returned an independent assessment of no confirmed deviations;
  no participant report was submitted because empty batches are rejected. No
  reviewer receipt exists; operator informed. Requested model
  `openai/gpt-5.6-luna` was not attested by returned launch metadata.
- Final context-reviewer handoff updated `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
  `.harpia/context/decisions.md`. The architect independently inspected their
  diff against implementation, suite evidence and accepted residuals;
  `git diff --check -- .harpia/context` exited 0. No application/test change
  or additional suite run occurred after the frozen gate.

## Deviation report and operator disposition

Five participants completed; `reviewer` and `cli-reviewer` returned
no-findings assessments but produced no MCP receipt. `resume_findings` returned
the three actual persisted participants (`reviewer-2`, `security-reviewer`,
`qa-regression-reviewer`). Findings below retain source severity; duplicates
are attributed rather than assigned a new severity. Operator disposition is
approval for promotion with all current findings accepted as unresolved
residuals, explicitly requested by the operator on 2026-12-20. The operator
did not request another corrective cycle. No current finding is claimed fixed.

### Medium — R2C-001: checksum-consistent corrupt archive accepted

- Participant: `reviewer-2`; `src/harpia/install/updater.py:248-309`.
- Criterion: reject invalid archive input and handle archive errors before
  candidate creation.
- Evidence: participant reports isolated bit-flip probes in which extraction
  returned successfully for partially corrupt archives, sometimes with marker
  validation still succeeding. Exact incomplete-tree-to-promotion behavior was
  not end-to-end established.
- Cause: copied bytes are not checked against each member's declared size and
  tar/gzip clean termination is not explicitly verified.
- Impact: an internally corrupt, checksum-matching origin artifact could be
  accepted and potentially build an incomplete package. Ordinary transit
  corruption with an unchanged checksum is rejected first.
- Potential solution: investigate reliable full-stream validation and per-member
  length checks, then add public-boundary corruption tests; do not assume merely
  reading a gzip stream proves valid tar semantics.
- Disposition: pending operator decision. System One: `consistent`; triage none.

### Medium — SEC-006B-CORR-001: archive metadata resource amplification

- Participant: `security-reviewer`; `src/harpia/install/updater.py:252-288`.
  Related duplicate: `reviewer-2` `R2C-002` at Low severity.
- Criterion: safe, bounded extraction; the two approved byte limits are
  implemented but do not cover archive metadata or entry counts.
- Evidence: participant created an archive of 9,547 compressed bytes with
  2,000 directory entries and zero regular-file bytes; extraction created all
  entries. `getmembers()` materializes metadata before content-size checks.
- Cause: no explicit bound on expanded tar metadata, member count, or total
  path information.
- Impact: an origin-supplied checksum-matching archive may exhaust memory, CPU
  or inodes before candidate creation; no destructive exhaustion test ran.
- Potential solution: establish separately approved limits and enforce them
  before unbounded metadata materialization, with regression tests.
- Disposition: pending operator decision; any new numerical threshold needs
  operator approval. System One: `consistent`; triage none.

### Low — QA-006B-CORR-001: missing success cleanup/repeat evidence

- Participant: `qa-regression-reviewer`; `tests/test_install_update_stable.py:
  470-502, 505-542, 656-693`. Related overlap: `reviewer-2` `R2C-003`.
- Criterion: test stable success/failure cleanup; repeatability was suggested by
  QA as supplemental coverage rather than an explicit task criterion.
- Evidence: successful stable test checks promotion and config, but not
  test-owned temporary directory emptiness or repeated stable updates.
- Cause: cleanup assertions focus on failure paths.
- Impact: success-path leakage or repeat-update regressions may go undetected;
  no actual leak has been demonstrated.
- Potential solution: assert cleanup at the public stable boundary and repeat
  the update against the same managed installation.
- Disposition: pending operator decision. System One:
  `human_review_required` (`review_context_unavailable`); triage none.

### Low — R2C-002: archive metadata resource amplification

- Participant: `reviewer-2`; `src/harpia/install/updater.py:47-48, 253-282`.
- Disposition: duplicate of `SEC-006B-CORR-001`; retain this participant's Low
  severity independently of the security participant's Medium severity.
- Evidence: a 120,606-byte gzip with 20,000 empty entries was extracted in an
  isolated probe; no actual resource-exhaustion test was run.
- Cause/impact/solution: as in the Medium finding above; any additional numerical
  bound requires operator approval.
- System One: `human_review_required` (`review_context_unavailable`); triage
  none.

### Low — R2C-003: cleanup and malformed-JSON evidence gap

- Participant: `reviewer-2`; `tests/test_install_update_stable.py:46-52,
  96-112, 470-502, 524-542`.
- Criterion: hermetic coverage of success cleanup and malformed metadata.
- Evidence: success cleanup overlaps `QA-006B-CORR-001`; participant also
  reports no test supplying invalid JSON at the public stable boundary.
- Cause: tests emphasize failure cleanup and draft-release metadata.
- Impact: a success cleanup or invalid-JSON regression could escape the suite;
  participant probes reported current behavior working for those cases.
- Potential solution: add public-boundary tests for successful cleanup and
  invalid JSON; avoid counting the overlapping cleanup as a separate defect.
- Disposition: pending operator decision. System One:
  `human_review_required` (`review_context_unavailable`); triage none.

### Informational — R2C-004: tag grammar mismatch

- Participant: `reviewer-2`; `src/harpia/install/updater.py:37`,
  `.github/workflows/release.yml:23-27`.
- Criterion: strict stable release tag grammar.
- Evidence: consumer accepts `v01.2.3`, whereas the release workflow rejects
  leading-zero components.
- Cause: consumer regex uses `[0-9]+` instead of strict semver components.
- Impact: a manually published nonconforming tag may be treated as eligible;
  no independent exploit demonstrated.
- Potential solution: match the producer grammar and test malformed tag
  rejection, or explicitly accept the deviation.
- Disposition: pending operator decision. System One:
  `human_review_required` (`review_context_unavailable`); triage none.

## Advisory finding analysis

`harpia_review_findings` advisory mode returned `human_review_required` for
each of `R2C-001`, `SEC-006B-CORR-001`, `QA-006B-CORR-001`, `R2C-002`,
`R2C-003`, and `R2C-004`, each with diagnostic `review_context_unavailable`
and no alerts. Original content was preserved; automatic correction and
promotion were false. The advisory results cannot establish correction or
change severity. In particular, short consolidated input and unavailable review
context limit the advisory analysis; the full independent participant reports
remain the detailed source.

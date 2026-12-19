---
signature_version: 2
task_id: HARPIA-INSTALL-REMOTE-PINNED-006
kind: standard
status: deprecated
date: '2026-12-19'
module: install, packaging, ci
objective: Provide a remote pinned installation that resolves the latest stable Harpia
  release, verifies its checksum fail-closed, installs from a bounded temporary checkout,
  and cleans up.
scope_summary: Publish tag-triggered release artifacts and a fixed-tag remote bootstrap
  that resolves the latest stable release, verifies SHA256SUMS, and delegates to the
  existing installer without changing staging or promotion semantics.
keywords:
- checksum
- ci
- install
- packaging
- release
origin_task: null
replacement_task: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001
accepted_findings: []
result_summary: Original remote pinned installation task is deprecated after independent
  review. The implementation and release contract are retained as the baseline for
  a narrowly scoped corrective task covering focused oracle gaps, release workflow
  hardening, bootstrap metadata/diagnostic/signal findings, and the explicitly recorded
  context scope override.
verification_summary: 'Architect focused perimeter: 22 passed. Architect full pytest
  after the version-expectation correction: 1766 passed, 104 skipped, 2 warnings in
  460.60 seconds. Ruff, bash syntax, workflow YAML parsing, and git diff --check passed.
  Mypy exited 1 with 18 pre-existing downstream HarnessSettings.name errors. Four
  participant receipts were created; resume_findings returned 10 findings. Advisory
  harpia_review_findings returned human_review_required with no alerts, no automatic
  correction, and no automatic promotion. Operator authorized a corrective cycle with
  only new focused tests, no optional gates, and no complete-suite rerun; this override
  will be recorded in the replacement task.'
source_path: .harpia/tasks/future/install-init-redesign/006-remote-pinned-installation.md
---

# Task: Remote pinned installation

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: active
- Type: standard
- Authorization: The operator explicitly authorized launching the canonical development cycle on 2026-12-19.
- Origin task: none
- Replacement task: none

## Operator scope override

- On 2026-12-19, the operator authorized adding `uv.lock` to the task
  whitelist because the dynamic package-version configuration removes the
  stale editable-package version entry from the generated lockfile. This is a
  bounded packaging consistency change; no other scope is expanded.
- On 2026-12-19, the operator explicitly required the remote-install release
  decisions to be recorded in maintained project context. This authorizes the
  narrow `.harpia/context/decisions.md` update that records the stable tag,
  fixed bootstrap reference, README version-command rule, asset names, and
  best-effort no-terminal limitation.

## Objective

Enable installation without a manual clone: a `curl | bash` style command resolves the latest stable Harpia release, verifies its integrity, and installs from a bounded temporary checkout.

## Context and approved decisions

- The current installer requires a local checkout: `install.sh --apply` runs from the repository root and validates `pyproject.toml` there (`install.sh`, `src/harpia/install/installer.py`).
- There is no release workflow; `.github/` contains only `PULL_REQUEST_TEMPLATE.md`. Existing tags are irregular (`v0.1.0-asus`, `V0.1.1-jev`); the first post-redesign release target is `v0.1.2`.
- Use stable `vMAJOR.MINOR.PATCH` tags. The tag-push workflow responds to an operator-created tag, validates it against the single runtime version source, and publishes the release artifact and checksum.
- Publish `harpia-framework-vX.Y.Z.tar.gz` and `SHA256SUMS`; the manifest contains the single release artifact digest, and the bootstrap binds both assets to one `releases/latest` response for the same stable release.
- Serve the bootstrap from the exact release tag used in the documented command, not from a mutable branch reference. Every release-version change must update the fixed-tag remote-install command in the maintained English, French, and Portuguese README quick starts.
- Support no-terminal execution on a best-effort basis where no interaction is required. Do not claim full non-interactive installation support while installer operations still require prompts; prompt-dependent paths must fail clearly rather than hang.
- The stable-release support for `harpia update` is deferred to `006B-stable-update-mode.md`; this task must not imply that `harpia update` can operate without a checkout.
- The existing local `install.sh` flow and installer staging, promotion, rollback, and recovery semantics must remain unchanged.

## Scope and non-goals

### Included

- A release publication mechanism with version-identified artifacts and integrity metadata, using stable semver tags, a tag-triggered GitHub Actions workflow, and `SHA256SUMS`.
- A root `remote-install.sh` bootstrap served from `https://raw.githubusercontent.com/kerestes/Harpia/vX.Y.Z/remote-install.sh` that resolves the latest stable release, downloads the source artifact into a bounded temporary directory, verifies the SHA256 checksum fail-closed, runs the existing installer from that checkout, and cleans up the temporary directory.
- The single release-version source and packaging wiring so runtime, distribution metadata, tag validation, and release artifacts cannot drift.
- The fixed-tag remote command in the maintained English, French, and Portuguese README quick starts, including checksum and trust-model limitations.
- A minimal entrypoint seam in the installer only if the existing `install.sh --apply` entrypoint cannot invoke the temporary checkout without it.
- Focused hermetic tests for release resolution, checksum verification, safe extraction, cleanup, no-terminal behavior, and preservation of the existing local installer flow.

### Excluded

- Publishing to PyPI.
- Non-Linux support.
- Stable-release support for `harpia update`.
- Changes to installer core staging, promotion, rollback, or registration behavior.
- User-facing documentation beyond the fixed remote command and its trust-model note; the broader documentation consistency pass remains card 007.
- Live GitHub release or clean-machine testing without separate authorization.

## Permitted files

- `.github/workflows/**`
- `remote-install.sh`
- `src/harpia/install/installer.py` (minimal entrypoint seam only)
- `src/harpia/__init__.py`
- `pyproject.toml`
- `README.md`
- `README.fr.md`
- `README.pt-BR.md`
- `uv.lock` (generated packaging-lock consistency update)
- `tests/test_remote_installation.py`
- `tests/test_install_script.py` and other directly relevant focused test files under `tests/`

Any additional application, workflow, documentation, context, or task file requires prior operator approval.

## Acceptance criteria

- [ ] The tag-triggered release process publishes a version-identified source artifact and `SHA256SUMS`; the tag must match the single runtime version source or publication fails.
- [ ] The documented bootstrap command references the exact release tag, and all maintained README quick starts are updated when that tag changes.
- [ ] The bootstrap resolves one latest stable release and binds its tag, artifact, and checksum metadata to that same release identity.
- [ ] Missing, malformed, draft, prerelease, mismatched, or unverifiable release metadata fails closed before installation.
- [ ] A checksum mismatch aborts with zero managed-installation side effects and never invokes the existing installer.
- [ ] The source artifact is downloaded and extracted only inside a bounded temporary directory with path-traversal protection.
- [ ] The existing installer runs from the temporary checkout and the temporary directory is removed after success, installer failure, checksum failure, and handled interruption.
- [ ] No-terminal execution works for paths requiring no interaction; prompt-dependent paths fail clearly without claiming complete non-interactive support.
- [ ] Runtime and distribution metadata use one release-version source.
- [ ] The existing local `install.sh --dry-run` and local `install.sh --apply` flows remain unchanged.
- [ ] Focused tests and the complete declared verification suite pass.

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_remote_installation.py tests/test_install_script.py tests/test_install_simplified.py` — verify release resolution, checksum fail-closed behavior, safe extraction, cleanup, no-terminal behavior, and local installer preservation.
- Run all remote-installation tests against fake or local release boundaries only; do not call GitHub or another live network service.

### Architect full-suite gate

- `uv run pytest` — run after the implementer perimeter passes and before reviewers or gates are launched. Record the exact result, duration, warnings, and skips.

### Other checks

- `uv run ruff check .` — must pass.
- `uv run mypy` — must pass for the declared repository scope; existing redesign-related failures must be recorded and cannot be silently attributed to this task.
- `git diff --check` — must pass.
- Validate the workflow YAML and release/tag-to-version check.
- In a bounded disposable environment, exercise tag resolution and checksum verification against a fake/local artifact source. This does not claim live-release availability.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not rerun repository test suites unless the architect explicitly authorizes the exact command in the active task.
- Reviewers and gates may run supplemental task-specific custom tests only in isolated `/tmp/opencode/HARPIA-INSTALL-REMOTE-PINNED-006/` workspaces without modifying the repository.
- Application or test changes after the architect's passing suite invalidate that evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

- Selector status: `selected`.
- Available gate answers: `security-reviewer: yes`, `qa-regression-reviewer: yes`, `cli-reviewer: no`.
- Suggested and selected gates: `security-reviewer`, `qa-regression-reviewer`.
- Unclear gates: none.
- Operator confirmation: not required because the selector returned at most two suggested gates.
- Candidates: `security-reviewer` (checksum and trust model), `qa-regression-reviewer` (installation regression), `cli-reviewer` (bootstrap UX and terminal behavior).
- The mandatory independent reviewer pair and final context-reviewer remain outside optional gate selection.

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports isolated; model-family diversity disclosed from evidence, never assumed.
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

- Implementation uses a dedicated worktree and branch separate from the card-005 worktree.
- Card 006 depends on the simplified installer from card 004 and is independent of card 005's init implementation within the declared file ownership.
- The task must not edit another worktree. Integrate only after the implementer perimeter and architect full-suite gate; perform redesign reconciliation before promotion to `main`.

## Risks and open decisions

- The `curl | bash` trust model is inherently network-dependent. Checksum verification and the exact release-tag ref mitigate corruption and inconsistency but do not independently authenticate the bootstrap or its origin; this limitation must be documented.
- GitHub API rate limits and tag-resolution reliability can affect reproducibility; failures must be bounded and clearly reported.
- No-terminal support is intentionally partial until all installer prompts have an approved automation contract.
- This task does not add concurrency locks, durable journals, or universal protection against uncoordinated writers.

## Completion evidence

- Implementer perimeter: `uv run pytest tests/test_remote_installation.py tests/test_install_script.py tests/test_install_simplified.py` — 22 passed.
- Bootstrap checks: `bash -n remote-install.sh`, workflow YAML parsing, `uv run ruff check .`, and `git diff --check` passed.
- First architect `uv run pytest` hard gate: 1765 passed, 104 skipped, 1 failed, 2 warnings. The failure was the pre-existing version literal `0.1.1` in `tests/test_install_lifecycle_stage1_stage2.py`; the expectation was updated to use `harpia.__version__`, invalidating that first suite evidence.
- Second architect `uv run pytest` hard gate after the test correction: 1766 passed, 104 skipped, 2 warnings in 460.60 seconds. The skips are the previously recorded redesign skips and are not passing evidence.
- `uv run mypy` exited 1 with 18 pre-existing downstream `HarnessSettings.name` errors in six files. No task-006 implementation file is implicated; the errors remain an unresolved redesign/reconciliation limitation and are not claimed as passing evidence.
- The canonical task header was created by `sign_task`; this body was appended after the signed header. Review and final context handoff remain pending.

## Finding analysis

- Participant reports were resumed for `reviewer`, `reviewer-2`,
  `security-reviewer`, and `qa-regression-reviewer`; all four receipts were
  `created`.
- The first advisory review call omitted the required `content` field and
  returned `finding_malformed` for all positions. This was an input error, not
  review evidence.
- The corrected advisory call returned `human_review_required` for all ten
  submitted positions, with no alerts, no automatic correction, and no
  automatic promotion.
- Consolidated findings:
  - Medium: `QA-006-001` / overlapping `R2-001` (focused oracle gaps);
    `SEC-INSTALL-REMOTE-006-001` (mutable `actions/checkout` release
    dependency).
  - Low: `QA-006-002` / overlapping `R2-002` (workflow semver validation);
    `R2-003` (duplicate release assets); `R2-004` (single-PID interruption);
    `R2-005` (bootstrap diagnostic noise); and the overlapping scope findings
    `REVIEW-REMOTE-006-SCOPE-001` / `R2-006`.
- Operator disposition is pending. No application or test correction has been
  authorized from these findings.

## Deviation report and operator disposition

No findings or deviations exist at cycle start. The current redesign baseline includes previously recorded skips and mypy failures; they are not passing evidence and must remain disclosed if encountered during this task.

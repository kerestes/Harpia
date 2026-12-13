---
signature_version: 2
task_id: HARPIA-UNINSTALL-CORRECTION
kind: corrective
status: promoted
date: '2026-11-28'
module: legacy-archive
objective: Correct only the accepted safety and robustness findings from the origin
  uninstall dry-run task. Preserve the origin behavior and keep the task non-destructive;
  do not add actual deletion or broaden the uninstaller.
scope_summary: Correct uninstall dry-run safety findings
keywords:
- accepted
- actual
- add
- and
- behavior
- broaden
- correct
- deletion
- destructive
- do
- dry
- findings
- from
- keep
- non
origin_task: .harpia/tasks/past/2026-11-28-HARPIA-UNINSTALL-DRY-RUN.md
replacement_task: null
accepted_findings:
- uninst-001
- uninst-002
- uninst-003
- uninst-004
- uninst-005
result_summary: null
verification_summary: null
source_path: null
---
# Task: Correct uninstall dry-run safety findings

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: Operator requested a corrective cycle and accepted the
  uninstall findings on 2026-11-28.
- Origin task: `.harpia/tasks/past/2026-11-28-uninstall-dry-run.md`
- Replacement task: none

## Objective

Correct only the accepted safety and robustness findings from the origin
uninstall dry-run task. Preserve the origin behavior and keep the task
non-destructive; do not add actual deletion or broaden the uninstaller.

## Accepted correction scope

### UNINST-001 — Preservation boundary

Only the explicitly approved Harpia-owned namespaces represented by the
current manifest contract may be planned for removal:

- `bin/`
- `runtime/`

Entries rooted at project, harness, hidden harness, external-runtime, Ollaya,
model, driver, or other unapproved namespaces must be rejected or preserved.
Do not add a generic allowlist that treats arbitrary managed-root paths as
Harpia-owned.

### UNINST-002 — Manifest location

The only accepted manifest path is exactly:

`<managed-installation-path>/manifest.yml`

Planner overrides that point outside this canonical path must be rejected.

### UNINST-003 — Dependency preflight

A compatible Python environment without PyYAML must receive an actionable
diagnostic from `uninstall.sh`; it must not leak `ModuleNotFoundError` or a
traceback. No dependency may be installed by this task.

### UNINST-004 — Invalid encoding

Invalid UTF-8 in `manifest.yml` must be converted into the typed manifest
error boundary and a deterministic rejected plan or actionable CLI error.

### UNINST-005 — Unreadable digest target

If a file digest cannot be read, the target must be preserved and classified as
unverifiable rather than aborting planning with a raw `PermissionError`.

### Operator-approved digest strengthening

For every manifest entry with `kind: file`, `sha256` is mandatory and must be a
valid 64-character hexadecimal SHA-256 digest. An omitted or explicit `null`
digest is invalid. Directory entries must not carry a digest.

## Context and approved decisions

- Ollaya is external and must not be contacted or removed.
- The uninstaller remains Linux-only and dry-run-only.
- No files are deleted, no global configuration is changed, and no user/system
  state is modified.
- The existing `manifest.yml` filename and version-1 YAML schema remain in
  force except for the mandatory file-digest rule above.
- The origin task's implementation, tests, and review history are preserved in
  `.harpia/tasks/past/2026-11-28-uninstall-dry-run.md`.
- No agents, projects, harness files, drivers, models, or external runtimes may
  be restored or removed.

## Scope and non-goals

### Included

- Correct the five accepted findings above.
- Add regression tests before implementation for each correction.
- Preserve deterministic plans, missing-manifest no-op behavior, digest conflict
  preservation, symlink rejection, and dependency-safe shell behavior.
- Update README only if the corrected safety contract needs documentation.

### Excluded

- Actual removal or `--apply`.
- A purge mode.
- New manifest namespaces beyond `bin/` and `runtime/`.
- Installer changes unrelated to uninstall safety.
- Ollaya access, package installation, service starts, shell startup changes,
  global configuration writes, project cleanup, or harness cleanup.
- Changes to agents, skills, catalogs, MCP, or database behavior.

## Permitted files

- `uninstall.sh`
- `src/harpia/install/manifest.py`
- `src/harpia/install/uninstaller.py`
- `tests/test_uninstaller.py`
- `tests/test_uninstall_script.py`
- `README.md` only when required by the corrected contract
- `.harpia/context/**` only through the final context-reviewer handoff

Do not modify the origin task archive, installer behavior outside the accepted
findings, user/system files, or `.opencode/**`.

## Acceptance criteria

- [ ] All five accepted findings have regression tests.
- [ ] Only `bin/` and `runtime/` ownership namespaces can produce removable
      plan entries.
- [ ] Project, harness, hidden harness, external-runtime, Ollaya, model, and
      driver paths are never removable.
- [ ] A manifest outside `<managed-installation-path>/manifest.yml` is rejected.
- [ ] Missing PyYAML produces an actionable prerequisite diagnostic.
- [ ] Invalid UTF-8 produces a typed manifest error or deterministic rejected
      plan, not a raw traceback.
- [ ] Unreadable digest targets are preserved as unverifiable.
- [ ] File entries require a valid SHA-256 digest; omitted and `null` values
      are rejected.
- [ ] Directory entries reject an attached digest.
- [ ] Dry-run remains deterministic, bytecode-free, and side-effect-free.
- [ ] No real files are deleted and no external services are contacted.
- [ ] All declared verification commands pass.

## Verification

- `bash -n uninstall.sh`
- `./uninstall.sh --dry-run`
- `uv run pytest tests/test_uninstaller.py tests/test_uninstall_script.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

The architect must run the complete declared verification suite before review.
If any command fails, apply the hard verification gate and do not launch
reviewers or gates.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports are
  isolated
- Optional gates selected by the operator: `qa-engineer`
- Gate selections declined by the operator: `security-reviewer`,
  `mcp-specialist`, `catalog-curator`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion
- Model-family limitation: model-family identities are not established; no
  cross-family diversity claim may be made.

## Worktree plan

Continue in the main worktree:

`/home/kerestes/Documentos/EmporioB2B/Emporio_git/Harpia`

The correction is not parallelized because all findings share the manifest and
uninstaller safety boundary.

## Risks and open decisions

- The manifest namespaces are intentionally conservative for this correction.
- A future installer task must define how it writes, upgrades, and hashes the
  manifest.
- Actual deletion and confirmation semantics remain future work.

## Completion evidence

Corrective implementation and architect verification:

- `bash -n uninstall.sh` — exit 0.
- `./uninstall.sh --dry-run` — exit 0; no manifest was present and no files
  were removed.
- `uv run pytest tests/test_uninstaller.py tests/test_uninstall_script.py` —
  exit 0; 24 passed.
- `uv run pytest` — exit 0; 59 passed.
- `uv run ruff check .` — exit 0.
- `uv run mypy` — exit 0.
- `git diff --check` — exit 0.
- No files were removed, no host configuration changed, no packages or
  services were touched, and no external Ollaya call was made.

The complete declared verification suite is fresh and green. Reviewers and the
selected QA gate must inspect this evidence and must not rerun the complete
suite as a condition of review; targeted checks may use isolated temporary
directories.

## Deviation report and operator disposition

### Medium — UNINST-REV3-001: Nested symlink bypasses ownership boundary

- **Source:** `qa-engineer` QA-UNINST-006.
- **File/line:** `src/harpia/install/uninstaller.py:168-200`;
  namespace helper at `:83-85`.
- **Violated criterion:** Only `bin/` and `runtime/` targets may be removable;
  project and unapproved targets must never be removable.
- **Evidence:** `bin/link` symlinked to `.harpia`; the manifest entry
  `bin/link/project.yml` was classified as removable.
- **Cause:** Namespace validation is lexical and symlink detection checks only
  the final path component.
- **Impact:** A future apply implementation could remove project content
  through an approved-looking path.
- **Potential solution:** Reject symlinks in every path component or require
  the resolved target to remain inside the resolved approved namespace.
- **Disposition:** Confirmed corrective finding; promotion blocked.

### Low — UNINST-REV3-002: Inaccessible parent is classified as missing

- **Source:** `reviewer-2` UNINST-REV2-001.
- **File/line:** `src/harpia/install/uninstaller.py:202-205`.
- **Violated criterion:** Unreadable digest targets must be preserved as
  unverifiable rather than hidden as missing.
- **Evidence:** With `bin/` mode `000`, an existing `bin/tool` was returned in
  `plan.missing` rather than `plan.preserved`.
- **Cause:** `Path.exists()` returns false on permission/stat errors before
  digest handling can catch `OSError`.
- **Impact:** No deletion occurs, but inaccessible existing content is concealed
  from the plan.
- **Potential solution:** Distinguish `FileNotFoundError` from other stat
  errors and classify non-ENOENT failures as preserved/unverifiable.
- **Disposition:** Confirmed corrective finding; promotion blocked.

Reviewer reported no additional deviations. The complete ordered report is
presented to the operator for disposition.

## Operator approval

- The operator approved promotion with `UNINST-REV3-001` and
  `UNINST-REV3-002` accepted as low-priority residual risks for the dry-run
  prototype.
- `UNINST-REV3-001` is deferred to the future real apply implementation, which
  must perform complete symlink-component validation before any deletion.
- `UNINST-REV3-002` is accepted as a low-priority diagnostic robustness gap.
- No further corrective cycle is authorized for this task.
- Final `context-reviewer` handoff is required before promotion.

## Final context handoff and promotion

- `context-reviewer` completed the required final handoff.
- Updated context files: `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
  `.harpia/context/decisions.md`.
- `.harpia/context/index.md` required no update.
- `git diff --check -- .harpia/context` passed.
- The architect reviewed the context diff and found it factual and within the
  context-reviewer boundary.
- The task is promoted with both reported low-priority residual risks accepted
  by the operator.

---
signature_version: 2
task_id: HARPIA-UNINSTALL-DRY-RUN
kind: standard
status: deprecated
date: '2026-11-28'
module: legacy-archive
objective: Create a Linux-only `uninstall.sh --dry-run` prototype that plans removal
  of Harpia-owned installation artifacts from a versioned ownership manifest without
  performing any removal or changing the host.
scope_summary: Create the safe uninstall dry-run
keywords:
- a
- any
- artifacts
- changing
- create
- dry
- from
- harpia
- host
- installation
- linux
- manifest
- of
- only
- or
origin_task: null
replacement_task: .harpia/tasks/past/2026-11-28-HARPIA-UNINSTALL-CORRECTION.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: Create the safe uninstall dry-run

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `Proceed with the canonical cycle` (2026-11-28)
- Origin task: none
- Replacement task: `.harpia/tasks/current.md`

## Objective

Create a Linux-only `uninstall.sh --dry-run` prototype that plans removal of
Harpia-owned installation artifacts from a versioned ownership manifest without
performing any removal or changing the host.

## Context and approved decisions

- The implementation is being developed directly in the main worktree; no
  additional worktree is used.
- The current Harpia installer is only a non-destructive dry-run prototype.
  There is no real installation to remove and no production manifest yet.
- The uninstall prototype must therefore define and validate the manifest
  contract using deterministic fixtures, without creating a real manifest in a
  user directory.
- Ollaya is external to Harpia. The uninstaller must never remove Ollaya,
  Ollaya models, drivers, or external runtimes.
- Global configuration is preserved by default.
- Project files and harness-specific files are not owned by a global Harpia
  uninstall and must not be removed.
- All maintained content and generated documentation must be written in English.
- The implementation must preserve the existing Python architecture and use a
  thin shell adapter over testable Python logic.

## Ownership manifest contract

The prototype must validate a version-1 YAML manifest at the future managed
installation path:

```yaml
schema_version: 1
owned_paths:
  - path: runtime/.venv
    kind: directory
  - path: bin/harpia
    kind: file
    sha256: <optional-file-digest>
```

Manifest rules:

- `schema_version` must be exactly `1`.
- `owned_paths` must be a non-empty sequence of entries.
- Each `path` must be relative, normalized, and contained by the managed
  installation root.
- Absolute paths, traversal segments, empty paths, duplicate paths, and
  unsupported kinds must be rejected.
- File digests, when present, must be valid SHA-256 values.
- The manifest itself and the preserved global configuration are never removal
  targets in this dry-run.

Operator decision: the manifest filename is `manifest.yml` at the managed
installation root:

`<managed-installation-path>/manifest.yml`

## Scope and non-goals

### Included

- Add a root-level executable `uninstall.sh`.
- Support an explicit `--dry-run` mode only.
- Resolve the expected managed installation root through the existing
  `platformdirs` policy, with a dependency-safe fallback matching the installer
  prototype.
- Parse and validate the version-1 ownership manifest.
- Produce a typed removal plan containing:
  - owned entries that would be removed;
  - modified or digest-conflicting files that would be preserved;
  - invalid or unsafe entries rejected from the plan;
  - the absence of an installation manifest.
- Preserve global configuration, projects, harness directories, Ollaya, models,
  drivers, and external runtimes.
- Ensure repeated dry-runs are deterministic and side-effect-free.
- Add deterministic unit and shell tests using temporary directories and
  fixtures.
- Document that actual removal requires a future explicitly authorized task.

### Excluded

- Actual file deletion or directory removal.
- A `--purge` mode.
- Removing Ollaya, Ollaya models, GPU drivers, or system packages.
- Removing project-local `.harpia/` files.
- Removing `.opencode/`, Claude Code, Codex, or other harness files.
- Modifying shell startup files, aliases, `PATH`, or user configuration.
- Creating or writing a real installation manifest.
- Installing dependencies, starting services, or contacting Ollaya.
- Adding an MCP command, database, plugin loader, or stack catalog entry.

## Permitted files

- `uninstall.sh`
- `src/harpia/install/uninstaller.py`
- `src/harpia/install/manifest.py`
- `tests/test_uninstaller.py`
- `tests/test_uninstall_script.py`
- `README.md` only for the uninstall dry-run documentation
- `.harpia/context/**` only through the final context-reviewer handoff

Do not modify existing installer behavior, project files, harness output,
libraries, catalogs, agent definitions, skill definitions, or user/system files.

## Acceptance criteria

- [ ] `uninstall.sh --dry-run` runs on Linux without installing or requiring
      production installation state.
- [ ] The script is dependency-safe and reports an actionable prerequisite
      error if no compatible Python/`venv` interpreter can be selected.
- [ ] The manifest schema is validated exactly as defined in this task.
- [ ] Unsafe, absolute, traversal, duplicate, malformed, and unsupported
      manifest entries are rejected.
- [ ] Digest conflicts are reported and preserved, never treated as removable.
- [ ] The global configuration is preserved by default.
- [ ] Projects, harness-specific directories, Ollaya, models, drivers, and
      external runtimes never appear as removable ownership entries.
- [ ] Missing manifests are handled as a safe no-op plan.
- [ ] Repeated dry-runs produce equal plans and no filesystem changes or
      bytecode.
- [ ] Tests use isolated temporary directories and never delete real user files.
- [ ] The shell script, targeted tests, complete suite, Ruff, and mypy pass.

## Verification

- `bash -n uninstall.sh`
- `./uninstall.sh --dry-run`
- `uv run pytest tests/test_uninstaller.py tests/test_uninstall_script.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

The architect must run all declared verification commands before review. If any
command fails, apply the hard verification gate in the architect instructions:
do not launch reviewers or gates until the cause is resolved or the operator
has been informed of a pre-existing/out-of-scope failure.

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

Implementation takes place in the main worktree:

`/home/kerestes/Documentos/EmporioB2B/Emporio_git/Harpia`

The task is not parallelized because the manifest, path policy, shell adapter,
and tests share one safety boundary.

## Risks and open decisions

- The manifest contract defined here is a planning contract for the future real
  installer; it does not authorize actual installation or removal.
- A future task must define how the installer writes and upgrades this manifest.
- A future task must define explicit confirmation and apply semantics before
  any deletion behavior is implemented.

## Completion evidence

Implementation and architect verification:

- `bash -n uninstall.sh` — exit 0.
- `./uninstall.sh --dry-run` — exit 0; no manifest was present and no files
  were removed.
- `uv run pytest tests/test_uninstaller.py tests/test_uninstall_script.py` —
  exit 0; 16 passed.
- `uv run pytest` — exit 0; 51 passed.
- `uv run ruff check .` — exit 0.
- `uv run mypy` — exit 0.
- `git diff --check` — exit 0.
- No files were removed, no host configuration was changed, no packages or
  services were touched, and no external Ollaya call was made.

The operator approved `manifest.yml` as the manifest filename. The complete
declared verification suite is fresh and green. Reviewers and the selected QA
gate must inspect this evidence and must not rerun the complete suite as a
condition of review; targeted checks may use isolated temporary directories.

## Deviation report and operator disposition

### Medium — UNINST-001: Preservation boundary allows unowned harness and external paths

- **Source:** `reviewer` U-001, `reviewer-2` U2-003, and `qa-engineer`
  QA-UNINST-003; duplicate evidence unified.
- **File/line:** `src/harpia/install/uninstaller.py:23-34,166-174`.
- **Violated criterion:** Harness-specific directories and external runtimes
  must never appear as removable ownership entries.
- **Evidence:** Manifest entries such as `.cursor/settings.json` and
  `external-runtime/tool` appeared in the removable plan.
- **Cause:** Preservation uses a narrow fixed allowlist and has no conservative
  policy rejecting paths outside approved Harpia-owned namespaces.
- **Impact:** A future apply implementation could advertise removal of
  harness-specific or external runtime content.
- **Potential solution:** Define a conservative ownership namespace and reject
  every path outside approved Harpia-managed roots before classification.
- **Disposition:** Confirmed corrective finding; awaiting operator decision.

### Medium — UNINST-002: Explicit null digest bypasses validation

- **Source:** `reviewer-2` U2-001.
- **File/line:** `src/harpia/install/manifest.py:110-119`.
- **Violated criterion:** Explicit digest values must be valid SHA-256 values.
- **Evidence:** `sha256: null` was treated as omitted and a modified file was
  classified as removable.
- **Cause:** `raw_entry.get("sha256")` cannot distinguish an absent key from a
  present null value.
- **Impact:** A malformed manifest can bypass digest protection.
- **Potential solution:** Check key presence explicitly and require a valid
  64-character SHA-256 string when `sha256` is present.
- **Disposition:** Confirmed corrective finding; awaiting operator decision.

### Medium — UNINST-003: Compatible Python without PyYAML leaks a traceback

- **Source:** `reviewer-2` U2-002 and `qa-engineer` QA-UNINST-002; duplicate
  evidence unified.
- **File/line:** `uninstall.sh:15-49`; `src/harpia/install/manifest.py:10`.
- **Violated criterion:** The Linux dry-run must provide actionable
  dependency-safe behavior.
- **Evidence:** A compatible Python 3.14 environment without PyYAML exited with
  `ModuleNotFoundError: No module named 'yaml'`.
- **Cause:** The shell checks Python and `venv` but not the runtime dependency
  before importing the manifest module.
- **Impact:** A clean compatible environment fails with an unhandled traceback.
- **Potential solution:** Add an actionable dependency preflight or implement a
  dependency-free manifest parser.
- **Disposition:** Confirmed corrective finding; awaiting operator decision.

### Medium — UNINST-004: Invalid UTF-8 manifests leak `UnicodeDecodeError`

- **Source:** `reviewer-2` U2-004 and `qa-engineer` QA-UNINST-001; duplicate
  evidence unified.
- **File/line:** `src/harpia/install/manifest.py:58-72`;
  `src/harpia/install/uninstaller.py:127-141`.
- **Violated criterion:** Malformed manifests must be rejected through the
  typed manifest error boundary.
- **Evidence:** Invalid UTF-8 caused a raw `UnicodeDecodeError` and traceback
  instead of a rejected plan entry.
- **Cause:** UTF-8 decoding errors are not caught by `_read_document()`.
- **Impact:** Malformed input aborts planning with an implementation exception.
- **Potential solution:** Catch `UnicodeError` and raise `ManifestError` with an
  actionable encoding diagnostic.
- **Disposition:** Confirmed corrective finding; awaiting operator decision.

### Low — UNINST-005: Unreadable digest targets abort planning

- **Source:** `qa-engineer` QA-UNINST-004.
- **File/line:** `src/harpia/install/uninstaller.py:80-85,217`.
- **Violated criterion:** Dry-run planning must safely preserve unverifiable
  targets rather than aborting unexpectedly.
- **Evidence:** A digest target with no read permission raised raw
  `PermissionError`.
- **Cause:** Digest I/O errors are not handled.
- **Impact:** The plan aborts, although no deletion occurs.
- **Potential solution:** Catch digest `OSError` and classify the entry as
  preserved and unverifiable.
- **Disposition:** Confirmed robustness finding; awaiting operator decision.

## Operator disposition

The operator requested a corrective cycle and accepted all five findings as
correction scope. The operator additionally approved the stronger ownership
contract: SHA-256 is mandatory for every manifest file entry; an omitted or
explicit `null` digest is invalid. Directory entries do not carry digests.

The original task is not promoted. Its implementation and review history are
preserved in this archive. Duplicate findings from the independent reports
remain unified above.

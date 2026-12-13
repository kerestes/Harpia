---
signature_version: 2
task_id: HARPIA-REAL-INSTALL-REMOVAL
kind: continuation
status: deprecated
date: '2026-11-28'
module: legacy-archive
objective: Implement the real Harpia installation and removal lifecycle in two phases
  while keeping the current task active until both phases are reviewed and promoted.
  Only Phase 1 may be implemented in the current delegation. The implementer must
  stop after Phase 1 reports and verification; Phase 2 will be appended to this task
  and delegated only after the Phase 1 checkpoint is accepted.
scope_summary: Implement real installation and removal
keywords:
- '1'
- '2'
- accepted
- active
- after
- and
- appended
- are
- be
- both
- checkpoint
- current
- delegated
- delegation
- harpia
origin_task: .harpia/tasks/past/2026-11-28-HARPIA-UNINSTALL-CORRECTION.md
replacement_task: .harpia/tasks/current.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: Implement real installation and removal

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `Proceed with the canonical cycle` (2026-11-28)
- Origin task: `.harpia/tasks/past/2026-11-28-uninstall-correction.md`
- Replacement task: `.harpia/tasks/current.md`

## Objective

Implement the real Harpia installation and removal lifecycle in two phases while
keeping the current task active until both phases are reviewed and promoted.
Only Phase 1 may be implemented in the current delegation. The implementer must
stop after Phase 1 reports and verification; Phase 2 will be appended to this
task and delegated only after the Phase 1 checkpoint is accepted.

## Approved contracts and decisions

- Initial runtime support is Linux only.
- The repository-root install path is the supported source for Phase 1:
  `python -m pip install .` must install Harpia into the managed `.venv`.
  Direct remote repository installation is not included until a release/source
  URL contract is approved.
- The managed Python environment is `.venv` under the existing `platformdirs`
  managed installation path.
- Ollaya is different from Ollama and must use its own CLI/API.
- The official Ollaya Linux installer command is:

  `curl -fsSL https://ollaya.dev/install.sh | sh`

  This command is documented by Ollaya's official Quickstart and Download
  documentation. It downloads a release with SHA-256 verification, may fetch
  CUDA libraries when an NVIDIA GPU is detected, never installs GPU drivers,
  and may configure a systemd service with sufficient privileges.
- Ollaya's native decision endpoints are `/api/tags`, `/api/decide`, and
  `/api/ps`. Do not use `/api/chat` or `/api/generate`.
- Ollaya returns typed answers and no generated reasoning or output tokens.
- The installer must discover available models, let the user select the
  decider model, and verify the selected model with typed `/api/decide` data.
- Initial harness choices are OpenCode, Claude Code, and Codex. Agent
  generation remains outside this task.
- The canonical manifest is
  `<managed-installation-path>/manifest.yml`.
- The uninstall apply command must be available through both:
  - `uninstall.sh --apply` from the repository root;
  - `harpia uninstall --apply` after installation.
- Global configuration is preserved by default. Ollaya, Ollaya models, drivers,
  projects, and harness-specific files are not removed by Harpia uninstall.
- All maintained code, tests, task files, and documentation must be in English.

## Phase plan

### Phase 1 — Real installation

Implement and test only the installation side:

- validate Linux and compatible Python/`venv` prerequisites;
- create the managed `.venv`;
- install Harpia from the repository root with `python -m pip install .`;
- create the managed `harpia` command without modifying shell startup files;
- detect or configure Ollaya;
- if the user authorizes installation and Ollaya is absent, run the official
  Ollaya installer command through a controlled subprocess boundary;
- detect/report GPU capability without installing drivers;
- ask whether the decider should use CPU or GPU according to the verified
  Ollaya contract;
- discover models through `/api/tags`;
- let the user choose the decider model and verify it through `/api/decide`;
- ask for the harness and up to three harness model preferences;
- write validated global configuration without overwriting existing config;
- write `manifest.yml` with ownership paths and SHA-256 digests for files;
- support safe reruns and report conflicts;
- do not generate agents.

At the end of Phase 1, the implementer must stop. The architect will run the
complete declared verification suite, record the Phase 1 checkpoint, and wait
for the operator before delegating Phase 2.

### Phase 2 — Real removal

Phase 2 is specified now but must not be implemented in the current delegation:

- expose one shared removal use case through `uninstall.sh --apply` and
  `harpia uninstall --apply`;
- show the ownership plan and require explicit confirmation;
- remove only unchanged, manifest-owned Harpia artifacts;
- preserve modified or unverifiable files and report conflicts;
- preserve global configuration by default;
- never remove Ollaya, models, drivers, projects, or harness-specific files;
- validate every symlink component before deletion;
- remove the managed command/runtime only after the operation can report safely;
- test the complete lifecycle: install, modify an owned file, remove, and verify
  preservation.

## Scope and non-goals for the current delegation

### Included now

- Phase 1 installation behavior and tests.
- Real installer logic behind deterministic seams for package, Ollaya, GPU,
  prompt, and filesystem effects.
- Temporary isolated integration tests that exercise a real `.venv` and local
  package installation without touching the operator's environment.
- Phase 1 documentation and manifest/configuration behavior.

### Excluded now

- Phase 2 implementation or real deletion.
- Remote repository/release installation.
- Agent generation or harness file writes.
- Ollaya driver installation.
- Live Ollaya or GPU use during tests.
- Changes to `.opencode/**`, project files, or user/system configuration.
- Database, plugin loader, MCP changes, or stack catalog entries.

## Permitted files

- `install.sh`
- `src/harpia/install/**`
- `src/harpia/config/global_config.py`
- `src/harpia/adapters/cli/**` only for the approved `harpia uninstall`
  command registration needed by Phase 2 planning; do not implement Phase 2
  behavior now
- `tests/test_install_*.py`
- `tests/test_uninstall_*.py`
- `tests/test_project_config.py` only when required by the real install contract
- `templates/global/config.yml` and `templates/global/README.md` when required
  by the schema version 2 contract
- `README.md`
- `pyproject.toml` only when required to package the real entrypoint
- `.harpia/context/**` only through the final context-reviewer handoff

Do not modify archived task history, agents, skills, catalogs, `.opencode/**`,
or user/system files.

## Phase 1 acceptance criteria

- [ ] A repository-root install creates and uses the managed `.venv`.
- [ ] Harpia is installed into that `.venv` using `python -m pip install .`.
- [ ] The managed `harpia` command invokes the `.venv` interpreter directly.
- [ ] Existing global configuration is preserved and validated configuration is
      written only after the required confirmations.
- [ ] Ollaya detection/configuration uses the official CLI/API boundary and
      never invokes Ollama.
- [ ] If Ollaya installation is authorized, the exact official command is
      invoked through a controlled, testable subprocess boundary.
- [ ] No GPU driver is installed automatically.
- [ ] Model discovery uses `/api/tags`; model verification uses typed
      `/api/decide`; no chat/generate endpoint is used.
- [ ] The selected decider model, harness, and up to three model preferences are
      persisted according to validated configuration schemas.
- [ ] The manifest records only Harpia-owned paths and SHA-256 file digests.
- [ ] Rerunning installation is idempotent and reports conflicts without
      overwriting user-owned files.
- [ ] Tests use temporary homes, virtual environments, deterministic fake
      services, and subprocess seams; they do not install Ollaya or alter the
      host.
- [ ] Phase 2 is not implemented or delegated in this checkpoint.
- [ ] All Phase 1 verification commands pass.

## Verification

- `bash -n install.sh`
- `uv run pytest tests/test_install_script.py tests/test_install_flow.py tests/test_project_config.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

Additional isolated integration commands must be recorded with exact exit
codes. No test may run the official Ollaya installer, modify the operator's
home, install system packages, start services, or contact live Ollaya.

After Phase 1, the architect must run the complete suite before any review. If
implementation-caused tests fail, append the correction to this active task and
redelegate the same implementer. If a pre-existing failure occurs, stop and
inform the operator. Do not launch reviewers or gates until the Phase 1
checkpoint is green.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports are
  isolated, but they are not launched at the Phase 1 checkpoint
- Optional gates selected by the operator: `qa-engineer`
- Gate selections declined by the operator: `security-reviewer`,
  `mcp-specialist`, `catalog-curator`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after both phases, tests, and code reviews,
  before promotion
- Model-family limitation: model-family identities are not established; no
  cross-family diversity claim may be made.

## Worktree plan

Implementation takes place in the main worktree:

`/home/kerestes/Documentos/EmporioB2B/Emporio_git/Harpia`

The task is not parallelized. Phase 2 depends on the Phase 1 manifest,
configuration, runtime, and ownership behavior.

## Risks and open decisions

- The official Ollaya installer is a remote shell command; production use must
  display the command and obtain explicit user authorization before execution.
- The installer must not claim success if Ollaya installation or verification
  fails.
- Direct remote repository installation remains deferred.
- The exact Ollaya GPU-selection environment contract must be verified against
  the installed Ollaya version before applying CPU/GPU preferences.
- Phase 1 stores harness preferences in a separate `harness.yml` because the
  existing canonical `config.yml` schema forbids unknown harness fields. This
  requires operator confirmation before Phase 2.
- Phase 1 records the managed virtual environment as `.venv` at the root of the
  managed installation path, while the promoted uninstall contract currently
  permits planned ownership only under `bin/` and `runtime/`. Phase 2 must
  reconcile these paths before any real removal is implemented.
- The task remains active between phases; Phase 1 completion is a checkpoint,
  not promotion.

## Completion evidence

Both implementation phases and architect verification:

- `bash -n install.sh` — exit 0.
- `bash -n uninstall.sh` — exit 0.
- `./install.sh --dry-run` — exit 0; no installation or host changes.
- `uv run pytest tests/test_install_script.py tests/test_install_flow.py tests/test_project_config.py`
  — exit 0; 35 passed.
- `uv run pytest` — exit 0; 78 passed.
- `uv run ruff check .` — exit 0.
- `uv run mypy` — exit 0.
- `git diff --check` — exit 0.
- Isolated uninstall dry-run — exit 0; no files removed.
- No official Ollaya installer, live Ollaya request, host package
  installation, service start, or user/system modification was performed.
- No agent generation was performed.

The complete declared verification suite is fresh and green. Reviewers and the
selected QA gate must inspect this evidence and must not rerun the complete
suite as a condition of review; targeted checks may use isolated temporary
directories.

## Deviation report and operator disposition

Phase 1 checkpoint decisions are pending operator disposition:

1. Accept the separate `harness.yml` file for harness preferences.
2. Reconcile the managed `.venv` path with the uninstall ownership contract,
   preferably by placing it under `runtime/.venv`, or explicitly approve
   expanding the uninstall namespace.

## Operator-directed Phase 1 amendment

The operator decided to evolve the existing global configuration schema instead
of maintaining a separate `harness.yml`. This amendment must be handled by
append and Phase 1 implementation remediation before Phase 2:

- Define and write `schema_version: 2` in the existing `config.yml`.
- Keep decider settings, including `compute_target`, under `decider`.
- Add validated harness settings under the same document:

  ```yaml
  harness:
    name: OpenCode
    model_preferences: []
  ```

- Keep the existing `platformdirs` path and strict unknown-field rejection.
- Read legacy schema version 1 without breaking existing users; do not rewrite
  it without explicit configuration authorization.
- When migration is needed to persist harness settings, require the existing
  configuration confirmation and preserve the original on refusal/conflict.
- Stop writing new `harness.yml`. If an old `harness.yml` exists, preserve it
  and report it as an unowned legacy file; do not delete it automatically.
- Update models, templates, tests, and documentation affected by schema version
  2. This is still Phase 1; do not implement Phase 2 or launch reviews yet.

## Operator-directed versioning and phase-continuation amendment

The operator clarified that Harpia has no existing users or released
configuration to migrate. Therefore:

- Keep `schema_version: 1` in `config.yml` while adding the approved `harness`
  and `decider.compute_target` fields.
- Do not add migration code or legacy-version compatibility for this
  pre-release development task.
- Keep the ownership `manifest.yml` at `schema_version: 1`.
- Preserve strict unknown-field validation and update the current schema,
  templates, and tests directly.
- If this Phase 1 amendment and its complete verification pass, continue
  directly to Phase 2 in the same task and implementer delegation.
- Do not launch reviewers or gates until both phases are implemented and the
  complete final verification is green.

## Ordered deviation report

### High — REAL-001: Unavailable Ollaya decision is accepted as verified

- **Source:** `reviewer` OLLAYA-VERIFY-001, `reviewer-2` R2-OLL-001, and
  `qa-engineer` QA-INSTALL-001; duplicate evidence unified.
- **File/line:** `src/harpia/install/installer.py:477-488`.
- **Violated criterion:** The selected model must pass typed `/api/decide`
  verification before installation succeeds.
- **Evidence:** A typed response with `choice: unavailable` still completed
  installation and persisted `config.yml`.
- **Cause:** The code checks only the `DecisionVerification` type, not the
  semantic answer.
- **Impact:** An unusable decider can be configured as successfully installed.
- **Potential solution:** Require the explicit typed readiness answer, such as
  `choice == "ready"`, and reject unavailable responses without inferring an
  unsupported score threshold.
- **Disposition:** Confirmed blocking corrective finding; awaiting operator
  decision.

### High — REAL-002: Installer follows symlinked managed paths

- **Source:** `reviewer` INST-SYM-001, `reviewer-2` R2-INST-001/R2-INST-002,
  and `qa-engineer` QA-INSTALL-002; duplicate evidence unified.
- **File/line:** `src/harpia/install/installer.py:423-447,576-594`.
- **Violated criterion:** Installation must remain inside the managed root and
  preserve user-owned files.
- **Evidence:** A symlinked `managed/bin` caused installation to create
  `outside/harpia`; a symlinked or pre-existing `.venv` could redirect
  `pip install .` to an external runtime.
- **Cause:** Only final path components are checked; parent components and
  runtime ownership are trusted.
- **Impact:** Installation can modify files and environments outside Harpia's
  managed root.
- **Potential solution:** Reject symlinked roots and parent components, validate
  runtime ownership before reuse, and use no-follow-safe path operations.
- **Disposition:** Confirmed blocking corrective finding; awaiting operator
  decision.

### High — REAL-003: Uninstaller follows a symlinked managed root

- **Source:** `reviewer` UNINST-SYM-001 and `qa-engineer`
  QA-UNINSTALL-001; duplicate evidence unified.
- **File/line:** `src/harpia/install/uninstaller.py:100-109,120,312`.
- **Violated criterion:** Removal must remain inside the lexical managed root
  after symlink validation.
- **Evidence:** A managed-root symlink to `outside` allowed apply to remove
  `outside/bin/harpia` and `outside/manifest.yml`.
- **Cause:** `.resolve()` follows the root symlink before validation.
- **Impact:** Authorized uninstall can delete files outside the intended root.
- **Potential solution:** Reject a symlinked managed root before resolution and
  validate every path component before planning or deleting.
- **Disposition:** Confirmed blocking corrective finding; awaiting operator
  decision.

### Medium — REAL-004: Real lifecycle coverage is incomplete

- **Source:** `reviewer` VERIFY-COVERAGE-001; QA performed additional isolated
  lifecycle checks but did not establish full installed-command coverage.
- **File/line:** `tests/test_install_real.py:113-130,152-189,327-351`.
- **Violated criterion:** Tests must exercise a real temporary `.venv`,
  repository-local package installation, installed command entrypoints, and the
  complete install/modify/remove lifecycle.
- **Evidence:** Core tests use fake venv/runner/gateway seams; the required
  lifecycle coverage is not fully represented in repository tests.
- **Cause:** Tests verify orchestration calls more extensively than actual
  subprocess/package/entrypoint behavior.
- **Impact:** The green suite does not fully prove the real install/remove
  lifecycle.
- **Potential solution:** Add isolated real-venv integration tests that install
  the local package, invoke both installed entrypoints, modify an owned file,
  and verify preservation/removal.
- **Disposition:** Confirmed acceptance-coverage finding; awaiting operator
  decision.

### Medium — REAL-005: Runtime namespace and manifest contract are inconsistent

- **Source:** `reviewer-2` R2-UNINST-001.
- **File/line:** `src/harpia/install/installer.py:541-559`;
  `src/harpia/install/uninstaller.py:94-97`.
- **Violated criterion:** Install and uninstall must share the approved
  ownership contract.
- **Evidence:** Installation records root `.venv`, while the prior uninstall
  contract allowed `bin/` and `runtime/`; implementation expanded the
  uninstaller behavior without a recorded operator disposition.
- **Cause:** Phase 2 proceeded before runtime path reconciliation was recorded.
- **Impact:** The manifest/removal contract is ambiguous.
- **Potential solution:** Move the runtime to `runtime/.venv` or explicitly
  approve `.venv` as an owned namespace.
- **Disposition:** Confirmed pending decision; promotion blocked.

### Medium — REAL-006: Existing runtime conflicts are not reported

- **Source:** `reviewer-2` R2-RERUN-001.
- **File/line:** `src/harpia/install/installer.py:426-437`.
- **Violated criterion:** Reruns must report conflicts without modifying
  unverified user-owned runtime content.
- **Evidence:** Existing `.venv/bin/python` causes `pip install .` to run without
  manifest ownership validation; partial directories are reused with
  `clear=False`.
- **Cause:** Runtime conflict handling covers files but not the environment.
- **Impact:** Reruns can silently mutate an unowned runtime.
- **Potential solution:** Require a matching manifest-owned runtime or report a
  conflict and stop before pip execution.
- **Disposition:** Confirmed corrective finding; awaiting operator decision.

### Medium — REAL-007: Uninstall apply can partially delete

- **Source:** `reviewer-2` R2-UNINST-002.
- **File/line:** `src/harpia/install/uninstaller.py:310-325`.
- **Violated criterion:** Apply must report failures safely and avoid silent
  partial removal.
- **Evidence:** Multiple deletions occur without exception handling; a later
  filesystem error can leave earlier artifacts deleted.
- **Cause:** No complete preflight, partial-result reporting, or rollback
  strategy exists.
- **Impact:** Installation can be left partially removed.
- **Potential solution:** Preflight targets, catch/report failures, and record
  partial results explicitly.
- **Disposition:** Confirmed safety finding; awaiting operator decision.

### Low — REAL-008: Existing invalid config can be conflict-free

- **Source:** `reviewer-2` R2-CONFIG-001.
- **File/line:** `src/harpia/install/installer.py:317-374,596-610`.
- **Violated criterion:** Existing schema-version-1 configuration must be
  completely validated.
- **Evidence:** Invalid `keep_alive` content can pass partial validation and
  remain without a conflict.
- **Cause:** Existing configuration validation does not cover all canonical
  `GlobalConfig` fields.
- **Impact:** Installation can report success with invalid persisted config.
- **Potential solution:** Reuse `load_global_config()` or an equivalent complete
  validator and report invalid existing config.
- **Disposition:** Confirmed corrective finding; awaiting operator decision.

### Low — REAL-009: Identical user file mode can change silently

- **Source:** `reviewer-2` R2-RERUN-002.
- **File/line:** `src/harpia/install/installer.py:446-448,576-594`.
- **Violated criterion:** Reruns must not modify user-owned files or metadata.
- **Evidence:** Byte-identical pre-existing `bin/harpia` is treated as owned and
  then chmodded to `0755`.
- **Cause:** Byte equality is treated as ownership and mode changes are not
  checked.
- **Impact:** User file metadata can change without a conflict.
- **Potential solution:** Chmod only newly created files or verify manifest
  ownership before changing metadata.
- **Disposition:** Confirmed corrective finding; awaiting operator decision.

`reviewer-2` reported no additional findings beyond those consolidated above.

## Operator disposition

The operator requested a focused corrective cycle for all findings in this
report. The task is not promoted because it contains unresolved High and Medium
blocking findings. Its implementation and review history are preserved in this
archive.

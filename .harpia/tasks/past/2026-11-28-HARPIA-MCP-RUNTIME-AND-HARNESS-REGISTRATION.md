---
signature_version: 2
task_id: HARPIA-MCP-RUNTIME-AND-HARNESS-REGISTRATION
kind: continuation
status: deprecated
date: '2026-11-28'
module: legacy-archive
objective: Extend the Linux installation and removal lifecycle so a clean Harpia installation
  exposes both the terminal command and the stdio MCP server, and registers the Harpia
  MCP server safely in supported harnesses without overwriting unrelated user configuration.
scope_summary: MCP runtime and harness registration
keywords:
- a
- and
- both
- clean
- command
- configuration
- exposes
- extend
- harness
- harnesses
- harpia
- in
- installation
- lifecycle
- linux
origin_task: .harpia/tasks/future/001-mcp-runtime-and-harness-registration.md
replacement_task: .harpia/tasks/past/2026-11-28-HARPIA-MCP-RUNTIME-CORRECTION.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: MCP runtime and harness registration

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `Proceed with the canonical cycle` — operator authorization on 2026-11-28
- Origin task: `.harpia/tasks/future/001-mcp-runtime-and-harness-registration.md`
- Replacement task: `.harpia/tasks/current.md` — MCP runtime correction

The operator explicitly narrowed this task to a fresh, newly implemented
contract. No compatibility or migration behavior for pre-existing Harpia
installations, legacy launcher formats, or legacy MCP registration records is
required.

## Objective

Extend the Linux installation and removal lifecycle so a clean Harpia
installation exposes both the terminal command and the stdio MCP server, and
registers the Harpia MCP server safely in supported harnesses without
overwriting unrelated user configuration.

The resulting runtime must support this process:

```text
install.sh --apply
  -> Python installer
  -> managed virtual environment
  -> harpia launcher
  -> harpia-mcp launcher
  -> harness MCP registration
  -> ownership record
```

and:

```text
uninstall.sh --apply
  -> Python uninstaller
  -> ownership verification
  -> remove unchanged Harpia-owned launchers
  -> remove unchanged Harpia-owned MCP entries
  -> preserve conflicts and unrelated configuration
```

## Context and approved decisions

- `install.sh` and `uninstall.sh` remain thin Linux bootstrap adapters.
- Installer and uninstaller behavior belongs primarily in Python.
- The existing managed command invokes the managed virtual-environment
  interpreter directly; `harpia-mcp` must use the same pattern.
- The package already declares `harpia-mcp` as a Python entrypoint, but the
  managed and user-local launchers are not yet created.
- The existing ownership manifest currently covers `bin/harpia` and the exact
  user-local `harpia` launcher.
- The new task must cover the corresponding `harpia-mcp` paths and MCP
  registration ownership.
- MCP registration is global per user and harness, not repeated for every
  project.
- The supported harnesses for this task are OpenCode, Codex, and Claude Code.
- Harness-specific configuration belongs behind adapters and must not leak
  into the installer core.
- The operator accepted all proposed optional gates:
  `mcp-specialist`, `security-reviewer`, and `qa-engineer`.
- The operator explicitly declined the need to support a pre-installed or
  legacy environment for this task; fresh-install behavior is the contract.

Relevant context:

- `.harpia/context/architecture.md`
- `.harpia/context/current_state.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.harpia/tasks/future/000-project-bootstrap-roadmap.md`
- `.harpia/tasks/future/001-mcp-runtime-and-harness-registration.md`

## Scope and non-goals

### Included

- Generate `<managed-root>/bin/harpia-mcp`.
- Generate `$HOME/.local/bin/harpia-mcp` only when the exact path is safe and
  unoccupied, using the same bounded external-launcher policy as `harpia`.
- Record both new launcher paths with SHA-256 ownership evidence.
- Add harness adapter boundaries for OpenCode, Codex, and Claude Code.
- Register the local stdio server named `harpia` through each supported
  harness's documented configuration mechanism.
- Make registration idempotent when the exact Harpia definition already
  exists.
- Preserve unrelated MCP servers and unrelated harness settings.
- Report unavailable harness tools, registration conflicts, and partial
  registration outcomes without claiming full success.
- Record enough ownership information to remove only unchanged Harpia-created
  MCP entries during uninstall.
- Remove unchanged Harpia-owned `harpia-mcp` launchers and registrations.
- Preserve modified, conflicting, unowned, unreadable, or unverifiable
  launcher and harness targets.
- Add deterministic tests for clean installation, registration, conflicts,
  ownership, uninstall, and partial outcomes.

### Excluded

- `harpia init`.
- Project registration and project-local configuration.
- The canonical planner agent.
- Stack catalog definitions and stack templates.
- `decide_stack` and `implement_stack` MCP tools.
- Any decider, Ollaya, scaffolding, or harness project-agent behavior.
- Project-local `.opencode`, `.codex`, or Claude Code planner files.
- Migration or compatibility with pre-existing Harpia manifests, launchers,
  or registration records.
- Removal of arbitrary user harness configuration.
- Shell startup-file changes.
- A database, plugin runtime, generic command manifest, or event bus.

## Approved contracts

### Launcher contract

Both managed launchers must be direct POSIX shell wrappers that use `exec`,
quote the absolute managed interpreter path, preserve the caller's arguments,
and invoke the correct Python entrypoint:

- `harpia` -> `harpia.adapters.cli.app:main`
- `harpia-mcp` -> `harpia.adapters.mcp.server:main`

The MCP launcher must not emit diagnostics to stdout. The MCP server owns
stdio protocol output; diagnostics belong on stderr.

### Harness registration contract

The canonical logical registration is a local stdio MCP server with the name
`harpia` and a command that starts `harpia-mcp`. The adapter owns translation
to the harness-specific representation:

- OpenCode V2 uses its documented `mcp.servers` local-server contract.
- Codex uses its documented `mcp_servers.<name>` TOML contract.
- Claude Code uses its documented stdio MCP server and user scope contract.

Adapters must invoke harness CLIs through structured argv when an official CLI
operation is used. They must not construct shell command strings or use shell
interpolation.

The installer must treat a missing harness executable as a harness-specific
registration result, not as permission to corrupt or fabricate configuration.
The final user-visible policy for skipped versus failed registration must be
represented in typed installer results and tests.

### Ownership contract

The installation must persist a normalized ownership record for every
successful MCP registration. The record must identify at least the harness,
scope, server name, and canonical registration definition or digest required
to prove unchanged ownership later.

The uninstaller may remove an MCP entry only when the current adapter-observed
entry exactly matches the recorded Harpia-owned definition. If the entry was
modified, replaced, unreadable, or cannot be verified, it must be preserved
and reported.

The implementation may introduce the new manifest/ownership representation
needed by this task. It does not need to parse or migrate the previous
representation.

### Partial-result contract

Installation and removal results must distinguish completed, skipped,
conflicting, preserved, failed, and remaining targets. A failure in one
harness must not silently claim that all harness registrations succeeded.

## Permitted files

- `install.sh`
- `uninstall.sh`
- `pyproject.toml`, only for entrypoint or package-data changes required by
  this task
- `src/harpia/install/**`
- `src/harpia/adapters/harness/**`
- `tests/test_install_real.py`
- `tests/test_uninstaller.py`
- `tests/test_install_script.py`
- `tests/test_uninstall_script.py`
- `tests/test_mcp_server.py`, only for launcher/MCP transport coverage required
  by this task
- new tests dedicated to harness adapters and integration ownership

Do not modify `.harpia/tasks/future/**`, project application templates,
catalogs, planner content, or engine/decider/scaffolding implementation.

## Acceptance criteria

- [ ] A clean Linux `--apply` installation creates a working managed
      `bin/harpia-mcp` wrapper that invokes the managed Python MCP entrypoint.
- [ ] When safe, installation creates the exact user-local
      `$HOME/.local/bin/harpia-mcp` wrapper; occupied, modified, symlinked, or
      unverifiable paths are preserved and reported.
- [ ] The ownership record contains valid SHA-256 evidence for every new file
      entry and valid registration ownership evidence for every successful
      harness registration.
- [ ] OpenCode, Codex, and Claude Code adapters translate the same logical
      Harpia MCP registration into their documented local stdio contracts.
- [ ] Registration is idempotent for an unchanged existing Harpia definition.
- [ ] Unrelated MCP servers and unrelated harness configuration remain
      unchanged.
- [ ] A conflicting Harpia entry is never overwritten silently.
- [ ] Harness registration uses structured subprocess arguments and never an
      implicit shell.
- [ ] MCP stdout remains protocol-safe; installer diagnostics do not corrupt
      stdio MCP traffic.
- [ ] Uninstall removes only unchanged, ownership-proven Harpia `harpia-mcp`
      launchers and registration entries.
- [ ] Uninstall preserves modified, conflicting, unowned, unreadable, or
      unverifiable targets and reports each disposition.
- [ ] Partial install and uninstall results identify completed, skipped,
      preserved, failed, and remaining targets.
- [ ] Repeated clean-contract installation and removal behave deterministically.
- [ ] The declared verification commands pass before review is launched.

## Verification

Run these exact commands from the repository root and record exit codes,
warnings, and limitations:

```bash
uv run pytest tests/test_install_real.py tests/test_uninstaller.py tests/test_install_script.py tests/test_uninstall_script.py tests/test_mcp_server.py
uv run pytest
uv run ruff check .
uv run mypy
```

The architect must not launch reviewers or optional gates while any declared
verification command is failing. This is a hard verification gate, including
for failures that appear unrelated to the task.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator:
  `mcp-specialist`, `security-reviewer`, `qa-engineer`
- Gate selections declined by the operator: none
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
this task before acting.

## Worktree plan

Not parallelized. The task has overlapping ownership across installer,
uninstaller, manifest, harness adapters, and integration tests. The named
implementer works in the current task context. No other agent may modify the
task whitelist.

## Risks and open decisions

- Harness CLIs may expose different add/list/get/remove capabilities. Each
  adapter must keep those differences local and must not weaken ownership
  verification.
- OpenCode configuration may contain JSONC comments or precedence layers.
  The adapter must preserve unrelated configuration or refuse unsafe mutation.
- A globally registered server can be visible outside Harpia projects. This
  task must not add project discovery or project authorization; the future
  project/MCP task owns that behavior.
- The exact normalized representation used for registration ownership must be
  stable within this new contract and covered by tests.
- The behavior for a harness executable that is not installed must be explicit
  in the typed result and user-facing report; do not silently treat it as
  successful registration.
- No compatibility or migration behavior for pre-existing installations is
  required by operator decision.

## Completion evidence

Architect verification after the implementer stopped:

- `uv run pytest tests/test_install_real.py tests/test_uninstaller.py tests/test_install_script.py tests/test_uninstall_script.py tests/test_mcp_server.py`
  — exit code 0; 85 passed; no warnings reported.
- `uv run pytest`
  — exit code 0; 129 passed; no warnings reported.
- `uv run ruff check .`
  — exit code 0; all checks passed.
- `uv run mypy`
  — exit code 0; no issues found in 38 source files.
- `git diff --check`
  — exit code 0.

Limitations:

- Real OpenCode, Codex, and Claude Code CLIs were not invoked. Harness adapter
  behavior is covered by deterministic filesystem fixtures and mocked
  availability.
- No application behavior is promoted by these commands alone; independent
  review and operator disposition remain required.

Implementation report: received from `python-implementer`; the architect
verified the repository and reran the declared commands independently.
Reviewer reports, gate reports, and the final context-reviewer handoff remain
pending.

## Deviation report and operator disposition

The architect consolidated the independent reports from `reviewer`,
`reviewer-2`, `mcp-specialist`, `security-reviewer`, and `qa-engineer`.
Duplicate reports were unified while retaining their source identifiers.
No Critical finding was confirmed.

Model-family limitation: the reports do not establish that the independent
reviewers and implementer used distinct model families. The architect makes no
cross-family diversity claim.

### High

#### HARPIA-HIGH-001 — External MCP launcher cannot be uninstalled

- **Source:** `reviewer` MCP-REV-001; `reviewer-2` R2-001;
  `mcp-specialist` MCP-UNINSTALL-001; `qa-engineer` HARPIA-QA-001
- **File and line:** `src/harpia/install/uninstaller.py:235-246`;
  `src/harpia/install/manifest.py:149-153`
- **Violated criterion:** Uninstall must remove unchanged,
  ownership-proven `harpia-mcp` launchers and accurately report remaining
  targets.
- **Evidence:** The manifest parser and installer accept and record
  `$HOME/.local/bin/harpia-mcp`, but uninstall planning compares external
  entries only with `external_launcher_path()` for `harpia`.
- **Cause:** `external_mcp_launcher_path()` was not included in the
  uninstaller's bounded external-path validation.
- **Impact:** A clean uninstall preserves an unchanged external MCP launcher
  and can leave the ownership manifest behind.
- **Potential solution:** Accept both bounded external launcher paths in
  planning and add a complete install/remove regression test.
- **Disposition:** Confirmed deviation; promotion blocked pending operator
  disposition.

#### HARPIA-HIGH-002 — Generated launchers do not preserve the first argument

- **Source:** `mcp-specialist` MCP-LAUNCHER-001
- **File and line:** `src/harpia/install/installer.py:673-680`
- **Violated criterion:** Managed launchers must preserve caller arguments.
- **Evidence:** The wrapper invokes Python with `-c '...' "$@"` without a
  synthetic `argv[0]`; Python treats the first caller argument as
  `sys.argv[0]`, so the CLI parser can lose the first option or subcommand.
- **Cause:** The generated command lacks a fixed program-name argument before
  the caller arguments.
- **Impact:** `harpia --version`, subcommands, and MCP launcher arguments are
  not reliably forwarded.
- **Potential solution:** Add a fixed `argv[0]` such as `harpia` or
  `harpia-mcp` before `"$@"`, with argument-forwarding tests for both
  launchers.
- **Disposition:** Confirmed deviation; promotion blocked pending operator
  disposition.

#### HARPIA-HIGH-003 — Successful registrations can lose ownership evidence

- **Source:** `reviewer` MCP-REV-002 and MCP-REV-003;
  `reviewer-2` R2-003; `mcp-specialist` MCP-OWNERSHIP-001;
  `qa-engineer` HARPIA-QA-002
- **File and line:** `src/harpia/install/installer.py:1227-1257`,
  `src/harpia/install/installer.py:1349-1371`,
  `src/harpia/install/installer.py:1407-1427`
- **Violated criterion:** Every successful registration must have verifiable
  ownership evidence, and repeated installation must remain deterministic.
- **Evidence:** Registration can succeed while manifest persistence fails or
  refuses a changed manifest. Existing registration ownership is not retained
  when a later attempt is skipped, conflicting, preserved, or unavailable.
- **Cause:** Manifest persistence is not transactional with registration, and
  the new manifest is reconstructed only from current `owned` results.
- **Impact:** The harness may contain a successful Harpia registration that
  uninstall cannot prove or remove; partial retries can permanently orphan
  registrations.
- **Potential solution:** Update only a validated Harpia-owned manifest,
  retain prior ownership across non-destructive outcomes, and fail or roll
  back registration when ownership persistence cannot complete.
- **Disposition:** Confirmed deviation; promotion blocked pending operator
  disposition.

#### HARPIA-HIGH-004 — Codex removal can delete unrelated configuration

- **Source:** `reviewer-2` R2-002
- **File and line:** `src/harpia/adapters/harness/codex.py:189-205`
- **Violated criterion:** Uninstall must preserve unrelated harness
  configuration.
- **Evidence:** When a following TOML table header contains a comment, the
  table boundary parser can fail to recognize it and remove the remaining
  configuration after the Harpia table.
- **Cause:** TOML table boundary detection is not comment-aware.
- **Impact:** Uninstall can delete unrelated Codex settings and servers.
- **Potential solution:** Implement comment-aware boundary parsing, use a safe
  structured writer, or refuse removal when the table cannot be located
  uniquely; add comments and array-table regression fixtures.
- **Disposition:** Confirmed deviation; promotion blocked pending operator
  disposition.

#### HARPIA-HIGH-005 — Partial uninstall can leave broken MCP registrations

- **Source:** `security-reviewer` SEC-004
- **File and line:** `src/harpia/install/uninstaller.py:443-476`,
  `src/harpia/install/uninstaller.py:478-506`
- **Violated criterion:** Partial uninstall must avoid unsafe side effects and
  clearly preserve remaining usable state.
- **Evidence:** Managed and external launchers are removed before MCP
  registrations. If registration removal later fails, harnesses retain a
  registration that points to a deleted launcher.
- **Cause:** Removal ordering has no rollback or compensation.
- **Impact:** A failed partial uninstall can leave broken global MCP entries.
- **Potential solution:** Remove registrations before launchers, or retain
  launchers until registration removal succeeds and provide rollback on
  failure.
- **Disposition:** Confirmed deviation; promotion blocked pending operator
  disposition.

#### HARPIA-HIGH-006 — Harness configuration mutation has path-based race windows

- **Source:** `security-reviewer` SEC-002 and SEC-003
- **File and line:** `src/harpia/adapters/harness/base.py:41-48`,
  `src/harpia/adapters/harness/base.py:126-132`,
  `src/harpia/adapters/harness/opencode.py:122-157`,
  equivalent adapter removal paths
- **Violated criterion:** Harness configuration must be preserved and mutation
  must remain confined to the intended target.
- **Evidence:** Symlink checks and ownership observations are followed by
  ordinary path-based reads and writes without descriptor-relative no-follow
  guarantees or an immediate revalidation before deletion.
- **Cause:** The adapters use check-then-mutate filesystem operations.
- **Impact:** Concurrent local mutation can redirect a write or cause removal
  of a replacement entry.
- **Potential solution:** Add descriptor-relative no-follow operations or
  atomic compare-and-replace with inode/content revalidation.
- **Disposition:** Confirmed deviation. Existing project context accepts
  analogous local TOCTOU risks, but this new harness-config scope requires an
  explicit operator decision; promotion is blocked pending disposition.

### Medium

#### HARPIA-MEDIUM-001 — Manifest registration ownership is not restricted to Harpia's canonical entry

- **Source:** `security-reviewer` SEC-001
- **File and line:** `src/harpia/install/manifest.py:201-241`,
  `src/harpia/install/uninstaller.py:367-405`
- **Violated criterion:** Uninstall must remove only ownership-proven Harpia
  registrations and preserve unrelated MCP entries.
- **Evidence:** A crafted manifest can declare an arbitrary harness, scope,
  name, and definition whose digest is internally consistent; uninstall then
  observes and removes that entry.
- **Cause:** The digest proves definition consistency but not canonical Harpia
  identity or adapter ownership.
- **Impact:** A malicious or malformed manifest could authorize deletion of an
  unrelated MCP registration.
- **Potential solution:** Require supported harness, user scope, server name
  `harpia`, and the adapter-generated definition for the managed
  `harpia-mcp` command.
- **Disposition:** Confirmed deviation; promotion blocked pending disposition.

#### HARPIA-MEDIUM-002 — OpenCode dual configuration layers can hide conflicts

- **Source:** `reviewer` MCP-REV-004
- **File and line:** `src/harpia/adapters/harness/opencode.py:23-28`,
  `src/harpia/adapters/harness/opencode.py:68-90`
- **Violated criterion:** OpenCode registration must preserve effective
  configuration or refuse unsafe mutation.
- **Evidence:** When both `opencode.json` and `opencode.jsonc` exist, the
  adapter selects one without inspecting the other. A conflicting definition
  in the other layer can remain effective while registration reports success.
- **Cause:** The adapter does not model OpenCode configuration precedence.
- **Impact:** Harpia can report a successful registration while OpenCode
  continues using a different server definition.
- **Potential solution:** Detect both files and either apply documented
  precedence deliberately or return a preserved/conflicting result.
- **Disposition:** Confirmed deviation; promotion blocked pending disposition.

#### HARPIA-MEDIUM-003 — Malformed registration definitions can crash uninstall planning

- **Source:** `reviewer` MCP-REV-005; `reviewer-2` R2-005;
  `security-reviewer` SEC-007; `qa-engineer` HARPIA-QA-003
- **File and line:** `src/harpia/install/manifest.py:222-233`,
  `src/harpia/install/manifest.py:317-321`,
  `src/harpia/install/uninstaller.py:208-222`
- **Violated criterion:** Invalid, unreadable, or unverifiable ownership data
  must be preserved and reported safely.
- **Evidence:** YAML values such as timestamps or sets can reach
  `registration_digest()`, which raises a raw serialization `TypeError`.
- **Cause:** Registration definitions are not recursively constrained to
  JSON-compatible values, and digest errors are not normalized to
  `ManifestError`.
- **Impact:** Uninstall planning can terminate with a traceback instead of
  producing a safe preservation result.
- **Potential solution:** Validate JSON-compatible mappings recursively and
  convert serialization failures into rejected manifest entries.
- **Disposition:** Confirmed deviation; promotion blocked pending disposition.

#### HARPIA-MEDIUM-004 — Partial uninstall results omit remaining registrations

- **Source:** `reviewer-2` R2-004
- **File and line:** `src/harpia/install/uninstaller.py:447-475`
- **Violated criterion:** Partial uninstall results must identify completed,
  failed, and remaining targets.
- **Evidence:** Early returns from filesystem deletion failure do not populate
  `remaining_registrations`, even though registration removal has not begun.
- **Cause:** Failure paths report filesystem targets only.
- **Impact:** Typed and user-visible results incompletely describe remaining MCP
  registrations.
- **Potential solution:** Populate all not-yet-attempted registration identifiers
  in every early-return path.
- **Disposition:** Confirmed deviation; promotion blocked pending disposition.

### Low

#### HARPIA-LOW-001 — Special-file targets can block installation or registration

- **Source:** `security-reviewer` SEC-005
- **File and line:** `src/harpia/install/installer.py:1415-1422`,
  `src/harpia/adapters/harness/base.py:104-123`
- **Violated criterion:** Occupied or unverifiable targets must be preserved
  and reported without hanging.
- **Evidence:** Existing non-symlink special files can be passed to
  `read_bytes()` or `read_text()` before their file type is rejected.
- **Cause:** The implementation checks symlinks but not regular-file type before
  reading.
- **Impact:** A FIFO or other special file can block installation or
  registration.
- **Potential solution:** Use `lstat()` and accept only regular files or
  absent paths; reject devices, FIFOs, sockets, and other special files.
- **Disposition:** Confirmed deviation; pending operator decision.

#### HARPIA-LOW-002 — Post-write digest failure can orphan a launcher

- **Source:** `security-reviewer` SEC-006
- **File and line:** `src/harpia/install/installer.py:1289-1348`
- **Violated criterion:** Every new file entry must have valid SHA-256
  ownership evidence.
- **Evidence:** A digest-read failure is converted to `None`, the path is
  omitted from the manifest, and installation can still succeed.
- **Cause:** Post-write ownership verification is best-effort instead of
  transactional.
- **Impact:** A created launcher can become unowned and remain after uninstall.
- **Potential solution:** Fail installation or report a conflict when
  post-write digest verification fails.
- **Disposition:** Confirmed deviation; pending operator decision. This overlaps
  an accepted residual risk in the existing project context but violates this
  task's explicit ownership criterion.

### Informational

#### HARPIA-INFORMATIONAL-001 — Real harness CLIs were not exercised

- **Source:** `reviewer`, `reviewer-2`, `mcp-specialist`, `qa-engineer`
- **File and line:** `tests/test_harness_adapters.py`; task verification
  evidence
- **Violated criterion:** None; this is a verification limitation, not a
  confirmed implementation defect.
- **Evidence:** Tests use deterministic filesystem fixtures and mocked
  executable availability; OpenCode, Codex, and Claude Code CLIs were not
  invoked.
- **Cause:** The current environment does not provide fresh real-harness
  interoperability evidence.
- **Impact:** Installed-version CLI behavior remains unverified.
- **Potential solution:** Add isolated real-CLI checks when those executables
  are available, without claiming this fixture evidence is equivalent.
- **Disposition:** Environment limitation; retain in completion evidence.

#### HARPIA-INFORMATIONAL-002 — Project context still describes the pre-registration architecture

- **Source:** `reviewer` MCP-REV-006
- **File and line:** `.harpia/context/current_state.md:63-83`,
  `.harpia/context/architecture.md:47-63`,
  `.harpia/context/modules.md:8-12`
- **Violated criterion:** None for the implementation acceptance criteria; this
  is a required context-maintenance observation.
- **Evidence:** Context still says harness registration and the MCP project
  integration are not implemented.
- **Cause:** Context handoff has not yet occurred.
- **Impact:** Future planning may rely on stale factual descriptions.
- **Potential solution:** Let the required `context-reviewer` update only
  affected `.harpia/context/**` after operator disposition.
- **Disposition:** Pending final context-reviewer handoff; not a correction
  request by itself.

## Consolidation notes

- The external-launcher, ownership-persistence, and malformed-manifest reports
  were confirmed independently by multiple reviewers and consolidated above.
- The reports did not identify a Critical finding.
- No finding was rejected as unsupported.
- No corrective change has been applied automatically.

## Operator disposition

Pending. The architect must wait for the operator to approve, approve with
accepted residual findings, or request a correction-only cycle. Promotion and
the final context-reviewer handoff are blocked until that decision.

## Corrective-cycle disposition

On 2026-11-28, the operator requested a corrective cycle for the confirmed
High, Medium, and Low findings in this report. The findings are accepted into
the correction scope; the Informational observations remain verification and
context-maintenance notes rather than implementation requirements.

This task is deprecated without rewriting its implementation or review
history. The replacement task groups the accepted findings into logical
correction axes and retains every source finding as an individual acceptance
check.

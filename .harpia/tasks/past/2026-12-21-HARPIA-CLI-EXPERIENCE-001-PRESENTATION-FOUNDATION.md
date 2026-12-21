---
signature_version: 2
task_id: HARPIA-CLI-EXPERIENCE-001-PRESENTATION-FOUNDATION
kind: standard
status: promoted
date: '2026-12-21'
module: cli
objective: Add rich as a direct dependency and build the shared presentation foundation
  and standard for Harpia CLI output.
scope_summary: Pinned rich dependency, shared presenter module with console factory,
  state colors, findings and reviewer-slot rendering, unit tests, and a documented
  presentation standard; no command output changes yet.
keywords:
- cli
- design-standard
- presentation
- rich
- terminal
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: 'Card 001 of the cli-experience-evolution trail: rich==15.0.0 as a
  direct pinned dependency; shared CLI presentation foundation (console factory, approved
  palette, section/finding/reviewer-slot renderers, emit_json JSON-path helper) with
  23 focused tests; presentation standard documented in .harpia/context/design.md
  with its index catalog entry; no command output changed (presenter not yet wired;
  card 002 wires status/doctor). Operator-authorized amendment remediated pre-existing
  repo-wide static debt (42 ruff + 20 mypy errors to zero) and fixed two latent HarnessSettings.name
  defects in list_agents/materialize_agent via the shared selected_project_harness
  contract, with four regression tests. Theme A (FORCE_COLOR non-TTY styling leak)
  corrected directly by the architect under a recorded operator-bypass: build_console
  derives force_terminal from the real stream TTY status, pinned as the card-002 contract.
  Themes B (emit_json self-referential test evidence) and C (legacy name-bearing doubles
  in test_agent_materialization/test_flexible_stack_phase2) accepted as recorded residual
  findings. Independent review: cli-reviewer gate 1 finding (Theme A, corrected),
  reviewer 2 findings, reviewer-2 3 findings; consolidated System One advisory analysis
  unavailable (finding_malformed), participant front-matter reviews recorded.'
verification_summary: 'Pre-amendment suite: 2040 passed (2 pre-existing FastMCP warnings).
  Post-amendment architect full-suite hard gate: uv run pytest -q exit 0, 2040 passed,
  2 warnings (19:37); uv run ruff check . exit 0; uv run mypy exit 0 (138 files);
  git diff --check clean. Invariance probes (HEAD baseline via git stash vs task state):
  status --json and doctor --json byte-identical, exit codes identical (0/0/0), --version
  string identical (0.1.2). Theme A correction (post-suite, operator-scoped): RED
  2 failed/21 passed pre-fix; GREEN uv run pytest -q tests/test_cli_presentation.py
  tests/test_cli_layout.py -> 26 passed; ruff and mypy clean on changed files; smoke
  probes --version and status --json exit 0. Per explicit operator instruction the
  complete suite was NOT rerun after the Theme A correction; the 2040-passed result
  is not claimed for the final code. Context handoff validated: design.md created;
  index/current_state/modules/decisions updated; diff within .harpia/context/** only.'
source_path: .harpia/tasks/future/cli-experience-evolution/001-presentation-foundation.md
---

## Plan objectives

- OBJ-001: rich is a direct pinned dependency resolving in the managed venv.
- OBJ-002: A shared presenter module under `src/harpia/adapters/cli/shared/` provides a TTY/NO_COLOR-aware console factory, state colors, section/finding/reviewer-slot renderers, and JSON-path helpers.
- OBJ-003: Focused unit tests prove no styling off-TTY or under `NO_COLOR`, severity mapping/order, and table structure.
- OBJ-004: The presentation standard (palette, section naming, invariants) is documented for the context handoff and operator approval; no existing command output changes.

## Lifecycle events

```yaml
events:
- type: operator-bypass
  authorized_at: "2026-12-21"
  authorized_by: operator
  scope: "Direct architect correction of the Theme A FORCE_COLOR clamp in src/harpia/adapters/cli/shared/presentation.py and its focused tests, outside the canonical cycle; promotion with context-reviewer handoff"
  skipped_stages:
    - implementer-delegation
    - full-suite-rerun
    - independent-reviewer-rereview
    - gate-rerun
    - pre-review-correction-loop
  reason: "Operator instruction 2026-12-21: the fix is ~10 lines and already identified; the architect corrects it directly, runs only the specific tests (not the complete suite), then promotes with the context-reviewer"
```

## Status and authorization

- Status: active
- Type: standard
- Authorization: Operator authorized the canonical development cycle for card 001 on 2026-12-21 ("perfeito, pode iniciar o ciclo canonico de dev"), approving the proposal: palette (green/blue/yellow/red, bold titles, dim labels), section naming, module name `shared/presentation.py`, and implementer `backend-developer`.
- Origin task: none
- Replacement task: none

## Objective

Add `rich` as a direct pinned dependency and build the shared presentation foundation and standard for Harpia CLI output, without changing any command output yet.

## Context and approved decisions

- Future card: `.harpia/tasks/future/cli-experience-evolution/001-presentation-foundation.md` (operator judgment 2026-12-20: `key: {json}` output is catastrophic; design discussion option A: rich-based shared presenter, first applied to status/doctor in card 002).
- `rich` 15.0.0 is present in `uv.lock` (transitive via fastmcp -> rich-rst) and installed in `.venv`; pinning `rich==15.0.0` matches the current resolution.
- Inherited invariants: `--json` output, exit codes, and `--version` stay unchanged; adapter modules stay within the 450-line budget enforced by `tests/test_cli_layout.py`.
- Existing `src/harpia/adapters/cli/shared/coordination_presenter.py` is untouched by this card.
- `.harpia/context/design.md` is a catalog candidate ("Not created") and is created through this cycle's context handoff with operator approval, not by the implementer.
- Approved proposal details (2026-12-21): palette uses basic rich style names only (green ok/success, blue info, yellow warning, red error, bold section titles, dim labels); section naming mirrors diagnostics result keys with human labels (Version, Installation, Global configuration, Project, Coordination index, Reviewers, Reconciliation, Findings, Developer setup); reviewer table columns Agent | Model | Source | Materialized status.

## Scope and non-goals

### Included

- `rich==15.0.0` exact pin in `[project].dependencies`.
- New shared presentation module `src/harpia/adapters/cli/shared/presentation.py` with:
  - console factory honoring TTY detection, `NO_COLOR`, and non-interactive contexts (injectable file/force_terminal for tests; `highlight=False`);
  - state color mapping (ok/success, informational, warning, error);
  - renderers for labeled sections, findings ordered by severity, and the reviewer slot table;
  - a helper keeping `--json` paths byte-identical.
- Focused tests, candidate `tests/test_cli_presentation.py`.
- Presentation standard content prepared for the context handoff (`design.md` creation and index catalog entry happen in the context-reviewer pass).
- `uv.lock` refresh limited to promoting `rich` to a direct dependency: a mechanical consequence of the permitted `pyproject.toml` change, anticipated by the operator-approved proposal (2026-12-21); no other packaging change is authorized.

### Excluded

- Any change to command output rendering (card 002).
- Non-interactive prompt/exit contracts (card 003).
- MCP adapter presentation.
- Branding banner (card 005).
- Changes to `shared/coordination_presenter.py`.

## Permitted files

- `pyproject.toml`
- `src/harpia/adapters/cli/shared/presentation.py` (new)
- `tests/test_cli_presentation.py` (new, focused)
- `.harpia/context/design.md` and `.harpia/context/index.md` catalog entry (context handoff only, not implementer)

## Acceptance criteria

- [ ] `rich` is a direct pinned dependency (`rich==15.0.0`) and resolves in the managed venv.
- [ ] The shared presenter renders a section, a finding list, and a reviewer-slot table per the documented standard.
- [ ] No styling is emitted when stdout is not a TTY or `NO_COLOR` is set.
- [ ] No existing command output changes; `--json`, exit codes, and `--version` are byte-identical.
- [ ] `tests/test_cli_layout.py` still passes (module budget).
- [ ] The presentation standard (palette, section naming, invariants) is documented for the context handoff with its invariants.
- [ ] The task-declared complete suite and static checks pass.

## Verification

### Implementer task-perimeter tests

- `uv run pytest -q tests/test_cli_presentation.py tests/test_cli_layout.py` — new presenter tests plus the layout budget; expected all pass.
- `uv run ruff check src/harpia/adapters/cli/shared/presentation.py tests/test_cli_presentation.py` — expected clean.
- TDD: tests written first (Red), then implementation (Green).

### Architect full-suite gate

- `uv run pytest -q` — complete suite, expected all pass.
- Architect records command, exit code, warnings, duration, limitations.

### Other checks

- `uv run ruff check .` (architect, after full suite) — expected clean.
- `uv run mypy` (architect, after full suite) — expected clean (strict).
- Manual invariance probe: `uv run harpia status --json`, `uv run harpia doctor --json`, `uv run harpia --version` unchanged (no command rewiring in this card).

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not rerun repository test suites unless the architect explicitly authorizes the exact command in the active task.
- Reviewers/gates may run supplemental task-specific custom tests only in isolated `/tmp/opencode/<task-id>/` workspaces without modifying the repository.
- Application/test changes after the architect's passing suite invalidate that evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

Performed 2026-12-21 via Harpia MCP `select_gates` with the available registered gate IDs (cli-reviewer, mcp-protocol-reviewer, qa-regression-reviewer, security-reviewer, system-design-reviewer, filesystem-reviewer). Status: selected. Answers: cli-reviewer yes; mcp-protocol-reviewer no; qa-regression-reviewer no; security-reviewer no; system-design-reviewer no; filesystem-reviewer no. Suggested gates: cli-reviewer (one gate; launched without further confirmation per the two-gate rule). No unclear gates; no operator confirmation required.

## Finding analysis

- Finding-analysis status: human_review_required (advisory call outcome)
- Finding-analysis results: advisory `harpia_review_findings` attempted twice
  on 2026-12-21 (first without the `detail` field; retry with the full
  mandatory field set); both returned `human_review_required` for all six
  consolidated findings with diagnostics `finding_malformed` and `model:
  null` — no provider analysis was performed on the consolidated batch. The
  advisory call is NOT a successful review; recorded as a limitation. The
  per-finding System One metadata from `resume_findings` front matter is the
  operative advisory source: cli-reviewer
  `CLI-PRESENTATION-FORCE-COLOR-001` consistent (no tags); reviewer-2
  `REV2-001`/`REV2-002` consistent; reviewer
  `REVIEWER-001-emit-json-evidence-chain` consistent; reviewer
  `REVIEWER-002-residual-legacy-name-doubles` and reviewer-2 `REV2-003`
  flagged with triage `needs_attention` and alert
  `SCOPE_CLAIM_INCONSISTENCY`.
- Finding-analysis limitations: consolidated advisory analysis unavailable
  (`finding_malformed` on both attempts); disposition delegated to the
  operator.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: backend-developer (operator-confirmed 2026-12-21)
- Independent reviewers: reviewer and reviewer-2, subject to live `resolve_reviewer_models` resolution at launch; initial reports isolated.
- Reviewer model resolution (2026-12-21, live `resolve_reviewer_models`): harness OpenCode; semantics **shared**; both slots resolve to `mimo/mimo-v2.6-pro` with source `project`; materialized files both `matched`, `materialized_drift` false. Requested assignment: reviewer → `mimo/mimo-v2.6-pro` (project), reviewer-2 → `mimo/mimo-v2.6-pro` (project); each reviewer launched with the resolved model passed explicitly. Disclosure: one model shared by both reviewers; no cross-family diversity claim. Attested model identity unknown (harness returns no session model metadata for subagent launches): recorded as requested but unattested.
- Optional gates available to the selector: cli-reviewer, mcp-protocol-reviewer, qa-regression-reviewer, security-reviewer, system-design-reviewer, filesystem-reviewer
- Gate model assignment (operator instruction, 2026-12-21): launch the cli-reviewer gate with the explicit model `openai/gpt-5.6-luna` (verified present and active via harness model search). Requested but unattested unless the harness returns model metadata for the launched session; no cross-family claim from launch parameters alone.
- Ollaya gate answers: cli-reviewer yes; mcp-protocol-reviewer no; qa-regression-reviewer no; security-reviewer no; system-design-reviewer no; filesystem-reviewer no
- Suggested gates: cli-reviewer
- Operator confirmation for unclear results: not required (no unclear gates)
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review, before promotion; `design.md` creation follows the context index routing rules.

## Worktree plan

Not parallelized. Executes in the `Harpia_CliExperience` worktree on `trail/cli-experience-evolution` (current branch), after card 000 (promoted as HARPIA-CLI-EXPERIENCE-000-STARTUP-LOGGING; no hard dependency) and before cards 002 and 003, which build on the presenter.

## Risks and open decisions

1. The exact `rich` version pin must match what the managed venv and dependency policy accept: verified `rich==15.0.0` in `uv.lock` and `.venv` (2026-12-21); reconfirm resolution after the pin.
2. The standard's color palette and section naming: proposed and operator-approved 2026-12-21 (green/blue/yellow/red, bold titles, dim labels; diagnostics-key section naming); card 002 renders against this standard.
3. If `rich` conflicts with the fastmcp stack resolution, disposition separately before proceeding: no conflict observed (rich is already a fastmcp transitive dependency).

## Completion evidence

- 2026-12-21 implementer (backend-developer) completed the task perimeter:
  `pyproject.toml` +`rich==15.0.0`; `uv.lock` +2 insertions (direct-dependency
  promotion only); new `src/harpia/adapters/cli/shared/presentation.py` (173
  lines) and `tests/test_cli_presentation.py` (20 tests). Focused evidence:
  `uv run pytest -q tests/test_cli_presentation.py tests/test_cli_layout.py`
  23 passed; focused ruff clean; `uv run mypy` on the new module clean
  (strict); `git diff --check` clean; `uv sync` exit 0; rich 15.0.0 resolves.
  TDD Red/Green/Refactor recorded in the implementer report.
- 2026-12-21 architect `implementation_triage` (advisory): status `assessed`,
  model `jev-1.14.0`; OBJ-001/OBJ-002/OBJ-003 `reported_coverage`;
  OBJ-004 `explicitly_unfinished` — expected, since the presentation-standard
  document (`design.md`) belongs to the context-reviewer handoff, not the
  implementer. Advisory only: not evidence of implementation or completion.
- 2026-12-21 architect diff inspection: `git status` shows only the four
  expected paths (2 modified, 2 new); `pyproject.toml` diff is the single
  dependency line; `uv.lock` diff is exactly the two allowed promotion
  insertions; no command module, existing test, or context file touched.
  Matches the implementer report; no discrepancy found.
- 2026-12-21 PAUSE: operator stopped the cycle due to imminent network loss
  ("pare vamos ficar sem rede"). Remaining steps deferred until network
  recovery: architect full-suite gate (`uv run pytest -q`, `uv run ruff
  check .`, `uv run mypy`), invariance probe, reviewer-pair launch with live
  model resolution, cli-reviewer gate launch with operator-requested model
  `openai/gpt-5.6-luna`, `resume_findings`, consolidated deviation report,
  and the advisory `harpia_review_findings` call. No reviewer, gate, or
  context review has been launched. Application/test files remain unfrozen.
- 2026-12-21 architect full-suite hard gate (resumed cycle):
  `uv run pytest -q` exit 0, **2036 passed, 2 warnings** in 1764.28s
  (29:24). The run exceeded the 10-minute foreground timeout and completed
  in background; no rerun was needed. The 2 warnings are pre-existing
  FastMCPDeprecationWarning (`Tool.inputSchema`/`Tool.outputSchema` in
  `tests/test_stack_integration_phase4.py`), matching prior cycle evidence.
  Logs: `/tmp/opencode/harpia-001/pytest-full.log`.
- 2026-12-21 static checks (architect): `uv run ruff check .` exit 1 with
  **42 errors**; `uv run mypy` exit 1 with **20 errors in 4 files**
  (`engine/use_cases/implementation_triage.py` ×12, `agents/materialization.py`
  ×1, `engine/use_cases/materialize_agent.py` ×1, `engine/use_cases/list_agents.py`
  ×6). Baseline proof via `git stash -u` (HEAD) → rerun → `git stash pop`
  (clean restore verified): HEAD shows the **same 42 ruff errors and same 20
  mypy errors in the same 4 files** (137 files checked at HEAD vs 138 with the
  new module). All failures are in files this task did not touch and are
  pre-existing on `trail/cli-experience-evolution`; this card introduces zero
  new static issues. The task's own new files pass focused ruff and strict
  mypy (implementer evidence, independently consistent with the baseline).
- 2026-12-21 invariance probe (same stash window): `harpia --version`,
  `harpia status --json`, `harpia doctor --json` run at HEAD (before) and at
  task state (after): `status --json` and `doctor --json` outputs
  **byte-identical**, exit codes identical (0/0/0), version string identical
  (`0.1.2`; the raw diff contained only `uv` environment-resync noise lines
  after the stash pop, not Harpia output). Evidence:
  `/tmp/opencode/harpia-001/{before,after}/`.
- 2026-12-21 acceptance-criteria status: rich pinned and resolving (met);
  presenter renderers per approved standard with passing focused tests (met;
  the written standard document is the context-reviewer handoff); no styling
  off-TTY/NO_COLOR (met by tests); no existing output changes (met, probe
  above); layout budget (met); complete suite (met); repo-wide static checks
  (FAIL identically at HEAD — pre-existing debt outside this card's permitted
  files; operator disposition pending).
- 2026-12-21 FREEZE: with the suite passing and no application/test change
  since, application and test files are frozen. Any later authorized change
  invalidates this suite evidence. (Superseded by the operator-approved
  amendment remediation below; a new freeze applies after its passing rerun.)
- 2026-12-21 amendment remediation (dedicated backend-developer instance,
  session ses_d66aa3e7): ruff 42 -> 0 (`ruff check --fix` for 6 I001 blocks,
  manual content-preserving E501 wraps, B904 `from None` at
  `skills/materialization.py:123` with sanitization-convention rationale);
  mypy 20 -> 0 (annotations in `implementation_triage.py`; `ProjectConfig |
  None` typing at three `list_agents.py` sites; union annotation in
  `agents/materialization.py:_owned_agent_file`). Latent defects fixed:
  `list_agents.py:200` and `materialize_agent.py:72` now use the shared
  `selected_project_harness(instance.metadata.harnesses)` contract
  (`harness_selection.py:107`, `ValueError` when not exactly one harness),
  consistent with `implement_stack`/`bind_skills`/`resolve_reviewer_models`;
  global config remains the source only for `harness.model_preferences`.
  Red/Green: 4 new regression tests (`tests/test_list_agents.py`,
  `tests/test_materialize_agent.py`) failed with `AttributeError` on the
  removed `HarnessSettings.name` before the fix and pass after; the
  materialize oracle is independent (project selects Codex, isolated global
  registers only OpenCode, artifact lands at `.codex/agents/...`). Legacy
  `name`-bearing doubles removed from
  `tests/test_agent_selective_materialization.py` (5 sites). Perimeter:
  `uv run ruff check .` 0 errors; `uv run mypy` clean (138 files); focused
  pytest 134 passed; `git diff --check` clean. Disclosed behavioral decision:
  projects without exactly one selected harness now raise the shared
  `ValueError` before writes instead of crashing with `AttributeError`.
- 2026-12-21 architect amendment triage (advisory): status `assessed`, model
  `jev-1.14.0`; all four plan objectives `insufficient_mention`. Recorded as
  a report-scope artifact: the report sent to triage covers the amendment
  scope only; the original presentation objectives were assessed
  `reported_coverage` (OBJ-001/002/003) and `explicitly_unfinished`
  (OBJ-004, context-handoff owned) in the first triage of 2026-12-21.
  Advisory only: not evidence of implementation or completion.
- 2026-12-21 architect diff inspection (amendment): key diffs verified —
  both `.name` call sites remediated consistently via the shared helper;
  `model_preferences` still read from global config (exists in the real
  schema); typing changes are annotation-only; B904 `from None` with content
  unchanged; new regression tests use real schema-v1 config with isolated
  HOME/XDG and an independent harness oracle. Files changed match the
  amendment permitted list exactly; card 001 deliverables untouched.
- 2026-12-21 hard-gate rerun (previous 2036-passed evidence INVALID for the
  changed code): first rerun launch was cancelled by a server restart before
  producing any result (no orphan pytest processes, no partial logs, working
  tree verified intact); it does not count as a completed run. Second launch
  (2026-12-21, post-restart) COMPLETED: `uv run pytest -q` exit 0,
  **2040 passed, 2 warnings** (the same pre-existing FastMCP deprecations in
  `tests/test_stack_integration_phase4.py`) in 1177.42s (19:37);
  `uv run ruff check .` exit 0 (All checks passed); `uv run mypy` exit 0
  (Success, no issues in 138 source files); `git diff --check` exit 0. Logs:
  `/tmp/opencode/harpia-001/rerun/`.
- 2026-12-21 FREEZE (re-applied): with the rerun passing and no change since,
  application and test files are frozen for review. Any later authorized
  change invalidates this suite evidence and requires a new architect-owned
  full-suite run before promotion. Reviewers and gates rely on the recorded
  evidence above and do not rerun repository test suites.
- 2026-12-21 review launch: `reviewer` and `reviewer-2` with the live-resolved
  model `mimo/mimo-v2.6-pro` (shared semantics; no cross-family claim;
  requested but unattested) and the `cli-reviewer` gate with the
  operator-requested model `openai/gpt-5.6-luna` (requested but unattested).
  Initial reports isolated; one-batch `harpia_review_findings` participant
  submission duty declared to each.

- 2026-12-21 Theme A direct architect correction (operator-bypass event
  above; no subagent, no canonical cycle):
  - RED: added three focused tests to `tests/test_cli_presentation.py`
    (`FORCE_COLOR=1` non-TTY -> no ANSI; `FORCE_COLOR=0` non-TTY -> no
    ANSI; explicit `force_terminal=True` hatch still styles). Against the
    pre-fix code: `uv run pytest -q tests/test_cli_presentation.py` ->
    **2 failed, 21 passed**; both failures were the `FORCE_COLOR` tests
    leaking ANSI (`ColorSystem.STANDARD`), confirming the defect.
  - Fix in `src/harpia/adapters/cli/shared/presentation.py`: `build_console`
    now derives `force_terminal` from the real stream TTY status when the
    caller omits it (defensive `_stream_is_tty` helper mirroring rich's own
    closed-file handling); rich's `FORCE_COLOR` terminal override no longer
    reaches non-TTY streams; `NO_COLOR` remains natively honored; the
    explicit `force_terminal` test/developer hatch is preserved. Module
    docstring updated to the clamped semantics. 195 lines (budget 450).
  - GREEN: `uv run pytest -q tests/test_cli_presentation.py
    tests/test_cli_layout.py` -> **26 passed**; `uv run ruff check` on both
    changed files clean; `uv run mypy` on `presentation.py` clean (strict);
    `git diff --check` clean; smoke probe `uv run harpia --version` (0.1.2,
    exit 0) and `uv run harpia status --json` (exit 0) unchanged.
  - Verification limitation (operator-scoped): per the explicit operator
    instruction, ONLY the specific tests were run; the complete suite was
    NOT rerun after this change. The pre-fix full-suite evidence (2040
    passed) is invalid for the post-fix code and is not claimed. Static
    checks were run on the changed files only.
- 2026-12-21 operator disposition for this task: proceed to promotion with
  the Theme A correction applied; Theme B (`emit_json` test evidence chain)
  and Theme C (legacy `name`-bearing doubles in
  `tests/test_agent_materialization.py` and
  `tests/test_flexible_stack_phase2.py`) are accepted as recorded residual
  findings, not corrected in this task; the `FORCE_COLOR` clamp semantics
  (strict criterion: non-TTY never styled, `FORCE_COLOR` never overrides)
  is the pinned contract for card 002.

## Deviation report and operator disposition

Participants present (via `resume_findings`, 2026-12-21): cli-reviewer (1
finding), reviewer (2), reviewer-2 (3). No Critical/High findings. Ordered by
severity; System One triage is advisory metadata kept separate from severity.
Full report bodies: `.harpia/tasks/findings/HARPIA-CLI-EXPERIENCE-001-PRESENTATION-FOUNDATION/{cli-reviewer,reviewer,reviewer-2}.md`.

### Medium

1. `CLI-PRESENTATION-FORCE-COLOR-001` (cli-reviewer gate) — `FORCE_COLOR`
   leaks ANSI styling into non-TTY output: `build_console` delegates terminal
   detection to rich, which treats any non-empty `FORCE_COLOR` as terminal
   capability; violates the no-styling-off-TTY automation criterion. System
   One (front matter): consistent, no tags.

### Low

2. `REV2-001` (reviewer-2) — independent corroboration of the same
   `FORCE_COLOR` behavior, filed at Low; notes `FORCE_COLOR=0` (intending to
   disable color) produces the opposite effect; no test covers the path
   (fixture deletes the variable). System One: consistent.
3. `REV2-002` (reviewer-2) — the `emit_json` byte-identity test uses a
   self-referential oracle and never observes the real diagnostics `--json`
   emission; behavior correct today, drift would go undetected. System One:
   consistent.

### Informational

4. `REVIEWER-001-emit-json-evidence-chain` (reviewer) — same theme as
   `REV2-002`; suggests rename or binding the test to the diagnostics
   emission. System One: consistent.
5. `REVIEWER-002-residual-legacy-name-doubles` (reviewer) — six legacy
   `harness=SimpleNamespace(name=...)` doubles remain in
   `tests/test_agent_materialization.py` (5 sites) and
   `tests/test_flexible_stack_phase2.py` (1 site), outside the amendment
   perimeter; inert today, would mask a reintroduced `harness.name` read.
   System One: flagged, `needs_attention`, alert `SCOPE_CLAIM_INCONSISTENCY`.
6. `REV2-003` (reviewer-2) — the same
   `tests/test_flexible_stack_phase2.py:127` double as finding 5; follow-up
   cleanup recommended. System One: flagged, `needs_attention`, alert
   `SCOPE_CLAIM_INCONSISTENCY`.

### Consolidated themes

- Theme A (`FORCE_COLOR`, findings 1+2): two independent participants; needs
  a pinned decision before card 002 — clamp styling off-TTY regardless of
  `FORCE_COLOR`, or amend the acceptance criterion acknowledging `FORCE_COLOR`
  as an explicit user override.
  - Architect independent verification (2026-12-21, rich 15.0.0 source
    `console.py` + environment probes): with `force_terminal=None`, rich's
    `is_terminal` returns True for ANY non-empty `FORCE_COLOR` value
    (including `"0"`, which rich only checks `!= ""`) regardless of the
    stream's real TTY status (console.py:964-966); an explicit
    `force_terminal` value overrides everything (console.py:939-940). The
    leak requires `FORCE_COLOR` set, `NO_COLOR` NOT set, and a color-capable
    environment (`TERM`/`COLORTERM`); without color-capability info
    `_detect_color_system` returns None and output stays plain. `NO_COLOR`
    itself is honored correctly (rich native; verified in this environment,
    where `NO_COLOR=1` suppressed styling even with `FORCE_COLOR=1`). The
    current factory passes no overrides, so the leak path is reachable from
    card 002 onward; today no command module imports the presenter, so
    runtime impact is zero. Clamp option (a): derive `force_terminal` from
    the real stream `isatty()` when the caller passes no override (~6-10
    lines) + 2-3 focused tests pinning `FORCE_COLOR=1`/`FORCE_COLOR=0`
    off-TTY behavior and preserving the explicit-override test hatch; within
    existing permitted files, but a post-freeze app change invalidates suite
    evidence (full-suite rerun) and reviewers/gates are already launched
    (corrective cycle or defer-to-card-002 required). Amend option (b):
    zero code, decision recorded in design.md/task.
- Theme B (`emit_json` evidence chain, findings 3+4): test-evidence strength
  only; behavior verified correct today.
- Theme C (legacy `name` doubles, findings 5+6): inert today; cleanup sits
  outside the frozen perimeter; System One flagged both with
  `SCOPE_CLAIM_INCONSISTENCY`.

### Evidence limitations

- The original invariance-probe artifacts (`/tmp/opencode/harpia-001/{before,after}/`,
  first-run `pytest-full.log`) were lost in the server restart /tmp cleanup;
  reviewer-2 independently corroborated byte-identity and exit codes with a
  synthetic fixture (HEAD clone vs task state), and reviewer matched the
  rerun logs at `/tmp/opencode/harpia-001/rerun/` against its record.
- Consolidated advisory analysis unavailable (`finding_malformed`, see
  Finding analysis); the participant front-matter reviews stand as the
  recorded System One metadata.

### Operator disposition

Decided 2026-12-21: Theme A corrected by direct architect edit under the
recorded operator-bypass lifecycle event (no subagent, no canonical cycle);
the `FORCE_COLOR` clamp semantics are the pinned contract for card 002.
Theme B (`emit_json` test evidence chain) and Theme C (legacy `name`-bearing
doubles) accepted as recorded residual findings, not corrected in this task.
Operator authorized promotion with the context-reviewer handoff
(`design.md` created; index/current_state/modules/decisions updated; diff
validated by the architect). Verification limitation recorded: the complete
suite was not rerun after the Theme A correction (explicit operator scope);
the pre-correction 2040-passed result is not claimed for the final code.

## Amendment 2026-12-21: operator-approved scope expansion — static-check debt remediation

### Evidence requiring correction

- Architect hard gate 2026-12-21: `uv run pytest -q` passed (2036 passed, 2
  pre-existing FastMCP deprecation warnings), but `uv run ruff check .` exited
  1 with 42 errors and `uv run mypy` exited 1 with 20 errors in 4 files.
- Baseline proof via `git stash -u` -> HEAD -> rerun -> `git stash pop`
  (clean restore verified): HEAD shows the same 42 ruff errors and the same
  20 mypy errors in the same files. Pre-existing debt on
  `trail/cli-experience-evolution`; this task introduced no new static issues.
- Operator directive (2026-12-21): "nao existe falharam, se falou temos que
  corrigir", then explicit selection of "Expandir escopo do task atual" and
  "pode corrigir direto, cria append e chama o dev numa nova instancia
  dedicada a essa correçao".

### Operator-authorized scope expansion

Additional permitted files (remediation only):

- `src/harpia/adapters/mcp/implementation_triage.py`
- `src/harpia/engine/use_cases/implementation_triage.py`
- `src/harpia/engine/use_cases/list_agents.py`
- `src/harpia/engine/use_cases/materialize_agent.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/skills/materialization.py`
- `src/harpia/tasks/plan_objectives.py`
- `tests/test_implementation_triage.py`
- `tests/test_mcp_implementation_triage.py`
- `tests/test_agent_selective_materialization.py`
- Focused regression-test additions for the `HarnessSettings.name`
  remediation (candidates `tests/test_list_agents.py`,
  `tests/test_materialize_agent.py`; existing coverage in
  `tests/test_agent_selective_materialization.py` uses legacy-shape doubles
  that mask the real-config failure mode).

### Exact work to implement

1. Ruff (42 errors): fix all E501/I001/B904. Use `ruff check --fix` for the
   six I001 import blocks; manual content-preserving wraps for E501 (string
   literals are asserted in tests — wrapping must not alter message or
   description content); `skills/materialization.py:123` B904: add `from None`
   (sanitized-boundary convention) unless investigation shows exception
   chaining is contractually required.
2. Mypy (20 errors):
   - `engine/use_cases/implementation_triage.py`: annotate
     `implementation_triage` (the `service` parameter and the
     `ImplementationTriageResult` return) and the nested `result` helper;
     resolves 12 errors without behavior change.
   - `engine/use_cases/list_agents.py:193`: `project_config: object | None`
     causes the five `"object" has no attribute` errors; type it as the
     actual metadata model type (investigate `LocalInstance.metadata`'s type)
     so attribute accesses type-check.
   - Latent defects (behavior-relevant): `list_agents.py:200` and
     `materialize_agent.py:72` read `global_config.harness.name`, but
     `HarnessSettings` has no `name` field (removed by the models correction;
     see `.harpia/context/current_state.md`). Existing tests mask this with
     legacy-shape doubles. Investigate the contractually correct harness
     source (project-metadata selected harness vs. global configuration),
     remediate both call sites, and add regression tests exercising the
     directory-present path against the real `GlobalConfig` schema shape.
   - `agents/materialization.py:663`: fix the
     `PlannerMaterialization`/`ReviewerMaterialization` assignment typing
     (widen the local's type or restructure the branches) without behavior
     change.
3. No changes to the card 001 deliverables (`shared/presentation.py`,
   `tests/test_cli_presentation.py`, `pyproject.toml`, `uv.lock`) and no
   command-output changes.

### Verification and invalidation

- Implementer perimeter: `uv run ruff check .` -> 0 errors; `uv run mypy` ->
  0 errors; focused pytest for affected test files
  (`tests/test_implementation_triage.py
  tests/test_mcp_implementation_triage.py
  tests/test_agent_selective_materialization.py
  tests/test_skill_materialization.py` plus the new regression tests). The
  repo-wide static checks ARE the perimeter for this amendment because the
  amendment's objective is to make them pass.
- The prior full-suite evidence (2036 passed, 2026-12-21) is INVALID for the
  changed code. The architect reruns the declared full suite
  (`uv run pytest -q`) as the hard gate after this remediation, before any
  reviewer/gate launch.
- After the architect's passing rerun, application/test files freeze again.
- Implementer: a new dedicated `backend-developer` instance per operator
  direction (same role named by the task; not a role substitution).

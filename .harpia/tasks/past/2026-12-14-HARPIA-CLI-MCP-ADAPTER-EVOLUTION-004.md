---
signature_version: 2
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-004
kind: standard
status: promoted
date: '2026-12-14'
module: cli-adapter
objective: Reorganize the decomposed CLI modules into a lean domain grouping with
  explicit deterministic registration from app.py, colocated interactions/presenters
  and one shared coordination presenter, removing temporary facade re-exports, with
  help text, prompts, options and exit codes identical before and after and the 450-line
  adapter module budget enforced by a layout inventory test.
scope_summary: 'Structural CLI-only refactor per revised final proposal (operator
  orientation 2026-12-14: cards are guidance, no speculative structure). Baseline:
  run card-002 help inventory and focused CLI suites before moving. Target layout:
  app.py composition root only (app/dev_app, root callback, register calls preserving
  legacy help order dev,init,update,uninstall,worktree,reconcile, main; __all__ app/dev_app/main;
  harpia.adapters.cli.app:main unchanged); commands/root.py unchanged; new commands/project_lifecycle
  package (init.py, dev_setup.py handlers only; interactions.py with TerminalInitInteraction,
  TerminalDevSetupInteraction and a domain-local _confirm_replacement helper preserving
  prompt text/defaults; register_project_lifecycle(app, dev_app)); commands/install_lifecycle.py
  merging update+uninstall verbatim with register_install_lifecycle; commands/worktree.py
  stays flat (no create/list subgroup) gaining TerminalWorktreeInteraction colocated
  and register_worktree; commands/reconcile.py gaining the reconcile presenter/helpers
  colocated and register_reconcile; shared/coordination_presenter.py as the only shared
  module holding diagnostic phrases and _echo_coordination_state (genuinely multi-domain).
  Delete adapters/cli/interactions.py and adapters/cli/presenters.py and commands/update.py/uninstall.py
  after moves. Wire only helpers with real current callers: domain-local confirmation
  replacement and shared coordination presenter. Explicitly excluded/deferred by operator
  direction: no exactly-one-of helper (defer to card 006 first real consumer models
  set --global|--local), no diagnostics_models placeholder package (card 006 creates
  it with first command), no shared parameters module (Annotated options stay inline
  until a second real use), no new commands/options, no help/prompt/exit-code changes,
  no version subcommand or uninstall --dry-run (card 008), no MCP/engine/installer/documentation
  changes. Migrate only test import/monkeypatch targets (test_cli.py interactions/presenters/commands.init
  targets; other CLI tests import app only); add tests/test_cli_layout.py asserting
  every adapters/cli/**/*.py is <=450 physical lines with an empty recorded exception
  set. Implementer: backend-developer. Reviewers: reviewer, reviewer-2. Suggested
  optional gates at activation: cli-reviewer, system-design-reviewer (selector decides).'
keywords:
- card-004
- cli-adapter
- cli-domain-grouping
- cli-mcp-adapter-evolution
- facade-removal
- layout-inventory
- lean-structural
- refactor
- registration
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: 'Lean CLI domain grouping delivered: composition-root app.py with
  deterministic register_* calls in legacy order, project_lifecycle package, install_lifecycle
  module, flat worktree, colocated reconcile presenter, shared/coordination_presenter.py
  only; facade removed, app:main intact, all CLI modules <=450 lines (max 273) via
  new layout test. Zero findings from reviewer, reviewer-2, qa-regression-reviewer
  and cli-reviewer; operator approved 2026-12-14; context handoff updated modules.md
  and temporary trail record.'
verification_summary: 'Implementer perimeter 119 passed baseline, 120 after (incl.
  layout test), help byte-identical. Architect gate once: uv run pytest exit 0 (1454
  passed, 633.43s), ruff clean, mypy clean (114 files). Selected gates qa-regression-reviewer+cli-reviewer
  both zero findings; advisory no_suspicion_detected.'
source_path: null
---

# HARPIA-CLI-MCP-ADAPTER-EVOLUTION-004 — task body

## Authorization and dependencies

- Operator explicitly launched the canonical development cycle for this
  task on 2026-12-14, with an operator-requested checkpoint: after
  `select_gates`, report the selected gates to the operator for validation
  before delegating implementation.
- Operator direction recorded 2026-12-14: planned-card text is guidance,
  not law, and speculative structure without a real current consumer must
  not be added. This narrows the original future card 004: no
  exactly-one-of helper (deferred to card 006, first real consumer
  `models set --global|--local`), no `diagnostics_models` placeholder
  package (card 006 creates it with its first command), and no shared
  parameters module (inline `Annotated` Typer options stay until a second
  real use).
- Dependencies satisfied: card 001 design record
  (`.harpia/context/cli_mcp_adapter_evolution.md`, 450-line adapter budget,
  preservation inventories), card 002 promoted (card 003 promoted; trail
  branch `dev/cli-mcp-adapter-evolution`).
- Signing record: `.harpia/tasks/current.md` was absent before signing
  (classified absent, no overwrite consent needed); `sign_task` returned
  outcome `created` with coordination `registered` (best-effort receipt
  field, diagnostic `null`). This body was appended at EOF without editing
  the signed header.

## Verified starting state

- `src/harpia/adapters/cli/app.py` is a 60-line composition root with
  temporary facade re-exports; commands are flat under
  `commands/` (`root`, `init`, `dev_setup`, `update`, `uninstall`,
  `worktree`, `reconcile`); `interactions.py` (282 lines) and
  `presenters.py` (228 lines) are CLI-wide modules.
- Help inventory: `test_help_inventory_preserved`
  (`tests/test_cli.py:36`) covers root/group/command `--help`, command and
  option names, `--version`, and exit code 2 cases. Its loose
  `"directory" in reconcile_help` assertion is a known Low residual from
  card 002 and must not be tightened in this task.
- Test import/patch targets today: `test_cli.py` imports `app`, patches
  `harpia.adapters.cli.interactions.typer.*` and
  `harpia.adapters.cli.presenters.typer.echo`, and loads
  `harpia.adapters.cli.commands.init` by string;
  `test_cli_reconcile.py`, `test_cli_worktree.py`, `test_dev_setup.py`,
  `test_worktree_preparation.py` import only `app`.
- `harpia.adapters.cli.app:main` is referenced by `pyproject.toml` and
  installer launchers and must remain resolvable; no other `src/` module
  imports CLI internals.

## Objective and target layout

Lean structural refactor of the CLI adapter only; no behavior change.
Help output, prompts, options, and exit codes are identical before and
after.

- `app.py`: composition root only — Typer `app`/`dev_app`, root callback,
  deterministic register calls preserving the legacy root-help order
  (`dev`, `init`, `update`, `uninstall`, `worktree`, `reconcile`), and
  `main()`. `__all__` reduced to `app`, `dev_app`, `main`
  (facade re-exports removed).
- `commands/root.py`: unchanged (`command_group` callback is not a domain
  command).
- `commands/project_lifecycle/` (new package):
  `register_project_lifecycle(app, dev_app)`;
  `init.py` and `dev_setup.py` keep only the thin command handlers;
  `interactions.py` holds `TerminalInitInteraction`,
  `TerminalDevSetupInteraction`, and a domain-local
  `_confirm_replacement(kind, paths)` helper consolidating the two
  identical `confirm_replacement` bodies with identical prompt text and
  defaults.
- `commands/install_lifecycle.py`: `update` + `uninstall` bodies moved
  verbatim into one module with `register_install_lifecycle(app)`.
- `commands/worktree.py`: stays a single flat `worktree` command (no
  `create`/`list` subgroup in this task); gains
  `TerminalWorktreeInteraction` colocated and `register_worktree(app)`.
- `commands/reconcile.py`: gains `_echo_reconcile_result` and its helpers
  (`_short_id`, `_parent_label`) colocated, plus `register_reconcile(app)`;
  it imports diagnostic phrases from the shared coordination presenter.
- `shared/coordination_presenter.py` (new, with `shared/__init__.py`):
  the only shared module; holds `_DIAGNOSTIC_PHRASES` and
  `_echo_coordination_state`, genuinely used across project-lifecycle and
  reconcile domains. Helpers are shared only with at least two real
  current callers.
- Deleted after moves: `adapters/cli/interactions.py`,
  `adapters/cli/presenters.py`, `commands/init.py`,
  `commands/dev_setup.py`, `commands/update.py`, `commands/uninstall.py`.

## Non-goals

- No new commands or options; no `models`, `status`, or `doctor`
  (cards 006–007); no exactly-one-of helper, diagnostics placeholder
  package, or shared parameter aliases (see Authorization).
- No `harpia version` subcommand and no `uninstall --dry-run`
  (card 008); no `dev setup --repair` (card 009).
- No MCP adapter, engine, installer, harness, catalog, or documentation
  changes; no context-document edits by the implementer (final
  context-reviewer handoff owns context after review).

## Permitted files

- `src/harpia/adapters/cli/app.py`
- `src/harpia/adapters/cli/shared/__init__.py` (new)
- `src/harpia/adapters/cli/shared/coordination_presenter.py` (new)
- `src/harpia/adapters/cli/interactions.py` (delete after move)
- `src/harpia/adapters/cli/presenters.py` (delete after move)
- `src/harpia/adapters/cli/commands/project_lifecycle/__init__.py` (new)
- `src/harpia/adapters/cli/commands/project_lifecycle/init.py` (new)
- `src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py` (new)
- `src/harpia/adapters/cli/commands/project_lifecycle/interactions.py` (new)
- `src/harpia/adapters/cli/commands/install_lifecycle.py` (new)
- `src/harpia/adapters/cli/commands/worktree.py`
- `src/harpia/adapters/cli/commands/reconcile.py`
- `src/harpia/adapters/cli/commands/init.py` (delete after move)
- `src/harpia/adapters/cli/commands/dev_setup.py` (delete after move)
- `src/harpia/adapters/cli/commands/update.py` (delete after move)
- `src/harpia/adapters/cli/commands/uninstall.py` (delete after move)
- `tests/test_cli.py` (import/monkeypatch targets only; no assertion changes)
- `tests/test_cli_layout.py` (new layout inventory test)
- `tests/test_cli_reconcile.py`, `tests/test_cli_worktree.py`,
  `tests/test_dev_setup.py`, `tests/test_worktree_preparation.py`
  (import targets only, only if actually affected; none expected)

No other application, test, or documentation files may change.
`commands/root.py` must remain unchanged.

## Acceptance criteria

- [ ] Baseline first: help inventory and focused CLI suites pass before
      any move, and `test_help_inventory_preserved` passes unchanged
      after the regrouping.
- [ ] Target layout above exists; deleted files are gone; the only
      `shared/` module is `coordination_presenter.py`; moved bodies are
      verbatim except imports, registration wiring, and the
      `_confirm_replacement` consolidation (prompt text/defaults
      identical).
- [ ] Registration is explicit and deterministic from `app.py` in legacy
      help order; no command registered twice or missing; `worktree`
      remains one flat command.
- [ ] Facade re-exports removed from `app.py`; `__all__` is exactly
      `app`, `dev_app`, `main`; `harpia.adapters.cli.app:main` still
      resolves and `pyproject.toml` is unchanged.
- [ ] New layout inventory test asserts every `adapters/cli/**/*.py`
      module is at most 450 physical lines with an empty recorded
      exception set, and passes.
- [ ] Existing focused CLI suites pass with import/monkeypatch-target
      updates only; no assertion changes (including the known loose
      `directory` help assertion).
- [ ] No files outside the permitted list changed (other than this task
      record itself).

## Risks and guards

- Help-order or metavar drift when registration moves: preserve legacy
  registration order and help strings byte-identically; inventory test
  is the tripwire.
- String monkeypatch targets in `test_cli.py` break silently if a moved
  owner is missed: migrate every `interactions`/`presenters`/
  `commands.init` target listed above.
- Import cycles: domain modules may import `shared/` and siblings, never
  `app.py`; `dev_app` is passed into project-lifecycle registration.
- Presenter duplication: diagnostic phrases live once in `shared/`; the
  reconcile presenter imports them instead of copying.

## Verification ownership

- Implementer perimeter (baseline before moves, then after):
  `uv run pytest tests/test_cli.py tests/test_cli_reconcile.py tests/test_cli_worktree.py tests/test_dev_setup.py tests/test_worktree_preparation.py`
  plus, after the layout test exists,
  `uv run pytest tests/test_cli_layout.py`.
  The implementer does not run the complete repository suite.
- Architect hard gate (run once by the architect after implementer
  perimeter evidence, before any review launch; command, exit code, and
  warnings recorded here):
  `uv run pytest`; `uv run ruff check .`; `uv run mypy`.
- Reviewers and gates rely on the architect's recorded suite evidence
  and do not rerun repository suites unless the architect explicitly
  authorizes an exact command here. Supplemental custom tests, if any,
  run only in isolated `/tmp/opencode/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-004/`
  workspaces.
- After the architect gate passes, application/test files are frozen;
  any later authorized change requires a new architect full-suite run.

## People and gates

- Implementer: `backend-developer`
- General reviewers: `reviewer`, `reviewer-2`
- Final context review: `context-reviewer` (after operator disposition)
- Optional gates available for selection (canonical registry):
  `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`,
  `screen-design-reviewer`, `system-design-reviewer`,
  `qa-regression-reviewer`, `auth-and-secrets-reviewer`, `cli-reviewer`,
  `performance-reviewer`, `concurrency-reviewer`,
  `observability-reviewer`, `filesystem-reviewer`, `security-reviewer`.
- Suggested in the future card: `cli-reviewer`, `system-design-reviewer`;
  the selector decides.

## Gate-selection result (recorded before any delegation)

- `select_gates` returned `status: selected` for the exact resolved
  instance; all 13 answers are definite (no `unclear` gates,
  `operator_confirmation_required: false`).
- Answers: `yes` — `qa-regression-reviewer`, `cli-reviewer`;
  `no` — `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`,
  `screen-design-reviewer`, `system-design-reviewer`,
  `auth-and-secrets-reviewer`, `performance-reviewer`,
  `concurrency-reviewer`, `observability-reviewer`,
  `filesystem-reviewer`, `security-reviewer`.
- Selected set (only `yes` gates): `qa-regression-reviewer`,
  `cli-reviewer`. Note `system-design-reviewer` was suggested by the
  future card but answered `no` by the selector; `qa-regression-reviewer`
  was not suggested by the card but answered `yes`.
- Checkpoint: per the operator's launch instruction, the cycle pauses
  here for operator validation of this selected set. No implementer or
  reviewer delegation has occurred yet, and no implementation file has
  been changed by this signing/selection step.

## Lifecycle events

```yaml
- type: operator-direction
  authorized_at: "2026-12-14"
  authorized_by: operator
  scope: "Launch the canonical cycle for the revised lean card 004 proposal; pause after select_gates and report the selected gates for operator validation before delegating implementation."
  skipped_stages: []
  reason: "Explicit operator launch request with a post-selection validation checkpoint; no validation is skipped by this checkpoint."
- type: operator-direction
  authorized_at: "2026-12-14"
  authorized_by: operator
  scope: "Card text is guidance, not law: remove speculative structure without a real current consumer (exactly-one-of helper deferred to card 006, no diagnostics placeholder package, no shared parameters module)."
  skipped_stages: []
  reason: "Operator revised the proposal to the leanest adequate shape before launch."
```

## Architect gate result (recorded before review launch)

- Implementer perimeter evidence accepted after inspection: baseline
  119 passed before moves; after moves 120 passed (119 + layout test),
  help capture identical across 13 cases, moved bodies verified
  identical by comparison script. No RED phase was run (verbatim
  structural refactor; not relabeled as TDD).
- Architect-owned complete suite, run exactly once after the implementer
  perimeter and before review launch:
  `uv run pytest` — exit 0, 1454 passed in 633.43s (wall 658s), no
  warnings in the captured log.
- `uv run ruff check .` — exit 0, all checks passed.
- `uv run mypy` — exit 0, no issues in 114 source files.
- Application and test files are frozen from this point. Any later
  authorized application/test change invalidates this evidence and
  requires a new architect-owned full-suite run before promotion.
- Review launch set: `reviewer`, `reviewer-2`, plus selected optional
  gates `qa-regression-reviewer` and `cli-reviewer` (operator validated
  the selector's set on 2026-12-14).
- Reviewer-model resolution (`resolve_reviewer_models`, this session,
  immediately before launching the pair): semantics `distinct`;
  `reviewer` requested `mimo/mimo-V2.6-pro` (source `installation`,
  materialized `matched`); `reviewer-2` requested
  `openai/gpt-5.6-luna` (source `installation`, materialized
  `matched`); overall materialized drift `false`. Requested values are
  passed explicitly per launch; attested models will be recorded only
  where the harness returns session model metadata, otherwise recorded
  as requested-but-unattested. Optional gates receive no model from this
  resolver.
- Reviewer launch correction: the first `reviewer` launch attempt with
  the resolver-returned string `mimo/mimo-V2.6-pro` was refused by the
  harness (`Model "mimo/mimo-V2.6-pro" is not available`). The harness
  model catalog lists the same model as `mimo/mimo-v2.6-pro`
  (lowercase), so the reviewer is relaunched with that exact catalog ID.
  Requested (resolver) value remains `mimo/mimo-V2.6-pro`; launched value
  is `mimo/mimo-v2.6-pro`; attested value only if the harness returns
  session metadata. No model-family substitution is claimed beyond this
  case correction. `reviewer-2` launched with the resolver value
  `openai/gpt-5.6-luna` unchanged.

## Review consolidation (resume_findings + advisory)

- Participants launched independently with isolated initial reviews:
  `reviewer`, `reviewer-2`, `qa-regression-reviewer`, `cli-reviewer`.
- Outcome per participant: all four reported **zero findings** in their
  final texts. Each attempted the mandatory one-batch participant
  submission with an empty `findings` array; Harpia participant
  validation rejected every empty batch (`findings must not be empty`),
  so no participant report files or receipts exist for this task. No
  finding was fabricated to force a submission.
- `resume_findings(directory)` for the exact resolved instance returned
  `participants: []` — only participants actually present are returned,
  and none have persisted reports. This is recorded as a
  submitted-nothing outcome for all four participants, never as an
  expected/missing-participant claim.
- Consolidated deviation report: **no findings at any severity**
  (no Critical, High, Medium, Low, or Informational deviations).
  Informational observations explicitly recorded by participants as
  non-findings: (1) the card-002 help inventory is a presence/exit-code
  identity inventory, not golden text, and its loose `directory`
  assertion remains untouched by design for a later card; (2) facade
  removal (`__all__` now exactly `app`, `dev_app`, `main`) is
  intentional per this task and trail-internal import-breakage policy,
  with no in-repo consumer broken; (3) `.harpia/context/modules.md`
  still describes the old CLI layout, deferred to the final
  context-reviewer handoff.
- Reviewer models: `reviewer` requested `mimo/mimo-V2.6-pro` (resolver;
  source `installation`, semantics `distinct`, materialized `matched`),
  launched as catalog ID `mimo/mimo-v2.6-pro` after the uppercase ID was
  refused by the harness; attested `unattested` (no session model
  metadata returned). `reviewer-2` requested and launched
  `openai/gpt-5.6-luna` (source `installation`, materialized
  `matched`); attested `unattested`. No cross-family claim is made from
  launch parameters alone; the resolver semantics were `distinct` as
  requested. Gates received no model.
- Advisory System One analysis after consolidation:
  `harpia_review_findings` (no `participant_id`, empty findings) returned
  `mode: advisory`, `status: no_suspicion_detected`, zero finding
  results, `automatic_correction: false`,
  `automatic_promotion: false`. Advisory only; it changed no severity
  and authorized no correction or promotion.
- Deviation report presented to the operator on 2026-12-14; awaiting
  operator disposition (approve / approve with accepted residual
  findings / corrective cycle). Nothing has been corrected or promoted
  automatically.

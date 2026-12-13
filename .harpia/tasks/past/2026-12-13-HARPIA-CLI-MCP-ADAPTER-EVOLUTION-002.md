---
signature_version: 2
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-002
kind: standard
status: promoted
date: '2026-12-13'
module: cli-adapter
objective: Decompose src/harpia/adapters/cli/app.py (750 lines) by moving existing
  code verbatim into focused modules, leaving app.py as a thin composition root; observable
  behavior (help text, prompts, output wording, exit codes) is identical before and
  after.
scope_summary: 'Mechanical move-only decomposition: help-inventory test first; move
  the three terminal interaction classes to an interactions module and the coordination/reconcile
  presenters to a presenters module; move per-command implementations (init, dev setup,
  update, uninstall, worktree, reconcile, root callback) to per-command modules; app.py
  keeps Typer construction, registration wiring, main() and re-exports the entrypoint/tests
  resolve today; update only test monkeypatch/import targets that move, with no assertion
  changes.'
keywords:
- card-002
- cli-adapter
- cli-mcp-adapter-evolution
- decomposition
- help-inventory
- move-only
- refactor
- typer
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: 'Decomposed src/harpia/adapters/cli/app.py (750 to 60 lines) move-only
  into interactions.py, presenters.py and commands/{root,dev_setup,init,update,uninstall,worktree,reconcile}.py;
  app.py is now a thin composition root (Typer construction, registration wiring in
  original order, main(), temporary facade re-exports) with entrypoint harpia.adapters.cli.app:main
  unchanged. Added help-inventory preservation test passing before/after; test changes
  limited to retargeting import/monkeypatch targets. Under appended operator authorization,
  architect corrected the pre-existing stale README doc-contract test (retargeted
  to docs/mcp-interface.md). Approved by operator with two accepted residuals: loose
  directory assertion in the new inventory test (closable at card 008) and facade
  __all__ omitting command callables from star-imports (closable at card 004).'
verification_summary: 'Implementer perimeter: focused CLI suites 59 passed; help inventory
  passed pre- and post-move. Architect gate: first uv run pytest exit 1 (1450 passed,
  1 pre-existing README/test drift failure unrelated to this diff); after authorized
  correction, rerun uv run pytest exit 0 (1451 passed, 682s), ruff check . clean,
  mypy clean (110 files). Reviewer pair submitted created reports (consolidated: 1
  Low inventory assertion, 1 Low duplicate-pair facade __all__; System One human_review_required/review_context_unavailable;
  architect advisory human_review_required/finding_malformed recorded as limitation).
  Optional gates cli-reviewer/qa-regression-reviewer bypassed by operator. Final context-reviewer
  handoff: modules.md CLI row updated only; diff validated by architect.'
source_path: .harpia/tasks/future/cli-mcp-adapter-evolution/002-cli-adapter-decomposition.md
---

# Task HARPIA-CLI-MCP-ADAPTER-EVOLUTION-002: CLI adapter decomposition (mechanical, move-only)

## Status and authorization

- Status: active
- Type: standard (refactor; no behavior change, no new classes)
- Authorization: operator explicitly launched the canonical dev cycle on
  2026-12-13 after the final open-question analysis reported no open
  questions for the approved plan. Source card:
  `.harpia/tasks/future/cli-mcp-adapter-evolution/002-cli-adapter-decomposition.md`.
- Dependency: card 001 design record
  (`.harpia/context/cli_mcp_adapter_evolution.md`), resolved 2026-12-13.
- Branch: `dev/cli-mcp-adapter-evolution` (verified current; tree clean at signing).
- Signing: `sign_task` outcome `created`; coordination `registered`.

## Objective

Decompose `src/harpia/adapters/cli/app.py` (750 lines) by moving existing
code verbatim into focused modules, leaving `app.py` as a thin composition
root. Observable behavior — help text, prompts, output wording, exit
codes — is identical before and after.

## Approved implementation plan (operator-approved proposal)

### 1. Help-inventory test first (in `tests/test_cli.py`)

Add a preservation inventory using `CliRunner` on `app`, asserting exit
codes and the presence of command/option names (identity inventory, not
golden text). Measured baseline on the pre-move code:

- Exit 0: `--help`, `dev --help`, `dev setup --help`, `init --help`,
  `update --help`, `uninstall --help`, `worktree --help`,
  `reconcile --help`.
- `--version` prints `harpia.__version__` and exits 0.
- Exit 2: no args, `uninstall` without `--apply`, `worktree` without
  required `--branch`/`--mode`, unknown subcommand.
- Option names present: root `--version`; `uninstall --apply`;
  `worktree --branch --mode --source --path --prepare`;
  `reconcile --check` and the `directory` argument.

The inventory must pass before the move and again, unchanged, after it.

### 2. Interactions module

New `src/harpia/adapters/cli/interactions.py`: move verbatim
`TerminalDevSetupInteraction`, `TerminalInitInteraction` and
`TerminalWorktreeInteraction` (the latter currently sits after `main()`
in `app.py`). Keep the duplicated `confirm_replacement` bodies as-is;
deduplication is a shared helper of card 004, out of scope here.

### 3. Presenters module

New `src/harpia/adapters/cli/presenters.py`: move verbatim
`_DIAGNOSTIC_PHRASES`, `_CONFLICT_DIAGNOSTICS`,
`_echo_coordination_state`, `_short_id`, `_parent_label` and
`_echo_reconcile_result`.

### 4. Per-command modules

New subpackage `src/harpia/adapters/cli/commands/` with one module per
command implementation, exposing the plain function (no Typer decorator,
no domain registration function — that is card 004):

- `root.py` — `command_group` (root callback, eager `--version`)
- `dev_setup.py` — `dev_setup`
- `init.py` — `init`
- `update.py` — `update`
- `uninstall.py` — `uninstall`
- `worktree.py` — `create_worktree_cli`
- `reconcile.py` — `reconcile_cli`

Bodies verbatim, including lazy imports inside `update`, `uninstall` and
`worktree`, and the `Annotated` signatures of `worktree`/`reconcile`.

### 5. Thin `app.py` composition root

`app.py` keeps only: Typer construction (`app`, `dev_app`, `add_typer`),
registration wiring in the current order via
`app.callback(invoke_without_command=True)(command_group)`,
`dev_app.command("setup")(dev_setup)`,
`app.command("init")(init)`, `app.command("update")(update)`,
`app.command("uninstall")(uninstall)`,
`app.command("worktree")(create_worktree_cli)`,
`app.command("reconcile")(reconcile_cli)`, `main()` unchanged, and facade
re-exports of the moved names tests resolve today (removed in card 004).
No interaction or presenter logic remains in `app.py`. The permanent
entrypoint `harpia.adapters.cli.app:main` must still resolve.

### 6. Test target updates only (no assertion changes)

- The two `dispatch` substitutions for `init` in `tests/test_cli.py`
  (currently patching `harpia.adapters.cli.app.dispatch`) move to the
  `init` command module (`harpia.adapters.cli.commands.init`), because
  `init` will resolve `dispatch` in that module's globals.
- `TerminalInitInteraction` imports and `typer.*` patches move to the
  interactions module; `_echo_coordination_state` imports/patches move
  to the presenters module.
- `tests/test_cli_worktree.py`, `tests/test_cli_reconcile.py`,
  `tests/test_dev_setup.py`, `tests/test_worktree_preparation.py` import
  only `app` from `harpia.adapters.cli.app`; no edit expected unless
  verification shows otherwise.

## Non-goals (excluded)

- Domain registration functions, shared parameter/policy helpers, presenter
  colocation (card 004).
- Any help text, prompt, option or exit-code change (card 008).
- MCP adapter, engine, installer and documentation changes.
- Any behavior change, new command, or new class.

## Permitted files

- `src/harpia/adapters/cli/app.py` (facade/composition only)
- New modules under `src/harpia/adapters/cli/` (`interactions.py`,
  `presenters.py`, `commands/**`) per the approved plan above
- `tests/test_cli.py`, `tests/test_cli_reconcile.py`,
  `tests/test_cli_worktree.py` (inventory test and import/monkeypatch
  targets only)
- `tests/test_dev_setup.py` and `tests/test_worktree_preparation.py` only
  if their `app` import is affected (not expected)

## Acceptance criteria

- [ ] Help-inventory test passes before and after the move, unchanged.
- [ ] Moved bodies are verbatim; `app.py` contains no interaction or
      presenter logic.
- [ ] Existing CLI suites pass with no assertion changes; entrypoint
      `harpia.adapters.cli.app:main` still resolves.
- [ ] No files outside the permitted list changed.

## Risks

- Registration-order drift changing help listing order (mitigated by the
  inventory test and by preserving the current wiring order).
- Circular imports if command modules imported the Typer apps (avoided:
  plain functions, wiring stays in `app.py`).
- Top-level-izing lazy imports (avoided: bodies stay verbatim).
- The eager root `--version` callback must be registered exactly as today.

## Roles

- Implementer: `backend-developer`
- Independent reviewers: `reviewer`, `reviewer-2`
- Optional gates: determined by Harpia MCP `select_gates` over the
  currently available registered gate IDs (recorded below); card 002
  suggests `cli-reviewer` and `qa-regression-reviewer`.
- Final context review: `context-reviewer` (after operator disposition,
  before promotion; may edit only `.harpia/context/**`)

## Verification ownership

- Implementer perimeter (focused, TDD loop; does NOT run the full suite):
  `uv run pytest tests/test_cli.py tests/test_cli_reconcile.py tests/test_cli_worktree.py`
  plus `tests/test_dev_setup.py tests/test_worktree_preparation.py` if touched.
- Architect hard gate (complete suite, exactly once, before review launch):
  `uv run pytest`
- Architect also runs: `uv run ruff check .` and `uv run mypy`
  (recorded with exact command, exit code, warnings, duration, limitations).
- Reviewers/gates use the architect's recorded full-suite evidence and do
  not rerun repository suites unless explicitly authorized here.
- After the architect suite passes, application/test files are frozen.
  Any later authorized change invalidates that evidence and requires a
  new architect-owned full-suite run before promotion.

## Gate selection record

- `select_gates` result: `status: selected`.
  Answers: `yes` = `qa-regression-reviewer`, `cli-reviewer`;
  `no` = `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`,
  `screen-design-reviewer`, `system-design-reviewer`,
  `auth-and-secrets-reviewer`, `performance-reviewer`,
  `concurrency-reviewer`, `observability-reviewer`,
  `filesystem-reviewer`, `security-reviewer`; `unclear` = none.
- Selected set: `qa-regression-reviewer`, `cli-reviewer`.
  `operator_confirmation_required: false` (all answers definite; launched
  without an additional confirmation, per the canonical cycle).
- Resolved instance: family `fam_ea8842589dfb460ab8c4eb1bddba6c3f`,
  instance `inst_a763d60a7246407492d2cce234ea14d7`, root
  `/home/kerestes/Documentos/Emporio_Mkt/git/Harpia_Skills`.

## Implementer evidence and architect hard gate record

### Implementer perimeter (backend-developer, reported)

- Help-inventory test added first and passed on the original `app.py`
  (`uv run pytest tests/test_cli.py::test_help_inventory_preserved -q`
  → 1 passed, exit 0), and passed again after the move.
- Perimeter after the move:
  `uv run pytest tests/test_cli.py tests/test_cli_reconcile.py tests/test_cli_worktree.py -q`
  → 59 passed, exit 0 (run after the move and again after scoped ruff
  formatting fixes).
- Scoped `ruff check` on touched files and scoped `mypy` on
  `src/harpia/adapters/cli/**`: clean (implementer-run; architect gate
  below is the authoritative full run).
- Verbatim claim by implementer: every moved block asserted
  byte-identical by line-range extraction; `app.py` contains no
  interaction/presenter logic; lazy imports preserved; no command module
  imports `app`/`dev_app`. Architect spot-inspected `app.py` (60 lines,
  wiring order preserved) and the `tests/test_cli.py` diff (inventory
  test added; only import/monkeypatch targets retargeted, no assertion
  changes). Full verbatim judgment remains subject to review.

### Architect-owned hard gate (exactly one complete-suite run)

- Complete suite: `uv run pytest`
  → **exit 1; 1450 passed, 1 failed; duration 635s** (pytest-reported
  634.64s). The suite was run exactly once; no rerun was authorized or
  performed. All CLI suites in the run passed (no failures under
  `tests/test_cli.py`, `test_cli_reconcile.py`, `test_cli_worktree.py`,
  `test_dev_setup.py`, `test_worktree_preparation.py`).
- Failure: `tests/test_architect_cycle_contract.py::test_readme_mcp_contracts_match_implemented_tools`
  asserts `README.md` contains the `` `decide_stack` | Produce read-only
  catalog-backed technology proposals ... `` table line.
- Pre-existing / out-of-scope evidence: `git diff HEAD` for this task
  touches neither `README.md`, nor
  `tests/test_architect_cycle_contract.py`, nor `src/harpia/adapters/mcp/**`;
  current `README.md` contains no `decide_stack` string at all. The test
  was last touched by `89224fa` and `README.md` by the later docs
  restructure `fbd3714`, both before this task. The failure is therefore
  not caused by this decomposition.
- Lint: `uv run ruff check .` → exit 0, "All checks passed!".
- Types: `uv run mypy` → exit 0, "Success: no issues found in 110 source
  files".

### Gate disposition

- **Progression is BLOCKED before review launch**: the complete suite
  exited 1, so per the canonical cycle no reviewer or gate has been
  launched and no model resolution for the reviewer pair has been
  requested yet.
- Fixing this failure inside this task is not possible within scope:
  `README.md` is a documentation change and the test is outside the
  permitted files, and changing its assertion is prohibited here.
- Awaiting an explicit operator disposition: (a) authorize a separate
  correction for the README/test contract drift, after which the
  architect reruns the complete suite before review; (b) explicitly
  accept this pre-existing failure as a recorded residual/override and
  authorize review launch despite the red gate (recorded as an override,
  never as a passing suite); or (c) stop the cycle here.
- Application/test files are treated as frozen pending that disposition;
  any authorized change requires a new architect-owned complete-suite run.

### Gate failure characterization (architect follow-up, operator question)

- The failing test (`test_readme_mcp_contracts_match_implemented_tools`,
  last touched by `89224fa`) hardcodes that the root `README.md` contains
  specific MCP-contract sentences.
- Commit `fbd3714` ("docs: establish contribution protocol and restructure
  documentation", before this task) slimmed `README.md` (251 lines; zero
  occurrences of `decide_stack`/`sign_task`) and moved the MCP interface
  documentation to `docs/mcp-interface.md`, which the README now links
  under "Further documentation". That commit did not update this test.
- In `docs/mcp-interface.md` the `decide_stack` table sentence still
  matches the tested substring (line 12) and "creates only the signed
  header" is present (line 35), but the `sign_task` table line was
  reworded (line 16: "Create the exact instance's signed current-task
  header; a consented overwrite archives the predecessor first"), so
  even a retargeted exact-sentence assertion would fail there.
- No MCP behavior changed: `decide_stack` project-independence and
  header-only `sign_task` creation are covered behaviorally elsewhere
  (e.g. `tests/test_mcp_decide_stack.py`, `tests/test_mcp_task_signing.py`).
  The red test is a stale documentation-location/wording contract, not a
  behavior regression from this decomposition.
- Candidate corrections (require explicit operator authorization; scope is
  outside this task's permitted files and its no-assertion-change rule):
  (a) retarget the test to `docs/mcp-interface.md` with loose semantic
  fragments (tool names, "project-independent", "creates only the signed
  header", absence of the stale claims), preserving the doc-sync intent
  without pinning whole sentences; (b) delete the doc-string test and
  rely on the behavioral tests only. Restoring the MCP table to the root
  README would contradict the deliberate `fbd3714` restructure.
  Recommendation: (a). After any authorized test change, the architect
  reruns the complete suite before review launch.

## Operator overrides appended at activation gate (2026-12-13)

Append-only record (signed header untouched): the operator authorized
(1) the architect to make the option-1 gate-unblocking correction
directly ("faz vc mesmo") instead of delegating it, retargeting the
stale documentation-contract test to `docs/mcp-interface.md` with loose
semantic fragments; (2) a fresh architect-owned complete-suite run after
that test change; and (3) proceeding to review with the independent
reviewer pair only, without the selected optional gates
(`cli-reviewer`, `qa-regression-reviewer`).

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-13"
    authorized_by: operator
    scope: "Option-1 correction of tests/test_architect_cycle_contract.py (retarget to docs/mcp-interface.md, semantic fragments) executed directly by the architect to unblock the hard gate"
    skipped_stages:
      - delegated-implementation
    reason: "Operator explicitly authorized the architect to make this simple correction directly"
  - type: operator-bypass
    authorized_at: "2026-12-13"
    authorized_by: operator
    scope: "Optional gates cli-reviewer and qa-regression-reviewer selected by select_gates for this cycle"
    skipped_stages:
      - cli-reviewer
      - qa-regression-reviewer
    reason: "Operator decided to proceed with reviewers only"
```

Skipped-validation disclosure: the two optional gates above will not run
and produce no evidence for this cycle; the independent reviewer pair
and the advisory finding analysis still run. The delegating-implementation
skip covers only the micro-correction above, not the decomposition,
which was implemented by `backend-developer`.

### Additional architect suite run (authorized)

- Reason: the option-1 test correction above changed a test file after
  the first complete-suite run, invalidating that evidence; per the
  canonical cycle the architect reruns the complete suite before review.
- Exact command: `uv run pytest` (run once for this rerun).
- Pre-rerun structural verification of the direct correction:
  `uv run pytest tests/test_architect_cycle_contract.py::test_mcp_interface_doc_matches_implemented_tools -q`
  → 1 passed, exit 0; `uv run ruff check tests/test_architect_cycle_contract.py`
  → All checks passed.

### Architect rerun result and review launch record

- Rerun complete suite: `uv run pytest` → **exit 0; 1451 passed;
  duration 682s** (pytest-reported 679.98s). This supersedes the first
  (failed) gate run; the first run's pre-existing failure and its
  correction are recorded above.
- Final-state lint/types after the correction: `uv run ruff check .`
  → exit 0; `uv run mypy` → exit 0 (110 source files).
- Application/test files are now FROZEN for review. Any later change
  requires a new architect-owned complete-suite run before promotion.
- Optional gates: NOT launched, per the appended operator bypass
  (`cli-reviewer`, `qa-regression-reviewer` skipped; see Lifecycle
  events). Review proceeds with the independent reviewer pair only.
- Reviewer model resolution (`resolve_reviewer_models`, live, at launch):
  harness `OpenCode`, semantics `distinct`, materialized drift `false`.
  Requested: `reviewer` → `mimo/mimo-V2.6-pro` (source `installation`,
  materialized `matched`); `reviewer-2` → `openai/gpt-5.6-luna`
  (source `installation`, materialized `matched`). Requested values are
  passed explicitly per launch; attested identity is recorded only if
  the harness returns session model metadata, otherwise unattested.
  No cross-family claim is made from launch parameters alone.

### Reviewer launch failure disclosure (reviewer)

- First `reviewer` launch with the resolved string `mimo/mimo-V2.6-pro`
  failed before starting: the harness reported that model string as not
  available. No session ran and no submission was fabricated.
- Catalog lookup (`tools.opencode.models`, query "mimo") shows the same
  model under harness-canonical ID `mimo/mimo-v2.6-pro` (provider
  `mimo`, lowercase `v`). The architect relaunched `reviewer` with that
  catalog ID; this is a disclosed ID-format translation of the resolved
  assignment, not a silent model substitution. Requested remains
  recorded as above; attested remains unattested unless the harness
  returns session model metadata.
- `reviewer-2` launched with `openai/gpt-5.6-luna` (exact catalog ID
  exists under provider `openai`).

## Review consolidation and advisory record

### Participant receipts (participant mode, isolated initial reviews)

- `reviewer`: outcome `created`, 2 findings (1 Low, 1 Informational),
  `submission_sha256` recorded in report front matter; report
  `.harpia/tasks/findings/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-002/reviewer.md`.
  Requested model `mimo/mimo-v2.6-pro` (catalog ID for resolved
  `mimo/mimo-V2.6-pro`); attested: unattested (no session model metadata
  returned). Disclosure by reviewer: a grep incidentally displayed one
  line of a peer report; it was not opened or consulted and played no
  part in the review.
- `reviewer-2`: outcome `created`, 1 finding (Low); report
  `.harpia/tasks/findings/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-002/reviewer-2.md`.
  Requested model `openai/gpt-5.6-luna`; attested: unattested.
- No cross-family diversity claim is made from launch parameters alone.
- Optional gates `cli-reviewer`/`qa-regression-reviewer`: not launched
  per appended operator bypass.

### Consolidated deviation report (ordered Critical > High > Medium > Low > Informational)

No Critical, High, or Medium findings. Three participant findings
consolidate into two distinct deviations:

1. **Low — `cli-help-inventory-directory-argument-loose-substring`**
   (`reviewer`): `tests/test_cli.py:86` asserts `"directory" in
   reconcile_help`, which also matches the argument's help prose, so a
   rename of the positional argument (proven by isolated mutation) would
   pass the inventory undetected. Confirmed test-precision deviation;
   delivered CLI behavior is unaffected and the move itself is not
   implicated. Potential solution: bind the usage token `[DIRECTORY]`
   instead of prose. Frozen-file note: correction needs an authorized
   change plus a new architect suite run, or deferral to card 008.
2. **Low — facade `__all__` omits moved command callables (duplicate
   pair, severity disagreement recorded)**: `R2-CLI-002-001`
   (`reviewer-2`, Low) and `app-facade-all-narrows-star-import-surface`
   (`reviewer`, Informational) describe the same root cause:
   `src/harpia/adapters/cli/app.py:25-33` declares `__all__` with seven
   names, so `from harpia.adapters.cli.app import *` no longer exports
   the seven command functions it exported pre-move, while direct
   imports, attribute access, registered commands, and the
   `harpia.adapters.cli.app:main` entrypoint are unchanged and no
   in-repo consumer star-imports the module. Presented once at the
   higher claimed level (Low) with both attributions. Potential
   solution: add the command names to `__all__` (or record the narrowed
   facade as an accepted trail-internal change closed by card 004's
   facade removal).

Both reviewers independently verified the four acceptance criteria
against the repository (verbatim bodies, thin composition root,
inventory before/after, no assertion changes beyond retargeting,
entrypoint resolution, permitted-file scope), subject to the findings
above.

### System One metadata (advisory only)

- Participant reports: all three findings carry disposition
  `human_review_required` (raw status `human_review_required`), triage
  tags: none, alerts: none, diagnostics: `review_context_unavailable`.
  Disposition and triage are presented side by side and were not merged
  into severity; System One changed no severity and accepted/rejected
  nothing.
- Architect advisory call (`harpia_review_findings`, no
  `participant_id`, after consolidation): mode `advisory`, status
  `human_review_required`; per-finding status
  `human_review_required` with diagnostic `finding_malformed`, no
  alerts, no dimensions, model `null` (all three findings);
  `automatic_correction: false`, `automatic_promotion: false`,
  `original_findings_preserved: true`. Recorded as an unavailable/
  uncertain advisory outcome — a limitation, never a successful review.
  No retry was made; the call corrected nothing and promoted nothing.

### Awaiting operator disposition

No correction or promotion has been performed. Awaiting one of:
approve with the two deviations recorded as accepted residuals
(DEV-01 closable in card 008's inventory hardening; DEV-02 closable at
card 004 facade removal), or request a corrective cycle (deprecate this
task and open a correction-only task), after which the final
context-reviewer handoff and `promote_task` would follow the canonical
flow.

### Architect clarification: hypothetical-impact characterization

Operator asked whether the consolidated findings are only hypothetical
cases. Architect verified independently (supplemental, no repo change):

- DEV-02 mechanism is a real, present, measured surface difference:
  star-import of the pre-move `app.py` (HEAD) exports 35 names including
  all seven command functions; star-import of the new facade exports
  only the `__all__` names and no command callable, while direct
  attribute/import access (`harpia.adapters.cli.app.init`) still works.
  Repository grep finds zero star-import consumers of the CLI adapter
  module. The harmful case (an external wildcard consumer) is
  hypothetical/unobserved; the trail's design record tolerates internal
  import breakage on the branch and card 004 removes the facade.
- DEV-01's weak assertion is a real present property of the new test
  (`"directory"` also occurs in help prose: 4 occurrences in
  `reconcile --help`, including the rendered lowercase usage token
  `[directory]` — note the reviewer's suggested uppercase `[DIRECTORY]`
  does not match this Typer rendering). The failing case (a future
  argument rename passing undetected) is hypothetical; no current CLI
  behavior is wrong.
- Classification: both are confirmed low-impact deviations whose
  harmful impact is prospective/hypothetical; neither is a delivered
  behavior defect and neither breaks an acceptance criterion as worded.

## Operator disposition (2026-12-13)

- Disposition: **approved with accepted residual findings; promote**.
  The operator confirmed both consolidated deviations are
  prospective/hypothetical-impact cases (architect verification and
  classification recorded above) and explicitly authorized promotion
  ("entao pode promover").
- Accepted residuals (not corrected in this task):
  - DEV-01 (Low): loose `directory` substring assertion in the new
    help-inventory test (`tests/test_cli.py:86`); closable by binding
    the rendered lowercase `[directory]` usage token in a follow-up
    (e.g. card 008 inventory hardening), requiring its own suite run.
  - DEV-02 (Low, duplicate pair): facade `__all__` omits the seven moved
    command callables from star-import exports; no in-repo consumer is
    affected and card 004 removes the facade.
- Approval with residuals is not a correction: no application/test file
  changes follow from this disposition, and the frozen state and the
  passing rerun suite evidence stand as recorded.
- Next canonical steps: final `context-reviewer` handoff; architect
  validates its context diff; then `promote_task` with
  `status: promoted` relaying this disposition.

## Final context handoff validation (architect)

- Context-reviewer diff reviewed: exactly one line changed in
  `.harpia/context/modules.md` (CLI row entrypoints updated to the
  decomposed layout; responsibility cell unchanged). `git diff --check`
  clean; no other `.harpia/context/**` file changed; no new context
  document created.
- Validation: every named entrypoint exists in its claimed module
  (imports in the 60-line `app.py` plus the moved modules themselves);
  the temporary trail record `cli_mcp_adapter_evolution.md` was
  deliberately left as dated pre-decomposition history; behavior-only
  context documents needed no change.
- Noted, left untouched as pre-existing and out of scope: the context
  index catalog describes the temporary trail record as deleted at
  "card 008" while the record itself says card 010; card 010 closure
  owns that cleanup.
- Architect validation result: context diff ACCEPTED. Proceeding to
  `promote_task` with status `promoted`, relaying the operator
  disposition above (approved with DEV-01/DEV-02 accepted residuals).

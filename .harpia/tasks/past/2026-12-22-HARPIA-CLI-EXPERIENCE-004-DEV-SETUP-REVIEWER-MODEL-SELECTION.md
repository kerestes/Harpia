---
signature_version: 2
task_id: HARPIA-CLI-EXPERIENCE-004-DEV-SETUP-REVIEWER-MODEL-SELECTION
kind: standard
status: promoted
date: '2026-12-22'
module: engine, cli
objective: Make dev setup propose the reviewer-pair model choice explicitly and surface
  shared-model consequences.
scope_summary: 'Option C: restructure dev-setup reviewer-pair prompts with a shared-semantics
  warning, add a post-setup resolved-assignment summary, and emit an informational
  reviewers_shared diagnostic finding; project-local writes only.'
keywords:
- cli
- dev-setup
- model-selection
- project-config
- reviewer-models
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Option C implemented and promoted with the participant findings preserved
  as accepted unresolved residuals. Dev setup now explicitly presents the reviewer-pair
  model choice, reports the resolved reviewer assignment and semantics, and diagnostics
  emits reviewers_shared for shared semantics. No finding is claimed corrected. Card
  003 remains deferred.
verification_summary: 'Implementer perimeter: 187 passed. Architect hard gate: uv
  run pytest -q exit 0, 2076 passed, 2 pre-existing FastMCP deprecation warnings,
  1162.41s. uv run ruff check . exit 0. uv run mypy exit 0 (138 source files). Final
  context-reviewer handoff updated four context documents only; git diff --check --
  .harpia/context exit 0. Participant reports from reviewer, reviewer-2, and cli-reviewer
  persisted; qa-regression-reviewer submitted no batch. Advisory harpia_review_findings
  returned human_review_required with finding_malformed for all seven positions and
  was not treated as successful review evidence.'
source_path: .harpia/tasks/future/cli-experience-evolution/004-dev-setup-reviewer-model-selection.md
---

# Task: dev setup reviewer-model selection (card 004, option C)

## Status and authorization

- Status: active. The operator authorized the canonical cycle on 2026-12-22
  ("pode implementar a opcao C como sugerido, pode lancar o ciclo canonico de dev").
- Operator decision: option C (both A and B), recorded on the future card at
  `.harpia/tasks/future/cli-experience-evolution/004-dev-setup-reviewer-model-selection.md`
  before activation.
- Source intent: future card 004 of the `cli-experience-evolution` trail. The
  future card is intent; this signed task carries the authorization.
- Card 003 (non-interactive CLI handling) is deferred by the operator. The
  pending dependency is recorded in Risks; new prompts must not hang without a
  terminal.

## Plan objectives

- OBJ-001: Fresh interactive dev setup presents the reviewer-pair model decision explicitly: first model, then an explicit question about a second distinct model, with the shared-semantics warning when only one model is used.
- OBJ-002: The post-setup report states the resolved reviewer assignment (reviewer/reviewer-2 models, source, distinct/shared/none semantics).
- OBJ-003: Diagnostics emit an informational `reviewers_shared` finding when both reviewers share one model.
- OBJ-004: Focused tests cover the new prompt flow, the summary, and the finding; the task-declared complete suite and static checks pass.

## Objective

Ensure contributor setup explicitly offers the reviewer-pair model decision,
explains single-model shared semantics, reports the resolved reviewer
assignment after setup, and keeps the shared semantics visible in
status/doctor diagnostics.

## Scope and non-goals

### Included (option C = A + B)

- A: restructure `TerminalDevSetupInteraction.choose_agents` prompts to name
  the reviewer-pair semantics: first-model prompt, explicit question about a
  second distinct model, shared-semantics warning when the second model is
  declined; keep the one-configured-model suggestion and the
  two-configured-model suggestion flows; validate identifiers with existing
  rules; keep writes in `project.yml` agents.
- A/C: post-setup resolved-assignment summary computed with the shared
  resolver `resolve_reviewer_model_assignment` using the same inputs the
  materialization uses, added to `DevSetupResult` and echoed by the CLI
  command.
- B: informational `reviewers_shared` finding in the diagnostics use case when
  resolved semantics is `shared` (both `checked` and `installation_only`
  states).
- Update focused tests: `tests/test_dev_setup.py`,
  `tests/test_reviewer_model_resolution.py`, `tests/test_cli_diagnostics.py`,
  `tests/test_diagnostics.py`.

### Excluded

- Changing reviewer resolution precedence or the project-first rule.
- Global configuration writes during dev setup.
- New model catalogs, provider discovery, or automatic model choices.
- Silent reuse of the System One credential flow for model selection.
- Presentation-layer changes (card-001/002 renderers are not in the permitted
  perimeter; findings rendering is generic).
- Card 003's automation-input/exit-code contract (deferred; recorded below).

## Permitted files

- `src/harpia/engine/use_cases/dev_setup.py`
- `src/harpia/engine/requests.py` (only if the `DevSetupInteraction` protocol
  genuinely requires a change; the plan expects no protocol change)
- `src/harpia/adapters/cli/commands/project_lifecycle/interactions.py`
- `src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py`
- `src/harpia/engine/use_cases/diagnostics.py` (option B finding)
- `tests/test_dev_setup.py`
- `tests/test_reviewer_model_resolution.py`
- `tests/test_cli_diagnostics.py`
- `tests/test_diagnostics.py`

## Acceptance criteria

- [ ] A fresh interactive dev setup presents the reviewer-pair decision
      explicitly: a first-model prompt, then an explicit question about a
      second distinct model, explaining that one model is shared by both
      reviewers (no cross-family independence) and that two distinct models
      make the reviewers independent.
- [ ] With one configured model the suggestion is kept, the question is framed
      in reviewer-pair terms, and declining the second model surfaces the
      shared-semantics warning.
- [ ] With two configured models the existing suggestion flow is kept (first
      two models).
- [ ] The post-setup report states the resolved reviewer assignment and
      semantics (reviewer/reviewer-2 models, source, distinct/shared/none).
- [ ] Diagnostics emit an informational `reviewers_shared` finding when
      semantics is `shared`; no such finding when semantics is `distinct` or
      `none`.
- [ ] No global configuration is written; project writes follow existing
      replacement-confirmation rules.
- [ ] Without a terminal, new prompts fail explicitly (no hang): all new
      prompts stay inside the existing `choose_agents` call whose
      EOF/cancellation mapping the engine already handles; the card-003
      pending dependency is recorded.
- [ ] Focused tests cover fresh setup, one configured model, two configured
      models, the shared-model warning, and the `reviewers_shared` finding.
- [ ] The task-declared complete suite, `ruff check .`, and `mypy` pass
      (architect-recorded).

## Verification

Test ownership per the canonical cycle:

- Implementer task-perimeter commands (TDD loop; do not run the complete
  suite):
  `uv run pytest -q tests/test_dev_setup.py tests/test_reviewer_model_resolution.py tests/test_cli_diagnostics.py tests/test_diagnostics.py`
- Architect hard gate (complete suite, exactly once before review launch):
  `uv run pytest -q`
- Static checks recorded by the architect at the hard gate:
  `uv run ruff check .` and `uv run mypy`
- Reviewers and gates rely on the architect's recorded full-suite evidence and
  do not rerun repository test suites unless the architect explicitly
  authorizes a command and records the reason.

## Risks

1. Existing interaction tests and any automation relying on the single-prompt
   flow need disposition (card risk 2); the CliRunner input-driven tests in
   `tests/test_dev_setup.py` are the concrete case.
2. Materialization uses the first two project models; a second model changes
   native agent materialization — materialization plan tests must stay green
   (card risk 3).
3. Card 003 (non-interactive CLI handling) is deferred by the operator. The
   pending dependency is recorded here; this task must not regress the current
   non-TTY behavior, and the full card-003 contract (automation inputs,
   exit-code distinctions) remains pending.

## Agents, reviewers, and gates

- Implementer: `backend-developer` (available and authorized in this harness
  for delegated backend/CLI-engine implementation).
- Independent reviewers: `reviewer` and `reviewer-2`, models resolved live
  through MCP `resolve_reviewer_models` immediately before launch.
- Optional gates: pending `select_gates` result (recorded below after
  selection).
- Final context review: `context-reviewer` in a normal completed cycle.

## Worktree plan

Executes in the `Harpia_CliExperience` worktree on
`trail/cli-experience-evolution`. Independent of cards 000–002 (already
promoted); card 003 deferred with the pending dependency recorded above.

## Completion evidence

To be filled during the cycle.

## Deviation report and operator disposition

No findings yet.

## Implementation triage and diff inspection (2026-12-22)

- `implementation_triage` (jev-1.14.0): status `assessed`; OBJ-001, OBJ-002,
  OBJ-003, OBJ-004 all `reported_coverage`. Advisory comparison with the
  unverified implementer report; not evidence of implementation, tests,
  reviews, or completion. Limitation recorded by the tool: advisory only.
- Diff inspection: exactly 7 files changed, all within the permitted
  whitelist (4 production + 3 test); 450 insertions / 6 deletions.
  `src/harpia/engine/requests.py` unchanged (no protocol change was needed;
  all prompts stay inside the existing `choose_agents` call).
  `tests/test_reviewer_model_resolution.py` unchanged with the implementer's
  explanation (resolver read-only and unaffected); it runs green inside the
  perimeter.
- Production inspection found no material inconsistency within the task
  objective and perimeter: the post-setup summary uses the shared resolver
  with the exact materialization inputs; the `reviewers_shared` finding is
  informational in both diagnostics states; existing findings
  (`reviewer_drift`, `reviewers_unavailable`) and the presentation layer are
  untouched; the two+-configured decline fallback is preserved.
- Implementer perimeter evidence: focused command exit 0, 187 passed
  (baseline 173, +14 new tests), 468.89s; `ruff check .` and `mypy`
  self-feedback exit 0. The complete suite was not run by the implementer,
  per test ownership.
- Architect hard gate: complete suite `uv run pytest -q` launched after this
  inspection; the result is recorded below when it completes.
- Architect static checks (run alongside the suite, read-only):
  `uv run ruff check .` exit 0 ("All checks passed!"); `uv run mypy` exit 0
  ("Success: no issues found in 138 source files").

## Architect hard-gate suite result (2026-12-22)

- Command (task-declared complete suite, run exactly once by the architect):
  `uv run pytest -q`
- Exit code: 0. Result: 2076 passed, 2 warnings, 1162.41s (19:22).
- Warnings: the two pre-existing FastMCP deprecation warnings in
  `tests/test_stack_integration_phase4.py` (`Tool.inputSchema` /
  `Tool.outputSchema`), unchanged from the recorded baseline; no new warnings.
- Delta observation: 2076 vs the 2062 passed recorded at the previous cycle's
  hard gate — consistent with the +14 new tests reported by the implementer.
- Full log: `/tmp/opencode/HARPIA-CLI-EXPERIENCE-004-DEV-SETUP-REVIEWER-MODEL-SELECTION/full-suite.log`.
- Limitations: the suite was run on the architect's machine against the
  current working tree; warnings are pre-existing and not addressed by this
  task.
- Freeze: application and test files are frozen from this point. Reviewers
  and gates are read-only and rely on this recorded evidence; any later
  authorized application/test change invalidates this suite evidence and
  requires a new architect-owned full-suite run before promotion.

## Review results (2026-12-22, in progress)

- `qa-regression-reviewer` (gate, requested model `openai/gpt-5.6-luna`):
  completed with zero confirmed findings across all severities; per the
  empty-batch rule it submitted no batch, so **no MCP participant receipt
  exists** — this is a conversational no-findings assessment, not a submitted
  report. Its stated limitation: non-TTY behavior relies on the recorded suite
  evidence and CliRunner-based tests; it did not rerun tests (per policy).
- `reviewer` (requested model `mimo/mimo-v2.6-pro`, requested but unattested):
  completed — 1 finding: Low `F-001` (the fresh-setup decline of the second
  model prints no shared-semantics warning at the decision point, unlike the
  one-configured decline path; literal acceptance criteria met, plan-objective
  OBJ-001/scope-A fidelity gap). MCP receipt: outcome `created`, status
  `human_review_required`, report at
  `.harpia/tasks/findings/HARPIA-CLI-EXPERIENCE-004-DEV-SETUP-REVIEWER-MODEL-SELECTION/reviewer.md`
  (sha256 as reported: e9be054c…f14d32). Supplemental isolated probes only;
  no repository tests run (per policy). Observation recorded by the reviewer:
  the engine's `EOFError`/`StopIteration` mapping does not intercept the
  terminal adapter's EOF (typer raises `Abort`; closed fd raises `RuntimeError`)
  — behavior identical to pre-change prompts, no regression, within the
  deferred card-003 contract.
- `reviewer-2` (requested model `mimo/mimo-v2.6-pro`, requested but unattested):
  completed — 3 findings: Medium `R2-01-unsanitized-model-echo` (the
  post-setup summary and decline warning echo model identifiers raw, while
  diagnostics renders the same value class through `_identifier`; a
  URL-with-userinfo model prints credentials verbatim — demonstrated live);
  Low `R2-02-EOF-cancellation-mapping-bypass` (typer `Abort` bypasses the
  engine's `(EOFError, StopIteration)` mapping cited by the acceptance
  criterion; the run still fails explicitly with no writes and there is no
  regression, but the criterion's mechanism clause is false and the new
  test's oracle cannot detect it); Informational
  `R2-03-fresh-decline-warning-asymmetry` (overlaps reviewer `F-001`).
  MCP receipt: outcome `created`, status `alert_detected`, report at
  `.harpia/tasks/findings/HARPIA-CLI-EXPERIENCE-004-DEV-SETUP-REVIEWER-MODEL-SELECTION/reviewer-2.md`
  (sha256 as reported: 6ac3cc1d…abd81).
- `cli-reviewer` (gate, harness default; first launch cancelled by the harness,
  relaunched at operator direction "chame o cli novamente"):
  completed — 3 findings, all Informational:
  `CLI-001-raw-model-identifier-echo` (the post-setup summary and decline
  warning interpolate model identifiers raw while diagnostics redacts the same
  value class via `_identifier`; demonstrated live with a userinfo URL; no
  criterion violation, hygiene inconsistency; overlaps reviewer-2's Medium
  `R2-01` at a different severity);
  `CLI-002-decline-warning-asymmetry` (decision-point shared warning exists
  only in the one-configured path; overlaps `F-001`/`R2-03`);
  `CLI-003-eof-mapping-mechanism-clause` (click converts EOF to `Abort`, so
  the engine's `(EOFError, StopIteration)` mapping never fires; the observable
  contract — explicit failure, exit 1, no hang, zero writes — is preserved, no
  regression; overlaps `R2-02`).
  MCP receipt: outcome `created`, status `human_review_required`,
  report at
  `.harpia/tasks/findings/HARPIA-CLI-EXPERIENCE-004-DEV-SETUP-REVIEWER-MODEL-SELECTION/cli-reviewer.md`
  (sha256 as reported: 2f162dcf…6185d1561b).
  The gate noted a possible short-id vs full-id report-directory divergence
  caused by a typo in this task's earlier record; that typo was corrected
  before the gate's report was persisted, and all participant reports are in
  the full-id directory (verified by listing). No bundle consolidation is
  needed.

## Advisory finding analysis and consolidated deviation report (2026-12-22)

- Canonical advisory `harpia_review_findings` call (no `participant_id`):
  overall status `human_review_required`; all seven positions returned
  diagnostic `finding_malformed` with empty dimensions and alerts;
  `original_findings_preserved: true`; no automatic correction or promotion.
  Recorded as a limitation: the advisory analysis produced no usable
  per-finding dispositions and is NOT treated as a successful review (matches
  the recorded card-002 precedent). Disposition proceeds to the operator on
  the participant findings and the System One metadata from the
  `resume_findings` front matter only.
- Participants present: `cli-reviewer` (3 findings), `reviewer` (1),
  `reviewer-2` (3). `qa-regression-reviewer` absent (no batch submitted; its
  conversational no-findings assessment is recorded above).
- Consolidated ordered report presented to the operator: 0 Critical, 0 High,
  1 Medium (`R2-01`, overlapping `CLI-001` at Informational), 2 Low
  (`F-001`, overlapping `R2-03`/`CLI-002`; `R2-02`, overlapping `CLI-003`),
  4 Informational (overlaps). Three distinct issues across seven attributed
  findings; severity disagreements between participants are presented as
  reported, not merged.
- Operator disposition: pending.

## Operator disposition (2026-12-22)

- The operator authorized promotion ("pode promover") after receiving the
  consolidated deviation report.
- The reported findings remain unresolved and are recorded as accepted
  residual risk for this promotion; none is described as corrected. The
  advisory analysis limitation and all participant attribution remain part of
  the final task record.

## Final context handoff (2026-12-22)

- `context-reviewer` completed the required final handoff and updated only
  `.harpia/context/current_state.md`, `architecture.md`, `modules.md`, and
  `decisions.md` with verified current behavior, ownership, the option-C
  decision, architect verification, advisory-review limitation, and accepted
  residual findings.
- No facts were removed; no index or optional context document changed; no
  application, test, task, or findings file was edited by the handoff.
- Architect validation: `git diff --check -- .harpia/context` exit 0; the
  context diff was inspected and is limited to factual ownership/current-state
  updates. No test suites were rerun by the context reviewer.

## Completion evidence and final disposition

- Implementer perimeter: 187 passed, exit 0; `uv run ruff check .` exit 0;
  `uv run mypy` exit 0.
- Architect hard gate: `uv run pytest -q` exit 0, 2076 passed, 2
  pre-existing FastMCP deprecation warnings, 1162.41s (19:22).
- Reviews: reviewer, reviewer-2, and cli-reviewer submitted persisted
  participant reports; qa-regression-reviewer returned a conversational
  zero-finding assessment but no batch/receipt. Seven participant findings
  were consolidated into three distinct issues. The advisory analysis was
  `human_review_required`/`finding_malformed` for all positions and is not
  treated as successful review evidence.
- The operator authorized promotion after the deviation report. Promotion
  preserves all findings as accepted unresolved residuals; no finding is
  claimed corrected. Card 003 remains deferred.
- Promotion receipt is produced by `promote_task` after this record is
  archived; no promotion is claimed until that receipt is returned.

## Reviewer model resolution and launch record (2026-12-22)

- Live `resolve_reviewer_models` immediately before launch: harness OpenCode;
  semantics `shared`; `materialized_drift` false (both slots `matched`).
- Requested assignments: reviewer → `mimo/mimo-v2.6-pro` (source: project),
  reviewer-2 → `mimo/mimo-v2.6-pro` (source: project). Shared semantics: one
  model serves both reviewer slots; both reviewers are launched with this
  explicit model.
- Attestation: the harness does not return model metadata for launched
  subagent sessions; both assignments are recorded as requested but
  unattested. Because the resolution is shared, no cross-family diversity
  claim is made, and no family is claimed for the implementer either.
- Gates: `cli-reviewer` launched at the harness default (no explicit model
  requested). `qa-regression-reviewer` launched with the operator-requested
  explicit model `openai/gpt-5.6-luna` (validated active OpenAI-provider chat
  model; plain reference, no variant); recorded as requested but unattested.
- All four participants were launched with the task directory, their declared
  participant_id, and the one-batch submission duty; initial reports remain
  isolated; reviewers and gates are read-only and rely on the architect's
  recorded suite evidence.

## Participant model requests (2026-12-22)

- The operator requested that the `qa-regression-reviewer` gate be launched
  with the explicitly passed model `openai/gpt-5.6-luna` ("eu quero que pro qa
  regression vc selecione o openai/gpt-5.6-luna"). The identifier was
  validated as an active OpenAI-provider chat model; no variant was requested,
  so the plain reference is used.
- Optional gates receive no model from `resolve_reviewer_models`; this is an
  operator-directed explicit launch parameter for that gate only.
- At launch: pass the model explicitly, record the requested value here, and
  record the attested model only where the harness actually returns model
  metadata; otherwise record it as requested but unattested. No model-family
  claim is made from launch parameters alone.
- `cli-reviewer` remains on the harness default (no explicit model requested).
  The `reviewer`/`reviewer-2` pair continues to use live
  `resolve_reviewer_models` resolution immediately before their launch.

## Launch events (2026-12-22)

- The initial `backend-developer` launch was cancelled by the harness before
  producing changes; `git status` confirmed a clean working tree (no partial
  implementation). At operator direction ("continue pode chamar o dev
  novamente") the implementer was relaunched as a fresh session with the same
  scope. No evidence was lost and no scope changed.

## Gate selection (2026-12-22)

- `select_gates` returned status `selected` with answers: cli-reviewer yes,
  filesystem-reviewer no, mcp-protocol-reviewer no, qa-regression-reviewer
  yes, security-reviewer no, system-design-reviewer no.
- Suggested gates: `cli-reviewer` and `qa-regression-reviewer` — exactly two,
  no `unclear` answers, and `operator_confirmation_required: false`; launched
  without an additional operator confirmation per the two-gate rule.
- Selected set: `cli-reviewer`, `qa-regression-reviewer`, plus the canonical
  independent reviewer pair (`reviewer`, `reviewer-2`) and the final
  context review.

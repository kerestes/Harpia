---
signature_version: 2
task_id: HARPIA-INSTALL-INIT-DOCS-007
kind: standard
status: promoted
date: '2026-12-19'
module: docs, context, tests
objective: Verify and align installation/init/System One documentation and maintained
  project context with the implemented redesign, and add hermetic cross-flow regression
  evidence without changing application behavior.
scope_summary: 'Reduced documentation-verification cycle: audit the install/init redesign
  trail, update the nine localized docs plus READMEs and factual context, add the
  install-to-init regression test, and stop for operator review; no delegated developer
  or canonical review cycle.'
keywords:
- context
- docs
- init
- install
- regression
- system-one
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Reduced documentation-verification cycle completed. Installation,
  project-setup, System One, and README documentation were aligned with the implemented
  install/init redesign; stale current-state chronology was removed from maintained
  context; and a hermetic install-to-init-to-none regression was added. No application
  behavior changed.
verification_summary: 'Focused regression and affected suites passed independently:
  1, 60, and 56 tests respectively. Ruff and Mypy passed; git diff --check passed.
  The combined four-file focused command had 115 passed and one pre-existing logging-handler
  isolation failure. The full repository suite was not run under the reduced-cycle
  scope. Final context-reviewer handoff was explicitly bypassed by the operator because
  this task corrected the prior context handoff, with direct architect context-diff
  inspection.'
source_path: .harpia/tasks/future/install-init-redesign/007-docs-context-regression.md
---

# Reduced documentation-verification cycle

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-19"
    authorized_by: operator
    scope: "Documentation, maintained-context, and focused regression verification for the install/init redesign trail"
    skipped_stages:
      - delegated-implementation-agent
      - optional-gate-selection
      - independent-reviewer-pair
      - canonical-review-consolidation
      - final-context-reviewer-handoff
    reason: "The operator explicitly defined this as a reduced documentation-verification cycle to be performed directly by the operator and architect, with a stop for operator review before finalization."
```

## Status and authorization

- Status: active; implementation is limited to this reduced cycle and stops for operator review.
- This current task records the work after the operator requested an audit of the install/init redesign trail and direct correction of stale documentation and maintained context.
- The future card `.harpia/tasks/future/install-init-redesign/007-docs-context-regression.md` is guidance only; current repository behavior and tests take precedence.
- No delegated developer is used. No application behavior change is authorized.

## Objective

Audit the logical install/init redesign trail from commits `2172059`, `6d5e208`, `613b51f`, `6b92f2f`, `f808676`, and `1536b2b`; align user-facing documentation and factual maintained context with the current implementation; add hermetic cross-flow regression evidence; and stop before promotion or any further cycle.

## Scope and non-goals

### Included

- English, French, and Brazilian Portuguese installation, project-setup, and System One documentation.
- The three maintained README quick starts where wording is incomplete or ambiguous.
- Factual cleanup of affected `.harpia/context/**` documents, including removal of stale chronological status from current-state material.
- A focused hermetic regression test for installation, init, and deferred/none System One configuration.
- Documentation and context consistency checks, focused tests, Ruff, Mypy, and diff checks as available.

### Excluded

- Application behavior, installer behavior, CLI contracts, or MCP contracts.
- Historical task archives and findings under `.harpia/tasks/past/`.
- New providers, harnesses, release formats, schema migrations, or security changes.
- Promotion or archival of this task before operator review.

## Permitted files

- `docs/installation.md`
- `docs/installation.fr.md`
- `docs/installation.pt-BR.md`
- `docs/project-setup.md`
- `docs/project-setup.fr.md`
- `docs/project-setup.pt-BR.md`
- `docs/system-one.md`
- `docs/system-one.fr.md`
- `docs/system-one.pt-BR.md`
- `README.md`
- `README.fr.md`
- `README.pt-BR.md`
- `.harpia/context/**` for factual maintenance in this reduced operator-authorized cycle
- `tests/test_install_init_regression.py`
- directly affected focused test files only if required by the regression

## Acceptance criteria

- [ ] The three installation documents explain both remote pinned installation and local simplified installation.
- [ ] The three project-setup documents describe registered-harness selection, deferred System One handling, and project-local model collection.
- [ ] The three System One documents describe `undecided`, `none`, and `harpia systemone set` consistently with the implementation.
- [ ] README quick starts contain no stale claim about global harness selection or installer provider onboarding.
- [ ] Maintained context describes current implementation and limitations without stale task-lifecycle chronology in current-state material.
- [ ] A hermetic regression covers install to `undecided`, init with deferred System One handling, and explicit `none` configuration.
- [ ] No application behavior is changed.
- [ ] Work stops after the operator-facing report for review; no promotion is claimed.

## Verification

- `uv run pytest tests/test_install_init_regression.py tests/test_install_simplified.py tests/test_init.py tests/test_system_one_set.py`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

A repository-wide `uv run pytest` is not run automatically in this reduced cycle unless the operator requests it; any executed command and limitation will be recorded exactly.

## Audit findings before correction

- The README quick starts already contain the remote pinned command and mostly correct simplified-install wording.
- The deep installation documents omit the remote bootstrap details and use wording that can imply checkout-only installation.
- Project-setup documents omit the current registered-harness and deferred System One behavior; French and Portuguese refer to a global configured harness.
- System One documents omit the initial `undecided` state and the `systemone set` transition.
- Current context contains accurate implementation facts but also lifecycle/status prose that belongs in task history or decisions rather than current-state summaries.
- Existing focused tests cover install, init, and System One separately but do not cover the complete flow in one hermetic regression.

## Implementation and audit result

- Audited the logical trail commits `2172059`, `6d5e208`, `613b51f`, `6b92f2f`, `f808676`, and `1536b2b` against the current implementation and focused tests.
- Updated all three installation documents with the pinned remote bootstrap, local checkout flow, checksum/trust limitation, and simplified undecided state.
- Updated all three project-setup documents with registered-harness selection, deferred System One handling, explicit `none`, project-local models, and project-harness persistence.
- Updated all three System One documents with `undecided`, `none`, `harpia systemone set`, and the project-model distinction.
- Updated the three README quick starts to remove ambiguous global-harness wording and describe the current init flow.
- Corrected `.harpia/context/architecture.md` where it incorrectly stated that init never changes installation-wide configuration; undecided System One handling may update the global decider state, while global reviewer model preferences remain unchanged.
- Cleaned `.harpia/context/current_state.md` by removing task IDs, promotion status, historical suite counts, review-bypass chronology, and old mypy checkpoint prose from the current-state summary. Preserved current behavior, limitations, and live-release evidence gaps.
- Added `tests/test_install_init_regression.py`, covering hermetic installation to `undecided`, registered-harness init, project-local model persistence, deferred System One refusal to `none`, and an explicit idempotent `systemone set --provider none` use-case transition.

## Verification evidence

- `uv run pytest tests/test_install_init_regression.py` — exit 0; 1 passed in 7.27s.
- `uv run pytest tests/test_install_init_regression.py tests/test_install_simplified.py tests/test_init.py` — exit 0; 60 passed in 27.10s.
- `uv run pytest tests/test_system_one_set.py` — exit 0; 56 passed in 0.73s.
- `uv run pytest tests/test_install_init_regression.py tests/test_install_simplified.py tests/test_init.py tests/test_system_one_set.py` — exit 1; 115 passed, 1 failed. The existing `test_cli_invalid_selection_gives_safe_range_without_echo` fails only when `test_install_simplified.py` and `test_system_one_set.py` run in the same process because a prior logging handler retains a closed capture stream; each affected suite passes independently. No application behavior was changed to mask this unrelated test-isolation failure.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues found in 132 source files.
- `git diff --check` — exit 0.
- The repository-wide `uv run pytest` was not run, as authorized by this reduced cycle.

## Review boundary

The reduced cycle remains active and stops here for operator review. No delegated developer, optional gate, independent reviewer, canonical review consolidation, final context-reviewer handoff, or promotion was performed. No application behavior was changed.

## Operator disposition and finalization override

- Operator approved promotion as-is on 2026-12-19.
- The combined focused-suite logging isolation failure is accepted as a pre-existing, non-application residual; the independently passing focused suites, Ruff, Mypy, and diff check are accepted as the available verification evidence.
- The operator explicitly bypassed the final `context-reviewer` handoff because this reduced task directly corrected stale context left by the prior context maintenance work. The architect's context diff was inspected directly.

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-19"
    authorized_by: operator
    scope: "Final context-reviewer handoff for this documentation/context correction task"
    skipped_stages:
      - final-context-reviewer-handoff
    reason: "The task directly corrects the stale documentation and context produced by the prior context handoff; the operator authorized direct architect validation and promotion."
```

## Final result

- Result: documentation, README, context, and hermetic regression updates completed.
- No application behavior was changed.
- Promotion is authorized after this recorded operator disposition and bypass.

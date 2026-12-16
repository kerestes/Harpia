---
signature_version: 2
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006
kind: standard
status: deprecated
date: '2026-12-16'
module: cli-models
objective: Add CLI commands to inspect and configure global and project reviewer models
  using the shared live resolver.
scope_summary: CLI models show/set/clear with global/local scope, dry-run and JSON;
  validated atomic global config save reused by install finalization, bounded project
  agents updates, init compatibility with existing three preferences, read-only decider
  display; no MCP contract changes or automatic rematerialization. Pause after gate
  selection for operator validation before delegation.
keywords:
- card-006
- cli-mcp-adapter-evolution
- global-config
- project-config
- reviewer-models
origin_task: null
replacement_task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
accepted_findings: []
result_summary: Reviewer model CLI implemented; operator requested correction of six
  accepted findings, with REV-002 duplicate, rejected concurrent parent-directory
  swap as disproportionate, and retained REV-004 as informational.
verification_summary: Architect suite 1657 passed with 2 FastMCP deprecation warnings;
  ruff and mypy passed. Four independent participant batches submitted. Context handoff
  reviewed. Correction is not yet implemented.
source_path: null
---

## Authorization and dependency

- Operator requested the card 006 canonical development cycle on 2026-12-16, with an explicit pause after gate selection to present the chosen gates for validation before implementation delegation. This pause overrides automatic launch on definite gate answers; no validation stage is skipped.
- Card 005 is archived with status promoted at `.harpia/tasks/past/2026-12-14-HARPIA-CLI-MCP-ADAPTER-EVOLUTION-005.md`; current branch is `dev/cli-mcp-adapter-evolution`. The future-trail README still labels 005 planned and is stale.
- Source planning card: `.harpia/tasks/future/cli-mcp-adapter-evolution/006-reviewer-model-configuration.md`. Signing receipt: created, header SHA-256 `238881310822e7ee2198f740b208d380a173eabcbd84e503e80056156a2e851b`, coordination registered, exact local instance `inst_a763d60a7246407492d2cce234ea14d7`.

## Objective and approved direction

Provide CLI-only inspection and modification of reviewer model settings, reusing the existing live reviewer resolution, project-over-global precedence, model evidence and drift semantics. Implement `models show`, `models set`, and `models clear`; show supports JSON and raw scopes, mutation requires exactly one global/local scope and supports a write-free diff preview. Show System One provider, endpoint and model separately as read-only, without exposing secrets. Native reviewer materialization is not updated automatically. Provide a truthful remedy for drift without claiming model-free evidence is drift.

New set operations accept one or two reviewer model identifiers; existing three-preference global configurations remain valid and consumers, including init, select the first two. Preserve identical assignments' shared semantics and existing validation messages. No catalog validation, MCP schema change, decider configuration changes, credentials, status/doctor, help-polish or dev-setup features.

## Permitted implementation perimeter

- `src/harpia/config/global_config.py`: validated atomic global save owner; `src/harpia/install/finalization.py`: reuse save without changing finalization semantics, preserve existing timeout selections.
- `src/harpia/config/project_config.py` if a write helper is needed, keeping the strict loader contract; project writes change only the agents snapshot semantically and preserve identity, policy, inventory, bindings and unrelated fields.
- `src/harpia/engine/requests.py`, `src/harpia/engine/dispatcher.py`, necessary new model-configuration use case modules; `src/harpia/engine/use_cases/initialize_project.py` only for compatibility with existing three-preference global configurations.
- `src/harpia/adapters/cli/**` for models registration, handlers and presenters, including necessary new module(s) and exactly-one-scope validation; no speculative modules. Keep each CLI adapter module within 450 physical lines.
- Focused tests for the listed contracts, including new CLI-model tests and existing resolver, project config, install finalization, init, and layout tests; update relevant CLI inventory only for the authorized delta.
- Task record and final context handoff as required by the canonical cycle.

## Acceptance and risks

- Show reports each reviewer model, source, shared/distinct/none semantics, materialized status, global/local raw scopes on request, and separate read-only decider information; JSON carries equivalent structured information. Secrets must never appear in output or preview, including credential-bearing endpoints.
- Global set/clear changes only preferences while preserving decider and timeout values; local set/clear changes the project agents snapshot only. Atomic global save validates the replacement before replacing the original. Invalid input and unsafe filesystem conditions fail without unintended writes. Dry-run has no filesystem writes.
- Installation finalization preserves prior conflict, authorization and timeout behavior; original three-preference configs continue loading and init handles them using the first two. Existing MCP resolver behavior remains unchanged.
- Address failure safety, symlinks, conflicting changes, secret redaction, and loss of unrelated configuration. Avoid claiming atomic compare-and-swap or crash recovery beyond actual mechanisms. Previously deferred reviewer-model baseline/history after changes remains outside this card.

## Roles and verification ownership

- Implementer: `backend-developer`. Independent reviews: `reviewer` and `reviewer-2`; optional gates selected by MCP and validated by operator; final handoff: `context-reviewer`.
- Implementer perimeter: `uv run pytest tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_project_config.py tests/test_init.py tests/test_install_flow.py tests/test_install_real.py tests/test_cli_layout.py tests/test_cli.py` (new test file created during implementation; use isolated temporary/XDG roots and synthetic identifiers). Implementer does not run the full suite.
- Architect hard gate after implementer perimeter, before reviews: `uv run pytest` exactly once; additionally `uv run ruff check .` and `uv run mypy`. Record exact commands, exit codes, warnings, duration if available, and limitations. Any later application/test change invalidates suite evidence.
- Reviewers and gates do not rerun repository suites unless explicitly authorized and recorded. Supplemental isolated custom tests under `/tmp/opencode/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006/` are not a replacement for the suite.

## Gate selection and lifecycle

- Awaiting `select_gates`; the operator requires presentation and validation before implementation delegation, even if all selector answers are definite.

- `select_gates` returned `selected` for the exact instance. Answers: `yes`: `qa-regression-reviewer`, `cli-reviewer`, `filesystem-reviewer`, `security-reviewer`; `no`: `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`, `system-design-reviewer`, `auth-and-secrets-reviewer`, `performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`. No unclear answers; selector did not require confirmation. Selected set is the four yes gates. Operator-directed pause for gate validation applies regardless; no implementation or review has been delegated.

- Operator gate disposition (2026-12-16): use only `cli-reviewer` and `filesystem-reviewer`; explicitly bypass selector-yes `qa-regression-reviewer` and `security-reviewer` for this cycle. This changes optional review coverage only and does not establish that the skipped reviews passed. Independent reviewer pair and context handoff remain required.

### Lifecycle events

```yaml
- type: operator-bypass
  authorized_at: "2026-12-16"
  authorized_by: operator
  scope: "Optional gates for HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006"
  skipped_stages:
    - qa-regression-reviewer
    - security-reviewer
  reason: "Operator selected only cli-reviewer and filesystem-reviewer after the gate-selection pause."
```

## Implementation and architect verification in progress

- Implementer `backend-developer` reported completion after a partial first handoff and continuation. Focused perimeter: `uv run pytest tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_project_config.py tests/test_init.py tests/test_install_flow.py tests/test_install_real.py tests/test_cli_layout.py tests/test_cli.py -q` with isolated HOME/XDG roots: 266 passed in 131.47s; implementer reports `git diff --check` passed. No full-suite claim from the implementer.
- Architect `uv run ruff check .`: exit 1, 0.23s; 8 errors (3 import ordering and 5 long lines) in `src/harpia/adapters/cli/app.py`, `src/harpia/engine/dispatcher.py`, and `tests/test_cli_models.py`. Not passed. `uv run mypy`: exit 0, 3.42s, 126 source files; no warnings reported.
- Architect `uv run pytest` started once, result pending; application and tests must not be changed while it runs. The failing lint blocks review readiness and requires a correction; any subsequent application/test change requires a fresh architect suite before review.

- Architect full-suite attempt `uv run pytest`: interrupted by the harness at 1200s (exit 143/SIGTERM), reached approximately 91% of 1657 collected tests; no failure marker observed before interruption. Incomplete, not a passing suite. Full log: `/tmp/opencode/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006/architect-pytest.log`.
- Operator explicitly authorized architect-only automatic Ruff formatting if sufficient; otherwise append a task correction and re-delegate, and wait for the tests to finish first. After timeout, architect ran `uv run ruff check --fix src/harpia/adapters/cli/app.py src/harpia/engine/dispatcher.py tests/test_cli_models.py` (three import fixes; five line-length violations remained), then `uv run ruff format src/harpia/adapters/cli/app.py src/harpia/engine/dispatcher.py tests/test_cli_models.py` (two files reformatted), then `uv run ruff check .` (exit 0; all checks passed). No manual application/test edit was made. These automatic modifications invalidate previous suite evidence; rerun the architect full suite with a longer timeout due to the prior timeout.

- Architect full-suite retry after automatic formatting: `uv run pytest`, exit 0, 1657 passed, 2 warnings, pytest duration 1291.57s (wall 1293.17s). Warnings: FastMCP `Tool.inputSchema` and `Tool.outputSchema` deprecations in `tests/test_stack_integration_phase4.py`. Log: `/tmp/opencode/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006/architect-pytest-retry.log`.
- Architect `uv run ruff check .` after formatting: exit 0, no warnings. Architect `uv run mypy` after formatting: exit 0, 1.42s, 126 source files, no warnings. Application and test files frozen for review; subsequent authorized changes invalidate full-suite evidence.

- Live MCP `resolve_reviewer_models` for the exact instance returned semantics `distinct`, source `installation` for both: reviewer requested configuration `mimo/mimo-V2.6-pro`, reviewer-2 `openai/gpt-5.6-luna`, both materialized status `matched`. These are configuration values, not attested launched identities or proof of model-family diversity.
- Reviewer launch is blocked pending explicit operator request for these particular models: the subagent tool prohibits passing any `model` parameter unless the user explicitly asks for a particular model or variant. The canonical cycle requires passing the resolved models explicitly; a generic cycle authorization does not satisfy the tool restriction. No reviewer/gate was launched and no review evidence is claimed.

- Operator explicitly authorized launching with the two live-resolved model identifiers. Harness model catalog lookup found `openai/gpt-5.6-luna` active, but the exact case-sensitive live-resolved `mimo/mimo-V2.6-pro` does not match the catalog's `mimo/mimo-v2.6-pro`. The shared resolver preserves identifier case. No reviewer was launched and no substitution or identity attestation is claimed; operator decision is required to resolve the mismatch.

- Operator explicitly authorized using the available catalog identifier `mimo/mimo-v2.6-pro` for `reviewer`, treating it as the intended model despite casing drift from the live configured value `mimo/mimo-V2.6-pro`; this is an explicit one-cycle launch override and does not change configuration. `reviewer-2` requested `openai/gpt-5.6-luna` as resolved. Requested identities are not attested by the harness; no family-diversity claim is made. The intended independent reviewer pair and selected CLI/filesystem gates will launch without reading each other's reports.

- Launched independent `reviewer` (requested `mimo/mimo-v2.6-pro`, session `ses_d8221422affeVuYtfBf7fk8Opr`) and `reviewer-2` (requested `openai/gpt-5.6-luna`, session `ses_d82214209ffeQ5s5fDVcJRlYLY`). Harness returned session IDs only, so actual models are unattested and no model-family diversity claim is supported. Launched selected gates `cli-reviewer` (`ses_d822141e0ffe70JHDqne0Bx1Np`) and `filesystem-reviewer` (`ses_d822141ddffebQoZQlBx9vY2iS`) with harness default models. All were instructed to review independently, not read peer reports first, and submit one MCP participant batch.

- `filesystem-reviewer` initial submission failed with MCP error: `Participant submission requires a valid signed current task for the exact local instance.` No receipt. A retry in the same independent session was requested; review is not yet a recorded MCP submission.

- `filesystem-reviewer` retry also failed with the same invalid-signed-task MCP error; no receipt or stored participant batch. Reviewer supplied a detailed unsubmitted Medium observation `FS-006-001` on suppressed `ProjectWriteError.recovery_paths`; preserve as unsubmitted evidence for operator disposition, not a successfully submitted review. `cli-reviewer` also reported the same initial submission failure and is retrying.

- `cli-reviewer` retry also failed with the same invalid-signed-task MCP error; no participant receipt. It returned two unsubmitted Medium observations: `CLI-006-001` on output/dry-run redaction changing opaque model identifiers, and `CLI-006-002` on omitted endpoint paths. Treat these as unsubmitted observations, not a stored MCP batch; preserve for operator disposition.

- `reviewer-2` reported review completion but two failed MCP submissions with invalid-signed-task error; no receipt. It reported one unsubmitted Medium observation about global configuration parent-directory TOCTOU. Full detail requested. Requested launch model `openai/gpt-5.6-luna` remains unattested by harness metadata.

## Acceptance criteria

- `models show` reports per-reviewer model, source, shared/distinct/none semantics, materialized status, requested global/local raw scopes, and separately the read-only System One provider, endpoint and model; JSON provides equivalent structured information and no secret is printed.
- `models set` and `models clear` require exactly one global/local scope. Global changes only harness preferences using a validated atomic save while preserving decider and timeout values; local changes only project agent declarations while preserving identity, policy, inventory, bindings and other data. Dry-run shows the diff and performs no writes.
- New set accepts one or two models under existing validation rules. Existing three-preference global configs remain valid and init and other reviewer-pair consumers use the first two. No automatic rematerialization occurs, and existing MCP resolver behavior remains unchanged.
- Installation finalization preserves prior conflict, authorization and timeout behavior; invalid input and unsafe filesystem conditions fail without unintended writes. Adapter modules remain within 450 lines.
- Implementer-focused tests and architect-owned full-suite, lint and type checks are recorded, with independent review and approved gates following the declared lifecycle.

## Participant submission recovery

- `reviewer` independently diagnosed participant submission failures: the review-context parser requires the exact heading `## Acceptance criteria`; the original task used `## Acceptance and risks`. The section above appends the already stated criteria without editing the signed header or expanding scope. The four independent participants will be asked to resubmit their original batches, without reading peer reports; failed attempts had no receipts. This task-body-only append does not alter application/test files or invalidate the architect suite.

## Independent review and advisory result

- Following the acceptance-heading recovery, all four participants submitted MCP batches: `reviewer` created (5, SHA-256 `44f616e97ba6a0a1a6c809688e2991cd6fb02e42d0cea6503a3ceb27590af746`), `reviewer-2` created (1, `65d5e265e605aa9c2ff99d95115095226a960ca94ada5d89b91bbd2e7b6e872d`), `cli-reviewer` created (2, `c96c301b5554071ac5ca625fedd880b18fac4407b6c8fb4d8b5df12321e02115`), `filesystem-reviewer` created (1, `aa292c5dc1ef13656f0e46758f82fe6032dcf99fd00b95d4e514327cf2af9d23`). `resume_findings` returned these participants and nine findings.
- Canonical advisory `harpia_review_findings` without participant_id returned overall `human_review_required`, original findings preserved, no automatic correction or promotion. Per-finding: `CLI-006-001`, `CLI-006-002`, `FS-006-001`, `REV-001`, `REV-003`, `REV-004`, `REV-005`: `human_review_required` with diagnostic `review_context_unavailable`, no alerts; `REV-002` and `R2-006-GLOBAL-PARENT-RACE-001`: `no_suspicion_detected`, no diagnostics or alerts. This separate advisory result does not replace participant front-matter System One metadata or determine severity/disposition.
- Participant front matter: `REV-001` flagged with `needs_attention` / `REACHABILITY_CONFLICT`; `REV-003`, `REV-004`, `REV-005` human_review_required (`review_context_unavailable`); all other findings consistent with no triage tags. System One is advisory only.
- `REV-002` duplicates the identifier-fidelity issue in `CLI-006-001` (participant severities retained separately). Other findings await operator disposition; no automatic correction or promotion.

## Operator disposition for corrective cycle

- On 2026-12-16 the operator approved the presented correction-only proposal and requested a new developer session. Accepted findings for correction: `CLI-006-001` (with duplicate `REV-002`), `CLI-006-002`, `FS-006-001`, `REV-001`, `REV-003`, and `REV-005`. Correct `REV-003` by allowing legitimate symlinked ancestor directories while continuing to reject a symlinked final configuration file. Preserve secret safety and indicate omitted endpoint portions if needed.
- Operator rejected `R2-006-GLOBAL-PARENT-RACE-001` as disproportionate for the local scenario; no descriptor-relative concurrent directory-swap protection is required in this correction. This is a residual risk, not a resolved finding. `REV-004` informational 0600 new-file mode is proposed to be retained and recorded, not corrected. The current task and findings must be archived with status deprecated and replacement `HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001` after final context-reviewer handoff. No application/test modification is authorized until the replacement task is signed and gates selected.

- Final context-reviewer handoff completed before corrective archival. Architect inspected the context diff in `architecture.md`, `cli_mcp_adapter_evolution.md`, `current_state.md`, `decisions.md`, and `modules.md`, confirmed it describes the working tree and pending corrections without claiming completion, and ran `git diff --check` (exit 0). No repository suite was rerun for the context-only handoff. Informational `REV-004` remains proposed for retention rather than asserted as resolved.

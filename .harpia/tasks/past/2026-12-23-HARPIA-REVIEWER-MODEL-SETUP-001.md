---
signature_version: 2
task_id: HARPIA-REVIEWER-MODEL-SETUP-001
kind: standard
status: promoted
date: '2026-12-23'
module: cli, agents, installation
objective: Make reviewer model selection explicit and prevent model changes from causing
  false materialization conflicts.
scope_summary: Update init and developer setup CLI presentation; decouple generated
  reviewer models; add installation artifact and model lifecycle regression coverage.
keywords:
- dev-setup
- implement-stack
- init
- installation
- reviewer-models
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implemented clear two-model reviewer selection in init and developer
  setup, model-free native reviewer rendering and lifecycle/artifact regressions;
  operator directed promotion without corrections, accepting recorded residual observations
  and clarifying empty repeat selections intentionally use fallback.
verification_summary: 'Architect uv run pytest -q exit 0: 2271 passed, 2 FastMCP deprecation
  warnings, 1212.74s; focused and supplemental tests recorded; independent reviewer
  and QA/CLI gate batches submitted, filesystem review without MCP batch; no post-suite
  hash snapshot, live installation provenance unknown; context handoff validated.'
source_path: null
---

## Objective and approved decisions

Make model 1 and model 2 explicit in both `harpia init` and `harpia dev setup`, conform those commands to the existing CLI presentation standard, and prevent model-configuration changes from producing false reviewer materialization conflicts. The operator approved decoupling generated reviewer model declarations from live reviewer-model resolution, with no automatic migration or backwards compatibility for old projects. Preserve protection against genuinely modified or unsafe agent files. The live `resolve_reviewer_models` remains authoritative at launch. Add extensive behavior-based regression tests.

Investigate installation artifact provenance within the existing checkout and add a real wheel/install regression verifying selected source and installed `list_agents` both without and with an instance. A clean wheel built from this checkout matched source in the preceding investigation; the original active installation's source was not established. Do not claim a root cause or implement speculative packaging fixes. Do not alter the live installation, StudioValentino, external projects, or credentials.

## Acceptance criteria

- Both interactive commands distinctly ask for reviewer model 1 and model 2, apply the existing zero/one/two ordered resolution and global fallback, and present actual configured assignments and shared/none semantics without claiming attested model diversity; preserve cancellation and automation contracts.
- Both commands follow the existing CLI design standard, preserving machine-readable behavior, non-TTY safety, accessibility and existing command semantics.
- Newly generated reviewer definitions are decoupled from configured model values; init, dev setup, stack implementation, relevant regeneration and discovery paths remain internally consistent for supported harnesses. Model change via local configuration does not alone trigger a false stack conflict. Preserve unsafe and genuinely modified targets; no automatic legacy migration is required.
- Fresh isolated project regressions cover init and dev setup, zero/one/two models, ordering and global fallback, changes after setup, stack application, independent live model resolution, actual modified-file protection, repeated behavior and failure/cancellation boundaries. Do not weaken existing tests.
- An isolated real build/install verifies selected source files match the installed wheel and exercises installed `list_agents` for no directory and an exact valid instance. Disclose dependency, resource and platform limitations; investigate any reproduced provenance defect and fix only a demonstrated defect within the permitted perimeter.

## Scope and permissions

Implementer: `python-implementer`. Reviewers: `reviewer`, `reviewer-2`; final `context-reviewer`. Optional gates selected through Harpia MCP.

Permitted application files: `src/harpia/agents/materialization.py`, `src/harpia/agents/reviewer_models.py`, `src/harpia/engine/use_cases/initialize_project.py`, `src/harpia/engine/use_cases/dev_setup.py`, `src/harpia/engine/use_cases/implement_stack.py`, `src/harpia/engine/use_cases/list_agents.py`, `src/harpia/engine/use_cases/model_configuration.py`, `src/harpia/adapters/cli/commands/project_lifecycle/interactions.py`, `src/harpia/adapters/cli/commands/project_lifecycle/init.py`, `src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py`, `src/harpia/adapters/cli/shared/presentation.py`, `src/harpia/install/staging.py`, `src/harpia/install/updater.py`.

Permitted test files: `tests/test_init_optional_models.py`, `tests/test_init.py`, `tests/test_dev_setup.py`, `tests/test_cli_models.py`, `tests/test_reviewer_model_resolution.py`, `tests/test_agent_materialization.py`, `tests/test_agent_selective_materialization.py`, `tests/test_mcp_implement_stack.py`, `tests/test_stack_integration_phase4.py`, `tests/test_list_agents.py`, `tests/test_install_init_regression.py`, `tests/test_install_real.py`, and new `tests/test_reviewer_model_lifecycle.py`, `tests/test_installed_artifact_provenance.py`.

Do not change other application, test, governance or context files. If an essential change lies outside the perimeter stop and report. Do not add a generic migration, touch existing external projects, force-overwrite native files, or change model provider selection. Preserve exact-instance boundaries and evidence limitations.

## Verification

Implementer focused perimeter: `uv run pytest -q tests/test_init_optional_models.py tests/test_init.py tests/test_dev_setup.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_agent_materialization.py tests/test_agent_selective_materialization.py tests/test_mcp_implement_stack.py tests/test_stack_integration_phase4.py tests/test_list_agents.py tests/test_install_init_regression.py tests/test_reviewer_model_lifecycle.py tests/test_installed_artifact_provenance.py`. Run focused red-green tests first; do not run the full suite. Real packaging tests must be isolated and disclose any network/dependency requirements.

Architect complete-suite hard gate: `uv run pytest -q` exactly once after implementation and pre-review inspection; rerun after any authorized application/test change. Reviewers/gates do not rerun suite unless explicitly authorized.

## Risks

CLI output compatibility, downstream renderer and harness semantics, exact byte comparisons and unintended overwrite, installation resource resolution or stale build provenance, provider identity unattested, and test coverage quality. Existing installations and legacy projects are explicitly not migrated.

## Lifecycle events

- 2026-12-23: Operator authorized canonical cycle and approved model decoupling; no backward compatibility or automatic migration.

## Gate selection

Harpia MCP `select_gates` returned `selected` for the exact instance. Answers: `yes`: `qa-regression-reviewer`, `cli-reviewer`, `filesystem-reviewer`, `security-reviewer`; `no`: `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`, `system-design-reviewer`, `auth-and-secrets-reviewer`, `performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`. No unclear answers. The tool's `operator_confirmation_required: false` is recorded as returned; the architect's governing two-gate rule requires an operator choice because four gates are suggested. No implementer or review has launched; selected set and operator choice are pending.

Operator choice: select subset `qa-regression-reviewer`, `cli-reviewer`, `filesystem-reviewer`; `security-reviewer` was not selected. General reviewer pair remains required.

## Implementer availability correction

Before any delegation, the architect verified that `python-implementer` is harness-available but is not in this project's canonical agent registry or project inventory. The implementer for this task is therefore `backend-developer`, which is registered, present in the project inventory and available in the harness. This correction was made before implementation; no implementer was launched under the earlier designation. All other scope and verification remain unchanged.

## Operator-approved perimeter amendment — 2026-12-23

The implementer found `tests/test_worktree_preparation.py:492–547` asserts model-bearing native reviewer regeneration through `plan_inventory_agent`. On request the operator explicitly authorized extending the whitelist to `tests/test_worktree_preparation.py` and focused verification of its affected regeneration test. Update assertions for the approved model-free generation while retaining unrelated behavior and meaningful assertions. Run `uv run pytest -q tests/test_worktree_preparation.py` as supplemental focused perimeter verification. No application or test changes were reported before this amendment; no previous full-suite evidence exists. All remaining scope, approvals, and architect-owned full-suite requirement remain unchanged.

## Operator-approved correction amendment — 2026-12-23

Evidence: the implementer reports that `tests/test_agent_routing_phase3.py` asserts embedded model fields in reviewer files, contrary to the approved model-free rendering; its original path was outside the whitelist. An earlier focused run exited 1 (364 passed, 1 failed, 2 warnings), failing `tests/test_dev_setup.py::test_text_and_json_check_agree_without_minting_identity` after adding the Developer setup heading. That run began before later test changes and does not verify the current tree. No architect-owned complete suite has run.

The operator explicitly authorized this append and relaunch. Add `tests/test_agent_routing_phase3.py` to permitted files; adjust its affected assertions to verify model-free reviewer files and the live configured model assignment while retaining binding and preservation assertions. Fix the permitted developer-setup test to compare the new presentation meaningfully without weakening behavior. Run `uv run pytest -q tests/test_agent_routing_phase3.py`, `uv run pytest -q tests/test_worktree_preparation.py`, and the entire originally declared focused perimeter on the final tree. The architect must then run the declared complete suite before review; the earlier focused run is not final-tree evidence. Preserve signed header and previous entries. Implement only the active task and this amendment; stop if another file outside the perimeter is essential.

## Implementation handoff and advisory triage

Implementer reports final-tree focused perimeter exit 0: 366 passed, two FastMCP deprecation warnings; `uv run pytest -q tests/test_agent_routing_phase3.py` exit 0: 49 passed; `uv run pytest -q tests/test_worktree_preparation.py` exit 0: 38 passed. Ruff, targeted mypy and `git diff --check` reported exit 0. Wheel regression uses a real wheel and isolated installed project but borrows test-environment dependencies, may require network build dependencies, and does not establish original live installation provenance. No live install or external project was changed by implementer.

Harpia MCP `implementation_triage` returned `not_evaluable`, diagnostic `missing_objectives`, no objective evaluations. This is not a successful triage or proof of coverage. Architect manually inspected changed paths, implementation diff, lifecycle and artifact tests against the objective and perimeter; this manual comparison is not equivalent to provider assessment. Original installation provenance remains unknown. Earlier focused failure and invalidated run remain recorded above.

Architect suite attempt: `uv run pytest -q`, exit 143; terminated after one second because the architect incorrectly set the background tool timeout to 1000 ms. No test result or passing evidence was obtained. A fresh complete-suite execution is required and authorized to replace this interrupted attempt; this is not a second completed suite run.

## Architect complete-suite hard gate

`uv run pytest -q` completed exit 0: **2271 passed, 2 warnings in 1212.74s**. Warnings: FastMCP deprecation for `Tool.inputSchema` and `Tool.outputSchema` in `tests/test_stack_integration_phase4.py`. This is the first completed architect-owned full-suite run after implementation. Earlier one-second interrupted attempt and focused failure are recorded above. Application and test files are frozen pending operator authorization for changes.

## Reviewer model resolution

Live MCP `resolve_reviewer_models` returned harness `OpenCode`, semantics `shared`, `materialized_drift: false`: both `reviewer` and `reviewer-2` resolve to `mimo/mimo-v2.6-pro`, source `project`, materialized status `matched`. The harness reports no attested session model yet; cross-family diversity cannot be claimed. Reviewer launch is held for explicit operator authorization to pass this particular model, as required by the subagent tool's model parameter restriction. Optional gates have not been launched, preserving coordinated independent launch.

Operator explicitly authorized requesting `mimo/mimo-v2.6-pro` for both reviewer sessions. Model catalog lookup confirms exact chat model ID is listed active. Requested reviewer assignments: `reviewer` = `mimo/mimo-v2.6-pro`, project source, shared; `reviewer-2` = `mimo/mimo-v2.6-pro`, project source, shared. Attestation unavailable until/unless harness returns model metadata; no cross-family review claim. Authorized optional gates: `qa-regression-reviewer`, `cli-reviewer`, `filesystem-reviewer`.

Reviewer and gate independent initial sessions launched: reviewer `ses_d5abd284bffeL93CPTNsfl5wrK`; reviewer-2 `ses_d5abd283cffenhhViUd7UtED7Z`; qa-regression-reviewer `ses_d5abd282bffeBhjud2vNSkbulJ`; cli-reviewer `ses_d5abd281fffem75lXtg4SoYPbl`; filesystem-reviewer `ses_d5abd281effeH4DkoLgzqBM4zY`. Reviewer models requested as recorded; harness launch receipts did not attest model identities. Gate launches used harness defaults, not reviewer-model resolver assignments. Initial submissions must remain isolated.

Initial filesystem-reviewer session completed with no confirmed applicable findings; no MCP participant batch submitted because empty batches are rejected. The review report is missing from the findings bundle; do not describe it as an MCP-submitted review or infer completeness. The gate reports no hostile-filesystem custom checks and relied on architect suite evidence.

## Reviewer relaunch — 2026-12-26

Both initial general reviewer sessions were cancelled without submission; no reports or model attestation are claimed for them. The operator requested relaunch. Live resolver again returned `shared`, `mimo/mimo-v2.6-pro` for both slots, source `project`, both materialized `matched`, no drift; the same model was previously explicitly authorized. Catalog lists it active. Harness attestation is not available and no cross-family diversity is claimed. Repository status and diff were inspected; no frozen-file hash snapshot was recorded at the full-suite gate, so post-suite byte identity cannot be independently established from that evidence alone.

Fresh independent reviewer launches: `reviewer` session `ses_d4bbbeedeffes4fRvQ5M8Ae74o` and `reviewer-2` session `ses_d4bbbeecdffe2WhXmQclzBOy09`, each requested `mimo/mimo-v2.6-pro`, source project, shared; neither launch receipt attests the model identity. Both were instructed to avoid peer reports before initial submission and submit one MCP batch.

## Independent reviews and advisory consolidation — 2026-12-26

`reviewer` submitted 3 findings (created, human_review_required); `reviewer-2` submitted 4 (created, no_suspicion_detected); `cli-reviewer` submitted 1 (created); `qa-regression-reviewer` submitted 1 (created). `filesystem-reviewer` reported no findings but made no MCP submission (empty batches rejected). Reviewer model launch metadata did not attest identity. The original reviewer sessions were cancelled and replaced as recorded above.

`resume_findings` returned four participants and nine findings, including overlapping pairs CLI-REVIEWER-001/QA-001, reviewer-wheel-limitation-disclosure-gap/R2-HRMS-03, and reviewer-label-line-style-nonconformance/R2-HRMS-04. These remain separate original findings, marked duplicates or overlaps in the operator report, not removed or silently adjudicated.

Canonical advisory `harpia_review_findings`: first attempt mistakenly omitted required advisory `content` field; all nine returned `human_review_required` with diagnostic `finding_malformed`, no alerts, no model evaluation. Architect corrected the translation and retried with summary as content, exact participant and references: advisory status `no_suspicion_detected` for each of CLI-REVIEWER-001, QA-001, reviewer-cancellation-boundary-coverage-gap, reviewer-wheel-limitation-disclosure-gap, reviewer-label-line-style-nonconformance, R2-HRMS-01, R2-HRMS-02, R2-HRMS-03 and R2-HRMS-04; no alerts or diagnostics on the retry. This is advisory only; does not establish truth or change severity/disposition. The reviewer participant front matter for cancellation has `human_review_required` / `finding_budget_exceeded`; all other front-matter per-finding dispositions were `consistent` with no triage tags. No correction or promotion was performed. Await operator disposition.

## Operator disposition — 2026-12-26

Operator stated that no finding justifies a correction and explicitly directed promotion. CLI-REVIEWER-001 and QA-001 are not treated as defects: the operator clarified that rerunning interactive dev setup requires a fresh selection and leaving both answers empty intentionally selects global/harness fallback; the command explains and summarizes this. Other findings remain recorded as unresolved observations/accepted residuals; no corrective work or reviewer reclassification is claimed. Promotion is subject to final context handoff and an actual promoted receipt.

## Final context handoff — 2026-12-27

`context-reviewer` completed final handoff, updating `.harpia/context/current_state.md`, `architecture.md`, `modules.md`, and `decisions.md`; no application/tests changed during handoff and no suite was run by that reviewer. Architect inspected the four-file diff against current implementation, operator's explicit repeated-setup clarification, recorded verification and residual limitations; `git diff --check` exit 0. No new promotion receipt is implied. Suite evidence remains limited by the absent post-suite frozen-file hash snapshot.

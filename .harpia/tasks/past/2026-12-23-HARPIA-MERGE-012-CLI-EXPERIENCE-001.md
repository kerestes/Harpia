---
signature_version: 2
task_id: HARPIA-MERGE-012-CLI-EXPERIENCE-001
kind: standard
status: promoted
date: '2026-12-23'
module: cli
objective: Merge trail/012-lifecycle into trail/cli-experience-evolution preserving
  both branches and verifying integration.
scope_summary: Resolve merge conflicts, reconcile context and verify integrated CLI
  lifecycle and developer setup behavior.
keywords:
- cli
- developer setup
- lifecycle
- merge
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Merged lifecycle and CLI experience changes with operator approval;
  context handoff addressed REV-001; QA-MERGE-001 accepted as an unresolved test-evidence
  gap.
verification_summary: Focused perimeter 137 passed; architect full suite 2252 passed
  with two FastMCP deprecation warnings; independent reviews performed with shared
  requested reviewer model unattested; no empty findings receipts for CLI and reviewer-2.
source_path: null
---

## Plan objectives
- OBJ-001: Integrate trail/012-lifecycle into trail/cli-experience-evolution while preserving both branches' intended behavior and history.
- OBJ-002: Resolve textual and semantic conflicts, reconcile project context, and verify the combined result.

## Scope
Merge source 50cdfca0244fe79cf88bc0d0158aaa2a60c147c5 into destination 2c4afe8facd03c77b0b785fd930e1acd72d14aa6. No push or history rewrite. Permitted files: merge-affected paths, including .harpia/context/**, src/harpia/engine/use_cases/dev_setup.py, and integration tests as needed; other application modifications only if necessary to resolve integration behavior within the merge. Preserve archived tasks and findings verbatim. Implementer: backend-developer. General reviewers: reviewer and reviewer-2; optional gates as selected.

## Acceptance criteria
- Merge preserves both branches' intended lifecycle and CLI behavior; no unresolved conflict markers or unmerged paths remain.
- Developer setup retains lifecycle inventory/preservation safeguards and reviewer-assignment reporting; verify whether reporting describes configured rather than preserved native models.
- Reconcile context against integrated behavior; keep historical verification scoped to the commits actually tested.
- Focused tests and architect-owned complete suite pass, or failures are recorded without claiming success.

## Verification
Implementer focused perimeter: uv run pytest -q tests/test_dev_setup.py tests/test_init_optional_models.py tests/test_cli_harness_reconcile.py tests/test_cli_project_agents_update.py. Do not run full suite. Architect complete-suite hard gate: uv run pytest -q; architect records result and duration. Reviewers do not rerun suite unless explicitly authorized. Review auto-merged files and git diff --check; application and tests freeze after suite passes.

## Risks and non-goals
Do not change unrelated functionality, overwrite existing task archives, push, rewrite history, or silently treat branch-specific test results as evidence of integrated behavior. Resolve context discrepancies rather than blindly choosing one side. Preserve accepted residuals and provenance. The merge commit is part of the authorized integration; record verification before completing it.

## Gate selection
2026-12-23: Harpia select_gates returned yes: qa-regression-reviewer, cli-reviewer, filesystem-reviewer, security-reviewer; no: mcp-protocol-reviewer, system-design-reviewer; unclear: none. Four gates suggested; operator selection pending. Agent listing MCP was temporarily unavailable; local registry and project inventory list these roles, and the harness advertises them. No implementation or review has been delegated.
Operator chose subset: qa-regression-reviewer and cli-reviewer. filesystem-reviewer and security-reviewer not selected. No implementation delegation before this selection.

## Pre-review correction amendment — 2026-12-23
Evidence: final integration perimeter `uv run pytest -q tests/test_dev_setup.py tests/test_init_optional_models.py tests/test_cli_harness_reconcile.py tests/test_cli_project_agents_update.py` exited 1: 136 passed, 1 failed, 1267.79s. `test_update_restores_distinct_developer_permission_recipe` exhausts setup input at the second reviewer model confirmation before its intended assertion. Correct the integration fixture/input to follow the merged developer setup prompt and preserve the original permission-recipe assertion; investigate and fix only an actual integration defect if evidenced. Permitted files: tests/test_cli_project_agents_update.py and directly implicated integration code/tests within original merge scope. Run focused failing test first, then the full task perimeter command; architect reruns the complete suite afterward. Earlier test evidence does not establish passing for changed code. Implementer: backend-developer; read complete task and implement only this amendment.

## Implementation and pre-review evidence
Implementer reports four-file focused perimeter exit 0, 137 passed, 1294.09s; prior failing run preserved above; named corrected test passed separately. Advisory implementation_triage assessed both objectives as reported_coverage; this is comparison of an unverified report, not proof of completion. Architect inspected staged integration, no unmerged paths or unstaged differences, `git diff --check` and `git diff --cached --check` exit 0; added historical archive blobs match MERGE_HEAD. Full-suite gate pending.
Architect full-suite attempt `uv run pytest -q` was interrupted by an erroneously configured one-second tool timeout, exit 143 (SIGTERM); no suite result is claimed. Retry authorized for completion because the prior attempt did not complete.
Architect hard gate: `uv run pytest -q` exit 0; 2252 passed, 2 FastMCP deprecation warnings, pytest duration 2153.88s, wall 2155.56s. This completed retry follows the recorded timeout-interrupted attempt. Application and test files frozen for review; subsequent changes invalidate the suite result. No review has yet been launched.
Live reviewer model resolution: shared semantics; reviewer and reviewer-2 both project source mimo/mimo-v2.6-pro; each materialized matched. Harness requires explicit user request before passing a model parameter; requested assignments are not yet launched or attested. No cross-family diversity can be claimed. Awaiting operator instruction.
Operator explicitly requested mimo/mimo-v2.6-pro for both reviewer slots. Model catalog lists it active. Requested reviewer models: shared mimo/mimo-v2.6-pro, project source; attestation unavailable from launch tool, no cross-family diversity claim. Optional gates use harness defaults.
CLI gate reported no confirmed findings after independent inspection; no MCP participant submission because empty batches are unsupported. No receipt; report is not equivalent to a persisted submission. No real-terminal tests.
QA regression gate reports one finding submitted, receipt outcome created, advisory status human_review_required; independent initial review complete. No repository suite rerun or custom test.
Reviewer independent submission created: one Low finding, receipt status human_review_required; requested mimo/mimo-v2.6-pro, actual model unattested. Reviewer did not rerun suite.
Reviewer-2 completed independent examination with no findings, no participant submission: empty batches rejected; no receipt. Requested mimo/mimo-v2.6-pro, actual model unattested. Reviewer-2 did not rerun suite.

## Consolidated review and advisory
resume_findings returned QA-MERGE-001 (Low; evidence gap for divergent preserved reviewers, disposition human_review_required, no tags) and REV-001 (Low; context completeness, disposition human_review_required, no tags, diagnostic finding_budget_exceeded). Canonical advisory harpia_review_findings returned human_review_required for both, diagnostics finding_malformed for each, no alerts; this is not successful substantive advisory analysis, a severity change, correction, or approval. Operator disposition pending. CLI and reviewer-2 completed examinations without confirmed findings but did not submit because empty batches rejected; no receipts. Requested reviewer models shared, unattested. No real-terminal tests.

## Operator disposition — 2026-12-23
Operator approved promotion and merge, accepting QA-MERGE-001 as residual test-evidence gap without blocking or corrective test cycle. Operator directs final context-reviewer to review context generally where warranted and specifically address REV-001 identified current_state configured-versus-preserved distinction and modules key entrypoints. This is not a correction of QA-MERGE-001. Context-only changes do not invalidate application/test suite; any application/test modification requires a new complete suite.

## Final context handoff
Context-reviewer updated only architecture.md, current_state.md, decisions.md, and modules.md. Architect reviewed unstaged diff, verified named entrypoints against code, selected_project_harness use in list_agents and configured-assignment disclaimer, confirmed only context files changed, and ran git diff --check and git diff --cached --check (exit 0). REV-001 context completeness addressed in handoff. QA-MERGE-001 remains accepted, not corrected. Context reviewer ran no tests; no application/test edits after full suite.

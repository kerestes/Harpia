---
signature_version: 2
task_id: HARPIA-WINDOWS-PORTABILITY-001
kind: standard
status: promoted
date: '2026-12-28'
module: portability planning
objective: Establish platform-boundary contracts and an evidence-backed Linux baseline.
scope_summary: Inventory consumers, preservation guarantees, unresolved choices and
  verification boundaries without changing application behavior or implementing Windows.
keywords:
- baseline
- contracts
- portability
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Operator-directed direct documentation correction added the permissions
  boundary, relevant test references, limitations and future handoff; promoted without
  a corrective cycle or final context-reviewer at operator direction.
verification_summary: 'Architect full suite failed: 2267 passed, 4 failed, 2 warnings;
  all four failed tests passed individually on rerun under operator override. Documentation
  correction received citation inspection and whitespace checks only; no post-correction
  independent review or context-reviewer handoff.'
source_path: .harpia/tasks/future/windows-portability/001-contracts-baseline.md
---

## Objective
Establish an evidence-backed contract and dependency inventory for OS decoupling.

## Plan objectives
- OBJ-001: Map each identified platform-boundary consumer to current Linux behavior, evidence, limitations, and a proposed boundary.

## Scope and non-goals
Document lifecycle, filesystem, security, harness, runtime, processes, terminal, paths, resources, and test boundaries. Preserve the existing temporary planning record and clearly distinguish source inspection, existing test evidence, unverified Windows proposals, and unresolved decisions. Do not modify application code, tests, other context documents, task drafts, or claim Windows support. No new platform contracts or decisions are approved by this task.

## Permitted files
Implementation: `.harpia/context/windows_portability.md` only. Task lifecycle and review artifacts are managed under `.harpia/tasks/` by the architect and MCP. Final context handoff is separately constrained to `.harpia/context/**`.

## Acceptance criteria
- Each identified lifecycle, filesystem, security, harness and runtime boundary has source and relevant test references, consumers, current guarantees and limitations, proposed platform boundary, and unresolved decisions or explicit none identified.
- The inventory distinguishes actual evidence from proposed Windows behavior and existing limitations from stronger guarantees; it provides an actionable handoff to subsequent cards without implementing them.
- Existing planning decisions and outstanding Windows choices are retained without implying native Windows support or tests.

## Verification
Implementer: inspect cited source and tests; run `git diff --check`; explicitly inspect the untracked context file because ordinary Git diff does not include it. Report exact commands, outcomes, and limitations; do not run the full suite.
Architect: inspect the deliverable and citations, then run `uv run pytest -q` once as the complete-suite hard gate before reviews; this is the normal project suite, not a proof of native Windows or of factual completeness of documentation. Run `git diff --check` and inspect the untracked document separately. Record exact outcomes and warnings. Reviewers use recorded evidence and do not rerun the suite by default.

## Agents and gates
Implementer: backend-developer, constrained to the permitted documentation path. Independent reviewers: reviewer and reviewer-2; optional gates selected by MCP from available registered roles. Context-reviewer is final handoff after operator disposition. Every delegate reads AGENTS.md, `.harpia/context/index.md`, and this complete task before acting.

## Risks and open decisions
Windows 11 platform scope, filesystem/credential safety, process lifetime, harness scope and release trust remain unresolved as documented in the temporary planning record. Do not replace missing native evidence with simulations or assume stronger Linux guarantees. The temporary context file is currently untracked and the future drafts are ignored; do not delete, stage, or move them.

## Lifecycle events
2026-12-28: Operator explicitly authorized executing card 001 after scope confirmation. `sign_task` created the header for the exact instance; no overwrite. The complete Linux suite is retained as the normal canonical hard gate despite this documentation-only scope; it cannot establish documentation accuracy or Windows behavior. `list_agents` MCP returned temporary unavailability before signing; local registered roles and harness availability must be checked before delegation.

## Gate selection
2026-12-28: `select_gates` returned selected for this exact instance. Answers: system-design-reviewer yes; security-reviewer, mcp-protocol-reviewer, cli-reviewer, filesystem-reviewer, and qa-regression-reviewer no. Selected: system-design-reviewer. No additional confirmation required. Available IDs were restricted to the intersection of the local registry, project inventory, and agents exposed by this harness; `list_agents` itself was temporarily unavailable, so no materialization verification is claimed.

## Implementation handoff and advisory triage
2026-12-28: backend-developer reported expanding only `.harpia/context/windows_portability.md`, with cited source/tests, Linux guarantees and limitations, future boundaries and unresolved decisions; reported `git diff --check` exit 0 and `git diff --no-index --check /dev/null .harpia/context/windows_portability.md` exit 1 solely because files differ, with no whitespace diagnostics. No tests run by implementer. Triage returned `assessed`, OBJ-001 `reported_coverage`, model `jev-1.14.0`; advisory comparison of an unverified report, not proof. Architect inspected the complete 194-line untracked document and worktree status; existing index modification predates task. Architect repeated `git diff --check` exit 0, and no-index whitespace check returned 1 without diagnostics; Git's normal diff does not include the new file.

## Architect complete-suite attempt
2026-12-28: `/usr/bin/time -p uv run pytest -q` was inadvertently started with a one-second background timeout and terminated during uv environment/package build, exit 143 (SIGTERM); no pytest result or test count was produced. This is not a pass and is not a test assertion failure. The architect will reattempt the same declared suite with no explicit background timeout.

## Architect complete-suite result
2026-12-28: `/usr/bin/time -p uv run pytest -q` exit 1; pytest: 2267 passed, 4 failed, 2 FastMCP deprecation warnings, pytest reported 3007.36s; `time` reported real 2978.35s. Failed: `tests/test_install_mcp_resilience.py::test_clean_wheel_import_excludes_stale_generated_package` (setuptools fetch timeout); `tests/test_install_real.py::test_production_lifecycle_imports_current_mcp_from_managed_venv` (setuptools DNS resolution failure); `tests/test_installed_artifact_provenance.py::test_wheel_source_and_installed_agent_discovery` (wheel build exited 2, underlying captured stderr not shown in report); `tests/test_skill_packaging.py::test_wheel_contains_and_loads_every_registered_skill` (wheel build exited 2, underlying captured stderr not shown in report). The two latter failures may share the network problem but this run does not establish their root cause. Suite failed and progression to reviews is blocked; no reviewer or gate launched, no promotion.

## Operator override: failed-test reruns
2026-12-28: Operator reported intermittent network problems and explicitly directed that the four failed tests be run individually; if all pass, treat the suite gate as green for progression. This overrides the normal requirement for a passing complete-suite execution. The original full suite remains failed and will not be represented as passed; only individually observed rerun results may be claimed. If any rerun fails, the stated condition is unmet and progression remains blocked.

## Architect individual rerun evidence
2026-12-28: Each command ran independently and exited 0: `uv run pytest -q tests/test_install_mcp_resilience.py::test_clean_wheel_import_excludes_stale_generated_package` (1 passed, 16.50s); `uv run pytest -q tests/test_install_real.py::test_production_lifecycle_imports_current_mcp_from_managed_venv` (1 passed, 65.02s); `uv run pytest -q tests/test_installed_artifact_provenance.py::test_wheel_source_and_installed_agent_discovery` (1 passed, 16.98s); `uv run pytest -q tests/test_skill_packaging.py::test_wheel_contains_and_loads_every_registered_skill` (1 passed, 19.59s). In accordance with the recorded operator override, the review gate is released. The original full suite failed and has not been rerun; these separate passes do not retroactively convert it into a passing complete-suite run.

## Reviewer model resolution blocker
2026-12-28: `resolve_reviewer_models` for the exact instance returned semantics `shared`: both reviewer and reviewer-2 requested model `Harpia`, source `project`, materialized status `matched`, no reported drift. The harness requires an explicit model reference in `providerID/modelID` form; the resolved string `Harpia` has no provider separator. It cannot be passed as a valid explicit model reference, and model identity/family is unattested. Reviewer launches and the selected gate are paused pending operator direction; no review or family diversity is claimed.

2026-12-28: On operator instruction to resume task 001 review, live `resolve_reviewer_models` was called again for this exact worktree. It still returned `Harpia` for both reviewer slots, source `project`, semantics `shared`, materialized `matched`; invalid for this harness's required `providerID/modelID` model reference. No participants were launched. Project-local precedence prevents assuming that a separately changed installation-wide setting applies here.

2026-12-28: On operator request, retried live reviewer model resolution and investigated configuration read-only. Result remains project-sourced shared `Harpia`. Exact worktree `.harpia/project.yml` declares one OpenCode model `Harpia`; the shared resolver uses project declarations before global preferences and shares a single model. The global Harpia configuration at `/home/kerestes/.config/harpia/config.yml` currently has an empty `harness.model_preferences` list (no credentials read). Source model validators accept nonempty whitespace-free identifiers without checking harness provider/model syntax or a catalog; native `matched` only compares strings. No configuration was changed and no reviewers launched.

2026-12-28: New live resolution after operator configuration: distinct project-sourced assignments `reviewer` = `openai/gpt-5.6-luna`, `reviewer-2` = `mimo/mimo-v2.6-pro`; both materialized files still declare `Harpia` and report `drifted`. Live resolution is authoritative; native fields are not launch assignments. Model identities remain unattested and no family diversity is claimed. Awaiting explicit user confirmation of these specific model references before passing them to the session launch tool.

## Independent review launch
2026-12-28: Operator explicitly confirmed the resolved model references. Launched reviewer session `ses_d4229ceb5ffe7AzJzXUF0WPoXo` with requested project model `openai/gpt-5.6-luna`, reviewer-2 session `ses_d4229ce84ffewJCLvENhBSi8LS` with requested project model `mimo/mimo-v2.6-pro`, and selected system-design-reviewer session `ses_d4229ce4affesE4zBcB3FLjrmc` with harness default. Harness launch returned session IDs only; requested model identities are unattested and no model-family diversity is claimed. Independent submissions required, suite reruns not authorized.

2026-12-28: Reviewer session `ses_d4229ceb5ffe7AzJzXUF0WPoXo` failed at launch with harness error `Agent not found: "reviewer"`. No reviewer review or submission occurred, and model execution was not attested. Other participant sessions are pending. Do not silently substitute another role.

2026-12-28: system-design-reviewer session `ses_d4229ce4affesE4zBcB3FLjrmc` reported `permission.rejected: external_directory` reading the target worktree; review blocked, no assessment, tests, or MCP submission. No gate pass claimed.

2026-12-28: reviewer-2 session `ses_d4229ce84ffewJCLvENhBSi8LS` also failed `Agent not found: "reviewer-2"`; no review or participant submission, and model not attested. Operator directed review launches from the destination worktree; the architect session moved to this exact instance. Native reviewer files exist locally but the current subagent inventory does not expose `reviewer` or `reviewer-2`, and prior launch attempts returned agent-not-found. `list_agents` reports both registered but `materialized: false`, which is not harness availability. No substitute role is assumed.
2026-12-28: Relaunched system-design-reviewer from the target worktree as session `ses_d42271eb7ffe9Drtn0ayKjsRaa`, harness-default model. Outcome pending.

2026-12-28: system-design-reviewer session `ses_d42271eb7ffe9Drtn0ayKjsRaa` completed from the destination worktree and reported no applicable findings after inspecting the untracked inventory, source and verification evidence. It did not rerun tests; no participant batch/receipt was submitted because empty batches are rejected. This is a conversational assessment, not a persisted gate submission or proof of a passed gate.

2026-12-28: At operator request attempted both reviewer roles again after moving session into worktree; the subagent tool immediately returned `Unknown agent: reviewer` and `Unknown agent: reviewer-2`, with no sessions or reviews. Inspected local native Markdown: both are present, both declare `mode: subagent` and `model: Harpia` at line 242, inconsistent with the live resolved project models. OpenCode documentation specifies provider/model for native model fields, but these observations do not prove why the harness omits the agents. No native files modified.

2026-12-28: After operator corrected native reviewer definitions, live model resolution returned distinct project assignments `openai/gpt-5.6-luna` and `mimo/mimo-v2.6-pro`, both `model_absent` (no drift). Relaunched reviewer session `ses_d41992475ffeyN8tbz7tCj4lV6` and reviewer-2 session `ses_d4199245dffeb21BoncoJtY9SO` from the exact worktree with those explicitly operator-confirmed requested models. Harness returned session IDs only; model execution identity unattested, no cross-family diversity claim. Outcomes pending.

## Review evidence and advisory analysis
2026-12-28: `resume_findings` returned reviewer (one Medium finding, receipt `created`, sha256 `3a0a2cc4cb5aef96ba4c38a2924bf990ee069e09df9390424bda51897dd0e07c`) and reviewer-2 (one Medium finding, receipt `created`, sha256 `af4380509b56d223f95db6c34c956c48d130af0ce307f22a4f41916c643f863f`). Findings overlap on missing evidence-backed permissions boundary handoff and relevant tests; architect confirmed the uncited test references and recommends treating REV2-001 as overlapping, not an additional distinct defect. Participant System One: reviewer disposition consistent, triage none; reviewer-2 human_review_required, triage none, diagnostic finding_budget_exceeded. The separate canonical advisory `harpia_review_findings` call returned overall human_review_required with per-finding human_review_required and diagnostic `finding_malformed`, no alerts, for both structured findings. This is not a successful substantive advisory assessment; no severity or disposition automatically changed. System-design gate's conversational no-findings assessment has no persisted batch/receipt. Operator disposition pending.

## Operator-directed direct documentation correction and final disposition
2026-12-28: The operator directed the architect to correct the overlapping Medium findings directly, without opening a corrective cycle, and then promote without a context-reviewer handoff. The architect added one permissions-specific row to `.harpia/context/windows_portability.md`, identifying permission consumers, semantic path-scope limits, inspected examples in `tests/test_agent_permissions.py`, candidate card ownership and unresolved Windows policy. No application or test files changed. The architect inspected the cited tests and validator and ran `git diff --check` (exit 0) and `git diff --no-index --check /dev/null .harpia/context/windows_portability.md` (exit 1 for differing files, no whitespace diagnostics); the file remains untracked. No tests were rerun for this documentation correction. Prior independent reviewers did not review the corrected row, and the final context-reviewer handoff was skipped by explicit operator instruction. The original full suite failed; the four failed tests passed individually under the recorded operator override. The operator directs promotion with these verification limitations, not a claim that the original suite passed.

## Lifecycle events — operator bypass
```yaml
- type: operator-bypass
  authorized_at: "2026-12-28"
  authorized_by: operator
  scope: "Direct architect correction of permissions inventory and promotion of HARPIA-WINDOWS-PORTABILITY-001"
  skipped_stages:
    - corrective task and corrective implementation cycle
    - independent review of the corrected documentation
    - final context-reviewer handoff
  reason: "Operator explicitly requested direct correction and promotion without a corrective cycle or context reviewer."
```

---
signature_version: 2
task_id: HARPIA-MAIN-ADAPTER-INTEGRATION-001
kind: standard
status: promoted
date: '2026-12-15'
module: adapters
objective: Integrate main into the CLI/MCP adapter evolution branch while preserving
  both adapter architecture and main's stack and skill contracts.
scope_summary: Merge the verified main commit, reconcile adapter and test conflicts,
  and validate MCP and CLI behavior without unrelated changes.
keywords:
- cli
- integration
- main
- mcp
- merge
- skills
- stack
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Integrated main changes into the staged adapter-evolution merge; corrected
  incomplete skill-binding rollback diagnostics, reconciled context, and corrected
  the MCP documentation category count. Merge remains uncommitted; inherited catalog
  whitespace remains unresolved. Operator authorized direct medium correction without
  a fresh corrective review cycle.
verification_summary: 'Architect: UV_NO_SYNC=1 uv run pytest exit 0, 1645 passed,
  2 deprecation warnings; focused tests 21 passed; ruff and mypy exit 0. Final context
  diff checked. Independent reports predate the direct correction; four no-finding
  gates produced no MCP receipt. Initial unintended .venv synchronization disclosed.'
source_path: null
---

## Objective and approved integration

Integrate the verified main commit into `dev/cli-mcp-adapter-evolution`, preserving the branch's modular CLI/MCP architecture and main's stack, catalog, and skill contracts. Operator explicitly requires presentation and approval of selected gates before implementation starts, even if selector answers are definite. No validation stage is waived.

## Baseline and boundaries

- Exact instance: `/home/kerestes/Documentos/Emporio_Mkt/git/Harpia_Skills`.
- Branch baseline `2645775bf2b2579d782d3f98db3ff546aa367b4d`; fetched `origin/main` `73e76a5e61abce5e8e307d5c40dd34ee3b66e29a`; merge base `0cd20eb1e8f9c484c27711a63492bcedc5302b33`. `git fetch origin main` exited 0 on 2026-12-15. Recheck refs and status before integration; stop on unexpected drift.
- Architect owns Git integration and inspection; do not delegate Git mutations without separate authorization. Proposed merge is non-rewriting; no push, rebase, stash application/deletion, cleanup, installation update, identity replacement, or worktree creation. Preserve ignored files and investigate the existing `REBASE_HEAD` without deleting it. Stop if state is unsafe or unexpected.
- The merge imports the full upstream tree/history; conflict-resolution edits, distinct from upstream merge content, are restricted to `.harpia/context/index.md`, `.harpia/context/modules.md`, `src/harpia/adapters/mcp/`, and affected `tests/` files. If another path requires a manual change, stop for scope authorization. Do not edit historical task archives. Context handoff may edit `.harpia/context/**` after review.
- Implementer: `backend-developer`, after gate approval and after architect makes the authorized integration state available. General reviewers: `reviewer`, `reviewer-2`; final handoff: `context-reviewer`. Optional gates: selector result, subject to operator approval.

## Acceptance criteria

1. Preserve both parent histories and integrate the exact reverified main commit without rewriting branch history; no silent choice of one side for conflicts.
2. Preserve stable CLI/MCP entrypoints, modular registration and adapter size/layout rules; reconcile main's current catalog, stack and skill MCP request/response contracts, validation and error behavior with the domain modules.
3. Preserve existing tools and incorporate main's `list_skills` and `bind_skills`, updating ordered inventory and schema checks without weakening substantive assertions.
4. Reconcile conflicting tests and imports, including semantic issues that Git merges without markers; retain behavior evidence from both sides. Preserve relevant context from both trails.
5. No unrelated work, stash changes, push, installation changes, or identity changes. Report unresolved deviations and limitations; no automatic promotion.

## Risks and stopping conditions

Main changes the old MCP monolith while this branch removed or decomposed it; automatic merges may compile but violate schemas, categories, diagnostics, output ordering, or test monkeypatch targets. `REBASE_HEAD` exists although status reports a clean branch; determine safety before integration. Operator approval is required before launching selected gates/implementer and before any out-of-scope correction. Pause on conflicting contracts, unsafe Git state, changed baseline, or missing required role.

## Verification ownership

- Implementer task-perimeter: `uv run pytest tests/test_mcp_inventory.py tests/test_mcp_layout.py tests/test_cli_layout.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_decide_stack.py tests/test_mcp_implement_stack.py tests/test_mcp_list_stack_catalog.py tests/test_skill_binding_mcp.py tests/test_stack_integration_phase4.py tests/test_architect_cycle_contract.py` (after merge makes main's test files available). Use focused tests during TDD; do not run the full suite.
- Architect hard gate after implementer evidence: `uv run pytest`, exactly once before review, recording exit status, warnings, duration and limitations. Any later application/test change invalidates this evidence and requires a new architect-owned full-suite run.
- Architect supplementary checks: `uv run ruff check .` and `uv run mypy`, recording results; do not represent skipped checks as passed.
- Reviewers and gates are read-only and rely on architect suite evidence; no repository suite rerun unless explicitly authorized and recorded. Supplemental custom tests may run in `/tmp/opencode/HARPIA-MAIN-ADAPTER-INTEGRATION-001/`.

## Lifecycle events

- 2026-12-15: Operator authorized the canonical cycle and explicitly requested gate selection be presented for approval before implementation; this is a launch checkpoint, not a bypass of validation.

## Gate selection — 2026-12-15

`select_gates` returned `selected` for the exact instance. Answers: `mcp-protocol-reviewer=yes`, `qa-regression-reviewer=yes`, `cli-reviewer=yes`, `filesystem-reviewer=yes`, `security-reviewer=yes`; `http-api-reviewer=no`, `dba-reviewer=no`, `screen-design-reviewer=no`, `system-design-reviewer=no`, `auth-and-secrets-reviewer=no`, `performance-reviewer=no`, `concurrency-reviewer=no`, `observability-reviewer=no`. No unclear answers; tool reports `operator_confirmation_required=false`. Selected optional set: `mcp-protocol-reviewer`, `qa-regression-reviewer`, `cli-reviewer`, `filesystem-reviewer`, `security-reviewer`. Operator explicitly requested a pre-launch approval checkpoint notwithstanding the definite selector result. Status: awaiting operator approval; no implementer or review delegated.

- 2026-12-15: Operator approved the five listed optional gates and authorized implementation. `git status` was clean; `rebase-merge`, `rebase-apply`, `sequencer`, `MERGE_HEAD`, and `CHERRY_PICK_HEAD` were absent. `REBASE_HEAD` remains present without active rebase directories and is left untouched; no active operation was reported by Git.

## Integration initiation — 2026-12-15

Architect ran `git -c core.hooksPath=/dev/null merge --no-commit --no-ff --no-overwrite-ignore 73e76a5e61abce5e8e307d5c40dd34ee3b66e29a`; exit 1 denotes the expected conflicts, not a completed merge. `MERGE_HEAD` is the approved source commit. Six unmerged paths: `.harpia/context/index.md`, `.harpia/context/modules.md`, `src/harpia/adapters/mcp/server.py`, `src/harpia/adapters/mcp/translator.py`, `tests/test_architect_cycle_contract.py`, `tests/test_mcp_list_stack_catalog.py`. Architect owns Git staging and finalization; implementer resolves working files only. No commit, push, or stash operation was performed.

## Implementer interruption — 2026-12-15

The implementer reported incomplete integration: six index entries remain unmerged; only a server-import slice was green and the new-tool inventory remains red. Its first `uv run pytest tests/test_mcp_inventory.py::test_mcp_tool_inventory_matches_ordered_names` exited 4 and automatically rebuilt/reinstalled `harpia-framework` in the ignored repository `.venv`, contrary to the no-installation-update boundary. The implementer did not restore it. Subsequent isolated import regression `uv run --no-sync pytest tests/test_mcp_merge_import.py` passed (1 test); `uv run --no-sync pytest tests/test_mcp_inventory.py::test_mcp_tool_inventory_matches_ordered_names` exited 1 because new tools are not yet registered. The declared perimeter, full suite, lint, type checks, and reviews have not run. Avoid further environment synchronization; preserve and disclose this deviation. The architect will use `UV_NO_SYNC=1` with the declared command to prevent implicit synchronization, reporting the effective environment.

## Implementation evidence — 2026-12-15

`backend-developer` reported completion of working-tree reconciliation and TDD slices. With `UV_NO_SYNC=1`, the exact declared perimeter command exited 0: 82 passed, two FastMCP deprecation warnings, 152.27 seconds. Architect confirmed no remaining conflict markers in the six paths, staged the authorized resolutions, verified no unmerged entries and no unstaged changes, and confirmed the expected `HEAD`/`MERGE_HEAD`. `git diff --cached --check` exited 2 due to `src/harpia/catalog/loader.py:381: new blank line at EOF`; this file is incoming main content outside the manual-resolution whitelist. No merge commit or push was created. Complete suite remains pending.

## Architect complete-suite attempt — 2026-12-15

`UV_NO_SYNC=1 uv run pytest` was started once by the architect; the shell's 120-second background timeout terminated it with exit 143 (SIGTERM). Pytest collected 1,644 items and had not finished; no complete-suite result can be claimed, and no assertion failure is established by this interruption. The architect explicitly authorizes one additional identical complete-suite command with `UV_NO_SYNC=1` and a longer execution timeout because the tool timeout, rather than a reported test failure, interrupted the first attempt. No application/test change occurred between attempts. Full output: `/tmp/opencode/HARPIA-MAIN-ADAPTER-INTEGRATION-001/full-suite.log`.

## Architect hard gate — 2026-12-15

Authorized timeout retry: `UV_NO_SYNC=1 uv run pytest`; exit 0; 1,644 passed, 2 FastMCP deprecation warnings (`Tool.inputSchema` and `Tool.outputSchema` in `tests/test_stack_integration_phase4.py`); pytest 1077.38 seconds, wall 1079.00 seconds. The initial execution was terminated by the harness timeout, as documented above. Full output: `/tmp/opencode/HARPIA-MAIN-ADAPTER-INTEGRATION-001/full-suite-retry.log`. Application and test files are now frozen; any authorized changes invalidate this suite evidence.

## Architect supplementary checks — 2026-12-15

`UV_NO_SYNC=1 uv run ruff check .`: exit 1; six findings (E501 in `runtime.py:62`, `skill_binding.py:164`, `stack_schemas.py:34`; I001 in `tests/test_mcp_inventory.py:10`, `tests/test_mcp_list_stack_catalog.py:3`, `tests/test_stack_integration_phase4.py:3`). `UV_NO_SYNC=1 uv run mypy`: exit 1; redundant-cast error in `src/harpia/adapters/mcp/status_catalog.py:118`, 124 source files checked. These are failed supplementary checks, not passing evidence. No automatic application/test edits after the suite; communicate failures for independent review and operator disposition. `git diff --cached --check` upstream whitespace issue in catalog remains as recorded. HEAD and MERGE_HEAD remain the expected commits; no unmerged/unstaged files at check.

## Reviewer model resolution — 2026-12-15

Live `resolve_reviewer_models` for the exact instance returned OpenCode, `distinct`, no materialized drift: reviewer requested `mimo/mimo-V2.6-pro` (installation, matched); reviewer-2 requested `openai/gpt-5.6-luna` (installation, matched). Model identity is requested only, not attested; no cross-family independence claim. The active harness subagent tool permits an explicit model argument only if the user explicitly asks for a particular model. The user has not yet requested either exact identifier; therefore the architect must obtain explicit model requests before launching the reviewer pair with these values. Reviews and gates have not started.

## Operator-approved append — 2026-12-15

The operator requested an append to this same active task and re-engagement of the developer after the recorded Ruff and mypy failures. Scope is limited to resolving the six reported Ruff violations and the reported mypy redundant-cast error in the already authorized MCP adapter/test files, without changing behavior or weakening checks. Do not repair the separate incoming-main catalog whitespace finding or address unrelated findings. Implementer: the same `backend-developer` session; no Git staging or other Git mutation by implementer. Preserve the existing environment with `UV_NO_SYNC=1`; do not sync, reinstall, or restore `.venv`. The implementer reruns the task-declared perimeter tests and the specific Ruff/mypy commands, not the complete suite. Architect owns the next full-suite hard gate: any application/test modification invalidates the previously passing full suite and requires `UV_NO_SYNC=1 uv run pytest` again before review. No reviewers or gates have yet been launched. Reviewer model authorization remains outstanding.

## Append implementation — 2026-12-15

The same `backend-developer` reported completion of the seven scoped formatting/import/type-cast fixes. `UV_NO_SYNC=1 uv run ruff check .` exited 0; `UV_NO_SYNC=1 uv run mypy` exited 0 (124 source files); the task-declared perimeter pytest command exited 0 (82 passed, two FastMCP deprecation warnings). Architect inspected the seven-file diff, confirmed no unrelated unstaged paths and no conflict markers/index entries, and staged the authorized changes. The previous full-suite pass is invalidated; a fresh architect-owned full-suite run is required. The incoming-main catalog whitespace finding remains unmodified.

## Architect hard gate after append — 2026-12-15

`UV_NO_SYNC=1 uv run pytest`: exit 0; 1,644 passed, 2 FastMCP deprecation warnings on `Tool.inputSchema` and `Tool.outputSchema` in `tests/test_stack_integration_phase4.py`; pytest 1494.37 seconds, wall 1496.29 seconds. Log: `/tmp/opencode/HARPIA-MAIN-ADAPTER-INTEGRATION-001/full-suite-append.log`. Application and test files are frozen again. The implementer reported Ruff and mypy passing after the append; the unrelated incoming-main catalog whitespace and initial unintended `.venv` change remain disclosed. Merge remains uncommitted. Reviewer model authorization remains outstanding; no reviewers or gates have started.

## Review launch authorization — 2026-12-15

Operator explicitly confirmed the proposed assignments: `reviewer` requested `mimo/mimo-V2.6-pro`, `reviewer-2` requested `openai/gpt-5.6-luna` (both installation source, distinct semantics, materialized matched). Harness model attestation is not available from the launch receipt; requested values are unattested, and no cross-family diversity claim is made. The five selected optional gates were previously approved. Reviewers/gates must not run repository suites and must submit one independent participant batch each without reading peer reports first.

## Review launch limitation — 2026-12-15

`reviewer` launch with resolved and operator-confirmed `mimo/mimo-V2.6-pro` failed: harness reported model unavailable; no session or reviewer submission exists. Live harness model catalog lists case-distinct `mimo/mimo-v2.6-pro` as active; opaque IDs must not be silently normalized or substituted over the live resolver. Operator decision is required to authorize the case-distinct model as an explicit launch override or change the configured model and re-resolve. `reviewer-2` launch requested `openai/gpt-5.6-luna` and five selected gates launched in parallel; the harness returned session IDs but no model attestation. Their initial independent reviews must remain isolated.

Security gate (`security-reviewer`, session `ses_d84535e44ffezZmphJ4jUovd4g`) completed a read-only initial review with no applicable finding confirmed but did not submit an MCP participant batch. On explicit follow-up it declined to call MCP with an empty batch, citing its instructions; no tool call or receipt exists. Treat participant submission as missing; do not claim a persisted report or infer MCP rejection. Operator is informed.

CLI gate (`cli-reviewer`, session `ses_d84535e70ffeE9xiXA6CCiEAvE`) reported no confirmed CLI finding but did not submit a participant batch; no MCP receipt exists. Its supplemental isolated CLI smoke attempt was blocked by an `external_directory` permission rejection and provides no test evidence. It did not rerun repository tests. Operator informed; submission is missing, not inferred complete from `resume_findings`.

QA gate (`qa-regression-reviewer`, session `ses_d84535e88ffeM52cKApoDKjul2`) reported no applicable finding, but submitted no participant batch and has no MCP receipt; review submission remains missing. It observed that the merge is not committed and that inventory schema checks compare to implementation constants, not an independent oracle. It inspected the full-suite log and ran no suite or supplemental tests. Operator informed.

MCP gate (`mcp-protocol-reviewer`, session `ses_d84535e94ffe8Il8ak1Wi5CnWZ`) reported no confirmed MCP finding and no participant batch/receipt. It reported supplemental in-memory output-schema and error-boundary checks, not independent stdio framing or lifecycle verification; it ran no repository suite. It stated empty batches are not accepted without reporting an actual call, so that statement is not verified tool evidence. Operator informed; submission is missing.

`reviewer-2` (session `ses_d84535ebaffekfbFUHtye6g9LI`) reported participant submission outcome `created`, aggregate `human_review_required`, one informational staged-whitespace finding, receipt hash prefix/suffix `930557246d…8372`. Requested model `openai/gpt-5.6-luna` was not attested by the session launch. Full structured findings will be obtained through `resume_findings` after independent submissions complete. No repository suite rerun was reported.

Operator clarified that the prior yes authorized use of `mimo/mimo-v2.6-pro` for `reviewer` despite the case-distinct resolver value `mimo/mimo-V2.6-pro`; this is an explicit single-launch model-assignment override, not a resolver match or an attestation. Requested model `mimo/mimo-v2.6-pro` is active in the harness model catalog; actual session model remains unattested unless the harness returns it. No independent review or validation is waived.

## Review consolidation and advisory — 2026-12-15

`resume_findings` returned exactly three present participants: `filesystem-reviewer` (1 Medium), `reviewer` (1 Low, 2 Informational), `reviewer-2` (1 Informational duplicate of reviewer whitespace finding). The no-finding `security-reviewer`, `cli-reviewer`, `qa-regression-reviewer`, and `mcp-protocol-reviewer` reported independent work but no MCP participant submission; do not claim persisted reports or infer MCP rejection of empty submissions. CLI supplemental smoke was blocked by permissions. Reviewer model parameters were requested but not attested; no cross-family claim. Reviewer was launched with explicit operator-approved lowercase model override after the resolver's case-distinct model was unavailable.

Participant System One metadata: `FS-INTEGRATION-001` consistent/no tags; `HMAI-REV-001` human_review_required/no tags (`finding_too_long`); `HMAI-REV-002` human_review_required/no tags (`review_context_unavailable`); `reviewer-2-staged-whitespace` human_review_required/no tags (`review_context_unavailable`); `HMAI-REV-003` consistent/no tags. Severity is unchanged; disposition and tags are advisory only.

The first write-free advisory `harpia_review_findings` call returned overall human_review_required and `finding_malformed` for all five because the architect supplied `summary` rather than the advisory content field; no successful analysis is claimed for that call. A second call provided concise `content` and `references`: overall human_review_required, all five per-finding human_review_required, no alerts, each diagnostic `review_context_unavailable` (model `jev-1.14.0`); the abbreviated inputs were not full evidence and cannot decide acceptance or severity. No automatic corrections or promotions occurred. FS finding concerns a synthetic partial-rollback failure; compare inherited main behavior and existing accepted diagnostics residual before disposition. Whitespace findings are duplicates, not two defects. All findings await operator disposition.

## Operator discussion — 2026-12-16

Operator stated that Low finding `HMAI-REV-001` should be corrected at handoff and asked whether Medium `FS-INTEGRATION-001` is simple to correct. The Low finding refers to `docs/mcp-interface.md`, outside both the current conflict-resolution whitelist and the context-reviewer's `.harpia/context/**`-only edit scope; the requested timing is recorded, but no documentation correction or expanded scope is claimed, and the execution mechanism must be resolved with the operator before that handoff. The question about the Medium finding alone does not authorize implementation or a corrective cycle.

## Operator-directed direct correction — 2026-12-16

Operator explicitly authorized the architect to implement `FS-INTEGRATION-001` directly without a complete corrective development/review cycle, run tests, and then promote. This overrides the normal correction-only task/delegation and fresh independent review/gates for this bounded finding; existing reviews remain evidence only for the pre-correction snapshot. Scope: preserve/report sanitized, bounded recovery paths and distinguish incomplete rollback from clean failure for `bind_skills`; add focused regression tests. No other finding is corrected by this override. Architect owns focused tests and a fresh full suite; previous suite evidence is invalid after changes. Final context handoff and promotion receipt remain required. Low documentation correction at handoff cannot be done by context-reviewer due to its context-only scope; resolve separately before final disposition.

## Direct Medium correction — 2026-12-16

Architect corrected `FS-INTEGRATION-001` under the operator's explicit direct-work/no-full-corrective-cycle override. TDD RED: `UV_NO_SYNC=1 uv run pytest -q tests/test_skill_binding_mcp.py::test_mcp_reports_incomplete_rollback_with_relative_recovery_path` exited 1 because MCP returned only `Unable to bind skills`. The narrow fix introduces a typed incomplete-rollback exception carrying instance-relative recovery paths, and an MCP ToolError exposing only JSON-escaped relative paths and a fixed incomplete-rollback message; raw exception text and absolute paths are not returned. Existing clean-rollback generic behavior is unchanged. The regression uses a synthetic temporary project, injects a config write failure and agent restoration failure, and calls the MCP tool through a FastMCP client; it checks the actual remaining state and sanitized error.

GREEN after refactoring: `UV_NO_SYNC=1 uv run pytest -q tests/test_skill_binding_mcp.py tests/test_mcp_layout.py` exited 0 (21 passed); `UV_NO_SYNC=1 uv run ruff check .` exited 0; `UV_NO_SYNC=1 uv run mypy` exited 0 (124 source files). The architect staged only `src/harpia/engine/use_cases/bind_skills.py`, `src/harpia/adapters/mcp/skill_binding.py`, and `tests/test_skill_binding_mcp.py`. The earlier suite and independent reviews cover only the pre-correction snapshot; the operator explicitly skipped a new review cycle for this correction. A fresh complete-suite hard gate is required before promotion.

## Architect hard gate after Medium correction — 2026-12-16

`UV_NO_SYNC=1 uv run pytest`: exit 0; 1,645 passed, 2 FastMCP deprecation warnings (`Tool.inputSchema`/`Tool.outputSchema` in `tests/test_stack_integration_phase4.py`); pytest 1011.13 seconds, wall 1022.85 seconds. Log: `/tmp/opencode/HARPIA-MAIN-ADAPTER-INTEGRATION-001/full-suite-medium.log`. Tests are green; code/tests frozen. Operator explicitly authorized direct correction without a new full corrective/review cycle and requested promotion after passing; the previous review reports predate the correction and are not represented as a fresh review. Remaining low documentation finding has not yet been corrected: operator requested it at handoff, but `docs/mcp-interface.md` is outside context-reviewer edit scope and original conflict-resolution whitelist.

## Final context handoff and Low documentation scope — 2026-12-16

`context-reviewer` returned seven context-only edits, no suite rerun, and reported `HMAI-REV-001` remains outside its write scope. Architect inspected the context diff and `git diff --check -- .harpia/context` exited 0; a focused final validation is pending. The operator previously explicitly directed that the Low documentation error be corrected during handoff. Accordingly, the handoff's authorized documentation scope is expanded only to replace the incorrect `five` with `four` for `list_stack_catalog` in `docs/mcp-interface.md:13`; no application or test changes. The selected implementer may perform that one documentation edit, not a new development cycle; architect validates it, and context handoff remains the last review. No fresh independent review is claimed for this documentation edit.

Low finding handoff correction: operator requested `HMAI-REV-001` be corrected at handoff; `backend-developer` changed only `docs/mcp-interface.md` table wording from five categories to four. Architect inspected the exact one-word diff and `git diff --check -- docs/mcp-interface.md` exited 0; staged the documentation. This is a documentation-only change after the full suite, not an application/test change. No independent review of this one-word correction was performed.

## Final handoff and disposition — 2026-12-16

`context-reviewer` inspected the corrected implementation and updated seven `.harpia/context/**` files. Architect reviewed the context diff, requested correction of the module-map registration row, verified `git diff --check -- .harpia/context` exited 0, and staged the seven context files. `HMAI-REV-003` is addressed in context; `HMAI-REV-001` is addressed by the one-word documentation correction recorded above. `FS-INTEGRATION-001` is corrected with focused and full-suite evidence, without fresh independent review by explicit operator override. The duplicate incoming-main whitespace observation remains unresolved; `git diff --cached --check` previously exited 2, and the operator requested promotion after the bounded Medium correction and passing tests with that observation disclosed. Four no-finding gates produced no MCP participant receipts; the initial unintended `.venv` change, model-attestation limitations, and two test warnings remain disclosed. The task promotion is not a Git merge commit; the merge remains uncommitted at the expected two parents. Operator requested promotion after the Medium correction and successful tests.

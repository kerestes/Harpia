---
signature_version: 2
task_id: HARPIA-PROJECT-AGENTS-UPDATE-001
kind: standard
status: deprecated
date: '2026-12-22'
module: cli, engine, agents
objective: Inspect and explicitly apply updates to existing project agents through
  a bounded CLI workflow.
scope_summary: Unify project agent update check and apply, preserving skills and requiring
  individual consent for each agent.
keywords:
- agents
- consent
- filesystem
- project
- update
origin_task: null
replacement_task: HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001
accepted_findings: []
result_summary: Operator authorized replacement to correct DEV-01 through DEV-05,
  DEV-07 through DEV-10 and DEV-12; DEV-06 accepted residual, DEV-11 verification
  note. Final context handoff validated; no release or approved promotion.
verification_summary: 'Architect suite exit 0: 2176 passed, two FastMCP warnings before
  AST-equivalent formatting; final 39 focused passed and Ruff, mypy and diff checks
  passed; final full-suite rerun waived only for formatting. Four participant reports
  persisted; advisory requires human review.'
source_path: null
---

# Project agents update

## Objective and approved decisions

Implement the unified future cards 004 and 005 for 0.1.2 as CLI-only `harpia project agents update --check` and `--apply`. On 2026-12-22 the operator approved the proposal and explicitly required announcing the number of agents with newer/different definitions and asking separately for each agent. These are differences from installed rendering, not evidence that the file is unmodified or that a historical version is known.

## Plan objectives

- OBJ-001: Inspect existing inventoried project agents without project writes and present exact-instance differences and limitations.
- OBJ-002: Apply independently confirmed agent updates or restore missing inventoried definitions through bounded writes and honest recovery reporting.
- OBJ-003: Preserve skills and bindings, verify necessary skill compatibility, and cover CLI and filesystem failure behavior with focused tests.

## Scope and non-goals

Resolve the nearest exact local Harpia instance from root or subdirectory, using its persisted harness and settings. Use inventory for existing agents; do not add unlisted agents. Reuse actual renderer/planning logic for each supported lifecycle and harness. Present human-readable information, including agent count, target path and meaningful diff; never assert that differing files are pristine. Apply recomputes its plan, defaults to preservation and obtains affirmative, individual consent per agent including restoration of a missing inventoried agent. EOF, cancellation, and refusal never authorize a write to the affected item; do not infer consent for subsequent items. Detect unsafe targets and fail closed. Verify required skills exist and are compatible, preserve all skill files, bindings and project metadata; block affected agents on incompatible or missing required skills. Revalidate relevant project metadata and expected target bytes immediately before writes; report observed stale state. Reuse bounded writer with honest limitations: expected-byte checks are not a serialized compare-and-swap, rollback is bounded and not durable crash recovery. Report actual applied, preserved, failed and recovery paths, and restart needs. Explain CLI startup managed logging may write outside the project even on check.

No JSON stable contract, no task 003 general unattended automation, no MCP tool, no automatic merge, no new agent addition, no multi-instance operation, no skill writes or rebinding, no generic migration, no schema relaxation for unknown IDs; existing strict project validation failure must be actionable and cause no project writes. Do not equate render differences with proof of historical origin or customization. Explicit refusal of an item must not pre-authorize it; zero changes on check. No invention of additional product capabilities.

## Acceptance criteria

- [ ] CLI offers the two explicit modes; invalid/ambiguous mode use fails without project writes and help distinguishes installation update, project update, logging and confirmation.
- [ ] Exact instance and harness are resolved; invalid nearest marker does not fall back, root is displayed, and check leaves project files and metadata unchanged.
- [ ] Inventory defines the scope and each item is classified honestly as equal, different/indeterminate, missing, or unsafe/unverifiable; count and per-agent meaningful diff are displayed without claiming origin or pristine status.
- [ ] Apply computes a fresh plan, obtains affirmative confirmation separately per changed/missing eligible agent, and defaults to preservation. EOF/cancellation cannot approve any item; do not overstate all-or-nothing behavior if earlier individually approved items were already written.
- [ ] Only approved inventoried agent targets are written; existing skill packages, skill bindings and project metadata are preserved, and missing/incompatible required skills block the affected agent.
- [ ] Unsafe paths, changed target bytes or metadata, unknown registry/config IDs, and operational failures do not silently overwrite; actual outcomes and recovery limitations are reported without claiming transaction-wide atomicity or live reload.
- [ ] Repeat runs, renderer parity, all supported harnesses and onboarding/developer paths, diff and confirmation, no-write checks, symlinks, interference, and bounded failure/recovery have focused deterministic coverage using isolated projects.
- [ ] Task-perimeter tests and architect-owned complete suite pass before independent review; failures and warnings are recorded truthfully.

## Permitted files

- `src/harpia/adapters/cli/app.py`, `src/harpia/adapters/cli/commands/root.py`, and new `src/harpia/adapters/cli/commands/project_agents.py`.
- New `src/harpia/engine/use_cases/project_agents_update.py`; `src/harpia/engine/requests.py` and `src/harpia/engine/dispatcher.py` only as needed for typed dispatch.
- `src/harpia/agents/materialization.py`, `src/harpia/agents/planning.py`, `src/harpia/engine/use_cases/list_agents.py`, `src/harpia/engine/use_cases/materialize_agent.py`, `src/harpia/skills/materialization.py` only for narrowly shared read/planning seams necessary for this workflow; preserve existing behavior.
- `src/harpia/scaffolding/writer.py` only if a demonstrated bounded writer gap prevents the approved behavior; no unapproved new concurrency guarantees.
- New `tests/test_project_agents_update.py`, `tests/test_cli_project_agents_update.py`; existing `tests/test_agent_materialization.py`, `tests/test_agent_selective_materialization.py`, `tests/test_materialize_agent.py`, `tests/test_list_agents.py`, `tests/test_project_writer.py`, `tests/test_cli.py`, `tests/test_cli_layout.py` if relevant.
- CLI help in permitted source files; no other documentation or application files without renewed authorization. Do not edit future cards.

## Verification ownership

Implementer (focused only, TDD): `uv run pytest -q tests/test_project_agents_update.py tests/test_cli_project_agents_update.py tests/test_agent_materialization.py tests/test_agent_selective_materialization.py tests/test_materialize_agent.py tests/test_list_agents.py tests/test_project_writer.py tests/test_cli.py tests/test_cli_layout.py`; `uv run ruff check .`; `uv run mypy`; `git diff --check`. Report commands, exit codes, warnings, and limitations; do not run the complete suite.

Architect hard gate after implementer evidence: `uv run pytest -q` exactly once before review, rerun after any authorized application/test change. Record result and limitations. Reviewers/gates do not rerun suite unless explicitly authorized; task-specific custom checks in `/tmp/opencode/HARPIA-PROJECT-AGENTS-UPDATE-001/` are supplemental. Freeze application and test files after suite passes.

## Agents and review

Implementer: `backend-developer`, subject to registered/project/harness availability. Independent reviewers: `reviewer`, `reviewer-2`; final context reviewer after operator disposition. Optional gates selected by MCP from available registered roles; no gate runs before selector result. Reviewer models resolved live immediately before launch.

## Risks and evidence

Inventory stores IDs and skills, not historical generated bytes; user-approved replacement can discard customization. Existing strict config validation rejects unknown IDs; it is not migration. Renderer selection for lifecycle variants requires verified parity rather than assumptions. Confirmation must identify agent and diff accurately, and output must not leak unnecessary content. Do not claim real harness interoperability, transaction-wide atomicity, crash durability or concurrent linearizability without evidence.

## Lifecycle events

- 2026-12-22: Operator approved the unified proposal, per-agent confirmation, recommended missing-agent restoration, skill preservation/blocking, human-readable output and nearest-instance resolution; authorized canonical cycle. `sign_task` created header with outcome `created`; resolved instance `inst_4c0d046abdf64ed4bbb890b49738d69a`. No overrides or skipped stages.

### Gate-selection receipt — 2026-12-22

`select_gates` returned `selected` for this exact instance. Answers: `mcp-protocol-reviewer=no`, `system-design-reviewer=no`, `qa-regression-reviewer=yes`, `cli-reviewer=yes`, `filesystem-reviewer=yes`, `security-reviewer=yes`. Suggested: `qa-regression-reviewer`, `cli-reviewer`, `filesystem-reviewer`, `security-reviewer`; unclear: none. Although the tool receipt reported `operator_confirmation_required=false`, the active architect contract requires explicit operator choice when more than two gates are suggested. No implementer or review delegated pending that choice.
- 2026-12-22: Operator selected only `cli-reviewer` and `qa-regression-reviewer`; `filesystem-reviewer` and `security-reviewer` are not selected. No independent reviewer bypass was authorized.

### Implementation blocker — 2026-12-22

The implementer stopped without changing application or test files. The persisted agent inventory records agent ID and required skills, not its materialization lifecycle. Developer setup and stack/additive rendering may differ, including developer-specific backend-developer permission scopes. For a changed or missing file, the correct previous renderer cannot always be established; choosing one silently could change agent behavior or permissions. Await operator decision between blocking unverifiable agents and an explicitly approved renderer-selection policy. Focused tests, complete suite and reviews have not run.

### Operator clarification — 2026-12-22

The operator explicitly rejected blocking agents merely because the historical materialization lifecycle or authorship cannot be established. Compare each inventoried project's applicable current agent package/rendering against the materialized text; do not infer whether a difference is a prior version or user modification. Show a neutral message such as `Agent differs; implement the agent from installed version Vx?`, with the actual installed version where available, and ask individually before replacement. For a missing inventoried agent, ask separately whether to recreate it. Preserve all earlier skill and path safety requirements. Do not silently misrepresent which current package or permissions will be installed: show the proposed concrete diff and relevant target. The operator's clarification supersedes the earlier requirement to prove historical renderer origin, not permission to guess a current project package when genuinely ambiguous. Implementer should use existing project inputs and applicable package/rendering, and report any remaining concrete inability to derive that package without guessing.

### Current package selection blocker — 2026-12-22

Implementer reports that the historical-origin clarification does not identify which current generator to use: `dev setup` has a distinct developer-profile renderer and backend-developer permission scopes, while ordinary additive/stack rendering uses inventory and bindings. Project metadata has no explicit profile selector. The choice changes the definition and permission scope proposed even after individual consent. Await operator decision; no code or tests changed and no verification run.

## Operator-approved scope amendment — 2026-12-22

The operator authorized the per-agent project inventory design and requested an append to this signed task followed by implementation, architect inspection of every modification, and any needed developer follow-up before the architect runs the full suite and starts review. The inventory foundation and CLI delivery are sequential implementation stages in this same active task. Preserve all prior evidence and the signed header. Existing review selection remains `cli-reviewer` and `qa-regression-reviewer` alongside the independent pair. Earlier attempts did not modify application/test code or run verification.

### Stage 1 — Explicit current generation profile in the project inventory

- Add a validated, explicit per-agent generation profile to `AgentSkillInventory` in `.harpia/project.yml`, representing the supported rendering paths evidenced by this repository, not a stored file version, checksum, or author. The installation owns current definitions; the project owns profile selection. No central profile database, inference from name, contents or checkout markers, or compatibility fallback that silently selects a profile. No generic pre-0.1.2 migration; missing/unsupported inventory profile must be diagnosed without project writes by the new command. Keep unrelated schema and configuration behavior unchanged.
- Use existing typed renderers and permission inputs. Determine profiles from actual production paths and keep distinctions that affect rendered output, including dedicated initialization agents, developer pack, and ordinary stack/additive rendering. Keep skill inventory and bindings coherent with the actual renderer; preserve the existing profile when an operation merely preserves a file or updates skill metadata without changing rendering policy. If a flow intentionally regenerates using another existing renderer, store the profile only as part of the corresponding successful bounded write; never relabel an unverified preserved artifact or silently broaden existing permissions. Report any specific semantic conflict that cannot be handled within these constraints rather than inventing policy.
- Cover all known inventory producers/rebuilders: initialization, developer setup, `implement_stack`, additive `materialize_agent` (including optional gates), `bind_skills`, and worktree preparation. Copy/skip paths preserve recorded inventory semantics; recreate must record the profile matching what it actually renders. Align existing `list_agents` materialization assessment with the shared profile-aware rendering where necessary. `select_gates` only selects; no change to gate selection or MCP public request/response contracts.
- Stage checkpoint: establish with focused TDD and fixtures that each producer records or preserves the profile correctly, metadata validation is strict, and renderers still use their proper permissions and project inputs. Cover materialization retries, preservation vs. regeneration, existing bindings, and worktree variations relevant to changed behavior.

### Stage 2 — Consume inventory profiles in the approved CLI

- Follow the original CLI scope and acceptance criteria, selecting the current recipe by recorded profile plus project settings, not by guessing historical origin. Compare the current expected rendering with local text. Announce the count of eligible differing agents separately from missing/blocked items, use neutral messages with installed Harpia version for replacements, and ask individually for each differing or missing eligible agent. Present the target and proposed difference before consent. Keep `--check` project-read-only; `--apply` does not write skills, bindings or metadata. Preserve safety, interference checks and bounded recovery from the original task.
- Add focused CLI/engine tests that demonstrate selection of the correct current recipe (including variants with different permission scopes), rejection of invalid profiles without project writes, count/neutral messages, and independent confirmation of replacements and recreations. Do not edit future cards.

### Additional permitted perimeter

In addition to the original whitelist, allow `src/harpia/config/project_config.py` and `src/harpia/engine/use_cases/{initialize_project,dev_setup,implement_stack,bind_skills,create_worktree}.py` for this narrowly scoped schema/producer work. The original whitelist already includes `materialize_agent.py`, `list_agents.py` and the shared agent planning/materialization modules. Additional focused test files: `tests/test_project_config.py`, `tests/test_init.py`, `tests/test_init_optional_models.py`, `tests/test_dev_setup.py`, `tests/test_mcp_implement_stack.py`, `tests/test_skill_binding_mcp.py`, `tests/test_agent_skill_bindings.py`, `tests/test_agent_routing_phase3.py`, `tests/test_stack_integration_phase4.py`, `tests/test_worktree_preparation.py`, `tests/test_worktree_engine.py`, `tests/test_cli_worktree.py`, and `tests/test_mcp_worktree.py`. Request architect authorization before editing outside the whitelist; do not broaden unrelated behavior or weaken tests.

### Verification and architect checkpoint

Implementer retains TDD and the originally declared focused tests/static checks. Additional focused command: `uv run pytest -q tests/test_project_config.py tests/test_init.py tests/test_init_optional_models.py tests/test_dev_setup.py tests/test_mcp_implement_stack.py tests/test_skill_binding_mcp.py tests/test_agent_skill_bindings.py tests/test_agent_routing_phase3.py tests/test_stack_integration_phase4.py tests/test_worktree_preparation.py tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py`. Return a factual per-file report mapping both stages to changes, focused test commands/results, and any incompleteness. Do not run the full suite.

Architect calls implementation triage on the report, then inspects every changed file and each stage against the approved contract and focused evidence. If incomplete or inconsistent, record the discrepancy and resume the same implementer before architect suite execution. Repeat until the inspection is satisfactory. Only then run the declared architect-owned `uv run pytest -q`. A failure blocks review; any application/test correction invalidates earlier complete-suite evidence. Once the full suite passes, freeze application/test files and proceed to the independent reviewer pair and the already selected CLI and QA gates. No review or implementation has been represented as passed by this amendment.

### Pre-suite inspection and completion amendment — 2026-12-22

The operator directed that the existing implementer session may finish without assuming its model changed; if there are gaps, preserve this task and use a fresh `backend-developer` session for completion. Model identity was not attested. The first handoff reported incomplete work and an additional focused subprocess still running. Architect inspected the four changed files: `project_config.py` adds an optional validated field without an inferred profile; `initialize_project.py` assigns profiles to initial entries; `test_project_config.py` covers accepted/invalid and omitted values; `test_init.py` covers starter initialization metadata only. The profile vocabulary and initialization assignments are provisional until renderer parity is demonstrated, including the dedicated context-reviewer planner, reviewer inputs, adopter path, and developer-specific scopes. A missing profile must not be interpreted by the update command as a default. The other five inventory-writing/rebuilding paths, profile-aware rendering/assessment, both CLI modes and their tests are absent. Do not treat this partial slice as approved for the full suite.

Complete only the existing amended scope: finish the foundation and producer/parity tests, then the CLI plan and apply, preserving the approved inventory, skills, confirmation, and bounded-write behavior. Reconcile or revise the provisional profile names/assignments using observed renderer semantics; retain scope and whitelist from the operator-approved amendment. Run both declared focused commands on final submitted files and applicable static checks. Developer's interim evidence was 100 focused tests passed for a config/init subset, original focused command exit 4 (missing new test files), Ruff exit 1 with six reported untouched-file issues, mypy exit 0 and diff check exit 0. No result established for the pending background command; it preceded a final test edit. Do not fix unrelated lint outside approved scope; record separately and establish attribution. The architect will inspect the fresh handoff and run the complete suite only after the perimeter and evidence are satisfactory; no reviewer launched and no previous full-suite evidence exists.

Original backend session subsequently reported completion of its additional focused command: 401 passed, two FastMCP deprecation warnings, 786.99 seconds, explicit exit code not supplied. A formatting edit to `tests/test_init.py` overlapped execution, so this is not clean final-state evidence. Both stages remain incomplete. Per operator direction, use a fresh backend-developer session for the completion amendment; no explicit model assignment or model attestation is claimed.

### Architect pre-suite inspection — provisional follow-up 2026-12-22

Fresh implementer submitted both stages, first focused command 149 passed (exit 0), second still running at handoff; Ruff exit 1 reported six pre-existing E501, mypy exit 0, diff check exit 0. `implementation_triage` returned `assessed` (`OBJ-001 partial_or_unclear`, `OBJ-002/003 explicitly_unfinished`); this was advisory on the provisional report, not a verdict or evidence. Architect independently inspected the changes. Two metadata issues need resolution before the suite: `dev_setup.py` preserves extra existing inventory entries only if bound, so a previously materialized unbound gate can survive on disk but disappear from the update inventory on same-harness rerun; and the planner/use case silently use the developer profile when regenerating most existing entries with missing profiles, contrary to the approved no-inference boundary (only backend-developer is rejected). Add focused producer regressions in the subsequent completion append after the active process finishes. Also confirmed an initialization integration gap: reviewer entries advertise required skills including `review-contract`, but init adds only reviewer definitions and existing parity tests explicitly skip checking reviewer skill artifacts. The new update correctly blocks these agents without the skills; decide whether this cycle may make init install the already-declared reviewer packages or record the limitation. No complete suite or review launched.

### Pre-review correction amendment — 2026-12-22

Second focused command completed on the submitted state: 403 passed, exit 0, 23m 41s, two FastMCP deprecation warnings (`inputSchema`, `outputSchema`) in unchanged `tests/test_stack_integration_phase4.py`. The first remained 149 passed, exit 0. This evidence is for the pre-amendment state and must be rerun on changed code.

Correct only these confirmed developer-setup inventory deviations. On same-harness `dev setup` rerun, retain existing inventoried agents not managed by the developer pack, including unbound materialized gates, when the flow leaves their native artifacts alone; preserve their recorded profile and required skills. Do not copy stale inventory blindly across a harness change or add a new cross-harness policy; if cross-harness conflict cannot be reconciled using approved behavior, report it. For existing entries without a profile, do not silently select developer rendering for regeneration: fail closed with an actionable diagnostic if an actual write would select an unrecorded profile. Preserve unmodified entries as-is and keep normal fresh developer setup recording the developer profile. Include focused regression evidence of both cases. Permitted files for this amendment: `src/harpia/engine/use_cases/dev_setup.py`, `src/harpia/agents/materialization.py` only for the related planning logic, and `tests/test_dev_setup.py`. The separate initialization/reviewer skill issue awaits operator disposition and is not authorized by this amendment. Do not edit the task file or run complete suite. Run both task-declared focused commands on final submitted code and report exact outcomes and static checks. Architect inspection and a fresh complete suite remain required before any reviews. Operator previously requested a fresh backend-developer session for correction after an inspection finds gaps.

### Operator-approved init correction — 2026-12-22

Operator explicitly authorized correcting `harpia init` so the two initial reviewers' already-declared required skill packages are materialized during initialization. Keep `project agents update --apply` agent-only; do not add skills to its writes or change skill bindings, reviewer definitions, scope or model precedence. Reuse the selected harness, canonical skill planner and existing bounded init transaction; deduplicate shared artifacts, preserve unrelated files and existing confirmation/conflict guarantees. Include the same skill targets in preflight/preview as in the actual write plan wherever generated or replaceable. Do not silently overwrite customized skill files. Add focused coverage showing fresh starter/adoption initialization materializes reviewer skill packages, including shared packages, and that after init with otherwise unchanged inputs these reviewers are not blocked by missing skill packages in the update plan. Include relevant harness formats and conflict/preservation behavior without weakening existing tests. Additional correction perimeter: `src/harpia/engine/use_cases/initialize_project.py`, `src/harpia/agents/materialization.py` only for a necessary shared init planning seam, `tests/test_init.py`, and `tests/test_cli_project_agents_update.py` or `tests/test_project_agents_update.py` for integration evidence. No other changes authorized by this append.

Do not start modifying files while the preceding correction's declared focused checks are still running; avoid mixing verification across trees. Once that session completes, use a fresh backend-developer session for this correction as directed by the operator. Run focused TDD and both task-declared focused commands on the final submitted code; the preceding results are historical after any new change. Architect inspects the final diff and evidence before running the complete suite; reviews remain blocked until the architect-owned suite passes.

The preceding backend-developer session was cancelled after reporting 149 passed (exit 0, 402.85 s, no warnings reported) for the first focused command on its correction state. The second focused command has no verified result; do not mark it passed. No matching pytest process was visible after cancellation. Operator then explicitly authorized delegation now. Fresh backend-developer session may implement only the init correction above, retaining the developer-setup changes; rerun both task-declared focused commands on the resulting tree. No specific model is requested or attested.

### Final pre-suite inspection — 2026-12-22

Architect inspected the changed application and test files, the developer-setup corrections (extra inventory retention and fail-closed missing profiles), and the approved initialization correction (one canonical reviewer skill plan for collision discovery and bounded writes, deduplication, explicit prior replacement confirmation, and no skill writes in update). No outstanding pre-suite correction was identified within the approved perimeter. The final developer reports both declared focused commands completed on the unchanged submission: 151 passed in 410.09 s without reported warnings; 417 passed in 1500.80 s with two FastMCP deprecations. Final handoff did not explicitly restate command exit numbers for the focused output. Mypy and diff check exit 0; repository-wide Ruff exit 1 with six existing E501 findings in untouched files (not reported as passing). Full suite and independent reviews remain unrun at this entry.

Final `implementation_triage` returned `assessed` on the combined report: `OBJ-001` and `OBJ-002` `reported_coverage`, `OBJ-003` `partial_or_unclear`. Advisory only. Architect independently examined skill preservation and verification, initializer install, binding retention, focused tests and bounded writer treatment; checks are local and do not establish live harness behavior or concurrent atomicity. Proceed to the declared full-suite hard gate, not to review yet.

### Operator-approved Ruff correction — 2026-12-22

Operator rejected leaving lint findings as residuals and authorized fixing all reported violations. Fresh `uv run ruff check .` exited 1 with exactly six E501 findings: `src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:348`, `tests/test_cli_models.py:83`, and `tests/test_init_optional_models.py:12,79,87,150`. No Ruff failure is accepted as residual. After the currently running architect suite ends, delegate a fresh backend-developer for this amendment. Permitted files for the amendment are exactly those three; use line wrapping only, preserving strings, behavior, test setup, inputs, and assertions. Do not edit or weaken lint configuration. If new findings outside that perimeter appear, report them for disposition instead of silently editing other files. Implementer verification: `uv run ruff check .`, `uv run pytest -q tests/test_cli_models.py tests/test_init_optional_models.py`, `uv run mypy`, `git diff --check`; report exact results, no complete suite. Architect inspects the formatting-only diff, then reruns the declared complete suite on the new tree before independent review. The in-progress full suite is not evidence for the corrected tree, irrespective of its result. Do not modify application/test files during the in-progress run. No review has been launched.

### Conditional operator override — 2026-12-23

Operator directed not to rerun the complete suite after the Ruff correction if it does not change tests. Applied only if architect inspection establishes that the correction is exclusively line wrapping, with no change to application behavior, test inputs, assertions, logic, or coverage. Two test files contain lines to wrap; their bytes may change, but their behavior must not. The implementer's focused pytest, full Ruff, mypy, and diff check remain required. The in-progress complete-suite result must be recorded for the tree actually tested; if it fails, do not advance to review on this waiver. If the formatting-only condition is met and the original suite passed, explicitly record the skipped full-suite rerun as an operator bypass and disclose that no full suite ran on the final formatted tree. If any substantive change is needed, the waiver does not apply and a fresh complete suite is required.

### Architect full-suite receipt — 2026-12-23

`uv run pytest -q` completed on the pre-formatting tree, exit 0: 2176 passed, two FastMCP deprecation warnings (`inputSchema` and `outputSchema`, `tests/test_stack_integration_phase4.py:57,77`), pytest duration 2719.06 s, shell duration 2734 s. No review started before the operator's Ruff correction. Delegate the formatting-only amendment now; inspect the resulting diff and focused/static evidence before establishing whether the conditional operator waiver applies.

### Formatting verification and review readiness — 2026-12-23

Architect inspected all three formatting files against HEAD (no earlier changes in those files) and verified identical Python ASTs with source locations omitted; visual diff confirms six line wraps without changed behavior or tests. Architect `uv run ruff check .` and `git diff --check` passed. Developer reports `uv run pytest -q tests/test_cli_models.py tests/test_init_optional_models.py` exit 0, 39 passed in 30.16 s, no warnings reported; `uv run mypy` passed. Formatting triage was assessed and advisory on the amendment report only (`OBJ-001 insufficient_mention`, `OBJ-002 reported_coverage`, `OBJ-003 partial_or_unclear`); no semantic changes to the previously inspected implementation. Freeze application and test files. Full suite passed only on the pre-formatting tree, not on the final formatted tree.

```yaml
- type: operator-bypass
  authorized_at: "2026-12-23"
  authorized_by: operator
  scope: "Complete-suite rerun after the six verified formatting-only corrections in three named Python files"
  skipped_stages:
    - complete-suite-rerun-after-formatting
  reason: "Operator waived the rerun if test behavior did not change; visual diff and normalized AST equivalence validate that condition. Original full-suite receipt and focused/static verification retained."
```

Live `resolve_reviewer_models` returned shared semantics: `reviewer` and `reviewer-2` each resolved to `mimo/mimo-v2.6-pro`, source `project`, both materialized slots matched, no drift. No model requested at launch or attested because no reviewer has been launched yet. Harness tool restricts explicitly passing a named model to an explicit operator request for the particular model; ask before passing it. No distinct-family review claim. Selected gates remain `cli-reviewer` and `qa-regression-reviewer`.

### Independent review launch — 2026-12-23

In response to the explicit named-model confirmation question, operator authorized starting. Live reviewer resolution reconfirmed shared project assignments, `mimo/mimo-v2.6-pro` requested for both, materialized status matched for each, no drift. Launch independent sessions; model identities are requested, not attested by launcher metadata, and no family diversity is claimed. CLI and QA use harness default without explicit model assignment. Initial submissions must remain isolated and use one `harpia_review_findings` participant batch per role. No suite reruns are authorized in review. Review subjects frozen at the final formatted tree; operator bypass, pre-formatting suite evidence, final focused checks and normalized AST evidence recorded above.

### Independent review consolidation — 2026-12-23

`resume_findings` returned four actual stored participants: cli-reviewer (5), qa-regression-reviewer (4), reviewer (4), reviewer-2 (3). No Critical or High findings. Consolidated 16 raw findings into 12 dispositions; no correction or promotion authorized yet. Ordered architect candidates: Medium — DEV-01 project-overlapping startup logs (CLI-AGUP-001, QA-AGENTS-UPDATE-001), DEV-02 ambiguous preview escaping (CLI-AGUP-002, QA-AGENTS-UPDATE-003), DEV-03 interruption handling (CLI-AGUP-003), DEV-04 harness/profile/repeat acceptance evidence (QA-AGENTS-UPDATE-002, F-001, R2-003; includes F-004 zero-count observation), DEV-05 unsanitized/unvalidated harness output (R2-001; reachable display distinct from DEV-10). Low — DEV-06 imprecise inventory error (CLI-AGUP-004), DEV-07 malformed confirmation handling (CLI-AGUP-005), DEV-08 bounded recovery evidence (QA-AGENTS-UPDATE-004), DEV-09 metadata nonblocking reader scope and evidence (F-002), DEV-10 unsupported harness traceback (R2-002). Informational — DEV-11 recorded formatting-only suite rerun bypass (F-003, no correction proposed), DEV-12 assert neutral wording and limited rollback guarantees (remaining F-004). All actionable dispositions pending operator decision. No reviewer reran repository tests; no model attestation or cross-family diversity claim.

Initial advisory `harpia_review_findings` invocation had missing advisory content and returned `human_review_required` / `finding_malformed` per item. Retried in advisory mode with accepted `content` fields and no participant ID: overall and DEV-01 through DEV-12 `human_review_required`; per-finding diagnostics empty, alerts empty except DEV-11 `CRITERION_MISMATCH` (`criterion_relation`). No triage tags reported by this advisory call. Original participant per-finding dispositions and zero tags are retained in the respective reports; neither advisory invocation changed severity, findings, acceptance, code or task status. DEV-11 is intentionally verification context, not a new unwaived acceptance failure.

### Operator disposition — 2026-12-23

Operator authorized the proposed corrective cycle. Accepted for correction: DEV-01 through DEV-05, DEV-07 through DEV-10, and DEV-12 as scoped in the architect proposal. DEV-06 remains an accepted residual (generic diagnostic, fail-closed behavior unchanged); DEV-11 is verification context with no corrective action. Keep severities and original participant evidence unchanged. Planned replacement task ID: `HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001`. Complete and validate the final context handoff, then archive this task as `deprecated` through MCP `promote_task` with the replacement ID. Both implementation and review remain frozen until the corrective task is signed and gate selection permits its launch.

### Final context handoff for deprecation — 2026-12-23

`context-reviewer` finished refresh of `.harpia/context/{current_state,architecture,modules,decisions}.md` only. Architect validated the diff against the frozen CLI/engine, worktree renderer and initialization behavior; it distinguishes working-tree facts, read-only writer scope vs startup logging, and pending correction. `git diff --check` exited 0; context reviewer reported all 28 index entries matched. No suite rerun in handoff. Ready for deprecated archival, not promoted approval.

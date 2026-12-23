---
signature_version: 2
task_id: HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-23'
module: cli, engine, filesystem
objective: Close accepted gaps in project agent update logging, preview, interruption
  reporting, and verification.
scope_summary: Correct only the accepted project agent update deviations without changing
  profiles, MCP, inventory schema, or individual consent.
keywords:
- agents
- consent
- corrective
- logging
- project
- update
origin_task: .harpia/tasks/past/2026-12-22-HARPIA-PROJECT-AGENTS-UPDATE-001.md
replacement_task: null
accepted_findings:
- dev-01
- dev-02
- dev-03
- dev-04
- dev-05
- dev-07
- dev-08
- dev-09
- dev-10
- dev-12
result_summary: Operator approved promotion after final context handoff. Corrective
  update safeguards delivered. CORR-DEV-01 through CORR-DEV-04 and original DEV-06
  remain unresolved residuals. No release publication.
verification_summary: 'Architect uv run pytest -q exit 0: 2193 passed, two FastMCP
  deprecation warnings. Focused 148 and 179 passed; Ruff, mypy and diff check passed.
  Three review batches stored; reviewer reported no confirmed deviations, no empty
  batch receipt. No model attestation, live harness, crash durability or concurrent
  atomicity claim.'
source_path: null
---

# Corrective task: Project agents update safeguards and verification

## Authorization and baseline

On 2026-12-23 the operator authorized the exact corrective proposal after disposition of the original reports. Origin: `.harpia/tasks/past/2026-12-22-HARPIA-PROJECT-AGENTS-UPDATE-001.md`; its deprecation receipt has outcome `created`, status `deprecated`, replacement this task, with all four submitted reports archived. The finalized context handoff was inspected before archival. Task IDs DEV-01 through DEV-05, DEV-07 through DEV-10 and DEV-12 identify the consolidated accepted findings; the signed header normalizes them to lowercase. DEV-06 remains a residual, not corrected; DEV-11 is verification context, not a corrective criterion. Keep original working-tree implementation, context and archive intact except where the new perimeter expressly permits changes. There was no prior release or promotion of the original task.

## Plan objectives

- OBJ-001: Prevent file logging from violating project-read-only check and rejected update invocation guarantees, while retaining unrelated CLI logging behavior.
- OBJ-002: Ensure the displayed diff is unambiguous and terminal-safe and that unsupported project harness input fails with a controlled diagnostic.
- OBJ-003: Report interrupted or malformed-input application outcomes accurately; verify bounded recovery and the public workflow across approved harness/profile combinations.

## Correction scope

- DEV-01: Keep the update workflow out of startup file logging, including a rejected update mode, even when managed configuration resides inside the local project. Scope this to the update workflow; avoid brittle argument heuristics that can miss equivalent actual invocation, and preserve other CLI command logging and executable behavior. Update help/outcome text to match the verified write boundary. No claim about unrelated CLI commands.
- DEV-02, DEV-05, DEV-10: Use an unambiguous terminal-safe diff representation that visibly separates literal escape text and nonprinting characters. Validate supported harness values at the new command's application boundary before output or native path derivation, for empty and populated inventories; protect project-derived display. Provide controlled actionable failure without writes. Do not alter globally supported harness vocabulary or project schema.
- DEV-03, DEV-07, DEV-08: Handle a catchable interruption around one independently approved write and malformed confirmation input without treating either as consent for further writes. Stop later items as appropriate, track prior completed items and restart needs, and report the current result or uncertainty and surviving recovery paths truthfully. Cover a benign deterministic interruption/failure after an observable write-side effect and verify actual cleanup and recovery output. Reuse scoped writer behavior or add only a narrow, justified seam; keep unrelated callers' behavior. Do not promise SIGKILL/crash durability, whole-plan rollback, or concurrency atomicity.
- DEV-04, DEV-09, DEV-12: Add public update coverage for OpenCode, Codex and Claude Code, with a developer recipe whose permissions differ, fresh-init zero-difference assertion, approved apply/restoration and successful repeat with no write, no new prompt and no restart hint. Assert neutral origin wording and bounded-write limitations. Retain the already delivered no-follow nonblocking project metadata read as an explicitly authorized narrow safety change and verify benign non-regular input is rejected without waiting or writing.

## Acceptance criteria

- [ ] Real entrypoint tests show both valid `--check` and rejected update mode leave the exact project unchanged when managed log storage would otherwise overlap it, and unrelated logging keeps its existing behavior.
- [ ] Distinct local and proposed content do not collapse into an identical approval display due to escaping; no project-controlled terminal output bypasses the intended escaping policy. Unsupported harness values fail with a controlled diagnostic for both empty and populated inventories, before any project write.
- [ ] Malformed prompt input never approves a write, stops later items and retains truthful summary of any already completed actions. Catchable interruption during an approved write stops later items and reports completed/uncertain state and bounded recovery without overstating guarantees. Focused deterministic evidence exercises an actual intermediate write effect, cleanup and observable reporting.
- [ ] OpenCode, Codex and Claude Code run through the public update path; coverage includes a distinguishable developer permission recipe and no change reported immediately after fresh init. Repeat after successful application is a no-op without another prompt or restart notice; existing authorization, skill preservation, and metadata safeguards are not weakened. Neutral origin and independent-write limitations are asserted.
- [ ] Non-regular project metadata is refused without blocking or creating files, with no change to unrelated project schema semantics.
- [ ] Both focused verification commands and static checks run on the corrective tree. Architect-owned complete suite runs once after approved inspection and before independent reviews; no formatting waiver carries forward to this behavioral correction.

## Non-goals

No DEV-06 diagnostic refactor; no change to inventory schema, profiles, MCP, skills or bindings ownership, installed-library update behavior, project scope, or per-agent default-No confirmation. No migration, automatic merges, global logger redesign, or release, Git mutation or promotion authority. Any material ambiguity or required work outside scope blocks only affected work and must be reported before change.

## Permitted files

- `src/harpia/adapters/cli/app.py`, `src/harpia/adapters/cli/commands/root.py`, `src/harpia/adapters/cli/commands/project_agents.py`, `src/harpia/logging.py` only for narrowly scoped startup logging and CLI output/confirmation.
- `src/harpia/engine/use_cases/project_agents_update.py`, `src/harpia/scaffolding/writer.py` only for accepted update safeguards; `src/harpia/config/project_config.py` only if necessary to retain the narrow nonblocking read, no schema edits.
- `tests/test_cli_project_agents_update.py`, `tests/test_project_agents_update.py`, `tests/test_logging.py`, `tests/test_project_writer.py`, `tests/test_project_config.py`, `tests/test_cli.py` for regression evidence. Other existing suites may run read-only. No application/test edits outside this list without renewed authorization.

## Verification ownership

Implementer (focused TDD, no complete suite): `uv run pytest -q tests/test_cli_project_agents_update.py tests/test_project_agents_update.py tests/test_project_writer.py tests/test_project_config.py`; `uv run pytest -q tests/test_cli.py tests/test_cli_layout.py tests/test_logging.py tests/test_init.py tests/test_dev_setup.py`; `uv run ruff check .`; `uv run mypy`; `git diff --check`. Report exact results, warnings and limitations. Use isolated temporary state and benign fixtures; no live harness, side effects outside fixture, or exploit reproduction.

Architect: call implementation triage, inspect the entire corrective delta and evidence, and resolve any gaps before running `uv run pytest -q` once as the full-suite hard gate. A substantive change after verification invalidates that evidence. Freeze application and test files after passing. Reviewers/gates do not rerun repository suites unless explicitly authorized and recorded.

## Participants and risks

Implementer: fresh `backend-developer`, no explicit model. Independent reviewers: `reviewer`, `reviewer-2`, live model resolution or disclosed same-session reuse before launch; no assumed model attestation. Optional gate availability verified against project and harness: `cli-reviewer`, `qa-regression-reviewer`, `filesystem-reviewer`, `security-reviewer`, `mcp-protocol-reviewer`, `system-design-reviewer`; wait for selection outcome. Final `context-reviewer` per canonical lifecycle. Preserve logging contract for unrelated commands, actual limited recovery and independent write semantics; avoid claims of live harness, interruption-proof writes or release support.

## Lifecycle events

```yaml
- type: corrective-cycle
  root_task_id: HARPIA-PROJECT-AGENTS-UPDATE-001
  origin_task: .harpia/tasks/past/2026-12-22-HARPIA-PROJECT-AGENTS-UPDATE-001.md
  accepted_findings: [DEV-01, DEV-02, DEV-03, DEV-04, DEV-05, DEV-07, DEV-08, DEV-09, DEV-10, DEV-12]
```

### Gate-selection receipt — 2026-12-23

`select_gates` returned `selected` for the exact instance: `cli-reviewer=yes`, `qa-regression-reviewer=yes`, `filesystem-reviewer=yes`, `security-reviewer=yes`, `mcp-protocol-reviewer=no`, `system-design-reviewer=no`; no unclear answers. Although the receipt says `operator_confirmation_required=false`, the architect contract requires explicit choice when more than two gates are suggested. The original task's CLI/QA-only decision applied to that task and is not silently carried to this new corrective task. Await operator choice; no corrective implementation or review delegated.

Operator selected only `cli-reviewer` and `qa-regression-reviewer` for this corrective task. `filesystem-reviewer` and `security-reviewer` are not selected. No independent reviewer bypass or full-suite waiver is authorized. Launch the fresh backend-developer now. No model is explicitly requested for the implementer or attested at launch.

### Architect pre-suite inspection — 2026-12-23

Fresh implementer submitted a baseline-relative correction of seven authorized files: CLI app, root routing and project-agent presentation; update engine; bounded writer; public CLI and config tests. Architect inspected the delta, including new files, and checked case coverage against accepted DEV IDs. Scoped stderr-only routing is selected before update option parsing; real-entrypoint tests compare project bytes/identity and exercise unrelated managed logging. The harness gate and consistent display occur before approval; present/previous outcomes and bounded recovery are distinct; opt-in writer cleanup is exercised after publication and with an injected cleanup failure. Test evidence includes the three harnesses, developer recipe, repeat no-op, neutral wording and no-block metadata refusal. No corrective gap identified requiring re-delegation before suite; no concurrent atomicity, crash durability or live harness claim.

Implementer reports both declared focused commands passed on unchanged corrective files: 148 passed in 230.82 s, and 179 passed in 1180.00 s, no warnings reported. Handoff does not explicitly state numeric exit codes for the pytest commands. Ruff, mypy (142 source files) and diff check reported passing; architect rechecked Ruff and diff check exit 0. `implementation_triage` returned `assessed`, `reported_coverage` for OBJ-001 through OBJ-003, advisory on the handoff only. Proceed to the fresh architect-owned suite. Original task formatting-only waiver does not carry forward. Review has not started.

### Architect corrective full-suite receipt — 2026-12-23

`uv run pytest -q` completed on the corrective working tree, exit 0: 2193 passed, two FastMCP deprecation warnings (`inputSchema` and `outputSchema`, `tests/test_stack_integration_phase4.py:57,77`); pytest duration 2097.29 s, shell duration 2099 s. No waiver applied. Application and test files frozen for independent review. A later substantive change invalidates this evidence. No live harness behavior, concurrent atomicity, or durable crash recovery verified. Gates selected: CLI and QA only.

### Corrective review launch — 2026-12-23

Live `resolve_reviewer_models` returned shared project source `mimo/mimo-v2.6-pro` for both slots; both materialized assignments matched, no drift. Operator explicitly requested one `openai/gpt-5.6-luna` and one `mimo/mimo-v2.6-pro`; both exact chat model refs are listed active. Scope of override: use `openai/gpt-5.6-luna` for `reviewer` (launch source: operator override of resolved project preference) and `mimo/mimo-v2.6-pro` for `reviewer-2` (launch source: project, retained by operator). No persistent preference was changed and no validation was skipped. Assignments are distinct as requested, not attested by launcher metadata; no verified cross-family claim. CLI and QA use default with no explicit assignment. Participants submit separate initial batches and do not read peers before submission. No test suites authorized for reviewers.

`reviewer` (Luna requested, not attested) completed its independent read-only review and returned no confirmed deviations. No participant batch was persisted: the participant translator rejects an empty batch (`findings_translator.py:131–133`). This is a direct agent handoff, not an MCP receipt; do not infer stored participation or invent a finding. Remaining initial reports stay isolated until submission.

### Corrective independent review consolidation — 2026-12-23

`resume_findings` returned three actual stored participants: cli-reviewer (2), qa-regression-reviewer (2), reviewer-2 (1). `reviewer` separately reported no confirmed deviations, with no persisted batch; empty participant batches are rejected. Models were requested, not attested. No suite reruns by reviewers. Five raw findings consolidated into four; none Critical or High. CORR-DEV-01 Medium: unreported directory if interrupted immediately after creation before bookkeeping (CLI-CORR-001 Medium; QA-AGUP-CORR-001 Low duplicate; preserve original ratings). CORR-DEV-02 Low: prompt and EOF cancellation on stdout (CLI-CORR-002). CORR-DEV-03 Low: residual `.restore` artifact can be omitted from recovery paths when restore and cleanup both fail (QA-AGUP-CORR-002). CORR-DEV-04 Low: conservative uncertainty for interrupts including known pre-write phase (R2-CORR-001; empty recovery list alone is not proof of complete restoration). DEV-06 from original remains separately accepted; no new residual accepted yet. Participant advisory dispositions were consistent except R2-CORR-001 `human_review_required` / `finding_budget_exceeded`; no triage tags reported. Consolidated advisory `harpia_review_findings` (no participant) returned `human_review_required` overall and for all four, no alerts or diagnostics on any. Advisory only; no correction or promotion started. Operator disposition pending.

### Operator disposition for promotion — 2026-12-23

After receiving the consolidated corrective report, the operator explicitly directed promotion instead of launching another correction. Record CORR-DEV-01 through CORR-DEV-04 as unresolved residuals at promotion, not fixed, rejected, or retested. DEV-06 from the original remains an accepted residual. Full corrective suite passed on the reviewed application/test tree; no rerun waived for this correction. Complete and validate the final context-only handoff before MCP promotion with status `promoted`.

### Final context handoff — 2026-12-23

`context-reviewer` refreshed `.harpia/context/current_state.md`, `observability.md`, and `decisions.md` only for this handoff. Architect checked the diff and `git diff --check` exited 0. Context accurately describes the scoped logging behavior, conservative recovery limitations, and the operator disposition without claiming fixes of residuals or release publication. No repository suite rerun during handoff. Proceed to tool promotion only.

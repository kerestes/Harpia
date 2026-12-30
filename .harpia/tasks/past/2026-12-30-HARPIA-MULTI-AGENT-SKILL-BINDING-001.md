---
signature_version: 2
task_id: HARPIA-MULTI-AGENT-SKILL-BINDING-001
kind: standard
status: promoted
date: '2026-12-30'
module: skill-binding
objective: Allow explicit skill bindings to multiple agents and provide safe actionable
  binding diagnostics.
scope_summary: Preserve existing agent bindings and stack phase boundary while enabling
  new agent bindings and distinguishing expected MCP binding errors.
keywords:
- diagnostics
- mcp
- multi-agent
- skill-binding
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Operator approved promotion as-is with accepted residuals QA-MULTIBIND-001
  and MCP-BIND-EMPTY-SELECTION-001; implemented sequential multi-agent skill bindings
  and sanitized typed MCP diagnostics. Agent-artifact errors remain generic and skill
  verification has a pre-transaction race.
verification_summary: Architect suite passed 2308, skipped 1, warnings 716; Ruff,
  mypy and git diff --check passed. QA and MCP submitted findings; reviewer, reviewer-2
  and security-reviewer reported no findings but no persisted empty batch. Model identities
  unattested. Final context handoff validated.
source_path: null
---

# Multi-agent skill binding and diagnostics

## Objective and approved scope

Permit sequential explicit bindings to distinct agents and expose safe, actionable MCP diagnostics for distinguishable expected binding failures. The operator explicitly excluded existing-local-skill collisions in implement_stack and confirmed the frontend's deleted files were operator-deleted; do not investigate or change either. Do not write to Front_Angular or the user's Harpia installation.

Keep the phase boundary: skill_binding_completed remains consistent with nonempty bindings and continues to block later implement_stack. Existing same-agent identical retries retain existing semantics; divergent same-agent reconfiguration remains rejected. Compatible roles and applicability remain advisory. Do not add binding removal, replacement, or changes to stack collision policy.

## Permitted files

- src/harpia/engine/use_cases/bind_skills.py
- src/harpia/adapters/mcp/skill_binding.py
- src/harpia/skills/contextual.py and src/harpia/skills/materialization.py only if needed for typed, safely mapped binding errors without changing other behavior.
- tests/test_skill_binding_mcp.py, tests/test_agent_skill_bindings.py and, if needed, a new tests/test_skill_binding_diagnostics.py.
- .harpia/context/** only by the final context reviewer.

## Acceptance criteria

1. Bind explicit skills sequentially to two distinct agents in an isolated project, including a shared skill; both persisted bindings and inventories remain correct and the first agent's files are preserved.
2. Identical retry and divergent same-agent rejection retain current semantics; approval/stack inventory, instance resolution, bounded writes, and existing rollback-incomplete reporting remain intact. Later implement_stack remains blocked.
3. MCP reports safe actionable distinctions for expected errors that can be identified reliably, including divergent existing binding, invalid skill selection, composition conflicts/dependencies and unsafe existing artifact conflicts as applicable. Do not classify by parsing arbitrary exception text or expose absolute paths, contents, secrets, or raw exceptions. Unexpected errors stay generic. Explicitly document any expected failure category not safely distinguishable.
4. Tests cover sequential multi-agent and shared-skill binding, idempotency, divergence and no unintended writes, preserved previous bindings, phase boundary, MCP diagnostics and sanitization, and transaction failures/rollback. Use isolated fixtures and TDD.

## Verification

Implementer focused perimeter: `uv run --frozen --python /usr/bin/python3.11 pytest tests/test_skill_binding_mcp.py tests/test_agent_skill_bindings.py -q` plus any new focused test file; targeted lint and `git diff --check`. Do not run full suite.

Architect complete-suite hard gate: `uv run --frozen --python /usr/bin/python3.11 pytest -q` exactly once before review, rerun after application/test changes; record duration, warnings and limitations. Supplemental `uv run --frozen --python /usr/bin/python3.11 ruff check src tests`, `uv run --frozen --python /usr/bin/python3.11 mypy`, `git diff --check`.

## Roles and risks

Implementer: backend-developer. Independent reviewers: reviewer and reviewer-2; optional gates selected by MCP; final context-reviewer before promotion. Potential risks include exposing private paths, changes to other use cases from shared exceptions, partial transaction rollback, and conflating retries with verified artifacts. No additional review or validation bypass is authorized.

## Gate selection — 2026-12-30

Harpia MCP select_gates returned status selected for the exact instance. Answers: security-reviewer yes; mcp-protocol-reviewer yes; qa-regression-reviewer yes; system-design-reviewer no; cli-reviewer no; filesystem-reviewer no. Suggested: security-reviewer, mcp-protocol-reviewer, qa-regression-reviewer; no unclear answers. The receipt reports operator_confirmation_required=false, but the governing three-gate rule requires operator choice before launch. Awaiting selection; no implementer or review delegated.

Operator decision 2026-12-30: authorize all three suggested optional gates: security-reviewer, mcp-protocol-reviewer, qa-regression-reviewer. Gates launch only after passing architect-owned suite and independently from reviewers.

## Implementation triage and pre-review correction — 2026-12-30

Implementation triage returned not_evaluable (missing_objectives); it is not successful triage or proof. Manual comparison and diff inspection found missing evidence for actual composition dependency/conflict errors and transaction failure after an existing first-agent binding; the implementer also reports generic agent-artifact conflicts and grouped composition diagnostics. The implementer reported 34 focused tests passed before a final message change, plus three focused cases after it. No full-suite or reviews have run for this task.

Correction amendment, within original objective and whitelist: add behavioral tests exercising actual reachable composition errors and a failing second-agent transaction, asserting preservation of the first binding, inventory, and native artifacts and correct rollback outcome. Confirm phase-boundary and retry behavior after multiple bindings. For safely distinguishable skill-artifact conflicts use an existing typed boundary where appropriate; do not infer types by exception message or broaden shared behavior. If agent-artifact errors cannot be reliably typed within permitted files, document the precise limitation rather than misclassifying. Preserve safe sanitized MCP messages and verify real errors reach the mapping. Permitted files remain exactly the original whitelist. Run the entire declared focused perimeter, any additional focused file and targeted lint; do not run the full suite. Architect must run the complete suite after delivery; earlier evidence does not establish the changed code. Read the entire task and implement only this amendment.

## Correction delivery and pre-suite inspection — 2026-12-30

Implementer reports the declared focused perimeter passed 39 tests, 12 AnyIO deprecation warnings, with isolated HOME/XDG/UV cache and HARPIA_DATA_DIR; targeted Ruff and git diff --check passed. Actual command: `HOME=/tmp/opencode/harpia-binding-home XDG_CACHE_HOME=/tmp/opencode/harpia-binding-cache XDG_CONFIG_HOME=/tmp/opencode/harpia-binding-config HARPIA_DATA_DIR="$PWD" UV_CACHE_DIR=/tmp/opencode/harpia-binding-cache/uv uv run --frozen --python /usr/bin/python3.11 pytest tests/test_skill_binding_mcp.py tests/test_agent_skill_bindings.py -q` followed by targeted Ruff and git diff --check. Architect inspected the three-file diff and focused test coverage. Limitations: agent-artifact ValueError remains generic; composition diagnostic groups dependency, conflict and resource failures; skill verification occurs before transaction and is not a concurrency guarantee. These require review and operator disposition.

## Architect suite interruption — 2026-12-30

Architect started `uv run --frozen --python /usr/bin/python3.11 pytest -q` under `/usr/bin/time -p` with an incorrectly configured one-second background timeout. The harness terminated it with SIGTERM (exit 143); no valid suite result. This was an architect execution error, not a test failure or passing evidence. The declared suite must be rerun to completion before review.

## Operator pause — 2026-12-30

Operator directed not to launch tests yet after suite rerun was started. Background harness reported Shell.NotFoundError; process inspection found no running pytest -q process. No valid completed suite result or confirmed interruption receipt is available. Tests, implementation delegation and review launch are paused until the operator explicitly authorizes resumption. Do not claim a passing suite.

## Authorized suite restart — 2026-12-30

Operator authorized suite resumption. Architect immediately stopped an initial run after noticing its explicit 600-second timeout was shorter than the previously observed approximately 20-minute suite; it is not valid evidence. Restarted the same declared suite with no explicit background timeout. No review launched.

## Architect complete-suite hard gate — 2026-12-30

Command: `uv run --frozen --python /usr/bin/python3.11 pytest -q`, measured using `/usr/bin/time -p`; exit 0; 2308 passed, 1 skipped, 716 warnings; pytest 1237.73s and wall 1238.68s. Log `/tmp/opencode/harpia-multi-binding-suite-final.log`. Warnings include AnyIO cancellation deprecations and FastMCP schema deprecations. Earlier interrupted executions above are not passing evidence. Application and test files frozen for review.

## Architect supplemental checks and reviewer model resolution

`uv run --frozen --python /usr/bin/python3.11 ruff check src tests`: exit 0. `uv run --frozen --python /usr/bin/python3.11 mypy`: exit 0, 146 files. `git diff --check`: exit 0. Live `resolve_reviewer_models` returned shared semantics: reviewer and reviewer-2 both requested `mimo/mimo-v2.6-pro`, source project, materialized matched, no drift. Harness model identity is not yet attested and no cross-family diversity can be claimed. Explicit model launch is restricted by the subagent tool unless the operator explicitly requests the model; awaiting that request, no reviewers launched.

Operator model override 2026-12-30: explicitly requested reviewer `openai/gpt-5.6-luna` and reviewer-2 Strata Qwen4, resolved through live model discovery to `strata/qwen4-35b-a3b-ud-iq4_xs`. This overrides the shared project assignment reported by the live resolver for this review only; the resolver's result is not changed. Requested model identities remain unattested unless the harness returns attestation; do not claim cross-family diversity from launch arguments. No reviewer is bypassed.

Review launch: reviewer requested `openai/gpt-5.6-luna` (operator override, unattested; session ses_d37f5ac17ffemB66raqETXcOzJ); reviewer-2 requested `strata/qwen4-35b-a3b-ud-iq4_xs` (operator override, unattested; session ses_d37f5ac0bffeok37eEeNW00B2h). Harness returned session IDs without model attestation; no cross-family diversity claim. Optional gates launched with default harness models: security-reviewer, mcp-protocol-reviewer, qa-regression-reviewer. Initial reviews isolated; submissions pending.

Review submission limitation: security-reviewer (session ses_d37f5abf1ffdGQi6WetCVET0WO) reported no applicable security finding, but submitted no batch because Harpia rejects empty batches. No participant receipt exists; do not treat the verbal report as a persisted submission or infer bundle completeness.

Review submission limitation: reviewer (session ses_d37f5ac17ffemB66raqETXcOzJ; requested openai/gpt-5.6-luna, unattested) reported no evidence-based deviations but did not submit an empty batch because participant validation rejects it. No participant receipt exists; do not infer persisted submission. Reviewer-2 remains pending.

Review submission limitation: reviewer-2 (session ses_d37f5ac0bffeok37eEeNW00B2h; requested strata/qwen4-35b-a3b-ud-iq4_xs, unattested) reported no evidence-based deviations but did not submit an empty batch because participant validation rejects it. No participant receipt exists; do not infer persisted submission. QA and MCP gates reported created receipts; consolidation follows.

## Consolidation and advisory finding analysis — 2026-12-30

`resume_findings` returned two present participants: qa-regression-reviewer (QA-MULTIBIND-001 Medium) and mcp-protocol-reviewer (MCP-BIND-EMPTY-SELECTION-001 Low), both with per-submission System One disposition consistent and no triage tags. Reviewer, reviewer-2 and security-reviewer reported no findings in their session outputs but had no persisted participant batch because empty batches are rejected. No completeness claim is inferred from resume.

Canonical advisory `harpia_review_findings`: first call returned `human_review_required` for both with `finding_malformed` because architect supplied participant-style detail without required advisory content; no analysis claimed from that attempt. Corrected advisory call returned overall `human_review_required`, no alerts, no diagnostics; both findings individually `human_review_required`. For QA, advisory dimensions included evidence aligned, reachability evidence_missing; for MCP, evidence insufficient, reachability evidence_missing. Advisory metadata does not change severity, accept/reject findings, correct code, or promote. Await operator disposition.

## Operator disposition — 2026-12-30

Operator explicitly requested leaving the current implementation as-is and promoting. QA-MULTIBIND-001 (Medium test-evidence gap) and MCP-BIND-EMPTY-SELECTION-001 (Low generic empty-selection diagnostic) are accepted residual findings, not corrected. Existing agent-artifact generic diagnostics and verification-before-transaction race remain documented limitations. No application or test change authorized. Proceed with final context handoff then promote_task.

## Final context handoff — 2026-12-30

Context-reviewer updated `.harpia/context/current_state.md`, `skills_agents.md`, `decisions_skills_agents.md`, and `decisions.md` for implemented distinct-agent binding, retry and phase semantics, sanitized diagnostics, and accepted residual findings. Architect inspected the complete context diff against engine/MCP behavior and operator disposition; `git diff --check` passed. No application/test changes or suite rerun after the successful architect gate. Final context review completed; promotion pending receipt.

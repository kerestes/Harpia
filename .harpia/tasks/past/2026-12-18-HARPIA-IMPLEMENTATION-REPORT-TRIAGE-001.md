---
signature_version: 2
task_id: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001
kind: standard
status: deprecated
date: '2026-12-18'
module: mcp
objective: Add advisory MCP triage comparing task plan objectives with implementer
  reports before architect verification
scope_summary: Structured task objectives and factual implementer handoff; instance-bound
  read-only System One report comparison with safe unknown outcomes; architect workflow
  and focused tests
keywords:
- implementer-report
- mcp
- plan-objectives
- system-one
- triage
origin_task: null
replacement_task: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001
accepted_findings: []
result_summary: Deprecated per operator request for correction of QA-TRIAGE-001, REV-001
  and REV-002; findings preserved; QA-TRIAGE-002 rejected; no correction claimed.
verification_summary: Implementer focused tests 34 passed; architect full suite reported
  1785 passed and two warnings, exit-code field not separately exposed and duration
  discrepant; independent review and QA submissions received, security empty submission
  rejected; context handoff validated.
source_path: null
---

# Task: Advisory implementation-report triage

## Authorization and current facts

The operator explicitly authorized the canonical development cycle for the
discussed implementation-report triage. The current task header was created
by `sign_task`, outcome `created`; resolved family
`fam_ea8842589dfb460ab8c4eb1bddba6c3f`, instance
`inst_fcdde3ecbb114856b2296cc61e4cd3e6`; header SHA-256
`5937b1ae5654efd59c58fe9a7d7a99ff28454db40ac4270fa8f371b809f2bb56`.

The operator chose a factual, open-ended implementer handoff: describe concrete
work performed and report known blockers or unfinished work if any; never
require an assertion that nothing remains for every objective. The architect,
not the implementer, invokes the new advisory MCP tool. The operator noted
that practical value can only be established during daily use; the preceding
synthetic-report experiments are exploratory and do not establish production
accuracy or token savings.

## Plan objectives

- OBJ-001: Add a read-only instance-bound MCP operation comparing structured task objectives with an implementer's factual report through the configured System One service.
- OBJ-002: Return per-objective advisory distinctions for reported coverage, partial or unclear coverage, no sufficient mention, and explicitly reported unfinished work, without asserting code correctness.
- OBJ-003: Teach the architect and task authoring to record compact objective IDs and run triage before the architect-owned complete suite.
- OBJ-004: Update backend, frontend and design handoffs to report concrete work and known limitations without requiring a per-objective declaration that nothing remains.
- OBJ-005: Verify instance binding, input handling, model failure behavior, provider neutrality, and MCP contracts with deterministic focused tests.

## Included scope and non-goals

The architect passes the implementer's report to the operation, which reads
only the current signed task at the exact resolved local instance and extracts
the explicit `## Plan objectives` section from its body. The task retains its
normal objective, scope and detailed acceptance criteria. Use stable IDs and
short objective descriptions. The report can contain IDs when applicable,
but remains an open factual description; known blockers are reported if known.
IDs are association hints, not proof; do not require a report item or a
negative assertion for each objective. Reject malformed or duplicate task
objective IDs and empty report inputs rather than guessing. Missing structured
objectives in older tasks is not evaluable; do not infer them from prose or
historic criteria. Preserve task identity and surface it in the result.

Use the existing provider-neutral decision service and `answer_many`, with
typed categorical choices and strict validation. Do not equate omission with
confirmed non-implementation. Preserve original objectives and distinguish
unavailable, malformed, truncated and incomplete results from success. Return
provider-reported model, input/output token usage and latency where available;
never invent counts. Report the assessment as a comparison with an unverified
report, not proof of implementation, tests, reviews, or task completion.
Provider absence/failure permits an architect-owned manual check with the
failure and limitation recorded; it is never reported as a successful triage.
Do not silently substitute providers. Prefer minimal input: task objectives
and report; the experiments did not demonstrate that header context improves
quality. Do not disclose raw sensitive content in logs. The caller must be
able to identify the exact resolved instance.

The architect examines triage, requests clarification or resumes the same
implementer session within authorized scope when needed, and preserves the
normal architect-owned full-suite and independent review flow. The operation
does not launch agents, alter task or application files, authorize changes,
automatically correct findings, approve, or promote. Do not mandate proving
production accuracy or daily token/time savings from synthetic experiments.
Do not alter gate-selection policy, reviewer model assignment, credential
storage, existing review-finding analysis, or promotion contracts.

## Permitted implementation files

- `src/harpia/adapters/mcp/server.py`, `src/harpia/adapters/mcp/contracts.py`,
  and a new focused `src/harpia/adapters/mcp/implementation_triage.py`.
- `src/harpia/engine/requests.py`, `src/harpia/engine/dispatcher.py`, and a
  new focused `src/harpia/engine/use_cases/implementation_triage.py`.
- A new focused `src/harpia/tasks/plan_objectives.py` for task-body objective
  extraction if needed; existing task reading helpers may be reused without
  modifying unrelated task behavior.
- `libraries/agents/architect.md`, `libraries/agents/backend-developer.md`,
  `libraries/agents/frontend-developer.md`, `libraries/agents/design-specialist.md`,
  `libraries/skills/task-authoring/SKILL.md`, and
  `.harpia/tasks/current.template.md`.
- New `tests/test_implementation_triage.py` and
  `tests/test_mcp_implementation_triage.py`; existing
  `tests/test_mcp_inventory.py`, `tests/test_mcp_layout.py`,
  `tests/test_mcp_server.py` and targeted agent/skill contract tests only
  where required to preserve or assert affected contracts.
- The architect maintains this task record; the final context reviewer may
  update `.harpia/context/**` under its normal authority.

No other files are authorized without clarification.

## Acceptance criteria

- A signed current task with structured objectives and a factual caller report
  yields a structured result identifying the exact local instance and each
  original objective. Missing/invalid task, absent objectives, duplicate IDs,
  empty report, malformed/incomplete answers, truncation and unavailable
  System One never imply completion. Tests use isolated project roots.
- Model choices preserve the meaningful distinction between an explicit
  reported omission, lack of enough information and partial reported coverage.
  Any attribution or evidence passage must be faithfully sourced, not invented.
  Generic completion claims and IDs/status labels alone do not prove coverage.
- Only the configured provider-neutral service is used; fake-provider tests
  cover no provider, failures and model/usage metadata. Reports and paths are
  handled safely and the operation causes no project/task writes or automatic
  agent action. Synthetic tests do not claim empirical decision accuracy.
- The architect workflow performs triage before its complete suite, uses the
  result as advisory, verifies relevant discrepancies, and may resume the same
  implementer within the existing task scope. On unavailability it records
  the manual-check limitation. Existing independent reviews, authorization,
  gate policy, and test ownership remain intact.
- Task authoring and template define stable compact objective IDs; the three
  implementer roles ask for factual work performed plus known limitations if
  any, while retaining each role's current reporting and validation duties.
  Design specification must not be presented as frontend implementation.
- No production-accuracy, token-economy, or daily-use claim is made from the
  exploratory simulations. No live provider call is required for repository
  tests.

## Verification ownership

- Implementer: `backend-developer`, TDD and focused perimeter only:
  `uv run pytest tests/test_implementation_triage.py tests/test_mcp_implementation_triage.py tests/test_mcp_inventory.py tests/test_mcp_layout.py tests/test_mcp_server.py`.
  Run narrower red/green tests as appropriate; do not run the full suite.
- Architect hard gate after implementer evidence: `uv run pytest`, exactly
  once before review. Record command, exit, duration, warnings and limitations.
  Application or test changes after a passing suite invalidate that evidence.
- Independent reviewers: `reviewer`, `reviewer-2`; optional gates selected
  by Harpia MCP from registered and available gate roles. Final handoff:
  `context-reviewer` after operator disposition and before promotion.
- No reviewer or gate reruns the repository suite unless explicitly
  authorized and recorded. Supplemental isolated custom tests are permitted
  under `/tmp/opencode/HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001/`.

## Gate selection and lifecycle evidence

`select_gates` returned `selected` for the exact resolved instance. Answers:
`qa-regression-reviewer=yes`, `security-reviewer=yes`; `http-api-reviewer`,
`mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`,
`system-design-reviewer`, `auth-and-secrets-reviewer`, `cli-reviewer`,
`performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`,
and `filesystem-reviewer` all `no`. No answers were unclear; no additional
confirmation was required. Selected optional gates are QA regression and
security. Independent reviewers and final context handoff remain required.

## Risks

System One judges untrusted self-report, not repository truth; semantic
matching can produce both missed discrepancies and false alerts. Report
contents may be transmitted to the configured remote provider. The new
workflow must not force a developer to assert no remaining work. No
cross-model-family diversity claim is supported until launch identity is
actually attested.

## Implementer verification evidence

The `backend-developer` reported completion after same-session follow-up.
Perimeter command:
`uv run pytest tests/test_implementation_triage.py tests/test_mcp_implementation_triage.py tests/test_mcp_inventory.py tests/test_mcp_layout.py tests/test_mcp_server.py`.
Reported exit 0, 34 passed, no warnings. Focused red/green evidence included
choice-description validation and previously task-read symlink and untyped
answer tests. The MCP-to-engine fake-provider test covers success and failure.
Existing provider adapters can classify incomplete answer sets as
`malformed_response`; these remain unavailable, never assessed. A separate
incomplete diagnostic is evidenced only for fake responses that reach the use
case. No live provider validation or empirical daily-use benefit is claimed.

## Architect-owned full-suite gate

Command: `uv run pytest` (run once via `time uv run pytest`). Pytest reported
1,785 passed, 2 warnings in 1535.52s; shell `time` reported real 24m54.548s,
user 22m58.218s and sys 0m35.836s. The shell completion notification did not
separately expose an exit-code field; pytest's summary reported all passed.
Warnings: existing `FastMCPDeprecationWarning` for `Tool.inputSchema` and
`Tool.outputSchema` in `tests/test_stack_integration_phase4.py:57,77`.
Application and test files are frozen; any authorized subsequent change
invalidates this gate and requires a fresh architect-owned full-suite run.

## Reviewer-model resolution

Live `resolve_reviewer_models` returned `distinct`: `reviewer` requested
`mimo/mimo-V2.6-pro` from installation (materialized matched), `reviewer-2`
requested `openai/gpt-5.6-luna` from installation (materialized matched).
Requested identities are not attested by session metadata, and no
cross-family diversity is claimed. Harness tool instructions prohibit passing
an explicit model unless the operator explicitly asks for a particular model;
the reviewer pair is pending that authorization rather than silently defaulted.
The operator then explicitly requested both resolved models for their
respective reviewer slots. Launch parameters remain requested, not attested.
The `reviewer` launch with requested `mimo/mimo-V2.6-pro` failed:
the harness reported that model is not available; no reviewer session or
submission exists from that launch. The `reviewer-2` launch requested
`openai/gpt-5.6-luna` and returned a session without model-attestation metadata.
No cross-family diversity claim is supported.
The operator explicitly requested `mimo/mimo-v2.6-pro` for the first reviewer
after the resolved mixed-case identifier failed. The live harness catalog
lists this lowercase identifier as available; this is a recorded operator
override of the first resolver slot, not a claim that the original ID worked.
The requested model is unattested unless session metadata proves otherwise.

## Initial optional-gate submission receipts

`qa-regression-reviewer` reported a participant submission receipt with
outcome `created` and status `human_review_required` (two findings).
`security-reviewer` reported no applicable findings but its empty batch was
rejected by participant validation; no security participant receipt exists.
The absent receipt is not a successful participant submission.

## Consolidation and advisory finding analysis

`resume_findings` returned `qa-regression-reviewer`, `reviewer`, and
`reviewer-2`; `security-reviewer` submitted no receipt because empty batches
were rejected, as reported above. The review pair's requested model identities
were not attested by returned session metadata; no model-family diversity
claim is made. The first reviewer used the operator-requested lowercase model
override after the resolved mixed-case identifier failed.

Ordered findings pending operator disposition:

- Medium `QA-TRIAGE-001` (QA): fake-provider tests do not assert the
  generic-claim/ID-only semantic guardrails in provider-facing questions.
- Medium `REV-001` (reviewer): MCP adapter conflates malformed inputs and
  processing failures in one error message.
- Medium `REV-002` (reviewer): tool name omitted from MCP middleware
  attribution; proposed `runtime.py` change lies outside original whitelist.
- Medium `REV2-TRIAGE-001` (reviewer-2): claims level-3 headings cause
  unrelated objectives to be silently included. Architect supplemental
  command `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python - <<'PY' ... PY`
  passed the exact example to `extract_plan_objectives` and observed
  `ValueError: invalid objective`, not inclusion. Architect recommends
  rejecting the alleged silent-inclusion claim; acceptance of a level-3
  heading as a terminator is a separate undecided contract question.
- Low `QA-TRIAGE-002` (QA): full-suite pytest duration and shell real time
  conflict by 40.972 seconds. Both were copied from the original completion
  notification; their provenance discrepancy remains unexplained. The
  passing test summary is not invalidated by that discrepancy, but exact
  duration is uncertain and no explicit shell exit-code field was returned.

Canonical advisory `harpia_review_findings` was first called with malformed
inputs missing the required content field: all five results were
`human_review_required` with diagnostic `finding_malformed`; no analysis was
claimed from that call. A corrected advisory call returned
`human_review_required` for every finding, no diagnostics. Alerts:
`REV-002` `SOLUTION_SCOPE_EXPANSION`; `REV2-TRIAGE-001`
`EVIDENCE_INCONSISTENCY`; `QA-TRIAGE-002` `SCOPE_CLAIM_INCONSISTENCY`;
`QA-TRIAGE-001` and `REV-001` none. These statuses and alerts are advisory;
they do not decide severity, acceptance, correction, or promotion.

## Operator disposition in progress

The operator stated that `QA-TRIAGE-002` is not a finding. Record it as
operator-rejected, not corrected: the discrepancy in the two reported
durations remains an acknowledged evidence limitation. No suite was rerun.
The operator requested an explanation of `REV2-TRIAGE-001`; its disposition
remains pending. No corrective cycle or promotion has been authorized yet.

## Architect assessment of remaining findings

- `QA-TRIAGE-001`: confirmed test-evidence gap. The tests assert the option
  descriptions but do not assert the question text's generic-claim and
  ID-only guardrails. This does not establish a model-quality defect; model
  behavior remains unverified.
- `REV-001`: confirmed error-message conflation. An isolated Python
  supplemental check called the adapter with an empty report, a relative
  directory and an injected unexpected error; all returned `ToolError:
  Unable to assess implementation report for the supplied directory`.
  Provider unavailability handled as a structured result remains distinguishable;
  the confirmed ambiguity concerns adapter exceptions.
- `REV-002`: confirmed attribution gap. An isolated in-process FastMCP call
  with a synthetic schema-invalid directory produced
  `ToolError: Invalid MCP tool arguments`; captured lifecycle event names
  were `MCP tool` for both start and failure. This violates the documented
  tool-name attribution; it is an observability/diagnostic gap, not evidence
  of inaccurate triage or exposed secrets.
- These observations are recommendations, not operator dispositions. No
  application/test file was modified and no suite was rerun.

## Final context handoff before corrective archive

The context reviewer updated `current_state.md`, `modules.md`,
`observability.md`, and `decisions.md`, describing the working-tree feature
and unresolved findings without claiming correction or promotion. The
architect inspected all four diffs against the task and implementation;
`git diff --check -- .harpia/context` exited 0. No repository suite was
rerun. This handoff is not an approval or a correction of the findings.

## Corrective disposition

The operator requested a corrective cycle for `QA-TRIAGE-001`, `REV-001`,
and `REV-002`, with the same QA regression and security gates. The intended
replacement task is `HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001`.
`QA-TRIAGE-002` was explicitly rejected by the operator. The architect
recommended rejecting the silent-inclusion claim in `REV2-TRIAGE-001` after
the reported example instead raised `ValueError`; the operator did not
include it in the corrective scope. No claim is made that any finding has
been corrected. Final context handoff and deprecated archive receipt remain
required before opening the corrective task.

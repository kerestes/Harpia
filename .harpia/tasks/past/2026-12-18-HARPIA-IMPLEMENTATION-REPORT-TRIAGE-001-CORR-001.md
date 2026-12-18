---
signature_version: 2
task_id: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-18'
module: mcp
objective: Correct three accepted implementation triage findings on semantic guardrail
  tests, MCP errors, and tool log attribution
scope_summary: Correction only for QA-TRIAGE-001, REV-001 and REV-002; preserve triage
  behavior, independent review and QA/security gates
keywords:
- corrective
- mcp
- observability
- system-one
- triage
origin_task: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001
replacement_task: null
accepted_findings:
- qa-triage-001
- rev-001
- rev-002
result_summary: Corrected QA-TRIAGE-001, REV-001 and REV-002; operator approved promotion
  with the disclosed Low/Informational dispatch ValueError classification residual
  preserved. Reviewer-2 was operator-dispensed after repeated usage-limit failures;
  MCP-protocol and observability gates were operator-bypassed; security reported no
  confirmed finding without a receipt.
verification_summary: 'Implementer focused tests: 41 passed. Architect full suite
  uv run pytest: exit 0, 1797 passed, 2 existing FastMCP deprecation warnings, 1410.58s
  pytest/1412s shell. Reviewer and QA submitted receipts confirming the three corrections;
  context handoff diff validated with git diff --check exit 0. No real-model accuracy
  or daily-use benefit claimed.'
source_path: null
---

# Corrective task: Implementation-report triage review findings

## Authorization and origin

The operator explicitly requested correction of the three confirmed findings
and requested the same QA regression and security gates. The originating task
was archived by `promote_task` with outcome `created`, status `deprecated`:
`.harpia/tasks/past/2026-12-18-HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001.md`.
Its findings bundle is preserved at
`.harpia/tasks/past/findings/HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001/`.
The original task's working-tree implementation is the baseline; preserve
all unrelated changes. The signed corrective header was created with outcome
`created`, SHA-256
`86eed0a231450b639d8b87306069a40fc371058aba1bb3e70a38f13af288cda4`;
the tool normalized accepted finding IDs in the header to lowercase, while
the original report identifiers remain uppercase below.

## Plan objectives

- OBJ-001: Add deterministic regression evidence for the triage instructions concerning generic completion claims and ID-only assertions.
- OBJ-002: Distinguish invalid MCP arguments from task-resolution and unexpected processing failures.
- OBJ-003: Attribute the new MCP tool's lifecycle logs and validation errors to its name.

## Accepted findings and bounded correction

- `QA-TRIAGE-001`: tests currently assert provider option descriptions but
  not the question text's generic-claim and ID-only safeguards. Add focused
  deterministic tests that inspect provider-facing questions, options and
  input; do not claim fake-provider tests establish model accuracy.
- `REV-001`: the MCP adapter conflates blank report, invalid directory and
  unexpected processing exceptions. Follow existing peer-adapter patterns
  for sanitized invalid-argument, instance/task-read and unexpected-failure
  cases, with MCP-facing tests. Preserve structured provider unavailable
  behavior and do not expose report contents or exception details.
- `REV-002`: the runtime middleware does not attribute `implementation_triage`
  lifecycle events and schema-validation errors to the tool. Add the name to
  the existing tool-name set and test attribution and validation handling.
  `src/harpia/adapters/mcp/runtime.py` is explicitly authorized for this
  correction. Do not refactor the shared middleware or other tools.

## Non-goals

Do not alter System One provider contracts, choice semantics, task objective
parser, actual model behavior, task signing/promotion, agent workflow, gate
selection policy, or unrelated logging behavior. The operator rejected
`QA-TRIAGE-002`; the original timing discrepancy remains disclosed.
`REV2-TRIAGE-001` is excluded: the specific alleged silent inclusion was not
reproduced. Do not claim daily-use efficacy, model accuracy, or correction
until verified. Do not modify application/test files after the architect
suite gate.

## Permitted files

- `src/harpia/adapters/mcp/implementation_triage.py`
- `src/harpia/adapters/mcp/runtime.py`
- `tests/test_implementation_triage.py`
- `tests/test_mcp_implementation_triage.py`
- `tests/test_mcp_server.py`
- The architect maintains this task record; the final context reviewer may
  edit `.harpia/context/**` after operator disposition.

## Acceptance criteria

- Focused deterministic tests assert that generic completion claims and
  IDs/status labels alone do not establish coverage in the actual questions
  passed to the provider, that report inputs reach the provider, and that
  controlled responses preserve the public advisory result. These tests do
  not claim real-provider accuracy.
- MCP input errors, expected instance/task failures and unexpected errors
  produce appropriately distinct sanitized responses consistent with existing
  peer adapters; no raw reports or exception details appear. Provider-level
  unavailable results remain advisory and never imply successful analysis.
- Successful and failed `implementation_triage` lifecycle events carry the
  tool name; framework schema-validation errors identify the tool while
  remaining sanitized. Other tools' behavior is preserved.
- Tests establish the accepted corrections without changing unrelated
  task scope or making code/model accuracy claims unsupported by evidence.

## Verification ownership

- Implementer: `backend-developer`, TDD and focused perimeter only:
  `uv run pytest tests/test_implementation_triage.py tests/test_mcp_implementation_triage.py tests/test_mcp_server.py`.
  Run narrower red/green tests as appropriate; do not run the full suite.
- Architect hard gate: `uv run pytest`, exactly once after implementer
  evidence and before review; record command, exit, duration, warnings and
  limitations. Authorized application/test changes after a passing suite
  invalidate that evidence and require a fresh architect suite.
- Required independent reviewers: `reviewer`, `reviewer-2`; final handoff:
  `context-reviewer` after operator disposition and before promotion.
- The operator requested the same optional gates as the original cycle:
  `qa-regression-reviewer` and `security-reviewer`. Gate selection must run,
  respecting available registered roles and recorded operator scope.
- No reviewer or gate reruns repository suites without explicit architect
  authorization. Supplemental isolated custom tests are permitted under
  `/tmp/opencode/HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001/`.

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001
    origin_task: .harpia/tasks/past/2026-12-18-HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001.md
    accepted_findings:
      - QA-TRIAGE-001
      - REV-001
      - REV-002
  - type: operator-bypass
    authorized_at: "2026-12-18"
    authorized_by: operator
    scope: "Corrective task optional gate selection"
    skipped_stages:
      - mcp-protocol-reviewer
      - observability-reviewer
    reason: "Operator explicitly chose exactly QA and security when informed of selector differences."
  - type: operator-bypass
    authorized_at: "2026-12-18"
    authorized_by: operator
    scope: "Corrective task independent review"
    skipped_stages:
      - reviewer-2
    reason: "The requested reviewer model repeatedly reached its usage limit; operator explicitly chose to dispense reviewer-2 rather than substitute its model."
```

## Gate selection and verification evidence

`select_gates` returned `selected` with `mcp-protocol-reviewer=yes`,
`qa-regression-reviewer=yes`, `observability-reviewer=yes`;
`http-api-reviewer`, `dba-reviewer`, `screen-design-reviewer`,
`system-design-reviewer`, `auth-and-secrets-reviewer`, `cli-reviewer`,
`performance-reviewer`, `concurrency-reviewer`, `filesystem-reviewer`,
and `security-reviewer` returned `no`. No answers were unclear.
The operator explicitly chose exactly `qa-regression-reviewer` and
`security-reviewer` after being shown the selector result. This overrides
the selector's `no` for security and bypasses the selected MCP protocol and
observability gates; the skipped gates are not treated as having passed.
Independent reviewers and final context handoff remain required.

## Implementer evidence

The same `backend-developer` reported completion of all three scoped
corrections and focused red/green evidence. Final perimeter command:
`uv run pytest tests/test_implementation_triage.py tests/test_mcp_implementation_triage.py tests/test_mcp_server.py`;
reported exit 0, 41 passed, no warnings. Architect inspected the corrected
adapter, middleware, and relevant tests; `git diff --check` exited 0. An
unexpected `ValueError` during dispatch is still categorized with expected
task-resolution failures due to the existing shared exception contract;
this is disclosed as an implementer-reported limitation. Fake-provider tests
do not establish real-model accuracy.

## Architect-owned full-suite gate

Exact suite command: `uv run pytest`, run once via
`start=$SECONDS; uv run pytest; code=$?; elapsed=$((SECONDS-start)); printf ...; exit "$code"`.
Exit code `0`; pytest reported `1797 passed, 2 warnings in 1410.58s`;
shell elapsed `1412` seconds. Warnings are FastMCP deprecations for
`Tool.inputSchema` and `Tool.outputSchema` in
`tests/test_stack_integration_phase4.py:57,77`. Application and test files
are frozen; later authorized application/test changes invalidate this suite.

## Reviewer-model assignments

Reusing the same-session live resolution and the operator's previous explicit
lowercase MiMo override: `reviewer` requested `mimo/mimo-v2.6-pro`
(the resolver's `mimo/mimo-V2.6-pro` identifier was unavailable);
`reviewer-2` requested `openai/gpt-5.6-luna`, installation source.
Session launch metadata does not attest model identity, and no cross-family
diversity is claimed.

## Corrective review receipts

- `reviewer`: submitted one finding, receipt outcome `created`, status
  `human_review_required`, SHA-256
  `da47d2d5d00ca445263e920d308ec7088e93cf2058838d7b5d20b46f7ee2cee1`.
- `qa-regression-reviewer`: submitted one finding, receipt outcome `created`,
  status `human_review_required`, SHA-256 prefix `b8674c42`.
- `security-reviewer`: no confirmed security finding and no participant
  receipt, because empty batches are rejected. This is not a submitted
  security report.
- `reviewer-2`: repeated launches failed with provider usage-limit errors.
  The operator explicitly dispensed this reviewer. No reviewer-2 report is
  claimed and no substitute model was used.

## Consolidation and advisory analysis

`resume_findings` returned only `qa-regression-reviewer` and `reviewer`.
Both reports describe the same residual from different severities:
unexpected dispatch `ValueError`s use the expected task-resolution message.
Consolidated order:

- Low `QA-CORR-001` (QA), also Informational `REV-CORR-RESIDUAL-001`
  (reviewer): the adapter distinguishes invalid arguments, expected
  `ValueError` task-resolution failures and non-`ValueError` unexpected
  failures, but an unexpected `ValueError` is indistinguishable from an
  expected one. It remains sanitized, non-successful and peer-consistent;
  the named distinctness test proves type-based, not origin-based, separation.
  Strict separation would require shared typed exceptions outside this
  corrective whitelist.

The first reviewer confirmed the three accepted original findings corrected:
provider questions contain the generic-claim and ID-only guardrails; MCP
error categories are distinct for designed paths; lifecycle and schema errors
are attributed to `implementation_triage`. QA independently confirmed those
criteria with supplemental checks. Security found no confirmed security
finding and submitted no receipt. `reviewer-2` was operator-dispensed.

Canonical advisory `harpia_review_findings` returned
`human_review_required` for both consolidated findings, no alerts or
diagnostics, model `jev-1.14.0`, with token usage 1241/272 and 1228/272.
This is advisory only and decides neither severity nor disposition.
The operator then said "pode promover" after receiving the consolidated
report and dismissing the clarification prompt. This is recorded as approval
to proceed to final context handoff and promotion. The Low/Informational
`ValueError` residual remains disclosed; no additional corrective cycle was
requested.

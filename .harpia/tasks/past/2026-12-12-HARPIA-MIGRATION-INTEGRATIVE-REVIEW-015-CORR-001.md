---
signature_version: 2
task_id: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015-CORR-001
kind: corrective
status: promoted
date: '2026-12-12'
module: migration-review
objective: Correct accepted integrative-review seam findings MCP-002, QA-001, QA-002,
  MCP-003, R1-002
scope_summary: MCP absolute-directory requirement and strict overwrite bool; committed
  real-output chain test; absent-config decide_stack message; ruff cleanup; accepted/deferred
  residuals excluded as recorded in body
keywords:
- absolute-directory
- chain-test
- mcp
- migration
- ruff
origin_task: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015
replacement_task: null
accepted_findings:
- mcp-002
- mcp-003
- qa-001
- qa-002
- r1-002
result_summary: 'Corrective cycle complete: MCP-002 absolute MCP directory in all
  8 instance-bound translators, MCP-003 StrictBool overwrite, R1-002 absent-config
  decide_stack message, QA-001 committed real-output chain test, QA-002 ruff cleanup.
  Operator approved promotion accepting CFS-001 and CR1-002 as residuals (CR1-001
  attribution recorded in task). Final context closure transferred durable facts,
  migrated still-open items to decisions Open, and removed the temporary architectural_migration.md
  plus its index entry.'
verification_summary: 'Implementer perimeter 75 passed plus focused ruff clean. Architect
  hard gate: pytest 1450 passed exit 0 in 641.67s, ruff check src/harpia tests clean,
  mypy src clean, git diff --check clean. Review: reviewer and filesystem-reviewer
  submitted findings (CR1-001/CR1-002 Informational, CFS-001 Low; accepted residuals);
  reviewer-2, qa-regression, mcp-protocol, and security completed with zero findings
  and no persisted submission (empty batches rejected); first reviewer submission-channel
  failure was relaunched successfully. Advisory human_review_required/review_context_unavailable
  recorded as limitation. Final context-reviewer closure diff validated by architect:
  temporary document deleted, no references outside historical task records, context
  diff-check clean.'
source_path: .harpia/tasks/past/2026-12-12-HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015.md
---

# Task HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015-CORR-001: corrective seam fixes

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015
    origin_task: .harpia/tasks/past/2026-12-12-HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015.md
    accepted_findings:
      - MCP-002
      - QA-001
      - QA-002
      - MCP-003
      - R1-002
```

## Status and authorization

- Status: active
- Type: corrective
- Authorization: operator disposition on 2026-12-12 in origin task
  HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015 (deprecated with this task as
  replacement_task): correct only MCP-002, QA-001, QA-002, MCP-003, R1-002.
- Origin task: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015

## Objective

Correct the five accepted findings from the integrative review, nothing else:
MCP-002 absolute MCP directory, QA-001 committed real-output chain test,
QA-002 ruff cleanup, MCP-003 strict overwrite bool, R1-002 decide_stack
absent-config message.

## Context and approved decisions

- Origin task deviation report and operator disposition (findings bundle in
  `.harpia/tasks/past/findings/HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015/`).
- Operator decision for MCP-002: absolute directory is required at the MCP
  boundary (safer; MCP server cwd is launch detail, not caller-controlled).
  CLI invocation-directory semantics unchanged.
- SEC-001 disposition: accepted residual, no code correction (new task_id per
  signing); guidance already recorded in `.harpia/context/current_state.md`
  by the origin task's context-reviewer handoff.

## Scope and non-goals

### Included

- MCP-002: require an absolute `directory` in every instance-bound MCP
  translator (implement_stack, sign_task, select_gates, harpia_review_findings,
  resolve_reviewer_models, resume_findings, promote_task, search_past_tasks),
  mirroring the create_worktree target_path absolute check; reject relative
  values with the existing sanitized invalid-arguments error before dispatch.
- MCP-003: declare sign_task `overwrite` with a strict boolean type
  (StrictBool pattern mirroring StrictInt), so string/numeric wire values fail
  framework validation with the existing sanitized error.
- R1-002: route absent/unreadable global-config load in the decide_stack path
  to the approved absence/unavailability message (one route only: factory
  mapping GlobalConfigError -> DecisionUnavailableError, or adapter catching
  GlobalConfigError before the ValueError domain branch). Blank-description
  domain failure message must remain unchanged.
- QA-001: one committed temporary-instance chain test using REAL producer
  outputs: sign_task creates header-only current.md, body with Acceptance
  Criteria appended (documented precondition), participant submission,
  resume_findings, promote_task, search_past_tasks — asserting task_id
  linkability, report/bundle byte preservation, and search eligibility of the
  real promoted archive (skipped_count 0). Only the decider is faked.
- QA-002: fix the 3 ruff errors in tests/test_reviewer_model_resolution.py
  (I001 import block, E501 lines 77 and 81) without behavior change.

### Excluded

- SEC-001 code fix (accepted residual + context guidance above).
- SEC-002, SEC-003, SEC-004, MCP-001, R1-001: accepted residuals, no changes.
- R2-001, QA-003, QA-004, QA-005: closure/other follow-up items, no changes
  (QA-003 branch test not in this corrective scope).
- Migration closure, adoption, legacy registry deletion, card 012 part B.
- Any behavior change for CLI adapters, absolute-path MCP callers, or
  create_worktree source_directory semantics beyond the listed translators.

## Permitted files

- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/decider/factory.py` (only if the R1-002 factory route is chosen)
- `tests/test_migration_chain.py` (new)
- `tests/test_mcp_task_signing.py`
- `tests/test_mcp_decide_stack.py`
- `tests/test_mcp_server.py`
- `tests/test_reviewer_model_resolution.py` (QA-002 style only)
- Final context-reviewer may edit only `.harpia/context/**` at handoff.

If correctness requires a file outside this list (for example an existing
test elsewhere calling MCP with a relative directory), STOP and report the
exact file/line to the architect instead of editing it; perimeter expansion
needs an amended task record.

## Acceptance criteria

- [ ] MCP-002: relative `directory` rejected with sanitized invalid-arguments
      error before dispatch for at least one read-only and one mutating
      instance-bound tool (tests pin both); absolute paths keep working.
- [ ] MCP-003: `overwrite="yes"` (string) over the MCP surface is rejected
      sanitized with zero writes; boolean true/false keep working (test).
- [ ] R1-002: absent global config yields the approved absence message or the
      generic temporary-unavailability message, never the
      description-domain message (test with empty config home); blank
      description still yields the domain message (existing test green).
- [ ] QA-001: committed chain test passes using real sign_task output with
      only the decider faked; resume submission_sha256 matches submit,
      promoted bundle bytes identical to submitted reports, search finds the
      archived task by task_id/keyword with skipped_count 0.
- [ ] QA-002: `ruff check src/harpia tests` clean (no behavior change in the
      touched test file beyond import order/line wrapping).
- [ ] No changes assignable to excluded findings; git diff limited to the
      permitted files above (plus this task record lifecycle/final handoff).

## Verification

### Implementer task-perimeter tests

- `.venv/bin/python -m pytest -q tests/test_migration_chain.py tests/test_mcp_task_signing.py tests/test_mcp_decide_stack.py tests/test_mcp_server.py tests/test_reviewer_model_resolution.py`
- `.venv/bin/python -m ruff check src/harpia/adapters/mcp src/harpia/decider tests/test_migration_chain.py tests/test_mcp_task_signing.py tests/test_mcp_decide_stack.py tests/test_mcp_server.py tests/test_reviewer_model_resolution.py`
- Implementer does NOT run the complete repository suite.

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — architect runs exactly once after
  implementer perimeter evidence passes, before reviewers/gates.
- `.venv/bin/python -m ruff check src/harpia tests`
- `.venv/bin/python -m mypy src`
- `git diff --check`

### Post-suite boundary

- After the architect's passing suite, application/test files freeze; any
  later change invalidates evidence and requires a fresh architect full run.

## Optional gate selection

- Available registered gate IDs passed to `select_gates`: the canonical 13
  (http-api, mcp-protocol, dba, screen-design, system-design,
  qa-regression, auth-and-secrets, cli, performance, concurrency,
  observability, filesystem, security reviewers).
- Ollaya gate answers: mcp-protocol-reviewer yes; qa-regression-reviewer
  yes; filesystem-reviewer yes; security-reviewer yes; all other nine no.
  Unclear: none. Operator confirmation not required.
- Suggested gates: mcp-protocol-reviewer, qa-regression-reviewer,
  filesystem-reviewer, security-reviewer.

## Finding analysis

- Status: human_review_required (advisory limitation recorded).
- Advisory call (content shape) returned five-dimension results for all 3
  findings with status human_review_required, diagnostic
  review_context_unavailable, no alerts; advisory does not change severity
  or disposition.
- Participant-stored System One: CFS-001 consistent/no_suspicion_detected;
  CR1-001 and CR1-002 human_review_required/review_context_unavailable.
  Presented separately from severity.
- Automatic correction: false. Automatic promotion: false.

## Agents, reviewers, and context

- Implementer: backend-developer
- Independent reviewers: reviewer and reviewer-2 (isolated initial reports)
- Context reviewer: final handoff before promotion, context/** only

## Worktree plan

Not parallelized. Origin task archived at
`.harpia/tasks/past/2026-12-12-HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015.md`
(deprecated receipt, outcome created); never edit past/ by hand.

## Risks and open decisions

- MCP-002 may break existing tests or probes that pass relative directories;
  sweep first, stay inside permitted files, stop-and-report otherwise.
- QA-001 test must not hand-write predecessor artifacts; the sign output and
  appended body are the fixture.
- R1-002 has two acceptable routes (factory vs adapter); choose one, do not
  do both.

## Completion evidence

- Origin deprecation: promote_task outcome created, status deprecated,
  replacement_task HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015-CORR-001,
  archived 2026-12-12-HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015.md with findings
  bundle; origin context handoff added SEC-001 limitation to current_state.md
  (architect-validated diff).
- sign_task receipt: outcome created, header_sha256
  6c2005c525686a625435f960841d2c9544c01de6c3d2777e6cdeb6d7c5071cdc,
  coordination registered (best-effort identity-only).
- Implementer perimeter: focused pytest 75 passed exit 0; focused ruff clean.
  Changed only whitelisted files: adapters/mcp/translator.py (absolute
  directory in all 8 instance-bound translators after expanduser),
  adapters/mcp/server.py (StrictBool overwrite; GlobalConfigError caught
  before ValueError in decide_stack), new tests/test_migration_chain.py,
  tests/test_mcp_task_signing.py, tests/test_mcp_decide_stack.py,
  tests/test_mcp_server.py, tests/test_reviewer_model_resolution.py (ruff).
- Architect full-suite hard gate (after perimeter, HEAD tree with fix):
  `.venv/bin/python -m pytest -q` -> 1450 passed in 641.67s, exit 0;
  `.venv/bin/python -m ruff check src/harpia tests` -> all checks passed;
  `.venv/bin/python -m mypy src` -> clean (99 files);
  `git diff --check` -> exit 0. Application/test files frozen from here.
- Reviewer model resolution reused within this session (corrective cycle):
  reviewer requested mimo/mimo-V2.6-pro, launched with catalog ID
  mimo/mimo-v2.6-pro; reviewer-2 requested/launched openai/gpt-5.6-luna;
  semantics distinct, source installation; attested unattested unless the
  harness returns session model metadata.
- Review launch record: reviewer-2, qa-regression-reviewer,
  mcp-protocol-reviewer, and security-reviewer completed with zero findings
  and no persisted submission (participant mode rejects empty batches;
  disclosed, nothing fabricated). filesystem-reviewer submitted CFS-001
  (Low). The first reviewer session completed its review but its submission
  channel failed persistently (harness-side execute input corruption; no
  batch written, confirmed absent in resume_findings). Per procedure the
  same declared participant `reviewer` is relaunched explicitly once,
  reusing this session's resolution; its prior intended content is NOT
  relayed as its submission.

## Deviation report and operator disposition

Consolidated from resume_findings (participants actually present: reviewer,
filesystem-reviewer; 3 findings, no Critical/High/Medium). reviewer-2,
qa-regression-reviewer, mcp-protocol-reviewer, and security-reviewer
completed with zero findings and no persisted submission (empty batches
rejected; disclosed). The first reviewer session failed its submission
channel (harness execute-input corruption, nothing written); the relaunched
same participant submitted CR1-001/CR1-002 successfully. All five accepted
findings were verified satisfied by every participant.

### Low

- CFS-001 (filesystem-reviewer) — Chain test isolates coordination index by
  fixture side-effect but never asserts the isolated index was written or
  the receipt coordination state; isolation verified working by external
  probe, real index unchanged, but unasserted in the committed test. Refs
  tests/test_migration_chain.py:52,133; sign_task.py:81. Solution: assert
  isolated_index file/content and/or signed coordination == registered.

### Informational

- CR1-001 (reviewer) — Working-tree diff includes current_state.md SEC-001
  hunk from the origin task's context handoff outside the corrective
  permitted-files list; attribution/record-keeping only, no behavior change.
  Solution: attribute at promotion (separate commit or explicit note here —
  this paragraph is that note).
- CR1-002 (reviewer) — MCP-003 tests pin explicit true and string rejection;
  explicit boolean false over the wire is covered only via omitted default.
  Solution: one explicit-false test line, or record default-omission tests
  as the pinned false leg (this paragraph records that leg explicitly).

Full evidence/cause/impact/solution per finding:
`.harpia/tasks/findings/HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015-CORR-001/`.

### Operator disposition

Operator disposition on 2026-12-13: approve and promote this corrective task,
accepting CFS-001 and CR1-002 as residual findings (CR1-001 attribution
already recorded above). The operator states this is the last task of the
architectural review cycle and directs removing the temporary migration
record from context at the final context-reviewer handoff: transfer any
still-durable facts to permanent context, migrate still-open items into
`decisions.md` Open (legacy registry deletion, adoption/index anomaly, card
012 part B, card 008 deferral, and the temp document's two in-card open
decisions), then delete `architectural_migration.md` and its index entry.
No code or adoption action beyond context edits is authorized by this
closure scope.

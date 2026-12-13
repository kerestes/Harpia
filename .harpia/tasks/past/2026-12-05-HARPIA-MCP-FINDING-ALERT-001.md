---
signature_version: 2
task_id: HARPIA-MCP-FINDING-ALERT-001
kind: standard
status: deprecated
date: '2026-12-05'
module: mcp-review
objective: Implement a read-only MCP finding-alert analyzer that evaluates supplied
  findings sequentially against the current task context.
scope_summary: Add harpia_review_findings with filesystem-backed task context, sequential
  per-finding Ollaya analysis, deterministic alert mapping, and closed MCP serialization.
keywords:
- alert
- finding
- mcp
- ollaya
- qa
- review
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-05-HARPIA-MCP-FINDING-ALERT-001-CORR-001.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# MCP finding-alert analysis

## Lifecycle events

```yaml
events:
  - event: operator_override
    date: '2026-12-05'
    summary: The operator canceled the interrupted unrelated task and explicitly authorized deleting its active current-task record before starting this cycle.
    scope: Delete the prior .harpia/tasks/current.md record and replace it with this approved task.
    skipped_validation:
      - prior task completion verification
      - prior task review and promotion
    evidence_status: skipped; no prior task completion is claimed
```

## Status and authorization

- Status: active.
- Type: standard.
- Authorization: The operator authorized the canonical development cycle on 2026-12-05 after approving the finding-alert proposal, the filesystem-backed context, sequential per-finding calls, and an approximate 2,000-3,000 token model context.
- Origin task: none.
- Replacement task: none.

## Objective

Implement `harpia_review_findings` as a read-only MCP tool. It receives a
project directory and an array of findings, reads the target project's current
task context locally, analyzes each finding in an isolated sequential Ollaya
request, and returns operator-facing alert signals without changing project
state.

## Context and approved decisions

- Relevant reports:
  - `docs/system-one-alert-triage.md`
  - `docs/system-one-finding-review.md`
- Relevant project context:
  - `.harpia/context/current_state.md`
  - `.harpia/context/architecture.md`
  - `.harpia/context/decisions.md`
- The endpoint experiment used synthetic findings only and tested compact
  headers around 1,500-2,700 input tokens. It is exploratory evidence, not
  production calibration.
- The MCP request receives `directory` and `findings[]`; it does not receive
  report paths.
- The target project's `.harpia/tasks/current.md` is read locally for task
  objective, scope, and acceptance criteria. The tool does not recursively
  discover reviewer reports.
- Each finding is analyzed independently. One Ollaya request contains the five
  typed dimensions:
  `evidence_relation`, `scope_relation`, `reachability`,
  `solution_proportionality`, and `criterion_relation`.
- The operator accepts an advisory error rate. The initial exploratory
  acceptance policy is dominant probability `>= 0.75` with a margin of `>=
  0.20`; this is an alerting policy, not a finding-truth or correction
  decision.
- Initial context is compact; ambiguous findings may be retried with locally
  available bounded evidence up to approximately 3,000 input tokens.
- `automatic_correction` and `automatic_promotion` are always false.
- The operator selected `qa-engineer` and `mcp-specialist` as optional gates.
  Automatic gate selection is bypassed because the required MCP function was
  unavailable; this is an authorized process override, not evidence that
  automatic selection passed.
- The canceled prior task was deleted by explicit operator instruction. Its
  completion, review, and promotion are not claimed.

## Scope and non-goals

### Included

- Add a typed MCP input for `directory` and an array of finding records.
- Read and validate the target project's current task context locally.
- Validate project-contained filesystem paths and regular-file boundaries.
- Analyze findings sequentially, with one isolated model request per finding.
- Support five per-question option sets in one Ollaya `/api/decide` request.
- Preserve choices, probabilities, latency, token usage, and failure
  diagnostics.
- Apply deterministic statuses:
  `alert_detected`, `human_review_required`, and
  `no_suspicion_detected`.
- Return a closed, protocol-safe aggregate result with per-finding results.
- Add synthetic transport, use-case, filesystem, and in-memory MCP tests.

### Excluded

- Confirming or rejecting the truth of a finding.
- Changing finding severity.
- Creating or modifying tasks, source files, configuration, or registry data.
- Launching, bypassing, or selecting reviewers or gates at runtime.
- Automatic correction, promotion, duplicate merging, or severity arbitration.
- Pairwise duplicate, root-cause, environment, or severity-conflict analysis.
- Recursive report discovery or a generic Markdown report index.
- Adding a new database, CLI command, persistence layer, or model provider.
- Editing `.opencode/**` or native harness files.
- Treating the live endpoint experiment as a production quality guarantee.

## Permitted files

### Implementation

- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/decider/ollaya_client.py`
- `src/harpia/decider/service.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/review_findings.py`
- `src/harpia/tasks/review_sources.py`

### Tests

- `tests/test_review_findings.py`
- `tests/test_mcp_review_findings.py`
- `tests/test_ollaya_decider.py`
- `tests/test_mcp_server.py`

## Acceptance criteria

- [ ] `harpia_review_findings(directory, findings)` is exposed through MCP.
- [ ] The input schema is typed and rejects malformed directory or finding
  values without echoing sensitive values.
- [ ] The use case reads the target project's current task context locally and
  does not recursively discover arbitrary report files.
- [ ] Each supplied finding is analyzed in an isolated sequential operation.
- [ ] Each model request contains all five dimensions with their own option
  sets.
- [ ] Existing `select_gates` behavior remains compatible.
- [ ] Compact context is used first; ambiguous results may use bounded
  expanded context up to approximately 3,000 input tokens.
- [ ] The `0.75` dominant-probability and `0.20` margin policy is applied
  deterministically to alert and neutral outcomes; insufficient or ambiguous
  evidence produces `human_review_required`.
- [ ] Findings retain their IDs and original content references; no finding is
  confirmed, rejected, merged, or severity-changed.
- [ ] All correction, promotion, task-write, source-write, and reviewer-launch
  flags remain false and no such side effect occurs.
- [ ] Ollaya transport, model, malformed-response, truncation, and context
  failures are normalized to stable review-needed diagnostics.
- [ ] The output schema is closed and serializes every supported result.
- [ ] Tests cover empty and malformed inputs, multiple sequential findings,
  filesystem containment, symlink rejection, missing task context, model
  responses, prompt-injection text, ambiguity, and output serialization.

## Verification

Focused tests:

```bash
.venv/bin/pytest tests/test_review_findings.py tests/test_mcp_review_findings.py tests/test_ollaya_decider.py tests/test_mcp_server.py
```

Full test suite:

```bash
.venv/bin/pytest
```

Static checks:

```bash
.venv/bin/ruff check src tests
.venv/bin/mypy
git diff --check
```

The live endpoint experiment remains supplemental evidence only. Automated
tests must use synthetic data and injected transports or test-owned temporary
roots, not the live endpoint or the source checkout as mutable fixtures.

## Optional gate selection

- Available gate IDs: `qa-engineer`, `security-reviewer`, `mcp-specialist`.
- Ollaya gate answers: not requested.
- Suggested gates: `qa-engineer`, `mcp-specialist`.
- Operator confirmation: authorized.
- `security-reviewer` was proposed but not selected by the operator.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Optional gates: `qa-engineer`, `mcp-specialist`.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. The implementation and tests share the MCP, decider, engine,
and task-context boundaries.

## Risks and open decisions

- The selected confidence policy is exploratory and may produce false alerts or
  missed alerts.
- The current task body format is Markdown; extraction must fail closed when
  objective, scope, or acceptance evidence cannot be identified.
- Live model latency and classification quality vary by configured endpoint and
  model.
- The existing decider batch API uses common options; its extension must not
  regress gate selection.

No operator decision remains required for the approved implementation scope.

## Completion evidence

- `.venv/bin/pytest tests/test_review_findings.py tests/test_mcp_review_findings.py tests/test_ollaya_decider.py tests/test_mcp_server.py` -> exit 0, 19 passed.
- `.venv/bin/pytest` -> exit 0, 582 passed.
- `.venv/bin/ruff check src tests` -> exit 0, no issues found in 79 source files.
- `.venv/bin/mypy` -> exit 0.
- `git diff --check` -> exit 0.
- No warnings or environment limitations were reported by these commands.
- The live Ollaya endpoint experiment remains supplemental and was not rerun as
  application verification.
- Independent reviews, selected gates, context handoff, and promotion remain
  pending.

## Deviation report and operator disposition

### Review evidence

- Independent `reviewer` report: completed.
- Independent `reviewer-2` report: completed.
- Selected `qa-engineer` gate: completed.
- Selected `mcp-specialist` gate: completed.
- Initial reports were isolated.
- `reviewer-2` reported a distinct `mimo` model family. Full family diversity
  for every reviewer/implementer pair was not independently established.
- All reports independently reran the declared focused/full tests and static
  checks. The matching evidence is 19 focused tests, 582 full-suite tests,
  Ruff, mypy, and `git diff --check` passing.
- No live Ollaya call, promotion, commit, or push was performed.

### Critical

None confirmed.

### High

#### HARPIA-MCP-FINDING-ALERT-001-HIGH-001 — Expanded context can destroy finding data

- **Source:** `reviewer-2`, corroborated by inspection.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:174-185`;
  `src/harpia/tasks/review_sources.py:35-36`.
- **Violated criterion:** Acceptance criterion 7, bounded expanded context;
  criterion 11, stable handling of truncation/context failures.
- **Evidence:** `_state()` slices the serialized JSON at 11,800 characters
  after placing the finding at the end of the payload. A large task body or
  finding can produce invalid JSON or remove the finding entirely, without a
  diagnostic.
- **Cause:** The budget is applied to the serialized aggregate instead of
  bounded structured fields.
- **Impact:** The retry intended to resolve model ambiguity may classify
  content the model did not receive and can produce an apparently confident
  result from incomplete evidence.
- **Potential solution:** Bound fields before serialization, preserve mandatory
  finding fields, guarantee valid JSON, and return
  `human_review_required` with a stable local-truncation diagnostic whenever
  content is omitted.
- **Disposition:** Confirmed and promotion-blocking.

#### HARPIA-MCP-FINDING-ALERT-001-HIGH-002 — Required acceptance coverage is incomplete

- **Source:** `reviewer-2`, `reviewer`, `qa-engineer`, and
  `mcp-specialist`.
- **File and line:** `tests/test_review_findings.py:81-154`;
  `tests/test_mcp_review_findings.py:14-47`.
- **Violated criterion:** Acceptance criterion 13.
- **Evidence:** The new tests do not cover empty inputs, malformed MCP
  records, prompt-injection content, all containment variants, transport/model/
  truncation diagnostics, deterministic alert mappings, threshold boundaries,
  or complete output serialization.
- **Cause:** Tests cover the nominal sequential path, ambiguity retry, limited
  context failure, one serialization path, and distinct option sets, but not
  the complete declared acceptance boundary.
- **Impact:** Regressions in validation, alert mapping, safety handling, and
  protocol serialization can pass the required suite.
- **Potential solution:** Add synthetic test-owned-root and injected-transport
  cases for every listed boundary, including the exact 0.75/0.20 policy.
- **Disposition:** Confirmed acceptance deviation and promotion-blocking.

#### HARPIA-MCP-FINDING-ALERT-001-HIGH-003 — Context failures do not return structured review-needed results

- **Source:** `mcp-specialist`, `qa-engineer`, `reviewer`, and
  `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:341-345`;
  `src/harpia/adapters/mcp/server.py:417-422`.
- **Violated criterion:** Acceptance criterion 11, context failures must
  normalize to stable review-needed diagnostics.
- **Evidence:** Missing or unusable task context raises
  `FindingReviewError`, which the MCP adapter converts to generic
  `ToolError("Unable to review the supplied findings")`. No structured
  `human_review_required` result, finding IDs, or stable context diagnostic is
  returned.
- **Cause:** Context loading occurs before per-finding result construction and
  uses the generic adapter error boundary.
- **Impact:** Callers cannot distinguish context unavailability from a generic
  tool failure or preserve the supplied findings in the result.
- **Potential solution:** Return a closed review-needed aggregate with
  per-finding `review_context_unavailable` diagnostics, or explicitly amend
  the protocol contract to define the generic error as the approved behavior.
- **Disposition:** Confirmed acceptance deviation and promotion-blocking.

### Medium

#### HARPIA-MCP-FINDING-ALERT-001-MED-001 — MCP finding input schema is open

- **Source:** `reviewer`, `mcp-specialist`.
- **File and line:** `src/harpia/adapters/mcp/server.py:408-410`;
  `src/harpia/adapters/mcp/contracts.py:76-81`.
- **Violated criterion:** Acceptance criterion 2, typed MCP input schema.
- **Evidence:** `findings` is annotated as `list[dict[str, object]]`; FastMCP
  exposes unrestricted finding objects without required ID/content fields.
  Runtime translator validation exists but is not discoverable through MCP
  schema.
- **Cause:** The adapter uses an open dictionary instead of an explicit typed
  finding record.
- **Impact:** Clients cannot discover the required input contract and malformed
  data reaches the application boundary before runtime validation.
- **Potential solution:** Publish a typed finding model with required ID/content
  fields and defined optional fields.
- **Disposition:** Confirmed protocol deviation; non-blocking only if the
  operator accepts the open input contract.

#### HARPIA-MCP-FINDING-ALERT-001-MED-002 — Dominant probability is calculated from selected choice

- **Source:** `mcp-specialist`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:245-250`;
  `:263-266`.
- **Violated criterion:** Acceptance criterion 8, deterministic
  0.75/0.20 policy and accurate dimension diagnostics.
- **Evidence:** `dominant_probability` is assigned from the model-selected
  choice rather than the maximum probability. A probe with selected choice
  0.2 and another option at 0.8 reported 0.2 as dominant.
- **Cause:** The implementation assumes the model-selected choice is always
  the top probability.
- **Impact:** Returned metrics do not describe the actual distribution and the
  policy can force unnecessary human review or misrepresent confidence.
- **Potential solution:** Compute the maximum and second-highest probabilities
  independently of the selected choice; add a regression test.
- **Disposition:** Confirmed correctness deviation.

#### HARPIA-MCP-FINDING-ALERT-001-MED-003 — Supplied reference aliases can lose data

- **Source:** `mcp-specialist`.
- **File and line:** `src/harpia/adapters/mcp/translator.py:291-299`.
- **Violated criterion:** Acceptance criterion 9, preserve original content
  references.
- **Evidence:** When both `references` and `content_references` are supplied,
  the translator prefers `references` and silently discards the other value.
- **Cause:** Alias normalization does not reject conflicts or merge both sets.
- **Impact:** Original evidence references can be lost before analysis.
- **Potential solution:** Reject conflicting aliases or merge and deduplicate
  both lists deterministically.
- **Disposition:** Confirmed preservation deviation.

#### HARPIA-MCP-FINDING-ALERT-001-MED-004 — Findings and sequential work are unbounded

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/adapters/mcp/server.py:408-410`;
  `src/harpia/adapters/mcp/translator.py:268-324`;
  `src/harpia/engine/use_cases/review_findings.py:313-331,356-359`.
- **Violated criterion:** No explicit acceptance criterion; related to the
  unresolved MCP decision-resource-budget backlog.
- **Evidence:** The array and each finding's content are unbounded, and an
  ambiguous finding may produce two sequential model calls.
- **Cause:** The operator approved sequential multi-finding analysis and no
  numeric count/content budget was added to the task.
- **Impact:** A caller can create unbounded latency and model-resource use.
- **Potential solution:** Define and approve count/content/call budgets, or
  explicitly accept this residual for the advisory tool.
- **Disposition:** Pending operator decision; not treated as a confirmed
  acceptance failure because the approved task intentionally permits
  sequential multi-finding calls.

### Low

#### HARPIA-MCP-FINDING-ALERT-001-LOW-001 — Empty input has no explicit contract

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:360-365`.
- **Violated criterion:** Acceptance criterion 13, empty-input coverage.
- **Evidence:** An empty findings array returns `no_suspicion_detected`, a
  vacuous neutral result; the service-failure path instead returns
  `human_review_required` with no findings.
- **Cause:** Aggregate status logic has no explicit empty-input branch.
- **Impact:** Callers may interpret absence of analyzed findings as evidence of
  no suspicion.
- **Potential solution:** Reject empty input or return an explicit
  review-needed/empty-analysis result, then test it.
- **Disposition:** Pending operator decision and coverage gap.

#### HARPIA-MCP-FINDING-ALERT-001-LOW-002 — Per-finding failure boundary is incomplete

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:313-331`.
- **Violated criterion:** Acceptance criterion 4, isolated per-finding
  operation.
- **Evidence:** `_result_for()` executes outside the per-finding `try` block.
  An unexpected result-construction exception can abort the entire batch.
- **Cause:** The exception boundary covers model calls but not final result
  construction.
- **Impact:** One unexpected finding failure can prevent results for later
  findings.
- **Potential solution:** Include result construction in the per-finding
  failure boundary and add a synthetic regression test.
- **Disposition:** Confirmed low robustness deviation.

#### HARPIA-MCP-FINDING-ALERT-001-LOW-003 — Legacy decider strictness changed without dedicated regression

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/decider/ollaya_client.py:251-259,274-277,334-338`.
- **Violated criterion:** Acceptance criterion 6, preserving existing
  `select_gates` behavior.
- **Evidence:** New validation rejects malformed extra duration/token metadata
  that older paths ignored. Valid responses remain compatible and the full
  suite passes, but the malformed-metadata compatibility behavior has no
  dedicated regression test.
- **Cause:** Shared client validation was expanded while adding diagnostics.
- **Impact:** Some malformed legacy responses may now become pending/errors
  instead of following prior behavior.
- **Potential solution:** Add a compatibility test or document and accept the
  deliberate fail-closed change.
- **Disposition:** Confirmed non-blocking compatibility observation.

#### HARPIA-MCP-FINDING-ALERT-001-LOW-004 — Output schema does not fully constrain serialized fields

- **Source:** `mcp-specialist`, `reviewer-2`.
- **File and line:** `src/harpia/adapters/mcp/server.py:167-170,195-201,212-225`.
- **Violated criterion:** Acceptance criterion 12, complete closed output
  contract.
- **Evidence:** `probabilities` is an unconstrained object and `timings` is
  serialized but omitted from the result item's required fields.
- **Cause:** Schema properties and serializer were not kept fully aligned.
- **Impact:** Clients receive a less precise contract than the result actually
  emits.
- **Potential solution:** Constrain probability values to numbers and require
  `timings` when the serializer always emits it.
- **Disposition:** Confirmed non-blocking protocol deviation.

#### HARPIA-MCP-FINDING-ALERT-001-LOW-005 — Required boundary tests are incomplete

- **Source:** `reviewer`, `qa-engineer`, `mcp-specialist`.
- **File and line:** `tests/test_review_findings.py:81-154`;
  `tests/test_mcp_review_findings.py:14-47`.
- **Violated criterion:** Acceptance criterion 13.
- **Evidence:** No focused tests cover all malformed adapter inputs, prompt
  injection, expanded alert mappings, complete diagnostics, or complete
  serialization. This overlaps with High-002 and is not an additional runtime
  defect.
- **Cause:** Test additions stopped at nominal, retry, context, and partial
  serialization paths.
- **Impact:** The listed boundaries remain regression-prone.
- **Potential solution:** Resolve under High-002; do not duplicate the work.
- **Disposition:** Duplicate of High-002; retained as corroborating evidence,
  not a separate correction item.

### Informational

#### HARPIA-MCP-FINDING-ALERT-001-INFO-001 — Unused `ChoiceOptions` alias

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/decider/service.py:11`.
- **Violated criterion:** None.
- **Evidence:** The alias is declared but signatures repeat the union inline.
- **Cause:** Refactoring residue.
- **Impact:** No runtime impact; minor maintainability noise.
- **Potential solution:** Remove the unused alias or use it consistently.
- **Disposition:** Informational, out of correction scope.

#### HARPIA-MCP-FINDING-ALERT-001-INFO-002 — Character-based context approximation

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:184-185`.
- **Violated criterion:** None independently; folded into High-001.
- **Evidence:** 11,800 characters do not guarantee approximately 3,000 tokens
  across models, languages, or code-heavy inputs.
- **Cause:** No tokenizer-backed budget is used.
- **Impact:** Actual input tokens may vary from the intended approximation.
- **Potential solution:** Resolve with the structured field budget and
  diagnostics under High-001.
- **Disposition:** Duplicate/related observation; no separate correction item.

#### HARPIA-MCP-FINDING-ALERT-001-INFO-003 — Path read has a check/use race

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/tasks/review_sources.py:49-57`.
- **Violated criterion:** None newly introduced.
- **Evidence:** Symlink/regular-file checks precede `read_text()` and are not
  descriptor-relative.
- **Cause:** Existing path-based read boundary.
- **Impact:** Matches the repository's accepted generic path-TOCTOU residual.
- **Potential solution:** Address only in a separately authorized security
  correction.
- **Disposition:** Accepted existing residual; out of scope.

#### HARPIA-MCP-FINDING-ALERT-001-INFO-004 — Directory is not registry-authenticated

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/tasks/review_sources.py:39-81`.
- **Violated criterion:** None; the approved design explicitly uses a supplied
  filesystem directory for local context.
- **Evidence:** The tool reads the fixed task path from the supplied directory
  without the project-origin registry check used by `decide_stack`.
- **Cause:** Filesystem-backed finding analysis was intentionally approved.
- **Impact:** Broader read scope than sibling project-aware tools, while still
  fixed-path, symlink-checked, read-only behavior.
- **Potential solution:** Add origin authentication only if the operator
  changes the approved filesystem contract.
- **Disposition:** Rejected as an out-of-scope deviation under the approved
  design.

### Consolidated disposition

Confirmed promotion-blocking findings: `HIGH-001`, `HIGH-002`, and `HIGH-003`.
Confirmed non-blocking findings: `MED-001`, `MED-002`, `MED-003`,
`LOW-002`, `LOW-003`, and `LOW-004`. Pending operator decisions:
`MED-004` and `LOW-001`. Informational observations are recorded above.
No finding has been corrected automatically, and no promotion decision has
been made.

### Operator disposition checkpoint

- The operator rejected rigid per-field finding schemas as a compatibility
  requirement. Findings are agent-authored and may omit fields or use variant
  names; the boundary must remain flexible while preserving the original
  record. `MED-001` is therefore treated as an approved contract override,
  not as a requirement to add a closed per-field input schema.
- The operator accepted sequential per-finding calls without a hard global
  findings-count cap. Latency is an accepted operational trade-off, and an
  overlong individual finding must fall back to structured
  `human_review_required` rather than fail opaquely.
- The operator confirmed that the model context is locally delimited and does
  not include the entire task by default. A tokenizer framework or broad
  resource-budget subsystem is not authorized by this decision.
- These decisions do not authorize implementation correction yet. The
  promotion-blocking findings remain pending a corrective-cycle decision.

### Corrective-cycle disposition

- On 2026-12-05 the operator authorized a corrective cycle for the selected
  findings, grouped into logical implementation axes.
- This task is deprecated without rewriting its prior reports or verification
  evidence.
- Replacement task: `.harpia/tasks/current.md`.
- The operator accepted the following correction scope:
  `HIGH-001`, `HIGH-002`, `HIGH-003`, `MED-002`, `MED-003`, `LOW-002`, and
  `LOW-004`.
- The operator explicitly rejected rigid per-field input typing as a product
  requirement. Flexible finding normalization is an approved override and is
  not treated as a correction of the open-schema reviewer observation.
- `MED-004` and `LOW-003` remain accepted residuals and are preserved as
  explicit non-goals in the replacement task.

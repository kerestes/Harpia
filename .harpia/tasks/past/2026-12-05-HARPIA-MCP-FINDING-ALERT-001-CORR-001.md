---
signature_version: 2
task_id: HARPIA-MCP-FINDING-ALERT-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-05'
module: mcp-review
objective: Correct the selected finding-alert defects through bounded input normalization,
  safe context fallback, confidence calculation, MCP serialization, and focused TDD.
scope_summary: Correct selected findings from HARPIA-MCP-FINDING-ALERT-001 by logical
  axes without adding rigid finding schemas, global call limits, tokenizer infrastructure,
  or unrelated governance behavior.
keywords:
- alert
- corrective
- finding
- mcp
- ollaya
- review
origin_task: .harpia/tasks/past/2026-12-05-HARPIA-MCP-FINDING-ALERT-001.md
replacement_task: .harpia/tasks/past/2026-12-06-HARPIA-MCP-FINDING-ALERT-001-CORR-002.md
accepted_findings:
- harpia-mcp-finding-alert-001-high-001
- harpia-mcp-finding-alert-001-high-002
- harpia-mcp-finding-alert-001-high-003
- harpia-mcp-finding-alert-001-low-002
- harpia-mcp-finding-alert-001-low-004
- harpia-mcp-finding-alert-001-med-002
- harpia-mcp-finding-alert-001-med-003
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# Corrective task: Finding-alert logical axes

## Lifecycle events

```yaml
events:
  - event: corrective_cycle_authorized
    date: '2026-12-05'
    summary: The operator authorized a correction cycle after reviewing the complete consolidated deviation report.
    origin_task: .harpia/tasks/past/2026-12-05-HARPIA-MCP-FINDING-ALERT-001.md
    accepted_findings:
      - harpia-mcp-finding-alert-001-high-001
      - harpia-mcp-finding-alert-001-high-002
      - harpia-mcp-finding-alert-001-high-003
      - harpia-mcp-finding-alert-001-low-002
      - harpia-mcp-finding-alert-001-low-004
      - harpia-mcp-finding-alert-001-med-002
      - harpia-mcp-finding-alert-001-med-003
  - event: operator_override
    date: '2026-12-05'
    summary: Keep the finding input flexible because agent-authored findings may omit fields or use variant names.
    scope: Do not replace the open finding record with a rigid per-field MCP schema.
    skipped_validation:
      - strict per-field MCP schema validation
    evidence_status: explicitly overridden by the operator; no skipped validation is treated as passed
```

## Status and authorization

- Status: active.
- Type: corrective.
- Authorization: The operator authorized this correction cycle on 2026-12-05
  after reviewing all independent and gate findings.
- Origin task: `.harpia/tasks/past/2026-12-05-HARPIA-MCP-FINDING-ALERT-001.md`.
- Replacement task: none.

## Objective

Correct the selected finding-alert defects in focused logical axes while
preserving the approved advisory model: findings are analyzed sequentially,
model uncertainty falls back to human review, and no project mutation or
automatic governance action occurs.

## Logical axes

### Axis 1 — Flexible finding normalization and preservation

Addresses `MED-003` and the operator-approved input-flexibility override.

- Keep the MCP finding record open to optional and variant agent-authored
  fields.
- Do not require every semantic field to exist.
- Preserve the original finding record and references.
- Merge compatible reference aliases deterministically without data loss.
- Do not introduce a rigid per-field input schema.

### Axis 2 — Safe context construction and human fallback

Addresses `HIGH-001`, `HIGH-003`, and `LOW-002`.

- Keep task context locally delimited; do not send the entire task by default.
- Never cut serialized JSON arbitrarily.
- Detect an overlong finding/context before model submission.
- Return a structured per-finding `human_review_required` diagnostic such as
  `finding_too_long` or `review_context_unavailable`.
- Preserve sequential per-finding isolation even when one finding fails.

The accepted residual `MED-004` remains preserved: there is no global findings
count cap. The correction only adds safe per-finding fallback behavior.

### Axis 3 — Confidence calculation and decider compatibility

Addresses `MED-002`.

- Compute dominant probability as the maximum probability in the distribution.
- Compute the margin from the two highest probabilities.
- Preserve the approved `0.75` dominant-probability and `0.20` margin policy.
- Preserve existing valid `select_gates` and decision behavior.

The accepted residual `LOW-003` remains a non-goal: no broad rollback of the
shared client's deliberate fail-closed metadata validation is authorized.

### Axis 4 — MCP result contract and focused TDD

Addresses `HIGH-002` and `LOW-004`.

- Add only focused tests for the corrected boundaries.
- Cover structured context/finding fallback, flexible inputs, reference
  preservation, confidence boundaries, sequential isolation, prompt-injection
  data, alert mapping, and complete result serialization.
- Align output schema types and required fields with the serializer.
- Do not create an exhaustive model-quality benchmark or real-endpoint test
  dependency.

## Scope and non-goals

### Included

- Correct only the four logical axes above.
- Use test-first development for each axis.
- Preserve the existing MCP tool name and sequential array contract.
- Keep all automatic correction, promotion, task writing, source writing, and
  reviewer launching disabled.

### Excluded

- Rigid per-field finding schemas or rejection of missing optional fields.
- A global findings-count limit or tokenizer/resource-budget subsystem.
- Pairwise duplicate/root-cause/severity analysis.
- Registry authentication for the approved filesystem directory.
- The accepted TOCTOU residual in path-based reads.
- Broad changes to `select_gates`, `decide_stack`, or unrelated Ollaya behavior.
- Removal of the accepted `LOW-003` fail-closed compatibility behavior.
- Changes to `.opencode/**`, native harness files, context files, or unrelated
  task history.

## Permitted files

### Implementation

- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/decider/ollaya_client.py`
- `src/harpia/decider/service.py`
- `src/harpia/engine/use_cases/review_findings.py`
- `src/harpia/tasks/review_sources.py`

### Tests

- `tests/test_review_findings.py`
- `tests/test_mcp_review_findings.py`
- `tests/test_ollaya_decider.py`
- `tests/test_mcp_server.py`

## Acceptance criteria

- [ ] Agent-authored finding objects with missing optional fields or variant
  field names are accepted without a rigid per-field MCP schema.
- [ ] Original finding content and all supplied references are preserved.
- [ ] Conflicting reference aliases are merged or rejected deterministically;
  neither is silently discarded.
- [ ] Oversized finding/context input never produces invalid JSON or silent
  truncation and returns structured `human_review_required`.
- [ ] Missing, malformed, or unreadable task context returns structured
  review-needed diagnostics for supplied findings without leaking paths or
  payloads.
- [ ] One failed finding does not abort results for later findings.
- [ ] Dominant probability and top-two margin are calculated from the actual
  probability distribution.
- [ ] Existing valid `select_gates` and decider tests remain passing.
- [ ] Focused tests cover the corrected axes, including injection text,
  malformed/empty boundary behavior as defined by the implementation, alert
  mappings, threshold boundaries, and complete serialization.
- [ ] The output schema matches the serialized result fields and remains
  protocol-safe.
- [ ] No project, task, registry, configuration, source, reviewer, or
  promotion side effect is introduced.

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

Tests must use synthetic data, injected transports, and test-owned temporary
roots. The live Ollaya endpoint remains supplemental evidence only.

## Optional gate selection

- Available gate IDs: `qa-engineer`, `security-reviewer`, `mcp-specialist`.
- Ollaya gate answers: not requested.
- Suggested gates: `qa-engineer`, `mcp-specialist`.
- Operator confirmation: authorized.
- `security-reviewer` remains unselected.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Optional gates: `qa-engineer`, `mcp-specialist`.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. The four axes overlap the same MCP, decider, engine, and test
files and must be implemented as one correction cycle.

## Risks and accepted residuals

- Model classification quality remains advisory and endpoint-dependent.
- No global findings-count cap is introduced; sequential latency remains an
  accepted residual.
- The shared decider's deliberate fail-closed metadata strictness remains.
- Existing path check/use race remains accepted and outside this correction.

## Completion evidence

- `.venv/bin/pytest tests/test_review_findings.py tests/test_mcp_review_findings.py tests/test_ollaya_decider.py tests/test_mcp_server.py` -> exit 0, 31 passed.
- `.venv/bin/pytest` -> exit 0, 594 passed.
- `.venv/bin/ruff check src tests` -> exit 0, no issues found in 79 source files.
- `.venv/bin/mypy` -> exit 0.
- `git diff --check` -> exit 0.
- No warnings or environment limitations were reported by these commands.
- `mcp-specialist`, `qa-engineer`, `reviewer`, and `reviewer-2` completed
  independent correction-cycle reviews.
- Reviewer reports reran the same verification evidence. No live Ollaya call
  or external MCP interoperability run was performed.
- Independent correction reviews, selected gates, context handoff, and
  promotion remain pending.

## Deviation report and operator disposition

### Review evidence and limitations

- The selected gates reported no new blocking QA or MCP findings.
- `reviewer` reported two Medium findings.
- `reviewer-2` reported one Medium and five Low findings plus Informational
  observations.
- Initial reports remained isolated.
- The cumulative working tree still contains origin implementation changes in
  `engine/dispatcher.py` and `engine/requests.py`; Git cannot attribute those
  changes separately from the uncommitted origin task. No out-of-scope
  corrective edit was confirmed from that fact alone.
- The installed/live MCP catalog was not used to verify a running server
  containing the new tool; in-memory FastMCP and schema probes passed.

### Critical

None confirmed.

### High

None confirmed. The three origin High findings are corrected within the
declared corrective axes.

### Medium

#### HARPIA-MCP-FINDING-ALERT-001-CORR-MED-001 — Original optional finding fields are not returned

- **Source:** `reviewer`.
- **File and line:** `src/harpia/engine/requests.py:168-185`;
  `src/harpia/engine/use_cases/review_findings.py:139-153,312-333`;
  `src/harpia/adapters/mcp/translator.py:364-408`.
- **Violated criterion:** Axis 1 and acceptance criterion requiring original
  finding preservation.
- **Evidence:** Optional fields such as `severity`, `evidence`, and `source`
  are preserved internally and sent to the model, but the result returns only
  `original_content` and `content_references`.
- **Cause:** The result model defines preservation as content and references,
  not the complete normalized original record.
- **Impact:** A caller cannot reconstruct all agent-authored fields after
  analysis.
- **Potential solution:** Add a JSON-safe `original_record` result field and
  closed output-schema entry, or explicitly narrow Axis 1 to content and
  references.
- **Disposition:** Open; not an accepted residual.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-MED-002 — Failure and populated-serialization coverage remains incomplete

- **Source:** `reviewer`.
- **File and line:** `tests/test_review_findings.py:158-186,326-364`;
  `tests/test_mcp_review_findings.py:15-65`.
- **Violated criterion:** Axis 4 focused TDD and complete serialization.
- **Evidence:** Tests do not exercise review-level transport failure, model
  mismatch, malformed/truncated responses, or a populated result containing
  dimensions, alerts, timings, latency, model, and token usage.
- **Cause:** The new tests focus on local fallback and policy behavior; the MCP
  serialization fixture is minimal.
- **Impact:** Diagnostic normalization and populated protocol serialization can
  regress without a focused failure.
- **Potential solution:** Add injected-client failure cases and one populated
  end-to-end in-memory MCP serialization test.
- **Disposition:** Open acceptance-coverage deviation.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-MED-003 — Degenerate probability distributions can appear confident

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:268-275`;
  `src/harpia/decider/ollaya_client.py:101-109`.
- **Violated criterion:** Axis 3 top-two margin policy.
- **Evidence:** A one-entry distribution such as `{"aligned": 0.8}` gets
  `margin=0.8` because the missing runner-up defaults to zero.
- **Cause:** No guard requires two valid probability entries.
- **Impact:** A malformed or degenerate model response can produce a confident
  alert or no-suspicion result instead of human review.
- **Potential solution:** Treat distributions with fewer than two valid entries
  as ambiguous and return `human_review_required`.
- **Disposition:** Confirmed edge-case deviation; operator disposition required.

### Low

#### HARPIA-MCP-FINDING-ALERT-001-CORR-LOW-001 — Malformed answer shape can lack a diagnostic

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:241-244,378-389`.
- **Violated criterion:** Stable diagnostics for malformed model outcomes.
- **Evidence:** An answer-set shape mismatch can result in
  `human_review_required` with empty diagnostics.
- **Cause:** Shape mismatch is treated as ambiguity and the final retry result
  does not add a diagnostic.
- **Impact:** The caller knows review is required but not why.
- **Potential solution:** Add a stable `ollaya_malformed_response` or
  `review_ambiguous` diagnostic.
- **Disposition:** Low residual; operator decision required.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-LOW-002 — Expanded retry is practically narrow

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:111-114`;
  `src/harpia/tasks/review_sources.py:35-39`.
- **Violated criterion:** None beyond the approximate expanded-context
  contract.
- **Evidence:** Expanded task JSON is subject to a 5,000-character structured
  context budget; larger bodies fall back to human review.
- **Cause:** The implementation prioritizes bounded context over full task
  expansion.
- **Impact:** Some ambiguous findings receive no second model attempt.
- **Potential solution:** Explicitly accept the narrow fallback behavior or
  define a separate bounded excerpt policy.
- **Disposition:** Accepted residual candidate; no blocking correctness defect
  established.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-LOW-003 — Translation remains batch-atomic for core-malformed records

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/adapters/mcp/translator.py:320-336`.
- **Violated criterion:** Tension with sequential isolation at the adapter
  boundary.
- **Evidence:** A record without a recognized core content alias rejects the
  entire input array before per-finding analysis begins.
- **Cause:** Core record validation occurs before construction of the typed
  request.
- **Impact:** Later valid findings are not analyzed when one record is
  malformed.
- **Potential solution:** Define per-record fallback IDs/content or explicitly
  preserve batch-atomic input validation.
- **Disposition:** Accepted implementation-defined boundary for this cycle;
  no correction authorized.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-LOW-004 — Cumulative file attribution remains ambiguous

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/dispatcher.py`,
  `src/harpia/engine/requests.py`; corrective whitelist at lines 150-165.
- **Violated criterion:** None confirmed.
- **Evidence:** These files are modified in the cumulative working tree but
  were already part of the origin implementation and are needed for routing.
- **Cause:** The origin and corrective tasks share one uncommitted changeset.
- **Impact:** Review attribution is less precise.
- **Potential solution:** Use a clean baseline or separate commit/worktree in a
  future cycle.
- **Disposition:** Environment/attribution limitation; no corrective defect
  confirmed.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-LOW-005 — Populated serialization lacks regression coverage

- **Source:** `reviewer-2`.
- **File and line:** `tests/test_mcp_review_findings.py:15-52`.
- **Violated criterion:** Axis 4 complete serialization coverage.
- **Evidence:** The MCP test serializes empty dimensions and metadata; it does
  not drive populated alerts, dimensions, timings, latency, model, and token
  usage through the public tool.
- **Cause:** The fixture verifies shape but not a populated result.
- **Impact:** A populated wire-contract regression could pass.
- **Potential solution:** Add one populated in-memory MCP round-trip test.
- **Disposition:** Corroborates `CORR-MED-002`; not a separate correction item.

### Informational

#### HARPIA-MCP-FINDING-ALERT-001-CORR-INFO-001 — Dead `FindingReviewError`

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:164`.
- **Violated criterion:** None.
- **Evidence:** The exception class is declared but no longer raised or
  referenced after structured context fallback.
- **Cause:** Residue from the previous error path.
- **Impact:** No runtime impact.
- **Potential solution:** Remove it in a cleanup pass.
- **Disposition:** Informational, out of scope.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-INFO-002 — Completion evidence wording

- **Source:** `reviewer-2`.
- **File and line:** `.harpia/tasks/current.md:250`.
- **Violated criterion:** None.
- **Evidence:** The wording associates “no issues found in 79 source files” with
  Ruff, while that wording is from mypy; both commands passed.
- **Cause:** Cosmetic recording imprecision.
- **Impact:** No implementation impact.
- **Potential solution:** Correct the task evidence wording.
- **Disposition:** Informational.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-INFO-003 — Boolean token metadata through injected clients

- **Source:** `src/harpia/engine/use_cases/review_findings.py:303-311`.
- **Violated criterion:** None in production Ollaya path.
- **Evidence:** `isinstance(True, int)` can admit boolean token values from an
  injected client, although the real client rejects booleans.
- **Cause:** Generic integer check.
- **Impact:** Only synthetic collaborator output can expose this.
- **Potential solution:** Reject booleans at the result boundary.
- **Disposition:** Informational hardening.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-INFO-004 — Preservation flag is constant

- **Source:** `src/harpia/engine/use_cases/review_findings.py:159,418`.
- **Violated criterion:** None.
- **Evidence:** `original_findings_preserved` is always `True`.
- **Cause:** The current contract guarantees preservation for every returned
  result path.
- **Impact:** The flag is not discriminating.
- **Potential solution:** Keep as a contract invariant or remove in a future
  schema revision.
- **Disposition:** Informational.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-INFO-005 — Case-variant core aliases are not recognized

- **Source:** `src/harpia/adapters/mcp/translator.py:316-330`.
- **Violated criterion:** None; the approved alias set is case-sensitive.
- **Evidence:** `ID` or `Content` are preserved as ordinary fields and do not
  satisfy the core aliases.
- **Cause:** Alias normalization is explicit rather than case-insensitive.
- **Impact:** Some agent-authored records with capitalization differences are
  rejected as core-malformed.
- **Potential solution:** Add case-insensitive aliases only if the operator
  broadens the flexible-input contract.
- **Disposition:** Informational, outside this correction scope.

### Consolidated correction disposition

The origin High findings remain corrected and no new High was confirmed.
Open Medium findings are `CORR-MED-001`, `CORR-MED-002`, and
`CORR-MED-003`. QA and MCP reported no blocking findings. Low and
Informational items are recorded with accepted, duplicate, environment, or
out-of-scope dispositions above.

No promotion decision has been made. The context-reviewer has not been
launched.

### Corrective-cycle disposition

- On 2026-12-06 the operator authorized a new correction cycle for
  `CORR-MED-003` and `CORR-LOW-003`.
- This task is deprecated without rewriting its prior reports or verification
  evidence.
- Replacement task: `.harpia/tasks/current.md`.
- The operator explicitly decided that a finding without an ID must be
  processed in its original array position and must not receive an artificial
  identifier.

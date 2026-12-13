---
signature_version: 2
task_id: HARPIA-MCP-FINDING-ALERT-001-CORR-002
kind: corrective
status: promoted
date: '2026-12-06'
module: mcp-review
objective: Correct no-ID finding position handling and degenerate probability fallback
  without changing the approved advisory contract.
scope_summary: Preserve array position for findings without IDs, isolate malformed
  records, and require two probabilities for confident alert classification.
keywords:
- alert
- corrective
- finding
- mcp
- position
- review
origin_task: .harpia/tasks/past/2026-12-05-HARPIA-MCP-FINDING-ALERT-001-CORR-001.md
replacement_task: null
accepted_findings:
- harpia-mcp-finding-alert-001-corr-low-003
- harpia-mcp-finding-alert-001-corr-med-003
result_summary: Corrected position-preserving no-ID fallback and degenerate probability
  handling; promoted with accepted Low and Informational residuals.
verification_summary: Focused 19 tests, related 15 tests, full 597-test suite, Ruff,
  mypy, git diff check, independent reviews, QA, MCP gate, and final context handoff
  passed.
source_path: .harpia/tasks/current.md
---

# Corrective task: Finding position and probability fallback

## Lifecycle events

```yaml
events:
  - event: corrective_cycle_authorized
    date: '2026-12-06'
    summary: The operator authorized a focused correction cycle for no-ID finding position handling and degenerate probability fallback.
    origin_task: .harpia/tasks/past/2026-12-06-HARPIA-MCP-FINDING-ALERT-001-CORR-001.md
    accepted_findings:
      - harpia-mcp-finding-alert-001-corr-low-003
      - harpia-mcp-finding-alert-001-corr-med-003
  - event: operator_override
    date: '2026-12-06'
    summary: Findings without IDs must retain their input array position and must not receive generated IDs.
    scope: Flexible finding normalization and per-record fallback.
    skipped_validation:
      - artificial-ID generation
    evidence_status: explicitly overridden by the operator; no skipped validation is treated as passed
```

## Status and authorization

- Status: active.
- Type: corrective.
- Authorization: The operator authorized this correction cycle on 2026-12-06.
- Origin task: `.harpia/tasks/past/2026-12-06-HARPIA-MCP-FINDING-ALERT-001-CORR-001.md`.
- Replacement task: none.

## Objective

Ensure every input array position receives an inspectable result, including
findings without IDs, and prevent degenerate model probability distributions
from producing confident alert or neutral classifications.

## Logical axes

### Axis 1 — Position-preserving finding normalization

Addresses `CORR-LOW-003` and the operator override.

- Process every array item independently.
- Preserve a supplied ID when present.
- For a missing ID, return `finding_id: null` and the original array position.
- Never generate an artificial finding ID.
- A malformed item must produce a per-position
  `human_review_required` result and must not abort later items.
- Preserve the approved flexible, open finding input contract.

### Axis 2 — Degenerate probability fallback

Addresses `CORR-MED-003`.

- Require at least two valid probability entries before calculating a margin.
- Treat a distribution with fewer than two entries as
  `human_review_required`.
- Preserve the existing maximum-probability and top-two-margin calculation for
  valid distributions.
- Preserve the `0.75` dominant-probability and `0.20` margin policy.

### Axis 3 — Focused TDD and protocol contract

- Add tests for no-ID position preservation, malformed-item isolation,
  nullable IDs, degenerate distributions, and populated MCP serialization.
- Keep output fields closed and explicit.
- Preserve sequential calls, no global findings-count cap, and all automatic
  action flags as false.

## Scope and non-goals

### Included

- Change the typed internal finding/result contract to represent nullable IDs
  and original positions.
- Change MCP output serialization/schema for nullable IDs and positions.
- Add per-item fallback without introducing artificial IDs.
- Add the degenerate-distribution guard and focused regression tests.

### Excluded

- Rigid per-field finding schemas.
- Global findings-count limits or tokenizer infrastructure.
- Returning every arbitrary optional input field in the output.
- Pairwise duplicate/root-cause/severity analysis.
- Changes to accepted `LOW-003` decider metadata strictness, TOCTOU
  behavior, directory registry authentication, or the prior correction's
  accepted coverage residuals.
- Changes to `.opencode/**`, native harness files, context files, or unrelated
  task history.

## Permitted files

### Implementation

- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/use_cases/review_findings.py`

### Tests

- `tests/test_review_findings.py`
- `tests/test_mcp_review_findings.py`

## Acceptance criteria

- [ ] Findings with IDs preserve those IDs.
- [ ] Findings without IDs return `finding_id: null` and their original input
  array position; no artificial ID is generated.
- [ ] Every array item produces a result or a sanitized per-position
  `human_review_required` fallback.
- [ ] A malformed item does not prevent later valid items from being analyzed.
- [ ] Output schema declares nullable `finding_id` and required position.
- [ ] Probability distributions with fewer than two valid entries require
  human review and cannot produce a confident alert or neutral status.
- [ ] Valid distributions continue to use maximum probability and top-two
  margin with the approved thresholds.
- [ ] Focused tests cover all correction behavior and populated MCP
  serialization.
- [ ] No project, task, registry, configuration, source, reviewer, or
  promotion side effect is introduced.

## Verification

Focused tests:

```bash
.venv/bin/pytest tests/test_review_findings.py tests/test_mcp_review_findings.py
```

Related and full tests:

```bash
.venv/bin/pytest tests/test_ollaya_decider.py tests/test_mcp_server.py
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

Not parallelized. The correction shares the MCP request/result and finding
review contracts.

## Risks and accepted residuals

- Findings without IDs are less convenient to reference, so position is the
  authoritative identity within the response.
- Model output remains advisory and endpoint-dependent.
- No global findings-count cap is introduced.

## Completion evidence

- `.venv/bin/pytest tests/test_review_findings.py tests/test_mcp_review_findings.py` -> exit 0, 19 passed.
- `.venv/bin/pytest tests/test_ollaya_decider.py tests/test_mcp_server.py` -> exit 0, 15 passed.
- `.venv/bin/pytest` -> exit 0, 597 passed.
- `.venv/bin/ruff check src tests` -> exit 0, no issues found in 79 source files.
- `.venv/bin/mypy` -> exit 0.
- `git diff --check` -> exit 0.
- No warnings or environment limitations were reported by these commands.
- `reviewer`, `reviewer-2`, `qa-engineer`, and `mcp-specialist` completed
  independent correction-cycle reviews.
- No live Ollaya call or external MCP interoperability run was performed.
- Independent correction reviews, selected gates, context handoff, and
  promotion remain pending.

## Deviation report and operator disposition

### Review evidence

- `reviewer`: no Critical, High, Medium, Low, or Informational findings.
- `qa-engineer`: no applicable QA findings.
- `mcp-specialist`: no Critical, High, or Medium findings; one inherited Low
  residual and one Informational observation.
- `reviewer-2`: three Low findings and five Informational observations.
- All reports independently reran the declared verification commands.
- The cumulative working tree still contains origin and prior-correction
  changes outside this task's narrow whitelist; no new position/nullable-ID/
  degenerate-probability attribution was confirmed in those files.

### Critical

None confirmed.

### High

None confirmed.

### Medium

None confirmed.

### Low

#### HARPIA-MCP-FINDING-ALERT-001-CORR-002-LOW-001 — Null ID aliases with a real ID are rejected

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/adapters/mcp/translator.py:269-278,348-353,389-390`.
- **Violated criterion:** Nullable ID and position-preserving finding
  normalization.
- **Evidence:** Records containing `id: "F-1"` and `finding_id: null` are
  treated as conflicting aliases and receive `finding_malformed`, despite a
  valid ID being present.
- **Cause:** Alias conflict detection treats null as a conflicting value rather
  than as an absent alias.
- **Impact:** A valid finding may fall back to human review unnecessarily.
- **Potential solution:** Treat null aliases as absent before conflict
  detection.
- **Disposition:** Low residual; operator may accept it.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-002-LOW-002 — Blank and null IDs differ

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/adapters/mcp/translator.py:350-353`;
  `:304-311`.
- **Violated criterion:** No-ID normalization consistency.
- **Evidence:** `id: null` proceeds as an unidentified finding, while `id: ""`
  becomes `finding_malformed`.
- **Cause:** Blank strings are classified as invalid rather than absent.
- **Impact:** Two equivalent “no ID” representations produce different
  statuses.
- **Potential solution:** Normalize blank IDs to missing IDs.
- **Disposition:** Low residual; operator may accept it.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-002-LOW-003 — Nullable-ID schema lacks direct assertion

- **Source:** `reviewer-2`.
- **File and line:** `tests/test_mcp_review_findings.py:54-63`.
- **Violated criterion:** Output schema contract coverage.
- **Evidence:** Tests do not directly assert nullable `finding_id` and required
  `position`, although runtime schema probes and populated serialization pass.
- **Cause:** Existing schema test asserts only selected fields.
- **Impact:** A schema regression could evade the focused test.
- **Potential solution:** Add direct assertions for nullable ID and required
  position.
- **Disposition:** Low coverage residual.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-002-LOW-004 — Inherited malformed-response diagnostic gap

- **Source:** `mcp-specialist`, `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:242-245,386-397`.
- **Violated criterion:** Prior correction's diagnostic boundary.
- **Evidence:** A shape-mismatched model response can remain
  `human_review_required` with empty diagnostics after the retry.
- **Cause:** The ambiguous flag is discarded after the second response.
- **Impact:** The caller cannot distinguish malformed shape from ordinary
  ambiguity.
- **Potential solution:** Add a stable malformed/ambiguous diagnostic.
- **Disposition:** Accepted inherited residual; outside this correction task.

### Informational

#### HARPIA-MCP-FINDING-ALERT-001-CORR-002-INFO-001 — Choice does not have to equal argmax

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:266,272-276,295`.
- **Evidence:** Confidence uses the distribution maximum while alert mapping
  uses the selected `choice`.
- **Impact:** A contradictory model response can produce a status based on the
  selected label rather than the argmax label.
- **Disposition:** Approved inherited boundary; not introduced by this task.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-002-INFO-002 — Dead margin fallback branch

- **Source:** `review_findings.py:274`.
- **Evidence:** The `len(ordered) == 1` fallback is unreachable after the
  degenerate-distribution guard.
- **Disposition:** Informational cleanup.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-002-INFO-003 — Position defaults to zero in internal constructors

- **Source:** `src/harpia/engine/requests.py:174`;
  `src/harpia/engine/use_cases/review_findings.py:153`.
- **Evidence:** Test helpers can omit position and receive the default `0`;
  production translator paths always set the real position.
- **Disposition:** Informational test/helper hardening.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-002-INFO-004 — Degenerate responses reuse inherited empty diagnostics

- **Source:** `review_findings.py:392`.
- **Evidence:** A second degenerate response can result in human review with no
  explicit diagnostic.
- **Disposition:** Same accepted residual as `CORR-LOW-004`.

#### HARPIA-MCP-FINDING-ALERT-001-CORR-002-INFO-005 — Completion evidence wording

- **Source:** `.harpia/tasks/current.md`.
- **Evidence:** The phrase “no issues found in 79 source files” belongs to
  mypy output rather than Ruff output.
- **Disposition:** Cosmetic task-record cleanup.

### Consolidated disposition

Both accepted correction findings are verified as corrected:

- `CORR-LOW-003`: per-position malformed-item isolation and nullable IDs.
- `CORR-MED-003`: degenerate probability distributions require human review.

No Critical, High, or Medium finding remains open. The remaining Low and
Informational items are residuals, coverage improvements, or inherited
out-of-scope observations.

### Operator promotion approval

- On 2026-12-06 the operator approved promotion of this correction with the
  Low and Informational residuals listed above accepted.
- The approval does not describe any residual as corrected.
- The final `context-reviewer` handoff completed and updated only the
  approved `.harpia/context/**` files.

### Final promotion record

- Date: 2026-12-06.
- Status: promoted.
- Context reviewer: completed the final handoff.
- Context files updated:
  `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and
  `.harpia/context/decisions.md`.
- `.harpia/context/index.md` was unchanged.
- Architect context-diff review: approved. The context accurately records the
  read-only advisory tool, flexible input contract, position-preserving
  findings, structured fallbacks, confidence policy, test evidence, and
  accepted residuals.
- Final verification:
  - Focused tests — exit 0; 19 passed.
  - Related tests — exit 0; 15 passed.
  - Full suite — exit 0; 597 passed.
  - Ruff — exit 0.
  - Mypy — exit 0.
  - `git diff --check` — exit 0.
- Promotion disposition: operator approved promotion with accepted Low and
  Informational residuals; no additional corrective cycle was started.

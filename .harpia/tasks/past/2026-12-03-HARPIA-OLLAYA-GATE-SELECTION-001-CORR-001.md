---
signature_version: 2
task_id: HARPIA-OLLAYA-GATE-SELECTION-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-03'
module: task governance and MCP
objective: Correct the seven accepted High, Medium, and Low findings from the Ollaya
  gate-selection review.
scope_summary: Reconcile automatic-launch workflow instructions; align and safely
  parse task-header validation; reject invalid gate inputs; map Ollaya setup failures
  to manual pending; add deterministic failure and definite-selection tests.
keywords:
- corrective
- gate-selection
- mcp
- ollaya
- tests
- validation
origin_task: .harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001.md
replacement_task: null
accepted_findings:
- harpia-gate-high-001
- harpia-gate-low-001
- harpia-gate-med-001
- harpia-gate-med-002
- harpia-gate-med-003
- harpia-gate-med-004
- harpia-gate-med-005
result_summary: Implemented Ollaya-assisted optional gate selection and corrective
  changes. Promoted with six unresolved findings accepted as residual risks; none
  are described as corrected.
verification_summary: 'Focused tests: 35 passed; full suite: 331 passed; Ruff passed;
  mypy: 79 source files passed; git diff --check passed. Reviewer-2 independently
  reran all five checks; QA and MCP reran their focused checks. Context review updated
  four context files; architect reviewed the context diff. No live Ollaya call was
  made.'
source_path: .harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001.md
---

# Task: Correct Ollaya gate-selection review findings

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator requested an automatic corrective cycle on 2026-12-03 for all seven confirmed High, Medium, and Low findings from the origin task.
- Origin task: `.harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001.md`
- Replacement task: none
- Accepted findings: `HARPIA-GATE-HIGH-001`, `HARPIA-GATE-MED-001`,
  `HARPIA-GATE-MED-002`, `HARPIA-GATE-MED-003`, `HARPIA-GATE-MED-004`,
  `HARPIA-GATE-MED-005`, and `HARPIA-GATE-LOW-001`.

## Objective

Correct only the seven accepted findings from the original Ollaya gate-selection task. Reconcile automatic cycle-launch instructions, make current-task header parsing and validation agree with the signer contract, prevent invalid available-gate input from silently becoming a successful empty selection, map Ollaya setup failures to manual pending, and add deterministic tests for the accepted behavior and missing branches.

## Context and approved decisions

- The original task, fresh verification, and consolidated review report are preserved in `.harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001.md`.
- The operator requested correction of all seven confirmed High, Medium, and Low findings. Informational observations are excluded.
- Preserve the approved gate policy: `yes` selects a gate, `no` omits it, and `unclear` is treated as `yes` and requires operator confirmation. Do not add numeric probability thresholds.
- Preserve the automatic cycle-launch behavior for tasks explicitly requesting development work: all definite results launch with only `yes` gates; any `unclear` includes that gate and asks “May I launch the cycle with these gates?” Pending Ollaya/configuration failures require manual handling.
- `qa-engineer` and `mcp-specialist` remain the selected optional gates for this corrective task, carried forward from the operator's original explicit selection.
- Live network calls remain opt-in manual experiments only. Automated verification uses deterministic fakes.

## Scope and non-goals

### Included

- Reconcile the architect and task-authoring instructions and current task template so automatic gate selection and cycle launch behavior is unambiguous and consistent with the operator's decision.
- Parse front matter using complete delimiter lines; validate task metadata against the actual version-2 signing constraints before sending any header to Ollaya.
- Make non-empty invalid or wholly ineligible gate-ID input pending/rejected rather than a successful empty selection; preserve a genuinely empty available-gate list as an empty selection.
- Return a manual-pending result when decider configuration/client setup is unavailable, without silently selecting all or no gates.
- Add deterministic tests for delimiter edge cases, signer-contract validation, invalid gate inputs, unregistered project rejection before model calls, pending on Ollaya/configuration failure, and all-definite yes/no outcomes.

### Excluded

- Changes to the original accepted findings beyond their correction scope, or to the excluded informational observations.
- Changes to task-signature fields or cryptographic signing.
- New agent/gate roles, confidence thresholds, database/storage, or live calls in automated tests.
- Changes to the selected independent reviewer pair, selected `qa-engineer`/`mcp-specialist` gates, or final context-reviewer requirement.
- Changes to `.harpia/context/**` or unrelated application behavior.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001.md`
- `.harpia/tasks/current.template.md`
- `libraries/agents/architect.md`
- `libraries/skills/task-authoring/SKILL.md`
- `src/harpia/tasks/gate_selection.py`
- `src/harpia/tasks/signing.py`
- `src/harpia/engine/use_cases/select_gates.py`
- `src/harpia/adapters/mcp/server.py`
- `tests/test_gate_selection.py`
- `tests/test_mcp_gate_selection.py`
- `tests/test_task_signing.py`
- `tests/test_mcp_task_signing.py`

Do not modify other files without stopping and reporting the scope conflict.

## Acceptance criteria

- [ ] The original task is archived as deprecated with this task as its replacement and only the seven accepted findings in its accepted-findings metadata; its original review and verification evidence are preserved.
- [ ] The architect, task-authoring instructions, and task template consistently describe the approved automatic definite-result launch path and unclear-result confirmation path, with no contradictory manual gate-selection instructions.
- [ ] Valid YAML front matter containing `---` inside a scalar value is parsed correctly; delimiters are recognized only as complete delimiter lines.
- [ ] Invalid headers are rejected before any Ollaya request, including invalid status/kind/lineage, blank required metadata, invalid keyword bounds, or an oversized header according to the signer contract.
- [ ] An actually empty available-gate list remains a valid empty result. A non-empty list containing invalid/ineligible IDs cannot silently produce `status="selected"` with no gates; it returns pending/rejected without an Ollaya call.
- [ ] An unregistered/invalid project is rejected before task state is sent to Ollaya.
- [ ] Ollaya transport/HTTP/protocol failure and decider configuration/client initialization failure produce an explicit manual-pending outcome; neither selects all gates nor silently selects none.
- [ ] Deterministic tests cover all-definite `yes`, all-definite `no`, mixed `yes`/`no`, and `unclear` answers, asserting suggested gates and confirmation flags.
- [ ] Automated tests use fake transports and fixtures only; no test contacts a live Ollaya endpoint.
- [ ] All declared focused/full verification commands pass and exact commands, exit codes, warnings, and limitations are recorded.

## Verification

- `.venv/bin/python -m pytest -q tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_task_signing.py tests/test_mcp_task_signing.py`
- `.venv/bin/python -m pytest -q`
- `.venv/bin/ruff check src/harpia/tasks src/harpia/engine/use_cases/select_gates.py src/harpia/adapters/mcp/server.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_task_signing.py tests/test_mcp_task_signing.py`
- `.venv/bin/mypy`
- `git diff --check`

No live Ollaya integration command is part of automated verification.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain isolated.
- Optional gates selected by the operator: `qa-engineer`, `mcp-specialist`
- Gate selections declined by the operator: `security-reviewer`, `database-reviewer`, `design-reviewer`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

Not parallelized. The accepted findings overlap in task workflow, selection contracts, and their shared tests.

## Risks and open decisions

- The task header remains normalized YAML metadata, not a cryptographic signature.
- This correction is limited to accepted findings; informational observations remain deferred.
- The operator declined expanding the direct-governance edit scope to `.harpia/tasks/README.md`; its exact-phrase authorization text remains outside this corrective whitelist and conflicts with the newly approved automatic launch flow. This is an unresolved scope residual, so the task is not eligible for promotion unless the operator later accepts that residual or authorizes a follow-up.
- If an unexpected required file or contract is outside the whitelist, stop and report rather than expanding scope.

## Direct meta-architectural override

- Authorization date: 2026-12-03.
- Scope: Architect directly edited only `libraries/agents/architect.md`,
  `libraries/skills/task-authoring/SKILL.md`, and
  `.harpia/tasks/current.template.md` to reconcile the accepted workflow finding.
- Reason: `python-implementer` reported that its higher-priority instructions
  prohibited editing agent, skill, and task-governance documents.
- Skipped stage: Delegated implementation was not performed for those three
  documentation files. The implementer completed the permitted source/test
  corrections. Independent reviewers and selected gates have not been skipped.
- Scope limitation: The operator declined adding `.harpia/tasks/README.md`; its
  conflicting exact-phrase rule remains an unresolved residual.

## Completion evidence

Architect verification after source/test corrections and the authorized direct
governance edits:

```text
.venv/bin/python -m pytest -q tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_task_signing.py tests/test_mcp_task_signing.py
  exit 0; 35 passed
.venv/bin/python -m pytest -q
  exit 0; 331 passed
.venv/bin/ruff check src/harpia/tasks src/harpia/engine/use_cases/select_gates.py src/harpia/adapters/mcp/server.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_task_signing.py tests/test_mcp_task_signing.py
  exit 0; All checks passed
.venv/bin/mypy
  exit 0; no issues found in 79 source files
git diff --check
  exit 0
```

No live Ollaya call was made. The direct edits were limited to the authorized
governance files. The task remains under review and is not promoted; the
out-of-scope authorization-document conflict remains unresolved.

## Deviation report and operator disposition

No Critical findings.

### High

**HARPIA-CORR-HIGH-001 — The repository task README still requires the exact authorization phrase**

- **Source:** `.harpia/tasks/README.md:12-14`; reconciled workflow in `libraries/agents/architect.md:41-66, 126-158`
- **Violated criterion:** Accepted origin finding `HARPIA-GATE-HIGH-001`; automatic launch behavior approved by the operator.
- **Evidence:** The README still states that only the exact phrase “Proceed with the canonical cycle” authorizes loading task-authoring, task creation, and delegation. The architect instructions now allow a clear implementation request to enter gate selection and automatically launch when all gate answers are definite.
- **Cause:** The operator declined expanding the direct-governance edit scope to include `.harpia/tasks/README.md`.
- **Impact:** Future architects may follow the README's exact-phrase rule instead of the automatic-launch workflow.
- **Potential solution:** Authorize a separate governance correction to update the README, or explicitly accept this residual and define which instruction is authoritative.
- **Disposition:** Accepted residual by operator approval on 2026-12-03; not corrected. The operator declined expanding this task to include `.harpia/tasks/README.md`.

### Medium

**HARPIA-CORR-MED-001 — Mixed valid and invalid available-gate IDs still reach Ollaya**

- **Source:** `src/harpia/engine/use_cases/select_gates.py:47-56, 90-102`; `tests/test_gate_selection.py:242-258`
- **Violated criterion:** Corrective task acceptance criterion 109 requires a non-empty list containing invalid/ineligible IDs to return pending/rejected without an Ollaya call.
- **Evidence:** Invalid IDs are filtered out. If at least one valid gate remains, Ollaya is called; a `no` answer for the valid gate can still return `status="selected"` with no suggested gates. QA and reviewer reproduced the behavior with a valid ID plus a typo.
- **Cause:** The use case only checks for candidates after silently filtering the input; it does not reject a mixed-validity list.
- **Impact:** A stale or misspelled availability entry can be concealed and the request can still produce an empty successful selection.
- **Potential solution:** If any supplied ID is invalid or ineligible, return pending/rejected before the model call; add a mixed valid/invalid regression test. Preserve the valid empty-list case.
- **Disposition:** Accepted residual by operator approval on 2026-12-03; accepted finding `HARPIA-GATE-MED-003` remains partially corrected. No additional corrective cycle was started.

**HARPIA-CORR-MED-002 — The scaffolded-project task template still specifies manual gate selection**

- **Source:** `templates/project/.harpia/tasks/current.template.md:76-83`; copy path `src/harpia/engine/use_cases/initialize_project.py:183`
- **Violated criterion:** Corrective acceptance criterion 2's consistency goal for task templates.
- **Evidence:** The repository-local `.harpia/tasks/current.template.md` has the new automatic selector fields, but the distributable project template still says “Optional gates selected by the operator” and “Gate selections declined by the operator.”
- **Cause:** `templates/project/.harpia/tasks/current.template.md` is outside the corrective task whitelist and was not part of the architect's directly authorized three-file override.
- **Impact:** Newly scaffolded projects receive task guidance that conflicts with the automatic gate-selection workflow.
- **Potential solution:** Authorize a correction-only scope extension to the distributable template and add a structural/template regression check, or explicitly accept this residual.
- **Disposition:** Accepted residual by operator approval on 2026-12-03; out of the authorized file scope. No file was changed.

### Low

**HARPIA-CORR-LOW-001 — Corrective-cycle and direct-override events are not structured in the task lifecycle block**

- **Source:** `.harpia/tasks/current.md:37-41, 146-158`; `libraries/skills/task-authoring/SKILL.md:65-109`; `.harpia/tasks/current.template.md:28-32`
- **Violated criterion:** Canonical task-authoring convention to record corrective cycles and explicit operator bypasses in `Lifecycle events`.
- **Evidence:** The active corrective task's events list remains empty. The corrective cycle and architect's direct-governance override are documented in front matter/prose, but no structured lifecycle event records them.
- **Cause:** The direct override and corrective lineage were documented in prose without updating the lifecycle event block.
- **Impact:** Future history tooling that relies on structured lifecycle events cannot count or identify this corrective cycle and direct override.
- **Potential solution:** Add the canonical `corrective-cycle` and operator-override/bypass events after the operator chooses their disposition; align event names with task-authoring conventions.
- **Disposition:** Accepted residual by operator approval on 2026-12-03; task lifecycle events were not amended after review.

**HARPIA-CORR-LOW-002 — The new signer-contract test does not exercise the keyword-count bound**

- **Source:** `tests/test_gate_selection.py:108-121`; signer bound `src/harpia/tasks/signing.py:23-24, 63-70`
- **Violated criterion:** Corrective acceptance criterion 108 and the scope requirement to test signer-contract bounds.
- **Evidence:** The fixture creates exactly 15 keywords, the permitted maximum. It fails because the list is not in canonical sorted order, not because it exceeds the count bound. The >64-character read-side case is also absent.
- **Cause:** The boundary fixture is off by one and tests normalization instead of the count limit.
- **Impact:** The implementation enforces the bounds, but the read-side regression tests would not catch their removal.
- **Potential solution:** Use 16 canonical sorted keywords and add a separate keyword-length-over-64 case.
- **Disposition:** Accepted residual by operator approval on 2026-12-03; test gap remains.

**HARPIA-CORR-LOW-003 — Archived origin accepted findings are not in signer-normalized order**

- **Source:** `.harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001.md:23-30`; `src/harpia/tasks/signing.py:48-71, 271-276`
- **Violated criterion:** Version-2 signing-contract normalization for `accepted_findings`.
- **Evidence:** The archived origin lists IDs in severity order rather than the canonical sorted order; applying the new metadata validator to that header raises `accepted_findings is not normalized`. The active corrective header validates.
- **Cause:** Accepted IDs were entered in report order when the original task was deprecated.
- **Impact:** The archive is not accepted by the new strict metadata validator if later reused as current input; gate selection does not read archived task headers.
- **Potential solution:** Normalize the archive metadata only if the operator authorizes modifying the archived record; otherwise preserve the archive and document it as historical.
- **Disposition:** Accepted residual by operator approval on 2026-12-03; archive metadata was not rewritten.

### Informational

**HARPIA-CORR-INFO-001 — Delimiter lines with trailing spaces fail closed**

- **Source:** `src/harpia/tasks/gate_selection.py:49-55`
- **Violated criterion:** None confirmed.
- **Evidence:** The parser matches delimiter lines exactly after removing line endings. A marker with trailing spaces is rejected; `sign_task` emits exact `---` lines and no valid signer-produced header is affected.
- **Cause:** Delimiter parsing intentionally requires exact marker lines.
- **Impact:** A manually edited header may require manual handling; no mis-parse or state disclosure is demonstrated.
- **Potential solution:** Accept trailing horizontal whitespace only if required by the task-header contract.
- **Disposition:** Fail-closed edge observation; not an accepted correction finding.

**HARPIA-CORR-INFO-002 — Origin and corrective changes share one uncommitted working diff**

- **Source:** Working-tree diff; origin changes in `src/harpia/adapters/mcp/contracts.py`, `translator.py`, `src/harpia/decider/ollaya_client.py`, `service.py`, `src/harpia/engine/dispatcher.py`, `requests.py`, and `tests/test_ollaya_decider.py`
- **Violated criterion:** None confirmed.
- **Evidence:** Those files remain modified from the origin task and were listed in the origin implementer's report. The corrective implementer reports edits only to `gate_selection.py`, `signing.py`, `select_gates.py`, and `test_gate_selection.py`; the architect directly edited the three authorized governance documents.
- **Cause:** No commit baseline separates the origin task from its correction.
- **Impact:** Git alone cannot attribute the entire working-tree diff to each task; no evidence here shows the corrective implementer edited those inherited files.
- **Potential solution:** Use a baseline commit or separate worktree for future correction cycles; no commit is authorized in this task.
- **Disposition:** Traceability/environment observation, not a confirmed whitelist violation.

**Rejected reviewer interpretation:** Reviewer-2 considered the mixed valid/invalid input behavior consistent with AC 5. The architect rejects that interpretation because AC 5 explicitly requires any non-empty list containing invalid/ineligible IDs to return pending/rejected without calling Ollaya.

## Final operator disposition

- On 2026-12-03, the operator approved promotion (“pode promover”) with the
  unresolved findings above accepted as residual risks.
- Accepted residual findings: `HARPIA-CORR-HIGH-001`,
  `HARPIA-CORR-MED-001`, `HARPIA-CORR-MED-002`,
  `HARPIA-CORR-LOW-001`, `HARPIA-CORR-LOW-002`, and
  `HARPIA-CORR-LOW-003`.
- These findings remain unresolved and are not described as corrected. No
  additional corrective cycle was authorized.

**Duplicate reports:** The QA and first-reviewer mixed-ID finding is consolidated into `HARPIA-CORR-MED-001`. The MCP gate reported no applicable finding.

**Review limitations:** Reviewer-2 independently reran all declared verification; QA reran focused tests and diff check; MCP reran its focused tests and diff check; reviewer 1 reviewed the correction without rerunning the full suite. All reports confirmed no live Ollaya call. Cross-family diversity is not claimed: reviewer-2 used the Mimo family; implementer and reviewer 1 model families are unknown.

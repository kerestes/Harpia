---
signature_version: 2
task_id: HARPIA-OLLAYA-GATE-SELECTION-001
kind: standard
status: deprecated
date: '2026-12-03'
module: task governance and MCP
objective: Select only applicable optional review gates from the current signed task
  metadata using configured Ollaya decisions.
scope_summary: Add gate selection for available registered gates and a repository
  directory. Read the current task header locally; classify each gate yes/no/unclear
  with role-focused typed questions. Include unclear as yes and require operator confirmation
  before launch; when all answers are definite, select yes gates. Never auto-select
  all on Ollaya failure. Keep live calls opt-in and tests deterministic.
keywords:
- gate-selection
- mcp
- ollaya
- review-gates
- task-signature
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001-CORR-001.md
accepted_findings:
- harpia-gate-high-001
- harpia-gate-med-001
- harpia-gate-med-002
- harpia-gate-med-003
- harpia-gate-med-004
- harpia-gate-med-005
- harpia-gate-low-001
result_summary: null
verification_summary: null
source_path: null
---

# Task: Ollaya-assisted optional gate selection

## Lifecycle events

```yaml
events:
  - type: corrective-cycle-opened
    authorized_at: "2026-12-03"
    authorized_by: operator
    scope: "Correct the seven confirmed High, Medium, and Low findings from the Ollaya gate-selection review; exclude informational observations."
    replacement_task: ".harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001-CORR-001.md"
    skipped_stages: []
    reason: "The operator authorized an automatic corrective cycle."
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-03, selected `qa-engineer` and `mcp-specialist`, and confirmed the gate-selection behavior below.
- Origin task: none
- Replacement task: `.harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001-CORR-001.md`

## Objective

Provide a typed Harpia gate-selection operation that reads the current task's signed metadata from the supplied local repository directory and asks configured Ollaya to classify only the available optional gates. The canonical architect workflow consumes that result: with no `unclear` decisions, it launches the cycle using the `yes` gates; if any gate is `unclear`, it treats those gates as `yes` and asks the operator to authorize launching with the resulting set.

## Context and approved decisions

- The operator chose Ollaya as the gate-selection authority and prefers false positives over false negatives.
- The task header is obtained locally and deterministically from `.harpia/tasks/current.md`; do not ask the caller to provide or reconstruct the header.
- The public selection operation accepts the available gates and a local repository directory. The MCP adapter translates the directory string to the typed request.
- Only agents registered with `exposure: gate` and present in the supplied available-gate set are candidates. Keep the mandatory `reviewer`/`reviewer-2` pair and final `context-reviewer` separate.
- Ask role-focused typed `choice` questions with `yes`, `no`, and `unclear` answers. Include `yes` gates in the suggested set; include `unclear` gates as if `yes`. Do not use probability thresholds.
- If all gate decisions are definite, the architect proceeds with the automatically selected `yes` gates without another gate-selection confirmation. If any decision is `unclear`, the architect asks: “May I launch the cycle with these gates?” and includes all `yes` and `unclear` gates in that proposed set.
- If Ollaya is unavailable, the response is malformed, the configured model does not match, or state is truncated, selection remains pending for manual handling. Do not silently select all gates or no gates.
- Live network calls are manual opt-in experiments only. Automated tests use deterministic transports and fixtures.
- The operator's approval of automatic cycle launch when all gate answers are definite overrides the current manual cycle-launch confirmation rule for this future workflow. This task itself was separately authorized by the operator.

## Scope and non-goals

### Included

- A typed gate-selection use case and MCP adapter accepting available gate IDs and a local repository directory.
- Trusted repository resolution, deterministic extraction and validation of the current task header, and configured Ollaya calls with one focused question per available gate.
- Typed multi-answer Ollaya response validation for the batched gate questions.
- A structured result containing per-gate answers, suggested gates, unclear gates, and whether operator confirmation is required.
- Architect and task-authoring instructions and the task template describing the agreed automatic selection/launch behavior.
- Deterministic unit and MCP tests for selection, malformed and incomplete responses, unclear handling, path/project errors, Ollaya failure, and output shape.

### Excluded

- Automatic launch of individual gate agents from inside the Harpia MCP server or engine use case; the architect workflow consumes the returned selection.
- Changes to the independent reviewer pair, context-reviewer handoff, gate roles, or agent registry.
- New confidence thresholds, probability-based overrides, generative fallback, or automatic selection of all/no gates on Ollaya failure.
- Live Ollaya calls in automated tests or CI.
- Changes to `.harpia/context/**`, global configuration schema, task-signature metadata schema, or task history beyond this active task.

## Permitted files

- `src/harpia/decider/ollaya_client.py`
- `src/harpia/decider/service.py`
- `src/harpia/tasks/gate_selection.py` (new)
- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/select_gates.py` (new)
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/adapters/mcp/server.py`
- `libraries/agents/architect.md`
- `libraries/skills/task-authoring/SKILL.md`
- `.harpia/tasks/current.template.md`
- `tests/test_ollaya_decider.py`
- `tests/test_gate_selection.py` (new)
- `tests/test_mcp_gate_selection.py` (new)
- `tests/test_mcp_runtime_corrections.py` only if a directly relevant existing regression requires it

Do not modify other files without stopping and reporting the scope conflict.

## Acceptance criteria

- [ ] The gate-selection request contains only the supplied available gate IDs and repository directory; the use case reads `.harpia/tasks/current.md` locally and validates its YAML front matter instead of accepting caller-supplied task metadata.
- [ ] Repository access follows the existing trusted project-origin boundary and rejects an unregistered/invalid project or unusable task header without sending task state to Ollaya.
- [ ] Only supplied, canonically registered agents with `exposure: gate` are eligible. Unknown IDs and non-gate roles cannot be selected by Ollaya.
- [ ] Ollaya receives the configured model and endpoint and one role-focused typed `choice` question per available gate, using the signed task header as state.
- [ ] Multi-answer responses are validated for HTTP success, exact model, expected answer keys, answer types, allowed `yes`/`no`/`unclear` choices, probability validity, and `state_truncated`.
- [ ] A definite `yes` is suggested; a definite `no` is omitted; `unclear` is included in the suggested set and marks operator confirmation as required.
- [ ] When all answers are definite, the result records the `yes` gates and the architect workflow launches the cycle using that set without asking for another gate-selection confirmation.
- [ ] When any answer is `unclear`, the architect workflow includes those gates as `yes` and asks the operator to authorize launching with the combined `yes`/`unclear` set.
- [ ] Ollaya transport failure, HTTP error, invalid model, malformed/missing answer, or truncation produces a pending/manual outcome; it never becomes a silent empty or all-gates selection.
- [ ] Automated tests use only deterministic fake transports and fixtures; no test contacts a live Ollaya endpoint.
- [ ] The MCP response is JSON-safe, contains no raw project/task text beyond the declared structured result, and sanitizes unexpected adapter failures.
- [ ] All declared focused and full verification commands pass, with exact outcomes recorded in completion evidence.

## Verification

- `pytest -q tests/test_ollaya_decider.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_mcp_task_signing.py`
- `pytest -q`
- `ruff check src/harpia/decider src/harpia/tasks src/harpia/engine src/harpia/adapters/mcp tests`
- `mypy`
- `git diff --check`

No live Ollaya integration command is part of automated verification. Any live experiment requires a separate explicit opt-in and must be reported separately from test results.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain isolated.
- Optional gates selected by the operator: `qa-engineer`, `mcp-specialist`
- Gate selections declined by the operator: `security-reviewer`, `database-reviewer`, `design-reviewer`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

Not parallelized. The MCP boundary, typed response contract, task-header extraction, and architect workflow share the same end-to-end contract.

## Risks and open decisions

- The signed task header is normalized YAML metadata, not a cryptographic signature.
- The live experiment set is synthetic and small; it is not production calibration. The approved categorical policy is `yes`/`no`/`unclear`; probabilities are evidence only and do not use thresholds.
- A missing or unregistered task/project must stop before any Ollaya request.
- The current `OllayaClient` accepts one decision and parses a single answer; the implementation must add a typed multi-answer path without weakening the existing single-answer contract.

## Completion evidence

Architect fresh verification on 2026-12-03:

```text
pytest -q tests/test_ollaya_decider.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_mcp_task_signing.py
  exit 127: pytest is not installed on system PATH
pytest -q
  exit 127: pytest is not installed on system PATH
ruff check src/harpia/decider src/harpia/tasks src/harpia/engine src/harpia/adapters/mcp tests
  exit 127: ruff is not installed on system PATH
mypy
  exit 127: mypy is not installed on system PATH
git diff --check
  exit 0
```

Equivalent repository-virtual-environment commands:

```text
.venv/bin/python -m pytest -q tests/test_ollaya_decider.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_mcp_task_signing.py
  exit 0; 14 passed
.venv/bin/python -m pytest -q
  exit 0; 314 passed
.venv/bin/ruff check src/harpia/decider src/harpia/tasks src/harpia/engine src/harpia/adapters/mcp tests
  exit 0; All checks passed
.venv/bin/mypy
  exit 0; no issues found in 79 source files
git diff --check
  exit 0
```

No live Ollaya call was made during implementation or automated verification. The system-PATH command failures are environment limitations; all declared checks passed with the repository virtual environment equivalents.

## Deviation report and operator disposition

No Critical findings.

### High

**HARPIA-GATE-HIGH-001 — Conflicting architect instructions leave automatic launch behavior ambiguous**

- **Source:** `libraries/agents/architect.md:56-66, 126-154, 186-202`; `.harpia/tasks/current.template.md:76-89`
- **Violated criterion:** Acceptance criteria 7 and 9; approved operator override that definite gate answers launch with the model-selected `yes` gates.
- **Evidence:** The new optional-gate section says definite answers launch without another confirmation, but the same architect document still requires exact operator authorization before the canonical cycle and says the operator may select all, none, or individual gates. The task template still labels selected and declined gates as operator selections. This leaves incompatible future workflow instructions.
- **Cause:** New automatic-selection instructions were added without reconciling the previous manual-selection and cycle-authorization text.
- **Impact:** Future architects may ignore the automatic result, ask for a second selection/authorization, or inconsistently launch a cycle.
- **Potential solution:** Reconcile the canonical-cycle authorization and optional-gate sections and task-template fields with the approved automatic definite-result / unclear-confirmation behavior.
- **Disposition:** Confirmed deviation; pending operator decision.

### Medium

**HARPIA-GATE-MED-001 — Front-matter parsing splits on delimiter substrings inside valid YAML values**

- **Source:** `src/harpia/tasks/gate_selection.py:48-49`
- **Violated criterion:** Acceptance criterion 1; deterministic validation of the current task header.
- **Evidence:** The parser calls `content.split("---", 2)`. A valid signed YAML value containing `---` is split as if it were a front-matter delimiter and rejected before the Ollaya request.
- **Cause:** Delimiters are recognized as arbitrary substrings rather than complete delimiter lines.
- **Impact:** A valid task can block gate selection and the intended cycle.
- **Potential solution:** Parse opening and closing `---` lines explicitly before loading the YAML.
- **Disposition:** Confirmed deviation; pending operator decision. Duplicate observations: `REVIEW-001` and `R2-004`.

**HARPIA-GATE-MED-002 — Read-side task-header validation is weaker than the signer contract**

- **Source:** `src/harpia/tasks/gate_selection.py:12-29`; `src/harpia/tasks/signing.py:13-25, 37-71, 145-192`
- **Violated criterion:** Acceptance criteria 1 and 2; unusable task metadata must be rejected before sending task state to Ollaya.
- **Evidence:** `TaskHeader` allows arbitrary status strings and does not enforce the signer's required-text normalization, keyword bounds, header-size bound, or kind/lineage constraints.
- **Cause:** A separate Pydantic read model does not share or reproduce the task-signing invariants.
- **Impact:** A manually malformed header that the signer would reject can still be treated as valid selection input and sent to Ollaya.
- **Potential solution:** Reuse or align validation with the task-signing contract and its relevant size, status, field, and lineage constraints.
- **Disposition:** Confirmed deviation; pending operator decision. Duplicate observations: `REVIEW-002` and `R2-007`.

**HARPIA-GATE-MED-003 — Invalid supplied gate IDs can produce a successful empty selection**

- **Source:** `src/harpia/engine/use_cases/select_gates.py:45-55`
- **Violated criterion:** The approved false-positive-over-false-negative selection policy and the contract that only available registered gates are candidates.
- **Evidence:** If a non-empty supplied ID list contains only typos or non-gate roles, filtering leaves no candidates and the use case returns `status="selected"` with no gates and no Ollaya call.
- **Cause:** Ineligible IDs are silently discarded and the empty candidate case is treated as a successful no-gate decision.
- **Impact:** A typo or mismatched availability list can silently omit all optional review gates.
- **Potential solution:** Preserve an empty input as “no gates available,” but reject or return a pending/manual result when a non-empty input contains no valid gate IDs; alternatively expose rejected IDs and stop automatic launch.
- **Disposition:** Confirmed deviation; pending operator decision. Source: `R2-001`.

**HARPIA-GATE-MED-004 — Gate-selection project and Ollaya failure outcomes lack end-to-end deterministic coverage**

- **Source:** `tests/test_gate_selection.py:50-87`; `tests/test_mcp_gate_selection.py:10-55`
- **Violated criterion:** Included scope and acceptance criteria 2 and 9.
- **Evidence:** Tests cover unclear selection, malformed task header, MCP result shape, and sanitization, but do not assert that an unregistered project stops before Ollaya or that transport/HTTP failure returns `status="pending"`.
- **Cause:** Those failure outcomes are implemented but not asserted at the use-case boundary.
- **Impact:** Regressions could bypass the trusted-origin stop or turn Ollaya unavailability into an incorrect selection without failing tests.
- **Potential solution:** Add fake-client tests for unregistered-project rejection with no model call and Ollaya failure mapping to pending.
- **Disposition:** Confirmed verification deviation; pending operator decision. Duplicate observations: QA finding and `R2-002`.

**HARPIA-GATE-MED-005 — Definite `yes`/`no` selection path is not tested**

- **Source:** `tests/test_gate_selection.py:50-70`
- **Violated criterion:** Acceptance criteria 6 and 7.
- **Evidence:** The only successful use-case test contains `yes` plus `unclear`; it does not assert omission of `no`, the all-definite result, or `operator_confirmation_required=False`.
- **Cause:** The selection fixture covers only the unclear branch.
- **Impact:** The automatic-launch path authorized by the operator lacks direct regression protection.
- **Potential solution:** Add deterministic all-yes, all-no, and mixed yes/no fixtures and assert the resulting gate set and confirmation flag.
- **Disposition:** Confirmed verification deviation; pending operator decision. Source: `R2-003`.

### Low

**HARPIA-GATE-LOW-001 — Local configuration failures do not return the pending/manual selection result**

- **Source:** `src/harpia/engine/use_cases/select_gates.py:56-68, 77-95`; `src/harpia/adapters/mcp/server.py:191-194`
- **Violated criterion:** Approved manual-handling behavior when Ollaya cannot be used; acceptance criterion 9.
- **Evidence:** Global-config loading and client construction occur outside the `pending` exception mapping. A configuration failure is raised through the MCP adapter as “Unable to select gates for the supplied project,” while Ollaya request failures inside `answer_many` return `pending`.
- **Cause:** Only the network/response operation is mapped to the pending result.
- **Impact:** Missing or invalid decider configuration does not follow the architect workflow's explicit pending/manual path and is reported as a project error.
- **Potential solution:** Either map decider configuration/client setup failures to pending or define and document a distinct configuration-error path that the architect also handles manually.
- **Disposition:** Confirmed behavior gap; pending operator decision. Source: `R2-006`.

### Informational

**HARPIA-GATE-INFO-001 — Batched truncation-flag presence is not covered by an implementation-specific live call**

- **Source:** `src/harpia/decider/ollaya_client.py:204-208`; `tests/test_ollaya_decider.py`
- **Violated criterion:** None confirmed; protocol compatibility observation.
- **Evidence:** The batched client requires a boolean `state_truncated` field. Automated tests correctly use fixtures and the current task forbids live calls; earlier manual experiments against the requested endpoint/model returned `state_truncated: false` for batched answers.
- **Cause:** Live integration is intentionally excluded from automated verification.
- **Impact:** No current demonstrated failure; deployment against a different Ollaya response contract would fail closed to pending.
- **Potential solution:** Keep the flag-required fixture contract and perform a separately authorized opt-in live integration check if the configured Ollaya deployment changes.
- **Disposition:** Not a confirmed deviation; environment/contract limitation.

**HARPIA-GATE-INFO-002 — Batched service uses a runtime fallback despite a required client protocol method**

- **Source:** `src/harpia/decider/service.py:19-35, 52-65`
- **Violated criterion:** None confirmed.
- **Evidence:** `DecisionClient` requires `decide_many`, while `answer_many` probes it with `getattr` and converts a missing method to `TypeError`, later mapped to pending.
- **Cause:** Defensive fallback is inconsistent with the declared protocol.
- **Impact:** A miswired client could look like ordinary Ollaya unavailability rather than a contract defect.
- **Potential solution:** Call the protocol method directly and let typing/runtime contract errors remain distinguishable.
- **Disposition:** Informational optional improvement; no acceptance criterion confirmed violated. Source: `R2-009`.

**HARPIA-GATE-INFO-003 — Verification commands require the repository virtual environment**

- **Source:** `.harpia/tasks/current.md:116-124, 146-162`
- **Violated criterion:** None remaining; verification limitation.
- **Evidence:** Bare `pytest`, `ruff`, and `mypy` exited 127 on system `PATH`; all equivalent `.venv/bin` commands passed and are now recorded above.
- **Cause:** Tooling is installed only in the repository virtual environment.
- **Impact:** No application verification failure; direct bare-command invocation is unavailable in this environment.
- **Potential solution:** Continue recording and using the repository-venv equivalents.
- **Disposition:** Environment limitation recorded; no code correction required.

**Rejected/duplicate observations:** Reviewer 1's `REVIEW-001`/`REVIEW-002` and reviewer 2's `R2-004`/`R2-007` are consolidated into MED-001/MED-002. The QA coverage observation and `R2-002` are consolidated into MED-004. The MCP specialist reported no applicable finding. No finding was automatically corrected; all confirmed deviations await operator disposition.

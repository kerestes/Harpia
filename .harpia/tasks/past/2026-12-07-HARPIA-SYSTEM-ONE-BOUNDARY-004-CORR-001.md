---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-BOUNDARY-004-CORR-001
kind: corrective
status: promoted
date: '2026-12-07'
module: decider
objective: Remove Ollaya-specific exception types from the review-findings use case.
scope_summary: Normalize decider failures through provider-neutral categories while
  preserving current review diagnostics.
keywords:
- decider
- error-boundary
- provider-neutral
- review-findings
origin_task: HARPIA-SYSTEM-ONE-BOUNDARY-004
replacement_task: null
accepted_findings:
- r2
result_summary: Corrected R2 by introducing provider-neutral decider failure categories
  and preserving legacy finding diagnostics.
verification_summary: 33 focused tests and 690 full-suite tests passed; Ruff, mypy,
  and diff checks passed; independent reviews found no R2 deviations; final context
  review completed.
source_path: .harpia/tasks/current.md
---

# Corrective task: Provider-neutral decider failures

## Lifecycle events

```yaml
events:
- type: operator-corrective-authorization
  date: '2026-12-07'
  summary: >-
    The operator authorized a canonical corrective cycle for accepted finding
    R2 only. The original task was archived and deprecated at
    `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-BOUNDARY-004.md`.
    Finding R1 was not accepted into this corrective scope and remains
    unresolved.
- type: operator-promotion-approval
  date: '2026-12-07'
  summary: >-
    The operator approved promotion of the corrective task after its
    verification and review evidence. This approves R2 correction only; it does
    not disposition or accept origin finding R1, which remains unresolved.
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator requested a corrective cycle for the Medium finding R2 on 2026-12-07.
- Origin task: `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-BOUNDARY-004.md` (`HARPIA-SYSTEM-ONE-BOUNDARY-004`)
- Replacement task: none
- Accepted findings: `r2` only. Do not include, fix, or disposition `R1` in this task.

## Objective

Remove provider-specific exception classes and HTTP transport errors from the `review_findings` use case by translating runtime failures at the decider boundary into provider-neutral failure categories, while preserving all currently observable finding diagnostics and behavior.

## Context and approved decisions

- Origin task `HARPIA-SYSTEM-ONE-BOUNDARY-004` is archived and deprecated; the full review reports, finding-analysis outcome, verification history, and operator disposition are preserved there.
- Accepted finding `R2` is the only corrective input: `review_findings.py` imports Ollaya error classes and classifies them directly, coupling application error handling to one provider.
- Current approved output diagnostics remain unchanged: `decider_unavailable`, `ollaya_state_truncated`, `ollaya_model_mismatch`, `ollaya_transport_failure`, `ollaya_malformed_response`, and `review_decision_unavailable`. This corrective task must not change their current mapping or public MCP result schemas.
- Provider-specific HTTP parsing and transport remain in `src/harpia/decider/ollaya_client.py`; application code consumes only neutral decision failure categories.
- The source of current Ollaya finding-review diagnostic behavior is `.harpia/context/architecture.md` and `.harpia/context/decisions.md`; the task's exact R2 finding is in the origin archive.
- No live provider calls are required or authorized by this corrective task; use deterministic offline tests.

## Scope and non-goals

### Included

- Define the smallest typed provider-neutral decider failure contract needed to classify transport, malformed-response, model-identity, and state-truncation failures.
- Make Ollaya adapter failures conform to that contract while retaining existing `OllayaError`-family exception names/compatibility where required by current tests or client code.
- Normalize expected HTTP transport failures at the Ollaya adapter boundary rather than exposing `httpx` failures to the use case.
- Update `review_findings` to depend on neutral decider failure types/categories and preserve every existing diagnostic mapping and result behavior.
- Add deterministic tests for provider-neutral failure classification, Ollaya failure translation, and exact legacy diagnostic outcomes.

### Excluded

- Any change to the Low finding R1: choice validation with empty option sets.
- Jev runtime implementation, provider configuration, authentication, keyring/secret storage, retries, model discovery, or provider fallback.
- Changes to public MCP schemas, finding diagnostic strings, thresholds, use-case decision policy, or review behavior beyond translating exception categories.
- Installer code, global/project configuration, catalog, or context documents.
- Live network/API tests.

## Permitted files

- `.harpia/tasks/current.md` for this corrective task and its lifecycle evidence.
- `src/harpia/decider/contracts.py`
- `src/harpia/decider/ollaya_client.py`
- `src/harpia/engine/use_cases/review_findings.py`
- `tests/test_ollaya_decider.py`
- `tests/test_review_findings.py`
- Directly related focused tests only if required to protect the unchanged diagnostic boundary.

Do not modify `src/harpia/install/`, MCP schemas/adapters, configuration, other use cases, the origin archive, or unrelated files.

## Acceptance criteria

- [x] `review_findings.py` no longer imports or branches on `OllayaError`, its subclasses, or `httpx` transport exception classes.
- [x] The provider-neutral decider contract exposes typed failure categories sufficient to distinguish transport, malformed response, model mismatch, and truncated state.
- [x] Ollaya-specific parsing and expected transport exceptions are translated inside the Ollaya adapter into those neutral categories; legacy Ollaya exception compatibility is preserved where existing callers/tests depend on it.
- [x] Existing finding-review diagnostics remain exactly unchanged for each corresponding failure category, including explicit provider absence.
- [x] Unknown/unclassified failures retain the existing safe `review_decision_unavailable` fallback; internal exception details are not exposed.
- [x] Focused tests cover every category and prove the legacy diagnostic mapping without direct Ollaya exception imports in the use case.
- [x] No changes are made to the unaccepted R1 finding or any unrelated behavior.
- [x] The public MCP finding result schema and the origin task's already accepted behavior remain unchanged.

## Verification

Every declared test command is a hard gate. A failure blocks review launch and promotion.

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q \
  tests/test_ollaya_decider.py \
  tests/test_review_findings.py
```

Expected: all tests pass, including deterministic tests for neutral failure categories, Ollaya translation, and unchanged finding diagnostics.

### Architect full-suite gate

```bash
.venv/bin/python -m pytest -q
```

Actual: exit 0; 690 passed in 181.56s. The complete repository suite passed before review launch.

### Other checks

```bash
.venv/bin/python -m ruff check src/harpia/decider src/harpia/engine tests
.venv/bin/python -m mypy src
git diff --check
```

Expected: each command exits 0. Record exact output, exit code, warnings, and limitations.

### Post-suite boundary

After the architect records a passing full suite, reviewers and gates do not rerun repository test suites unless the architect explicitly authorizes the exact command in this task. Supplemental tests may run only in isolated `/tmp/opencode/HARPIA-SYSTEM-ONE-BOUNDARY-004-CORR-001/` workspaces without modifying the repository. Any application/test edits after the passing full suite invalidate that evidence and require the architect to rerun it before promotion.

## Optional gate selection

Harpia MCP `select_gates` was called after this new signed task was written with `qa-engineer`, `security-reviewer`, `mcp-specialist`, and `database-reviewer` and the repository directory. It returned definite `no` answers for all four; the suggested gate set is empty, there are no unclear answers, and operator confirmation is not required. This is a selector result, not a pending/error outcome.

## Finding analysis

- Finding-analysis status: pending.
- Finding-analysis results: not called.
- Finding-analysis limitations: none known before invocation.
- Automatic correction: false.
- Automatic promotion: false.

## Agents, reviewers, and context

- Implementer: `backend-developer`.
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports must remain isolated.
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`.
- Ollaya gate answers: `qa-engineer: no`, `security-reviewer: no`, `mcp-specialist: no`, `database-reviewer: no`.
- Suggested gates: none.
- Operator confirmation for unclear results: not required; no answers were unclear.
- Context reviewer: required after implementation, tests, and code review, before promotion.
- Check registered resource, project configuration, harness availability, permissions/scopes, and model availability before each agent invocation.
- Model-family diversity is not yet established; report only what is verifiable.

## Worktree plan

Not parallelized. This correction changes one shared error contract and its use-case mapping; use the current repository worktree under the active Git policy.

## Risks and open decisions

- Existing finding diagnostics contain `ollaya_` names. Preserve them in this correction because the current approved context and origin task require unchanged use-case behavior. Broader renaming or fully provider-neutral public diagnostics is out of scope.
- Keep error translation narrow: do not convert arbitrary programming errors into provider failures.

## Completion evidence

Implementer report: added typed `DecisionFailure` categories in `contracts.py`; retained Ollaya exception classes as compatible adapter subclasses; translated expected transport failures inside `OllayaClient`; updated `review_findings` to classify only neutral failures and retain legacy diagnostic values; added deterministic tests. No R1 changes, Jev work, live calls, credentials, or context edits.

Implementer TDD: RED new tests failed during collection because the neutral failure class was absent; GREEN added the contract and adapter/use-case translations; REFACTOR consolidated mappings and used `StrEnum`; final perimeter tests passed.

Architect verification:

- `.venv/bin/python -m pytest -q tests/test_ollaya_decider.py tests/test_review_findings.py` — exit 0; 33 passed in 0.73s.
- `.venv/bin/python -m ruff check src/harpia/decider src/harpia/engine tests` — exit 0; all checks passed.
- `.venv/bin/python -m mypy src` — exit 0; no issues in 82 source files.
- `git diff --check` — exit 0; no output.
- `.venv/bin/python -m pytest -q` — exit 0; 690 passed in 181.56s (3:01).
- No live API checks were run; none were declared.

Independent reviews are complete; advisory analysis and final context review remain pending.

## Independent review reports and consolidated deviation report

### Isolated reports

- `reviewer`: completed independently; no objective findings within the accepted R2 corrective scope. It verified neutral failure imports/category mappings, Ollaya adapter translation, and diagnostic detail safety. It did not rerun repository tests.
- `reviewer-2`: completed independently; no objective findings within the accepted R2 corrective scope. It verified that the diff did not modify R1. It did not rerun repository tests.
- Both reports remained isolated until independently completed.
- The reviewer reports did not expose a model family; no cross-family review claim is made.
- Optional selector answers were definite `no` for every available gate; no optional gate was selected. The mandatory independent reviewer pair completed.

### Ordered deviation report

No confirmed deviations were reported within accepted corrective finding R2.

#### Informational — Origin finding R1 remains unresolved and out of scope

- **Source:** Origin task's `reviewer-2` report, preserved at `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-BOUNDARY-004.md`.
- **File and line:** `src/harpia/decider/ollaya_client.py:143-148` in the current tree.
- **Criterion/evidence:** Empty choice-option sets skip membership validation; an arbitrary nonblank choice may be returned. This was the origin task's Low finding R1.
- **Cause and impact:** Empty allowed options disable the membership guard; a direct choice call with no options does not fail closed.
- **Potential solution:** Reject choice questions without options or enforce membership unconditionally.
- **Disposition:** Not accepted into this corrective cycle, not corrected, and not treated as an accepted residual. Operator disposition remains pending separately; R1 was explicitly excluded from this correction.

## Advisory finding analysis

- Finding-analysis status: no_suspicion_detected.
- Finding-analysis results: `harpia_review_findings` returned `status: no_suspicion_detected` with `finding_results: []`, `original_findings_preserved: true`, `automatic_correction: false`, and `automatic_promotion: false`.
- Finding-analysis limitations: there were no accepted corrective-scope findings to analyze. The advisory tool does not resolve or disposition origin R1.
- Automatic correction: false.
- Automatic promotion: false.

## Deviation report and operator disposition

Corrective implementation, task verification, independent reviews, advisory analysis, final context review, and architect validation of its diff are complete. The operator approved promotion of the R2 corrective task. Origin R1 remains unresolved, outside this correction, and is not accepted as residual.

## Final context-review handoff and architect validation

- `context-reviewer` completed the refresh handoff and updated `.harpia/context/current_state.md`, `architecture.md`, `modules.md`, and `decisions.md`.
- The context reviewer used the existing core documents; no new context document or index change was warranted.
- Architect inspected the context-only diff against `src/harpia/decider/contracts.py`, `ollaya_client.py`, `engine/use_cases/review_findings.py`, and focused tests. The documented neutral error categories, Ollaya translation, preserved diagnostic mapping, and safe fallback match implementation and approved decisions.
- The context diff contains no assertion that R1 was fixed or accepted.
- `git diff --check` — exit 0 after context review.
- No application/test files changed after the passing full-suite verification; the 690-test result remains valid.

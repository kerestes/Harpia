---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001
kind: corrective
status: promoted
date: '2026-12-07'
module: install
objective: Remove the JEV_API runtime environment override and align planned provider
  work to keyring-backed credentials and deterministic mocked tests.
scope_summary: Correct Task 005's JEV_API override behavior, remove its helper and
  test, update future System One cards to prohibit production environment lookup and
  live-dependent tests, and preserve the original task history.
keywords:
- corrective
- credential
- environment
- jev
- keyring
origin_task: .harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005.md
replacement_task: null
accepted_findings:
- harpia-system-one-credential-storage-005-op-001
result_summary: Removed the JEV_API runtime reader and its dedicated test, aligned
  future provider plans, and promoted with the Low inventory/scope-attribution finding
  accepted as residual.
verification_summary: 7 focused tests and 698 full-suite tests passed; Ruff, mypy,
  diff check, and no-JEV_API source/test search passed. Independent reviews and security
  gate completed; final context review completed. No live calls or real credentials/keyring
  were used.
source_path: .harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005.md
---

# Task: Remove the Jev environment credential override

## Lifecycle events

```yaml
events:
- type: operator-authorization
  date: '2026-12-07'
  summary: >-
    The operator authorized this corrective phase to remove JEV_API credential
    lookup from production code, use mocked/fake credentials in deterministic
    tests, and align future System One task cards. The operator also authorized
    an iterative correction append and backend-developer reinvocation if the
    architect's full-suite gate fails. Phase 2 is Task 008, but may not launch
    until its declared Task 006 and Task 007 dependencies are promoted and the
    canonical cycle permits progression.
- type: operator-approval
  date: '2026-12-08'
  summary: >-
    After receiving the consolidated deviation report and advisory
    human_review_required result, the operator approved promotion. The Low
    inventory/scope-attribution finding is accepted as residual risk; the two
    Informational observations remain observations with no corrective action.
    Final context review and architect diff inspection remain before promotion.
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator approved the two-phase plan and explicitly launched phase 1 on 2026-12-07.
- Origin task: `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005.md`
- Replacement task: `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001.md` (`HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001`)
- Accepted correction item: `HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-OP-001`, the operator's decision that `JEV_API` is development-only and must not be read by Harpia runtime code.

## Objective

Remove the `JEV_API` process-environment credential override introduced by Task 005. Harpia runtime credential access must use the existing `SecretStore` boundary. Deterministic tests must use injected fakes/mocks and must not require credentials, network access, or external provider programs.

## Two-phase plan

### Phase 1 — This corrective task

- Remove the runtime `JEV_API` reader and its dedicated test.
- Preserve the existing keyring-backed `SecretStore`, non-echoing credential input, and all unrelated Task 005 behavior.
- Align future System One task cards and navigation with keyring-only runtime credential lookup and deterministic mocked tests.
- Preserve Task 005's original completion and review evidence; append a superseding operator decision and mark the task deprecated with this replacement reference.
- Run the focused secret-store tests, the complete repository suite, and declared static checks. The operator explicitly authorized an append-and-reinvoke loop, limited to this phase's whitelist, if the full suite fails.

### Phase 2 — Task 008, deferred

The operator requested a fresh backend-developer instance for Task 008 after phase 1 is verified. Task 008 depends on Tasks 003, 004, 006, and 007, which are not yet all promoted. Therefore phase 2 cannot launch until those dependencies are promoted and its own canonical task authorization, gate selection, and review requirements are satisfied. This corrective task does not implement Task 008 or bypass those dependencies.

## Context and approved decisions

- Origin: promoted Task 005 at `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005.md`.
- The operator's new decision supersedes Task 005's environment-override criterion for future/runtime behavior. The historical Task 005 report remains preserved; this correction appends the changed disposition rather than rewriting the old implementation evidence.
- Runtime credential lookup uses Harpia's `SecretStore` protocol. It must not import or inspect process environment for `JEV_API`.
- Tests use synthetic secrets and fake/mocked stores/transports. No live Ollaya or TypeSafe requests, real keyring access, or external provider CLI is permitted or required.
- Task 008's declared prerequisites are Tasks 003, 004, 006, and 007. Tasks 006 and 007 remain unpromoted.
- Repository instructions: `AGENTS.md`; context entrypoint `.harpia/context/index.md`; relevant current context `.harpia/context/current_state.md`, `architecture.md`, `modules.md`, and `decisions.md`.

## Scope and non-goals

### Included

- Remove `read_jev_api_override` and imports used only by that function from `src/harpia/secret_store.py`.
- Remove the environment-override test from `tests/test_secret_store.py`, retaining coverage of fake secret storage, sanitization, and non-echo input.
- Update future System One planning artifacts so Tasks 006–008 do not call for runtime environment credential lookup or test suites dependent on live external services.
- Add an operator lifecycle event to the Task 005 archive, mark it deprecated, and point to this corrective task without rewriting its historical reports.
- Run phase 1 verification and, if a declared test fails, append exact failure evidence and delegate a narrowly scoped correction to a fresh backend-developer invocation as the operator authorized.

### Excluded

- Implementing the Jev runtime provider (Task 006).
- Installer Jev provider selection, credential enrollment, model discovery, or readiness checks (Task 007).
- Implementing multi-provider hardening (Task 008).
- Changing the keyring backend, secret-store protocol, credential input, or existing Ollaya behavior.
- Any live API call or real credential/keyring access as a test.
- Removing historical `JEV_API` mentions from the archived Task 005 implementation report; they remain factual history, with the superseding decision appended.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005.md` (status/replacement metadata and appended lifecycle event only; preserve existing report)
- `.harpia/tasks/future/README.md` (sequence navigation/direction only)
- `.harpia/tasks/future/system-one-evolution/README.md`
- `.harpia/tasks/future/system-one-evolution/005-secure-installation-credential-storage.md` (supersession note only)
- `.harpia/tasks/future/system-one-evolution/006-jev-runtime-provider.md`
- `.harpia/tasks/future/system-one-evolution/007-jev-installation-onboarding.md`
- `.harpia/tasks/future/system-one-evolution/008-multi-provider-hardening-and-regression.md`
- `src/harpia/secret_store.py`
- `tests/test_secret_store.py`

Do not modify other application files, lockfiles, runtime configuration, or unrelated task/context records.

## Acceptance criteria

- [x] `src/harpia` contains no `JEV_API` lookup, environment override helper, or equivalent runtime environment credential path.
- [x] The obsolete environment-override test is removed; remaining secret-store tests use synthetic values and fake backends.
- [x] Runtime Jev credential access remains through the existing `SecretStore` contract only.
- [x] Future Tasks 006, 007, and 008 do not require `JEV_API` in code or live/external calls to pass deterministic tests.
- [x] Future task descriptions direct deterministic tests to injected fakes/mocks and synthetic data.
- [x] The Task 005 archive remains historically intact apart from status/replacement metadata and a new appended lifecycle event recording supersession.
- [x] The focused tests, full suite, Ruff, mypy, and diff check pass before review.
- [x] If any task-declared test fails, no review begins until the architect records the failure, appends the authorized correction-only evidence, delegates the bounded correction to a fresh backend developer, and reruns the required tests successfully.
- [x] Phase 2 Task 008 is not launched until Tasks 006 and 007 are promoted and the canonical Task 008 cycle is authorized.

## Verification

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q tests/test_secret_store.py
```

Expected: all secret-store tests pass using fake backends and synthetic secrets; no environment variable or real keyring is read.

### Architect full-suite gate

```bash
.venv/bin/python -m pytest -q
```

The architect runs this after perimeter tests pass and before review. A failure blocks review. The operator explicitly authorized a task append plus fresh backend-developer correction invocation until the suite passes, strictly within this whitelist.

### Other checks

```bash
.venv/bin/python -m ruff check src tests
.venv/bin/python -m mypy src
git diff --check
grep -RInE 'JEV_API|read_jev_api_override' src tests
```

The first three commands must exit 0. The final grep must find no matches in `src` or `tests` (expected grep exit 1 means no matches). Search findings in historical task records are retained as history and are not a failure.

### Post-suite boundary

After a passing full suite, reviewers and gates do not rerun repository test suites unless the architect authorizes the exact command in this task. Any application/test edit after the passing full suite invalidates that evidence and requires a fresh full-suite run before review progression.

## Optional gate selection

The architect must call Harpia MCP `select_gates` after writing this signed active task, using only currently registered/available optional gate IDs and this repository directory. The mandatory independent reviewer pair remains separate.

- Available registered optional gate IDs supplied: `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`, `design-reviewer`.
- Selector status: `selected`.
- Answers: `qa-engineer: no`, `security-reviewer: yes`, `mcp-specialist: no`, `database-reviewer: no`, `design-reviewer: no`.
- Suggested and selected gate: `security-reviewer`.
- Unclear gates: none.
- Operator confirmation: not required.
- Selector evidence: Harpia MCP `select_gates` returned `status=selected` and `operator_confirmation_required=false`.

## Finding analysis

- Finding-analysis status: pending
- Finding-analysis results: not run
- Finding-analysis limitations: none yet
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain isolated.
- Required specialized gate: `security-reviewer`, subject to selector result and availability.
- Final context review: required after implementation, tests, and code reviews.
- Before delegation, inspect registered roles, project configuration, harness availability, source resource, permission profile, scope, and model availability where exposed.

## Worktree plan

Not parallelized. This phase removes one helper and aligns a small, related set of future governance cards; file ownership is shared and the corrective scope should remain in the primary worktree.

## Risks and open decisions

- Phase 2 Task 008 remains blocked on promotion of Tasks 006 and 007.
- The prior accepted Task 005 credential replacement concurrency residual is unrelated and remains unchanged.
- No live-provider evidence is required for this corrective phase.

## Completion evidence

### Implementer report

- Implementer: `backend-developer`, registered, configured in `.harpia/project.yml`, present in the selected harness tool, and assigned the `implementation` profile.
- Changed application/test files: `src/harpia/secret_store.py` and `tests/test_secret_store.py`.
- Changed task/planning files: `.harpia/tasks/future/README.md`, `.harpia/tasks/future/system-one-evolution/README.md`, and planned cards 007 and 008. Task 006 already conformed to the approved decision and was left unchanged.
- TDD: the implementer temporarily changed the old environment test to assert the helper was absent; the focused run failed as expected (1 failed, 7 passed). After removal, the focused suite passed (8 passed). The temporary absence assertion was then removed, leaving no replacement environment test; final perimeter run passed (7 passed).
- Implementer did not run the full suite, static checks, diff check, live calls, or use real credentials/keyring, as required by the task boundary.

### Architect verification

| Command | Result |
|---|---|
| `.venv/bin/python -m pytest -q tests/test_secret_store.py` | Exit 0; 7 passed in 0.04s. |
| `.venv/bin/python -m pytest -q` | Exit 0; 698 passed in 198.80s. |
| `.venv/bin/python -m ruff check src tests` | Exit 0; all checks passed. |
| `.venv/bin/python -m mypy src` | Exit 0; no issues in 83 source files. |
| `git diff --check` | Exit 0; no output. |
| `grep -RInE 'JEV_API|read_jev_api_override' src tests` | Exit 1; no matches, as expected. |

### Architect correctness assessment

- Confirmed `read_jev_api_override`, its environment access, and imports used only by it are removed. A fresh search found no `JEV_API` or `read_jev_api_override` reference under `src`; the specified search also found no matches under `tests`.
- The existing `SecretStore`, keyring implementation, non-echo input, and fake-backed storage tests remain.
- Future System One cards and navigation now specify secret-store-only runtime credentials and deterministic mocked tests without required live provider calls. The Task 005 archive retains the historical completion evidence and appends the superseding operator decision and replacement-task pointer.
- No application or test changes were made after the full-suite pass. No live call, environment credential, real keyring, or external provider program was used in this corrective phase.
- Phase 1's implementation and test acceptance criteria are met, pending independent reviews, the selected security gate, advisory finding analysis, and operator disposition.
- Phase 2 Task 008 remains blocked because its Task 006 and Task 007 dependencies are not promoted.

### Limitations

- Reviewer model-family identities are not exposed by the project/harness configuration or delegation tool; cross-family diversity cannot be claimed.
- Task governance files are ignored in this checkout, so most future-card and active-task updates do not appear in tracked `git diff`; their on-disk contents were inspected directly.

### Final context-review handoff

- Context reviewer: completed after operator approval; independently inspected current code/tests, approved decisions, and verification evidence.
- Changed context paths: `.harpia/context/current_state.md`, `architecture.md`, `modules.md`, and `decisions.md`.
- Architect reviewed the context-only diff and confirmed the additions accurately document the secret-store boundary, the absence of the JEV_API runtime reader, the non-echoing input and fake-backed test boundary, and the still-accepted Task 005 keyring replacement concurrency residual.
- The context index required no change. No tests were rerun by the context reviewer; no application or test files changed after the passing full-suite verification.

## Deviation report and operator disposition

### Review and gate reports

- `reviewer`: no findings. The reviewer used OpenAI GPT-6 Luna.
- `reviewer-2` initial invocation: no findings, but used the same known OpenAI model family as `reviewer`.
- `reviewer-2` independent diverse-family re-review: findings F1–F3 below; used `mimo/mimo-v2.6-pro`. This report was not given any other review report.
- `security-reviewer`: no confirmed security findings. It independently inspected the changed credential boundary and future cards, did not rerun tests, and personally verified no environment-override references in `src`/`tests`.
- The final reviewer pair is `reviewer` (OpenAI) and the diverse-family `reviewer-2` re-review (MiMo). Implementer model family is not exposed, so diversity from the implementer cannot be claimed.
- Reports were consolidated after independent completion. No report was shared with another reviewer before that reviewer completed.

### Critical

None.

### High

None.

### Medium

None.

### Low

#### HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001-LOW-001 — Incomplete and inconsistent phase-one change inventory

- **Source:** `reviewer-2` diverse-family re-review (`mimo/mimo-v2.6-pro`).
- **File and line:** `.harpia/tasks/current.md:205–207`; `.harpia/tasks/current.md:107`; `.harpia/tasks/future/system-one-evolution/005-secure-installation-credential-storage.md:10–13, 22–37, 61–64`; `.harpia/tasks/future/system-one-evolution/006-jev-runtime-provider.md:23–24`.
- **Violated criterion:** Completion-evidence accuracy and the permitted-file annotation that the Task 005 future card may receive a “supersession note only.”
- **Evidence:** The completion inventory says the Task 006 card was left unchanged and omits the Task 005 future card. In fact, the architect edited Task 006 before delegation to remove the environment-override and live-test requirements; the Task 005 future card was changed beyond a status/supersession note to update its credential/testing text. Both paths are on the phase-one whitelist, but the Task 005 annotation is narrower than the changes made. The future-card files are Git-ignored, limiting diff-based attribution.
- **Cause:** The completion inventory was recorded from the implementer handoff without reconciling architect-authored pre-delegation changes and the full on-disk task-card edits against the whitelist annotation.
- **Impact:** Auditability and scope-attribution gap; no runtime behavior or acceptance criterion for credential handling is known to have failed.
- **Potential solution:** Record a reconciled file/change inventory and decide whether the Task 005-card edits are accepted under the operator's future-card-alignment authorization or require a separate governance correction.
- **Disposition:** Pending operator decision. Not silently corrected or accepted.

### Informational

#### HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001-INFO-001 — Stale pytest `lastfailed` cache node

- **Source:** `reviewer-2` diverse-family re-review.
- **File and line:** `.pytest_cache/v/cache/lastfailed` (generated cache; no source line).
- **Violated criterion:** None.
- **Evidence:** The cache retains a node ID that does not exist in current source/tests; pytest may preserve never-collected stale IDs.
- **Cause:** A historical test node ID remained in the local cache.
- **Impact:** No effect on behavior or the recorded passing tests.
- **Potential solution:** Optional local cache cleanup; no repository change required.
- **Disposition:** Informational, no action required.

#### HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001-INFO-002 — Generic harness subprocess environment inheritance

- **Source:** `reviewer-2` diverse-family re-review.
- **File and line:** `src/harpia/adapters/harness/base.py:118`; `src/harpia/adapters/harness/opencode.py:81,299`.
- **Violated criterion:** None in this phase; the changed code does not read `JEV_API`.
- **Evidence:** Unchanged subprocess adapters pass a copy of the process environment to child programs. If a developer has a `JEV_API` variable set, subprocesses may inherit it.
- **Cause:** Existing generic subprocess environment inheritance.
- **Impact:** Possible development-environment propagation to harness child processes; this corrective task did not add or change that behavior.
- **Potential solution:** Consider environment filtering as part of the appropriately scoped future security/redaction work, without broadening this correction.
- **Disposition:** Out of scope for phase 1; informational observation only.

### Operator disposition

The operator approved promotion on 2026-12-08 after receiving the consolidated reports and advisory result.

- `HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001-LOW-001`: accepted as an unresolved Low residual, not corrected. The incomplete/inconsistent change inventory and narrow Task 005 card annotation remain an auditability/scope-attribution limitation.
- `HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001-INFO-001`: informational stale local pytest cache observation; no action required.
- `HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001-INFO-002`: out-of-scope informational subprocess environment-inheritance observation; no action taken in this task.
- Final context-reviewer handoff completed; architect reviewed the context-only diff before promotion.

The architect called Harpia MCP `harpia_review_findings` after consolidating the reports.

- Overall status: `human_review_required`
- `original_findings_preserved`: true
- `automatic_correction`: false
- `automatic_promotion`: false
- Model: `winnow:e4b`

| Finding | Status | Alerts | Diagnostics | Returned dimension choices |
|---|---|---|---|---|
| `...LOW-001` | `human_review_required` | `[]` | `review_context_unavailable` | evidence `inconsistent` (0.4095; margin 0.0575); scope `within` (0.4682; 0.1822); reachability `reachable` (0.6719; 0.5429); solution `scope_expansion` (0.6155; 0.4558); criterion `mismatch` (0.3817; 0.1241) |
| `...INFO-001` | `human_review_required` | `SCOPE_CLAIM_INCONSISTENCY` on `scope_relation` | `review_context_unavailable` | evidence `insufficient` (0.4385; margin 0.0374); scope `outside` (0.8893; 0.8104); reachability `unreachable` (0.4288; 0.0636); solution `proportionate` (0.3583; 0.0929); criterion `missing` (0.5629; 0.3245) |
| `...INFO-002` | `human_review_required` | `[]` | `review_context_unavailable` | evidence `aligned` (0.3850; margin 0.0556); scope `outside` (0.7273; 0.5212); reachability `reachable` (0.4763; 0.2432); solution `scope_expansion` (0.6473; 0.4723); criterion `missing` (0.5221; 0.3240) |

The advisory result is uncertain/insufficient and does not resolve or disposition any finding. Operator disposition is required before promotion or any subsequent phase.

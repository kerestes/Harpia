---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005
kind: standard
status: deprecated
date: '2026-12-07'
module: install
objective: Implement Harpia's secure Jev credential-storage boundary using keyring
  with an explicit Linux Secret Service backend.
scope_summary: Add keyring-backed secret storage and non-echo credential input primitives;
  keep secrets out of configuration values, continuation state, arguments, logs, and
  artifacts; align future Jev provider/onboarding cards with approved keyring and
  post-validation persistence decisions.
keywords:
- credential
- jev
- keyring
- secret service
- secret storage
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001.md
accepted_findings: []
result_summary: Implemented keyring-backed Linux Secret Service storage and updated
  uv.lock; promoted with LOW-001 accepted as residual.
verification_summary: 57 focused and 699 full-suite tests passed; Ruff, mypy (83 source
  files), diff check, uv lock --check, and uv sync --locked --dry-run passed. Operator
  waived follow-up subagent reviews and context review after the lock-only correction.
source_path: .harpia/tasks/future/system-one-evolution/005-secure-installation-credential-storage.md
---

# Task: Secure installation credential storage

## Lifecycle events

```yaml
events:
- type: operator-override
  date: '2026-12-07'
  summary: >-
    After the reviewers' reports, the operator authorized the architect to update
    only uv.lock for MED-001, skip a new corrective-only task and all further
    subagent reviews/context review, accept LOW-001 as residual, and promote
    after the declared verification passes. This bypass is limited to the lock
    correction and task promotion.
- type: operator-override
  date: '2026-12-07'
  summary: >-
    The operator superseded Task 005's JEV_API environment-override behavior:
    JEV_API is development-only and must not be read by runtime code. The
    corrective replacement task removes that runtime helper, uses mocked
    credential sources in deterministic tests, and aligns future provider
    cards. Historical implementation, verification, review, and promotion
    evidence above remains unchanged.
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized implementation with `keyring`, approved
  the secret-store architecture and the scope of planned Jev tasks, and requested
  future-task alignment before canonical gate selection on 2026-12-07.
- Origin task: none
- Replacement task: `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001.md` (`HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001`)

### Operator process override

On 2026-12-07 the operator authorized the architect to update only `uv.lock` to
resolve MED-001, then promote after verification, with no new corrective-only
task and no further subagent delegation. Promotion administration is limited to
archiving this task and updating its source-card/navigation status. This
explicitly bypasses the normal corrective task replacement, repeat independent
reviews/security gate, and final context-review delegation. Promotion is
recorded as accepting `HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-LOW-001` as
residual risk; MED-001 is to be corrected, not accepted.

## Objective

Provide a typed, testable secret-storage boundary backed by `keyring`, using
Linux Secret Service explicitly and without unsafe backend fallback. Keep
credential entry and storage primitives ready for Jev installation onboarding,
without implementing Jev provider selection, authenticated model discovery, or
runtime decision behavior in this task.

## Context and approved decisions

- Governing plan: `.harpia/tasks/future/system-one-evolution/005-secure-installation-credential-storage.md`.
- Dependencies 001 and 003 are promoted.
- The operator approved `keyring` as the library, with Linux Secret Service
  explicitly selected. A future Windows port may use `keyring`'s native Windows
  backend through Harpia's stable secret-store protocol.
- Jev is used only when explicitly selected as System One; Ollaya and `none`
  remain available and must not read or write Jev credentials.
- In the future Jev onboarding flow, collect the credential without terminal
  echo, validate it while held in memory, and persist it in the keyring only
  after validation succeeds. Preserve a successfully stored credential if a
  later installation step fails.
- `JEV_API` is a temporary override, never persisted. No secret may enter YAML,
  continuation JSON, arguments, logs, task files, or test artifacts.
- The installer and managed runtime use separate virtual environments; the
  keyring dependency belongs to the packaged runtime dependency set. This task
  does not add a credential value to either environment.
- Current global configuration supports only `ollaya` and `none`; Jev provider
  selection/configuration is not implemented by this task. The future onboarding
  task owns writing any non-secret credential reference only when Jev is chosen.
- Repository configuration strictly pins runtime dependencies. The reviewed
  PyPI release for this task is `keyring==25.7.0`; its Linux Secret Service
  backend must be explicitly selected and must fail closed if unavailable.

## Scope and non-goals

### Included

- Add a small Harpia-owned secret-store protocol for lookup, secure write,
  replacement, and read-only presence checks.
- Add a `keyring` adapter that explicitly uses the Linux Secret Service backend
  and rejects unavailable, null, or otherwise non-approved backends.
- Add a non-echo credential-input primitive for later installer onboarding.
- Keep secret-store references non-secret and stable for later global
  configuration use; this task must not activate Jev or write a Jev reference
  into an Ollaya/`none` installation.
- Support `JEV_API` as a temporary runtime/test override without persistence.
- Add fake-store and logging/config regression tests. Never use a developer's
  actual credential store in tests.
- Before gate selection, align future tasks 006 and 007 with the approved
  `keyring` boundary, provider-choice behavior, post-validation persistence, and
  later-installation-failure retention decision.

### Excluded

- Adding Jev to global provider configuration or installer provider choices.
- Authenticated Jev model discovery, credential validation requests, model
  selection, or System One readiness requests; task 007 owns onboarding and
  task 006 owns runtime provider behavior.
- Changes to decision use cases, the Ollaya protocol, or Ollaya/`none`
  configuration behavior.
- Standalone authentication commands, plaintext credential files, automatic
  credential removal on uninstall, or Windows implementation.
- Any real credential-store access in deterministic tests.

## Permitted files

- `pyproject.toml`
- `uv.lock` (operator-authorized lock-only correction; no other follow-up scope)
- Promotion administration only: `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005.md`, `.harpia/tasks/future/README.md`, `.harpia/tasks/future/system-one-evolution/README.md`, and `.harpia/tasks/future/system-one-evolution/005-secure-installation-credential-storage.md`
- New secret-store module(s) under `src/harpia/`
- Relevant global configuration types, limited to non-secret reference support
  that does not enable Jev before task 006/007
- Directly related installer secret-input helper(s), if needed for a reusable
  non-echo primitive
- `tests/test_secret_store.py` (new)
- `tests/test_project_config.py`
- `tests/test_logging.py`
- `.harpia/tasks/future/system-one-evolution/006-jev-runtime-provider.md`
- `.harpia/tasks/future/system-one-evolution/007-jev-installation-onboarding.md`

Do not edit other application, installer, decider, or task files.

## Acceptance criteria

- [x] Harpia owns a small protocol separating credential policy from the
  `keyring` library and Linux backend details.
- [x] The Linux adapter explicitly selects Secret Service and never silently
  falls back to plaintext, null, or another unapproved backend.
- [x] The adapter supports lookup, presence-only checks, secure writes, and
  replacement; replacing an existing credential requires explicit confirmation
  at the owning interaction boundary.
- [x] The input primitive does not echo the entered credential.
- [x] If the platform cannot provide non-echoing input (including getpass
  fallback behavior), fail closed instead of reading through an echoing fallback.
- [x] Missing/unavailable/locked keyring conditions produce a bounded,
  sanitized failure; no plaintext fallback is created.
- [x] `JEV_API` can be read as a temporary override but is never persisted by
  the store or configuration layer.
- [x] Configuration and serialized values contain no credential value; this
  task does not select/configure Jev or write a Jev reference for Ollaya/`none`.
- [x] Tests use fake storage/backend behavior and assert synthetic secret values
  are absent from this task's error, log, and configuration outputs. Existing
  continuation-state coverage verifies its closed non-secret field set; this
  task adds no subprocess arguments or secret-bearing artifacts.
- [x] Future task 006 specifies runtime lookup through Harpia's secret-store
  boundary rather than direct backend coupling.
- [x] Future task 007 specifies explicit Jev/Ollaya/none selection, hidden
  credential entry, validation before persistence, temporary `JEV_API`
  behavior, no automatic provider fallback, and retention after later
  installation failure.

## Verification

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q tests/test_secret_store.py tests/test_project_config.py tests/test_logging.py
```

### Architect full-suite gate

```bash
.venv/bin/python -m pytest -q
```

### Other checks

```bash
.venv/bin/python -m ruff check src tests
.venv/bin/python -m mypy src
git diff --check
```

The architect runs the full suite after the implementer's perimeter tests pass
and before reviewer/gate launch. Record exact commands, exit codes, warnings, and
limitations. Additional backend checks must use a fake or isolated keyring, not
a user's real keyring.

### Post-suite boundary

After the architect records a passing full suite, reviewers and gates do not
rerun repository test suites unless the architect explicitly authorizes the
exact command in this task. Supplemental custom tests must run only in isolated
`/tmp/opencode/HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005/` workspaces. Any
application/test change after the full-suite pass invalidates that evidence and
requires the architect to rerun the full suite before review.

## Optional gate selection

The signed task and requested future-card alignment were written before calling
Harpia MCP `select_gates`.

- Available registered optional gate IDs: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `database-reviewer`, `design-reviewer`.
- Selector status: `selected`.
- Answers: `qa-engineer: no`, `security-reviewer: yes`, `mcp-specialist: no`,
  `database-reviewer: no`, `design-reviewer: no`.
- Suggested and selected gates: `security-reviewer`.
- Unclear gates: none.
- Operator confirmation: not required.
- Selector evidence: Harpia MCP `select_gates` returned
  `status=selected`, `suggested_gates=["security-reviewer"]`, and
  `operator_confirmation_required=false`.

The independent reviewer pair remains mandatory. Launch only the selected
security gate plus the required reviewer pair and implementer.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results:
  - Initial call: overall `human_review_required`; both findings had
    `human_review_required`, no alerts, and diagnostic `finding_malformed`;
    `original_findings_preserved=true`.
  - Retry with the adapter's required `id`/`content`/`references` shape:
    overall `human_review_required`; `original_findings_preserved=true`;
    `automatic_correction=false`; `automatic_promotion=false`.
  - `HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-MED-001` (position 0):
    status `human_review_required`; alerts `[]`; diagnostic
    `review_context_unavailable`; dimensions returned
    `evidence_relation=aligned`, `scope_relation=outside`,
    `reachability=reachable`, `solution_proportionality=scope_expansion`,
    `criterion_relation=missing`.
  - `HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-LOW-001` (position 1):
    status `human_review_required`; alerts `[]`; diagnostic
    `review_context_unavailable`; dimensions returned
    `evidence_relation=aligned`, `scope_relation=within`,
    `reachability=reachable`, `solution_proportionality=scope_expansion`,
    `criterion_relation=missing`.
- Finding-analysis limitations: The initial payload omitted the adapter-required
  `content` field and was malformed. The corrected retry still returned
  `review_context_unavailable` and human review is required. The MCP operation
  was advisory and took no automatic action.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Ollaya gate answers: `qa-engineer: no`, `security-reviewer: yes`,
  `mcp-specialist: no`, `database-reviewer: no`, `design-reviewer: no`.
- Suggested gates: `security-reviewer`.
- Operator confirmation for unclear results: not required.
- Required specialized gate: `security-reviewer`, subject to canonical selector
  result and availability.
- Context reviewer: required after implementation, tests, and code reviews,
  before promotion.
- Check registered roles, project configuration, harness availability,
  permission profile, scope, and model availability before each delegation.
- Independent-review reports: `reviewer` and `reviewer-2` completed; security
  gate completed with no finding. Their reports were not shared before
  completion.
- Reviewer model-family diversity: unknown; no model assignments are exposed in
  project or harness role configuration.

## Worktree plan

Not parallelized. This task has one shared secret-store/config boundary and
future-card updates that should be completed in the primary worktree.

## Risks and open decisions

- The keyring facade may discover different backends from ambient environment;
  the implementation must enforce the approved Secret Service backend.
- Secret Service requires an available user D-Bus/keyring service; installation
  behavior is fail-closed when persistent Jev storage is required and the
  backend is unavailable.
- A non-secret credential reference is defined for later use, but task 005 must
  not enable Jev configuration before tasks 006/007.
- The operator explicitly decided that a validated, persisted credential is
  retained if a later installation step fails. No compensation/removal is
  attempted by this task.
- `keyring` is installed as a runtime dependency even for installations using
  Ollaya or `none`; its backend is invoked only by explicit Jev-related use in
  later tasks.
- The task and future-card paths under `.harpia/tasks/` are ignored by Git in
  this checkout. Their content was updated in the working directory but is not
  represented in `git diff` or tracked status. No force-add or commit was
  authorized.
- Independent agent model-family identities are not exposed by the project
  configuration or delegation tool, so cross-family reviewer diversity cannot
  be claimed.

## Completion evidence

### Implementer report

- Implementer: `backend-developer`, registered and configured with the
  `implementation` profile; its source and task whitelist were inspected before
  delegation.
- Changed application/test files: `src/harpia/secret_store.py`,
  `pyproject.toml`, `tests/test_secret_store.py`, and
  `tests/test_project_config.py`.
- TDD:
  - Initial secret-store perimeter run failed during collection with
    `ModuleNotFoundError: harpia.secret_store` (exit 2).
  - The initial implementation passed the perimeter tests (56 passed).
  - A warning-fallback regression first failed as intended (1 failed, 56
    passed; the implementer did not report the shell exit code), then passed
    after the fail-closed change (57 passed).
  - The final `stacklevel=2` test-only lint adjustment passed the perimeter
    tests again (57 passed).
- No actual `JEV_API` value or user's keyring was accessed.

### Architect verification

| Command | Result |
|---|---|
| `uv pip install --python .venv/bin/python keyring==25.7.0` | Exit 0; installed keyring and six transitive packages because the project `.venv` had no pip and did not yet contain the declared dependency. |
| `.venv/bin/python -c 'from keyring.backends.SecretService import Keyring; print(Keyring.__module__)'` | Exit 0; output `keyring.backends.SecretService`. Import only; no keyring service was accessed. |
| `.venv/bin/python -m pytest -q tests/test_secret_store.py tests/test_project_config.py tests/test_logging.py` | Exit 0; 57 passed (implementer's final perimeter run). |
| `.venv/bin/python -m pytest -q` | Exit 0; 699 passed in 189.16s after the lock-only correction. |
| `.venv/bin/python -m ruff check src tests` | Exit 0; all checks passed on the final tree. |
| `.venv/bin/python -m mypy src` | Exit 0; success, no issues in 83 source files. |
| `git diff --check` | Exit 0; no output. |
| `uv lock` | Exit 0; added keyring 25.7.0 and its locked dependency graph to `uv.lock` (operator-authorized lock-only correction). |
| `uv lock --check` | Initial supplemental check exited 1 before correction; final check exited 0 after updating `uv.lock`. |
| `uv sync --locked --dry-run` | Exit 0; lock-based sync plan resolved successfully without applying the plan. |

Earlier verification attempts exposed and corrected: an E501 test line, a
missing installed keyring dependency/untyped backend factory, and B028 for the
simulated `GetPassWarning`; all final declared checks pass. No live Jev request,
real Secret Service read/write, or end-to-end installer provider selection was
run; those are outside Task 005 and the available tests use fake storage.

## Deviation report and operator disposition

### Critical

None.

### High

None.

### Medium

#### HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-MED-001

- **Source:** `reviewer`
- **File and line:** `pyproject.toml:16`; `uv.lock:657-688`
- **Violated criterion:** The approved runtime dependency must be reproducible
  from the project's dependency lock, consistent with strict dependency pinning.
- **Evidence:** `keyring==25.7.0` is present in `pyproject.toml`, but the
  `harpia-framework` dependency list and `requires-dist` metadata in `uv.lock`
  initially omitted it. After the operator's lock-only authorization, `uv.lock`
  now lists keyring in the package and `requires-dist` entries; `uv lock --check`
  now exits 0.
- **Cause:** The dependency declaration was added without regenerating the
  lockfile.
- **Impact:** A locked environment may fail to synchronize or omit keyring,
  causing secure-store initialization to fail.
- **Potential solution:** Update and verify `uv.lock` to match `pyproject.toml`.
- **Disposition:** Resolved by the architect's authorized `uv.lock` update and
  final lock checks; no reviewer re-review was run after the update under the
  operator's explicit no-subagent override.

### Low

#### HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-LOW-001

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/secret_store.py:69-75`;
  `tests/test_secret_store.py:59-72`
- **Violated criterion:** Replacement of an existing credential requires
  explicit confirmation.
- **Evidence:** `store()` checks presence and then separately writes. Concurrent
  callers could both observe an empty reference; the later write could replace
  the earlier one without confirmation. The test verifies sequential
  replacement only. No concurrent test or live concurrency behavior was run.
- **Cause:** Presence check and write are not an atomic operation.
- **Impact:** Concurrent credential enrollment could silently replace a
  credential.
- **Potential solution:** Define an approved concurrency guarantee and enforce
  atomic create/replace or another serialized write boundary.
- **Disposition:** Operator approved promotion after the lock-only correction;
  this LOW concurrency risk is accepted as residual, not corrected. It remains
  an unobserved potential risk.

### Informational

- `security-reviewer` reviewed the pre-lock-correction tree and confirmed no
  applicable security finding. It did not review the post-correction lockfile.
- Task and future-task files are ignored by Git in this checkout; their working
  tree updates are not represented in tracked `git diff`.
- Cross-family diversity between implementer/reviewers could not be verified
  because delegated model assignments are not exposed.

MED-001 is resolved. LOW-001 is accepted residual risk. The operator authorized
promotion after the lock-only correction and verification. No corrective task
or new subagent delegation was created.

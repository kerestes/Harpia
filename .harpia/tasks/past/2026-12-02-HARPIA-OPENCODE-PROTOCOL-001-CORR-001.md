---
signature_version: 2
task_id: HARPIA-OPENCODE-PROTOCOL-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-02'
module: adapters/harness/opencode
objective: Safely persist and verify OpenCode's explicit 2026-07-28 protocol for Harpia
  registration
scope_summary: Correct accepted OpenCode JSONC integrity and registration postcondition
  findings while adding the operator-approved protocol setting
keywords:
- jsonc
- mcp
- opencode
- protocol
- registration
- tests
origin_task: .harpia/tasks/past/2026-11-28-HARPIA-LAUNCHER-HARNESS-REGISTRATION-CORRECTION.md
replacement_task: .harpia/tasks/past/2026-12-03-HARPIA-OPENCODE-PROTOCOL-001-CORR-002.md
accepted_findings:
- harpia-cycle7-medium-001
- harpia-cycle7-medium-003
result_summary: null
verification_summary: null
source_path: .harpia/tasks/past/2026-11-28-HARPIA-LAUNCHER-HARNESS-REGISTRATION-CORRECTION.md
---
# Task: Safe OpenCode MCP protocol registration

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-OPENCODE-PROTOCOL-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-02'
module: adapters/harness/opencode
objective: Safely persist and verify OpenCode's explicit 2026-07-28 protocol for Harpia
  registration
scope_summary: Correct accepted OpenCode JSONC integrity and registration postcondition
  findings while adding the operator-approved protocol setting
keywords:
- jsonc
- mcp
- opencode
- protocol
- registration
- tests
origin_task: .harpia/tasks/past/2026-11-28-launcher-harness-registration-correction.md
replacement_task: .harpia/tasks/current.md
accepted_findings:
- harpia-cycle7-medium-001
- harpia-cycle7-medium-003
result_summary: null
verification_summary: null
source_path: .harpia/tasks/past/2026-11-28-launcher-harness-registration-correction.md
```

## Lifecycle events

```yaml
events:
  - type: corrective_cycle_authorized
    date: '2026-12-02'
    origin_task: .harpia/tasks/past/2026-11-28-launcher-harness-registration-correction.md
    accepted_findings:
      - HARPIA-CYCLE7-MEDIUM-001
      - HARPIA-CYCLE7-MEDIUM-003
    operator_instruction: >
      Write extensive tests first. After implementation, the architect must
      determine whether test coverage is sufficient. If it is not, return the
      task to the implementer for additional tests and do not start reviews or
      optional gates until the architect accepts test sufficiency.
  - type: selected_optional_gates
    date: '2026-12-02'
    gates:
      - qa-engineer
      - mcp-specialist
    not_selected:
      - security-reviewer
      - catalog-curator
  - type: architect_test_sufficiency_accepted
    date: '2026-12-02'
    evidence: >
      Architect reviewed the expanded tests and independently reran the task
      verification commands before launching any reviewer or gate.
  - type: initial_reviews_consolidated
    date: '2026-12-02'
    evidence: >
      reviewer and mcp-specialist reported no findings; reviewer-2 and
      qa-engineer reported findings. The architect independently reproduced
      the concurrent-write loss, JSONC comment-token fusion, and stale
      multi-layer conflict preservation behavior. No findings were sent to
      agents before their initial reports completed.
  - type: corrective_cycle_deprecated
    date: '2026-12-03'
    replacement_task: .harpia/tasks/current.md
    accepted_findings:
      - HARPIA-OPENCODE-MEDIUM-001
      - HARPIA-OPENCODE-MEDIUM-002
      - HARPIA-OPENCODE-MEDIUM-003
      - HARPIA-OPENCODE-LOW-001
      - HARPIA-OPENCODE-LOW-002
    operator_authorization: >
      The operator authorized a new corrective cycle and selected the
      recommended fail-closed behavior for previously owned stale conflicting
      layers; see the replacement task for bounded criteria.
```

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: The operator authorized launching the correction cycle on
  2026-12-02 and selected `qa-engineer` and `mcp-specialist`.
- Origin task: `.harpia/tasks/past/2026-11-28-launcher-harness-registration-correction.md`
- Replacement task: `.harpia/tasks/current.md`

## Objective

Make Harpia's OpenCode global registration persist and verify
`"protocol": "2026-07-28"` for its stdio server without corrupting unrelated
JSON or JSONC configuration. Correct only the accepted origin findings listed
in this task and the operator-approved protocol requirement.

## Context and approved decisions

- OpenCode 2.4.2 logs showed the Harpia server responding to
  `server-discover-probe-1` with `supportedVersions: ["2026-07-28"]`, followed
  by an incompatible initialize-handshake failure.
- Public OpenCode issue
  <https://github.com/anomalyco/opencode/issues/66577> reports this exact
  intermittent stdio probe/initialize failure on v2.4.2 and documents pinning
  the protocol as a workaround.
- `OpenCodeAdapter.definition()` currently returns only `type` and `command`.
  The ordinary registration path invokes `opencode mcp add` and trusts its exit
  status without rereading the resulting entry.
- The adapter already reads `opencode.json` and `opencode.jsonc`, and writes
  structured configuration for stale-entry migration. Its trailing-comma
  cleanup has an accepted string-corruption defect:
  `HARPIA-CYCLE7-MEDIUM-001`.
- The accepted origin finding
  `HARPIA-CYCLE7-MEDIUM-003` requires verifying the actual Harpia entry after
  CLI registration before reporting success.
- The accepted task context is
  `.harpia/tasks/past/2026-11-28-launcher-harness-registration-correction.md`.
- The operator has not authorized changes to their real home configuration.
  All implementation tests must use isolated temporary homes and fixtures.

## Scope and non-goals

### Included

- Add the OpenCode-specific 2026-07-28 protocol to the canonical Harpia
  registration definition.
- Ensure that, after the OpenCode CLI registers Harpia, the protocol is
  persisted on the existing reserved entry without replacing its other fields.
- Reread and verify the resulting effective Harpia definition before reporting
  successful registration.
- Correct the JSONC trailing-comma handling needed for safe structured
  read-modify-write, with extensive regression tests.
- Preserve unrelated settings and fail safely on malformed, conflicting, or
  concurrently changed configuration rather than claiming success.
- Keep the work OpenCode-specific; do not alter Codex or Claude Code
  registrations.

### Excluded

- Editing the operator's real `~/.config/opencode/` files or running a live
  registration against them.
- Implementing automatic reconnect or a `harpia reconnect --mcp` command.
- Changing FastMCP, the MCP server tools, launcher, or protocol behavior.
- Broadly correcting other accepted OpenCode findings, including multi-layer
  rollback, stale-reference matching, or real absolute-path CLI interoperability.
- Adding a new dependency or generic JSON/JSONC configuration framework.
  If a safe implementation cannot meet the acceptance criteria within this
  constraint, stop and report the blocker for an operator decision.

## Permitted files

- `.harpia/tasks/current.md`
- `src/harpia/adapters/harness/opencode.py`
- `tests/test_harness_adapters.py`
- `tests/test_mcp_runtime_corrections.py`
- Origin task lifecycle metadata only:
  `.harpia/tasks/past/2026-11-28-launcher-harness-registration-correction.md`

No other files may be modified without a new operator decision.

## Acceptance criteria

- [ ] Implementer adds and runs focused tests before changing implementation;
      the tests demonstrate the current missing-protocol and JSONC string
      corruption failures.
- [ ] Fresh OpenCode CLI registration results in a persisted Harpia definition
      containing `type: local`, the requested command, and
      `protocol: "2026-07-28"`.
- [ ] Protocol application changes only the `protocol` field on an existing
      Harpia entry; existing command, environment, cwd, timeouts, and other
      entry fields are preserved.
- [ ] Registration rereads the configuration and reports success only if the
      expected Harpia command and protocol are present.
- [ ] A successful CLI exit followed by a missing, malformed, mismatched, or
      unreadable postcondition is not reported as completed.
- [ ] JSON and JSONC fixtures preserve all parsed values unrelated to the
      Harpia protocol mutation, including strings containing `,}`, `,]`,
      escaped quotes, and backslashes; comments containing delimiter-like text
      and legal trailing commas are covered.
- [ ] Malformed/ambiguous configuration and a detected concurrent file change
      fail without overwriting the newer or unreadable user configuration.
- [ ] Tests cover existing Harpia entry options, unrelated servers/settings,
      JSON and JSONC targets, stale-entry migration, idempotency, and the
      registration ownership/postcondition behavior affected by the new
      protocol field.
- [ ] No Codex or Claude Code registration output changes.
- [x] The architect explicitly accepts test sufficiency before any independent
      review or optional gate begins.

## Verification

Implementer and architect must record exact commands, exit codes, and output
summaries:

- `uv run pytest tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py`
- `uv run pytest`
- `uv run ruff check src/harpia/adapters/harness/opencode.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py`
- `uv run mypy src/harpia`
- `git diff --check`

The focused tests must first fail against the pre-change implementation and
then pass after the implementation. All tests use temporary configuration
roots; do not invoke the real user's registration or mutate their OpenCode
configuration.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator: `qa-engineer`, `mcp-specialist`
- Optional gates recommended but not selected: `security-reviewer`
- Optional gates not relevant: `catalog-curator`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- Architect test-sufficiency checkpoint: after implementer completion and
  before reviewers/gates. If tests are insufficient, return to the implementer
  for test additions and rerun verification; do not launch reviewers/gates until
  the architect records sufficiency.

## Worktree plan

Not parallelized. The implementation and tests share the same OpenCode adapter
behavior and files.

## Risks and open decisions

- OpenCode protocol configuration is verified here against the operator's
  OpenCode 2.4.2 evidence. No broader minimum OpenCode version is invented.
- The existing JSONC parser/writer may not preserve comments or formatting.
  The required contract is semantic preservation of all unrelated parsed
  values; malformed or ambiguous input must fail closed.
- The existing accepted dual-layer rollback and stale-reference residuals are
  outside this task.

## Completion evidence

### Implementer TDD evidence

- Before implementation, the focused OpenCode test run exited `1` with
  5 failures and 5 passes. Failures covered the missing protocol, entry-field
  preservation, absent postcondition verification, and JSONC string corruption.
- In the architect-requested test-expansion pass, the targeted new regression
  selection exited `1` with 4 failures and 3 passes for ownership mismatch,
  unterminated comments, duplicate keys, and conflicting layers.
- The implementer reports the focused and full verification commands passed
  after implementation; the architect independently reran all declared
  verification commands below.

### Architect verification and test-sufficiency checkpoint — 2026-12-02

- `uv run pytest tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py`
  — exit 0; 31 passed in 0.57s.
- `uv run pytest` — exit 0; 324 passed in 44.99s.
- `uv run ruff check src/harpia/adapters/harness/opencode.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py`
  — exit 0; all checks passed.
- `uv run mypy src/harpia` — exit 0; no issues in 77 source files.
- `git diff --check` — exit 0.
- Test coverage reviewed and accepted before starting reviewers/gates. It covers
  fresh CLI registration, preservation of existing Harpia options, JSON/JSONC
  lexical edge cases, duplicate keys, malformed and unsafe post-write targets,
  conflicting global layers, detected concurrent changes, postcondition
  validation, stale migration, idempotency, and ownership observation. All test
  configuration roots are temporary. This checkpoint is not a code review or
  promotion decision.

## Deviation report and operator disposition

### Critical

None.

### High

None.

### Medium

#### HARPIA-OPENCODE-MEDIUM-001 — Concurrent configuration edit can be overwritten

- **Source:** `qa-engineer`; independently reproduced by architect.
- **File and line:** `src/harpia/adapters/harness/opencode.py:258-265, 291-294`;
  `src/harpia/adapters/harness/base.py:145-157`.
- **Violated criterion:** AC7 requires detected concurrent changes to fail
  without overwriting newer configuration; the approved safety contract is to
  avoid lost user edits.
- **Evidence:** The adapter rereads and compares layers, then later calls
  `write_json`. An architect probe changed `theme` immediately before the
  atomic replace. Registration returned `completed`, and the final file
  restored the older `theme` value, losing the concurrent edit.
- **Cause:** The compare and replacement are separate operations; the writer
  does not verify that the exact file snapshot is still current at the write
  boundary.
- **Impact:** A user's concurrent OpenCode configuration update can be lost
  while Harpia reports success.
- **Potential solution:** Add a deterministic test at the replacement boundary
  and choose a commit strategy that detects/refuses a changed file before
  replacing it. If non-cooperating writers make that guarantee impossible,
  narrow the contract and return a non-success result rather than claiming
  race-free protection.
- **Disposition:** Confirmed deviation; pending operator decision.

#### HARPIA-OPENCODE-MEDIUM-002 — JSONC comment removal fuses adjacent tokens

- **Source:** `reviewer-2`; independently reproduced by architect.
- **File and line:** `src/harpia/adapters/harness/opencode.py:500-516`.
- **Violated criterion:** AC6/AC7 and the scope require semantic preservation
  and fail-closed handling of malformed or ambiguous configuration.
- **Evidence:** The architect verified
  `{"a":1/*c*/2}` becomes `{"a":12}`,
  `{"a":tru/*c*/e}` becomes `{"a":true}`,
  `{"a":nu/*c*/ll}` becomes `{"a":null}`, and
  `{"a":1./*c*/5}` becomes `{"a":1.5}`. The parser accepts these invalid
  JSONC documents and may rewrite unrelated values.
- **Cause:** The comment-stripping pass deletes comments without ensuring the
  characters on either side remain separated as JSON tokens.
- **Impact:** Malformed user configuration may be accepted and semantically
  changed during protocol persistence or migration.
- **Potential solution:** Treat comments as token-separating whitespace or use
  a strict tokenizer; add regression tests proving malformed token fusion is
  rejected without a write.
- **Disposition:** Confirmed deviation; pending operator decision.

#### HARPIA-OPENCODE-MEDIUM-003 — Conflict guard can leave previously owned stale commands in place

- **Source:** `reviewer-2`; independently reproduced by architect.
- **File and line:** `src/harpia/adapters/harness/opencode.py:189-196`;
  stale migration at `:90-142`; `src/harpia/install/registration.py:68-82`.
- **Violated criterion:** The correction must not strand an owned MCP
  registration on a replaced managed runtime while treating registration as
  a warning.
- **Evidence:** With two global layers containing the same old Harpia command
  but different per-layer environment values, a `previously_owned=True`
  registration returned `preserved` and left both old commands unchanged.
  The install coordinator treats `preserved` as a warning and continues.
- **Cause:** The new layer-conflict check compares the entire entries and
  returns `preserved` before stale migration, without considering
  `previously_owned`.
- **Impact:** Reinstallation may leave OpenCode pointing at the old managed
  launcher after that runtime has been replaced.
- **Potential solution:** Decide whether previously owned stale entries should
  abort reinstall or be migrated layer-by-layer with preserved options and
  adequate rollback. Do not broaden this automatically because the wider
  multi-layer rollback finding is outside this task.
- **Disposition:** Confirmed behavior/risk; pending operator decision on
  whether to correct within scope or accept/defer as residual risk.

### Low

#### HARPIA-OPENCODE-LOW-001 — Unreadable postcondition has no focused test

- **Source:** `reviewer-2`.
- **File and line:** `tests/test_harness_adapters.py`,
  `tests/test_mcp_runtime_corrections.py`; read error boundary at
  `src/harpia/adapters/harness/opencode.py:462-466`.
- **Violated criterion:** AC5 explicitly includes an unreadable
  post-registration configuration; the operator required extensive scenario
  coverage before review.
- **Evidence:** Tests cover missing, malformed, mismatched, and symlinked
  postconditions, but no injected `OSError`/read failure after CLI execution
  was found.
- **Cause:** The test expansion did not include a post-CLI read failure case.
- **Impact:** The existing exception handling is not locked by a regression
  test for this branch.
- **Potential solution:** Add a temporary-home test that injects a read failure
  during the postcondition reread and asserts registration is not completed.
- **Disposition:** Confirmed coverage deviation; pending operator decision.

#### HARPIA-OPENCODE-LOW-002 — Active task signature YAML is malformed

- **Source:** `reviewer-2`; independently verified by architect.
- **File and line:** `.harpia/tasks/current.md:8-9`.
- **Violated criterion:** The signed task header must remain valid YAML and
  match the task-signature schema.
- **Evidence:** `status: under-review` is indented under `kind: corrective`;
  parsing the signature block with PyYAML raises `ScannerError`.
- **Cause:** A task-status edit introduced incorrect indentation.
- **Impact:** YAML consumers cannot parse the active signed header.
- **Potential solution:** Correct the indentation and validate that the
  signature block parses as the expected top-level mapping.
- **Disposition:** Confirmed task-record defect; pending operator decision.

### Informational

#### HARPIA-OPENCODE-INFO-001 — Multi-layer rollback exposure remains outside scope

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/adapters/harness/opencode.py:272-294`;
  `src/harpia/install/registration.py:94-106`.
- **Violated criterion:** None in this correction scope; the wider accepted
  multi-layer rollback limitation is explicitly excluded.
- **Evidence:** Protocol persistence can write multiple global layers, while
  the install coordinator snapshot boundary captures only the adapter target.
- **Cause:** Existing narrow snapshot ownership does not cover every layer
  the adapter may update.
- **Impact:** A later failure could leave a changed non-target layer.
- **Potential solution:** Track as residual risk and handle only in a separately
  authorized multi-layer rollback task.
- **Disposition:** Out of scope; not represented as fixed by this task.

#### HARPIA-OPENCODE-INFO-002 — Live OpenCode interoperability was not exercised

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`, and
  `mcp-specialist`.
- **File and line:** Environment limitation; no application file.
- **Violated criterion:** None; the task expressly prohibits mutating or
  registering against the operator's real configuration.
- **Evidence:** All tests used temporary homes and mocked CLI behavior. The
  user's live global config currently has no Harpia entry, and `opencode mcp
  list` reports no servers configured.
- **Cause:** Safe scope excluded live user configuration and real CLI
  registration.
- **Impact:** The adapter behavior is unit/integration-fixture verified, not
  live OpenCode verified.
- **Potential solution:** After disposition and a separately authorized
  isolated live-CLI experiment, verify the installed registration in a
  disposable OpenCode home.
- **Disposition:** Environment/scope limitation; not a passed live test.

### Reviewer-family limitation

`reviewer-2` reported model family `mimo`. The implementer's and `reviewer`
model families are unknown; full cross-family diversity cannot be confirmed.
No diversity claim is made.

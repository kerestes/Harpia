---
signature_version: 2
task_id: HARPIA-OPENCODE-MCP-HEALTH-001
kind: standard
status: deprecated
date: '2026-12-05'
module: install.harness-health
objective: Replace OpenCode human-readable MCP health parsing with structured API
  verification and bounded readiness retries.
scope_summary: Use OpenCode V2 MCP JSON status, retry cold-location startup, preserve
  guarded protocol fallback.
keywords:
- api
- health
- mcp
- opencode
- pending
- protocol
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-05-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: Resilient OpenCode MCP health verification

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-OPENCODE-MCP-HEALTH-001
kind: standard
status: deprecated
date: 2026-12-05
module: install.harness-health
objective: Replace OpenCode human-readable MCP health parsing with structured API verification and bounded readiness retries.
scope_summary: Use OpenCode V2 MCP JSON status, retry cold-location startup, preserve guarded protocol fallback.
keywords:
  - opencode
  - mcp
  - health
  - api
  - pending
  - protocol
origin_task: null
replacement_task: .harpia/tasks/current.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
```

## Lifecycle events

```yaml
events:
  - type: operator_authorization
    date: 2026-12-05
    summary: Operator authorized the canonical development cycle after closing the scope.
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `ok. entao vamos aumentar o tempo de espera 5 tentativas com delay de 2 segundos. ... perfeito, fechamos o escopo poe lancar a task com o ciclo canonico` on 2026-12-05
- Origin task: none
- Replacement task: .harpia/tasks/current.md

## Objective

Make selected OpenCode installation health verification prove the reserved
`harpia` MCP server through OpenCode's structured V2 MCP API rather than
human-readable CLI output. The verifier must tolerate OpenCode's cold-location
startup race without accepting a false positive, and must preserve the existing
registration, rollback, and protocol-negotiation boundaries.

## Context and approved decisions

- The relevant architecture and current implementation facts are in
  `.harpia/context/index.md`, `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
  `.harpia/context/observability.md`.
- OpenCode's `opencode mcp list` renders Unicode icons and is not a machine
  contract. OpenCode V2 exposes structured `GET /api/mcp` data through the
  `mcp.list` API operation in current releases.
- The API route is confirmed in OpenCode V2 `2.0.0`; that release uses the
  operation identifier `v2.mcp.list`. Later V2 releases use `mcp.list`. The
  route is the compatibility boundary; OpenCode 1.x is not supported by this
  task.
- OpenCode's MCP API can initially return an empty catalog or `pending` while a
  cold location is loading. This is a known upstream behavior documented by
  OpenCode issue `#54192`.
- The operator approved five total health attempts with a two-second delay
  between attempts. There is no delay after the final attempt.
- A structured `connected` status is required for success. Empty data,
  missing `harpia`, and `pending` are retryable during the bounded readiness
  window. `failed`, `needs_auth`, `disabled`, malformed API data, and
  exhausted retries fail closed.
- The existing protocol fallback remains restricted to an explicitly
  recognized OpenCode protocol-negotiation failure. A readiness timeout or
  `pending` state must not by itself force protocol `2026-07-28`.
- No application source generation, global configuration schema change,
  OpenCode configuration ownership change, or general retry framework is
  authorized.
- The API is experimental upstream. The implementation must validate its
  response shape and fail closed when the endpoint or compatibility contract
  is unavailable.

## Scope and non-goals

### Included

- Replace OpenCode selected-harness health verification's human-readable status
  parsing with structured JSON API retrieval.
- Support the OpenCode V2 API compatibility boundary, including the route and
  operation-name difference between V2 `2.0.0` and later V2 releases.
- Pass the installation/project directory as the API location.
- Implement exactly five total health attempts with a two-second delay between
  attempts.
- Distinguish retryable cold-start states from terminal structured failures.
- Preserve exact named-server, configuration, command, type, and supported
  protocol checks already owned by the OpenCode adapter.
- Add deterministic tests for empty, pending, connected, failed, malformed,
  unavailable, and protocol-negotiation paths, including no fallback caused
  solely by pending startup.

### Excluded

- Supporting OpenCode 1.x's incompatible server API.
- Parsing `opencode mcp list` output as the primary health contract.
- Accepting arbitrary substring matches such as `contains harpia and connected`.
- Changing the fresh-registration protocol default.
- Triggering protocol fallback for generic startup delay, empty API data, or
  `pending`.
- Changing OpenCode's own service, API, MCP catalog, or startup behavior.
- Changes to Claude Code, Codex, Ollaya onboarding, project initialization,
  global configuration schema, or unrelated installer behavior.
- Adding a new generic subprocess retry abstraction.
- Real user configuration mutation as a test fixture.

## Permitted files

- `src/harpia/adapters/harness/base.py`
- `src/harpia/adapters/harness/opencode.py`
- `tests/test_harness_adapters.py`
- `tests/test_install_mcp_resilience.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_install_real.py`

No other application, context, agent, skill, catalog, task, or harness-output
files may be modified by the implementer.

## Acceptance criteria

- [ ] OpenCode health verification obtains structured JSON from the V2 MCP API,
      not from the formatted `opencode mcp list` text.
- [ ] The implementation supports the V2 `2.0.0` route and later V2 operation
      naming without claiming OpenCode 1.x compatibility.
- [ ] The requested location directory is sent to OpenCode and is not silently
      replaced by the service's default location.
- [ ] The verifier performs five total attempts with exactly two seconds
      between attempts and no unbounded wait.
- [ ] An initial empty API catalog or `pending` Harpia status is retried and a
      later structured `connected` status succeeds.
- [ ] Exactly one structured `harpia` record is required; unrelated names,
      duplicate names, absent status objects, unknown statuses, and malformed
      JSON fail closed.
- [ ] Structured `failed`, `needs_auth`, and `disabled` states fail with bounded
      sanitized diagnostics and are not converted into success.
- [ ] Pending/empty readiness exhaustion does not trigger protocol fallback.
- [ ] Explicit recognized protocol-negotiation failure retains the existing
      guarded `2026-07-28` fallback behavior.
- [ ] Existing rollback and selected-harness failure behavior remains intact.
- [ ] Tests cover the retry sequence, terminal statuses, API compatibility,
      location forwarding, malformed responses, and protocol-fallback boundary.
- [ ] All declared verification commands pass.

## Verification

- `uv run pytest -q tests/test_harness_adapters.py`
- `uv run pytest -q tests/test_install_mcp_resilience.py`
- `uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py`
- `uv run pytest -q tests/test_mcp_runtime_corrections.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- A bounded isolated live probe may use a synthetic HOME/XDG root and the
  installed OpenCode V2 CLI. It must not use real credentials or leave changes
  in the developer's global configuration.

## Optional gate selection

- Proposed gates: `qa-engineer`, `mcp-specialist`.
- Gate selection was not completed because the Harpia `select_gates` MCP tool
  became unavailable in the tool catalog during launch.
- No optional gate is selected or launched without explicit operator selection.
- This is a tooling limitation, not evidence that either gate passed.
- Mandatory independent reviewers remain required.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available: `qa-engineer`, `mcp-specialist`
- Ollaya gate answers: unavailable because the gate-selection tool was
  unavailable
- Suggested gates: `qa-engineer`, `mcp-specialist`
- Operator confirmation for unclear results: pending; no optional gate launch
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and independent
  review, before promotion.

## Worktree plan

Not parallelized. One implementer owns the permitted application and test files.
The architect verifies the current repository and declared commands before
launching independent review.

## Risks and open decisions

- OpenCode's `/api/mcp` is an experimental upstream API and may evolve. The
  adapter must validate responses and fail closed rather than silently fall
  back to text heuristics.
- OpenCode's known cold-location race can persist beyond the bounded window or
  return an empty catalog even when configuration exists. The task records the
  resulting failure as a bounded diagnostic, not as proof that no registration
  exists.
- OpenCode status `connected` may precede full tool-catalog availability in
  some upstream versions. This task's approved contract verifies connection
  status only; it does not invent a separate tool-catalog endpoint contract.
- Real native interoperability beyond the locally available OpenCode V2 CLI
  remains environment-limited. No Codex or Claude Code behavior is changed or
  claimed.
- The task-signing MCP tool was unavailable in the current tool catalog. The
  signature metadata was authored from the repository template and this
  limitation is recorded rather than presented as signing evidence.

## Completion evidence

To be filled with exact commands, exit codes, warnings, limitations, TDD
evidence, review reports, gate selection, and final disposition.

## Deviation report and operator disposition

No implementation or review findings exist yet.

## Architect audit and authorized correction continuation

On 2026-12-05, the architect independently inspected the implementer's diff
before review launch and found a blocking implementation deviation:

- The real OpenCode V2 API response includes a `location` member alongside
  `data`, but `_parse_opencode_mcp_api` required the top-level key set to be
  exactly `{"data"}`.
- `integrationID` is optional in the OpenCode MCP server schema, but the
  parser required it in every server record.
- The focused tests passed with incomplete fixtures and therefore did not
  prove the actual API envelope.

The operator explicitly authorized appending this correction scope to the
active task and recalling the same implementer instance. The correction is
limited to:

- accept and validate the documented OpenCode API envelope containing
  `location` and `data`;
- treat `integrationID` as optional according to the supported V2 schema;
- preserve strict validation of the required `data`, server name, and status
  fields;
- add regression fixtures matching observed OpenCode V2 responses, including
  empty and connected results;
- rerun every declared verification command before reviewer launch.

No reviewer or optional gate has been launched while this blocking deviation
remains unresolved. The original implementation evidence is preserved above
as reported evidence and is not relabeled as passing architect verification.

## Deprecation and corrective replacement

On 2026-12-05, the operator requested a corrective cycle after the independent
review pair completed. This task is deprecated without rewriting its prior
implementation, verification, review, or deviation history.

Replacement task: `.harpia/tasks/current.md`

Accepted correction findings:

- `HARPIA-OPENCODE-MCP-HEALTH-001-HIGH-001`
- `HARPIA-OPENCODE-MCP-HEALTH-001-HIGH-002`
- `HARPIA-OPENCODE-MCP-HEALTH-001-MEDIUM-002`
- `HARPIA-OPENCODE-MCP-HEALTH-001-MEDIUM-003`
- `HARPIA-OPENCODE-MCP-HEALTH-001-LOW-001`

Deferred or non-blocking observations:

- `HARPIA-OPENCODE-MCP-HEALTH-001-MEDIUM-001` (explicit production location
  threading) is deferred for the local-installation MVP because Harpia's
  registration is global and the installer source root is the operational
  working context. It remains a documented residual, not a claim of full
  project-location generality.
- `HARPIA-OPENCODE-MCP-HEALTH-001-LOW-002` (stale base aliases) is deferred
  because no current caller uses those aliases.
- `HARPIA-OPENCODE-MCP-HEALTH-001-INFO-001` remains informational.

The operator also authorized a process pause after the correction implementer
finishes. Independent review, optional gates, context handoff, and promotion
must not start until the operator performs the real installation test and
authorizes continuation.

## Architect verification before review launch

The correction was independently inspected and the blocking envelope deviation
is resolved in the current diff. The real API envelope now accepts the
documented `location` and `data` members, validates `location.directory`, and
allows the schema's optional `integrationID`.

Fresh architect verification completed on 2026-12-05:

- `uv run pytest -q tests/test_harness_adapters.py` — exit 0; 30 passed.
- `uv run pytest -q tests/test_install_mcp_resilience.py` — exit 0; 68 passed.
- `uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py` — exit 0; 33 passed.
- `uv run pytest -q tests/test_mcp_runtime_corrections.py` — exit 0; 15 passed.
- `uv run pytest` — exit 0; 582 passed in 74.30 seconds.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues in 77 source files.
- `git diff --check` — exit 0.

The first correction verification attempt reported by the implementer timed out
at 120 seconds with exit 143; the required rerun completed successfully at the
longer bound. That timeout is retained as a limitation, not a pass.

No live OpenCode probe was run by the implementer or architect after the
correction. The local OpenCode V2 API command was previously observed to return
the `location` plus `data` envelope; no global configuration was changed by
this task verification.

The task is eligible for the mandatory isolated independent review pair.

## Runtime failure evidence after review launch

On 2026-12-05, a subsequent installation reached selected-harness health and
reported:

```text
OpenCode MCP API health check failed: malformed Harpia status
```

The current parser rejects a schema-valid terminal status because it requires
the status object to contain only `status`. A controlled live OpenCode probe
returned the following shape for a failed local MCP process:

```json
{
  "location": {"directory": "<redacted>"},
  "data": [{
    "name": "harpia",
    "status": {
      "status": "failed",
      "error": "Connection closed: MCP server process exited with code 1: ..."
    }
  }]
}
```

This confirms that the user-facing `malformed Harpia status` message masks the
actual OpenCode process error. The probe configuration was restored exactly
afterward; no global configuration was left changed.

## Consolidated independent review deviation report

The independent reviewers completed isolated reports on 2026-12-05. Reviewer
families were not both disclosed; reviewer-2 reported `mimo-v2.6-pro`, while
reviewer-1's family was unavailable. No optional gate was selected or run.

### High

#### HARPIA-OPENCODE-MCP-HEALTH-001-HIGH-001 — Identical dual-layer registration rejected

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/opencode.py:57-62`
- **Violated criterion:** Existing registration and selected-harness health
  behavior must remain intact; identical entries across supported OpenCode
  layers must remain valid.
- **Evidence:** `verify_health` requires exactly one entry across both
  `opencode.json` and `opencode.jsonc`, while registration and protocol
  fallback intentionally accept and write identical entries in both layers.
- **Cause:** Configuration-layer multiplicity was confused with duplicate
  runtime records.
- **Impact:** A registration accepted as completed can fail health and trigger
  installation rollback after protocol fallback or dual-layer configuration.
- **Potential solution:** Reject conflicting layer entries, but accept one or
  more identical valid layer entries; require exactly one `harpia` record only
  in the API `data` array.
- **Disposition:** Open; promotion-blocking pending operator correction or
  explicit acceptance.

#### HARPIA-OPENCODE-MCP-HEALTH-001-HIGH-002 — Valid OpenCode status members rejected

- **Source:** `reviewer`, `reviewer-2`, architect runtime probe
- **File and line:** `src/harpia/adapters/harness/opencode.py:776-795`
- **Violated criterion:** Structured `failed`, `needs_auth`, and `connected`
  responses must follow the documented OpenCode V2 schema and preserve bounded
  diagnostics.
- **Evidence:** `failed` and `needs_auth` require an `error` field, and
  connected server records may include optional `title`; the parser rejects
  these fields. The user's installation reported `malformed Harpia status`.
  A controlled live response with `status: failed` plus `error` was rejected
  identically.
- **Cause:** Validation only modeled reduced test fixtures, not the complete
  documented status variants.
- **Impact:** Real terminal errors are hidden as malformed data, preventing
  diagnosis; valid connected responses with `title` can cause false-negative
  installation rollback.
- **Potential solution:** Allow optional string `title`; require string
  `error` for `failed` and `needs_auth`; sanitize and return the bounded
  error; preserve strict rejection of unknown fields/statuses.
- **Disposition:** Open; promotion-blocking pending operator correction or
  explicit acceptance.

### Medium

#### HARPIA-OPENCODE-MCP-HEALTH-001-MEDIUM-001 — Production location is not explicit

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `src/harpia/install/staging.py:226-242`;
  `src/harpia/adapters/harness/opencode.py:47-67`
- **Violated criterion:** The requested installation/project directory must be
  sent to OpenCode.
- **Evidence:** The production verifier call supplies only `timeout_seconds`;
  the adapter falls back to `Path.cwd()`. The explicit location parameter is
  covered only by adapter-level tests.
- **Cause:** The active whitelist did not include the staging caller that must
  thread the directory.
- **Impact:** Installation invoked from a different directory can query the
  wrong OpenCode location.
- **Potential solution:** Authorize `staging.py` and thread an absolute
  installation/repository directory through the selected-harness verification
  call, with a production-path regression test.
- **Disposition:** Open; requires operator scope decision.

#### HARPIA-OPENCODE-MCP-HEALTH-001-MEDIUM-002 — Terminal and exhaustion coverage incomplete

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `tests/test_install_mcp_resilience.py:1634-1729`
- **Violated criterion:** Tests must cover terminal statuses, exact five-attempt
  exhaustion, malformed responses, duplicate records, location propagation,
  and the no-protocol-fallback boundary.
- **Evidence:** Current added tests cover a three-call pending-to-connected
  sequence and unknown status, but not schema-valid `failed`/`needs_auth`
  errors, disabled, five empty/pending calls with four delays, duplicate API
  records, malformed JSON, or pending exhaustion without fallback.
- **Cause:** The tests mirrored incomplete parser fixtures.
- **Impact:** The High parser deviations escaped all declared passing tests.
- **Potential solution:** Add schema-accurate tests for every acceptance path
  and the production caller.
- **Disposition:** Open; promotion-blocking pending correction.

#### HARPIA-OPENCODE-MCP-HEALTH-001-MEDIUM-003 — Malformed protocol can escape controlled rollback

- **Source:** `reviewer`
- **File and line:** `src/harpia/adapters/harness/opencode.py:107-109`;
  `src/harpia/install/staging.py:387-428`
- **Violated criterion:** Malformed configuration must fail closed through the
  bounded installer error and rollback boundary.
- **Evidence:** A non-string protocol value such as a list can raise
  `TypeError` during set membership before staging's controlled exception
  boundary handles the failure.
- **Cause:** Protocol type validation occurs after set membership.
- **Impact:** Malformed configuration can escape the intended installation
  failure and rollback path.
- **Potential solution:** Validate protocol type before membership and normalize
  malformed configuration to the adapter's controlled failure result.
- **Disposition:** Open; promotion-blocking pending correction.

### Low

#### HARPIA-OPENCODE-MCP-HEALTH-001-LOW-001 — API operation fallback consumes readiness budget

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/opencode.py:84-88`
- **Violated criterion:** Exactly five health attempts with two-second delays
  between attempts.
- **Evidence:** Operation-name fallback uses a readiness-loop iteration and
  switches operation without sleeping, leaving fewer readiness polls and a
  zero-delay transition.
- **Cause:** Compatibility probing and readiness polling share one counter.
- **Impact:** Older V2 compatibility paths receive a shorter readiness window.
- **Potential solution:** Resolve the operation name outside the five-attempt
  readiness budget.
- **Disposition:** Open; non-blocking only if explicitly accepted.

#### HARPIA-OPENCODE-MCP-HEALTH-001-LOW-002 — Base health aliases can bypass structured verification

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/base.py:155-157`;
  `src/harpia/adapters/harness/opencode.py:115-147`
- **Violated criterion:** OpenCode health verification must use the structured
  API rather than retired human-readable parsing.
- **Evidence:** Base-class aliases are bound before the OpenCode override and
  can route future `health_check`/`check_health` callers to text parsing.
- **Cause:** The subclass override did not rebind the aliases.
- **Impact:** No current caller is affected, but a future caller can silently
  bypass the new contract.
- **Potential solution:** Rebind or remove the stale aliases and tighten the
  related regression test.
- **Disposition:** Open; non-blocking only if explicitly accepted.

### Informational

#### HARPIA-OPENCODE-MCP-HEALTH-001-INFO-001 — Envelope strictness and ignored unrelated records

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/opencode.py:765-779`
- **Violated criterion:** None directly; this is a contract observation.
- **Evidence:** The parser requires exactly the current top-level envelope and
  skips unrelated/non-object records before checking the named Harpia record.
- **Cause:** Fail-closed compatibility strategy.
- **Impact:** Future upstream envelope members can fail closed; malformed
  unrelated records are not independently diagnosed.
- **Potential solution:** Retain fail-closed behavior while documenting the
  supported API schema and adding explicit tests.
- **Disposition:** Informational, pending operator disposition.

## Consolidated disposition

The task is not eligible for promotion. The current user's installation failure
is confirmed as `HARPIA-OPENCODE-MCP-HEALTH-001-HIGH-002`: a valid OpenCode
terminal error was misclassified as malformed status. The remaining High and
Medium findings must receive operator disposition before any corrective
continuation is launched.

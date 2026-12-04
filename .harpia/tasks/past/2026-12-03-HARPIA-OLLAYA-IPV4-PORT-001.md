---
signature_version: 2
task_id: HARPIA-OLLAYA-IPV4-PORT-001
kind: standard
status: deprecated
date: '2026-12-03'
module: install
objective: Accept a bare IPv4 address as an Ollaya endpoint and default its port to
  11435 when omitted.
scope_summary: Normalize bare IPv4 input to HTTP with port 11435 unless an explicit
  port is supplied; preserve full URL handling and reject IPv6.
keywords:
- endpoint
- installer
- ipv4
- ollaya
origin_task: null
replacement_task: HARPIA-OLLAYA-IPV4-PORT-001-CORR-001
accepted_findings:
- HARPIA-OLLAYA-IPV4-PORT-001-MED-001
- HARPIA-OLLAYA-IPV4-PORT-001-LOW-001
- HARPIA-OLLAYA-IPV4-PORT-001-LOW-002
- HARPIA-OLLAYA-IPV4-PORT-001-INFO-001
- HARPIA-OLLAYA-IPV4-PORT-001-INFO-002
- HARPIA-OLLAYA-IPV4-PORT-001-INFO-003
result_summary: Implemented bare IPv4 endpoint normalization and promoted with
  accepted residuals; later deprecated when the operator requested correction
  of MED-001, LOW-001, and LOW-002.
verification_summary: 'Architect fresh verification: focused tests 33 passed,
  full tests 383 passed, Ruff, mypy (79 files), and diff check passed. QA gate
  reported accepted residual findings.'
source_path: src/harpia/install/contracts.py
---

# Task: Accept bare IPv4 Ollaya endpoints

## Lifecycle events

```yaml
events:
- type: operator_bypass
  date: '2026-12-03'
  authorization: Operator instructed architect to sign the task manually because
    Harpia MCP was unavailable.
  scope: Manually populate the deterministic task metadata and accepted-finding
    fields in this task file only.
  skipped: Harpia MCP sign_task invocation; no cryptographic signature was
    produced or claimed.
- type: corrective_cycle_requested
  date: '2026-12-03'
  authorization: The operator requested correction of MED-001, LOW-001, and
    LOW-002, superseding the earlier instruction not to start a correction
    cycle for these three findings.
  accepted_findings:
  - HARPIA-OLLAYA-IPV4-PORT-001-MED-001
  - HARPIA-OLLAYA-IPV4-PORT-001-LOW-001
  - HARPIA-OLLAYA-IPV4-PORT-001-LOW-002
  replacement_task: HARPIA-OLLAYA-IPV4-PORT-001-CORR-001
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized launching the canonical cycle on 2026-12-03, specified IPv4 only, and selected only the `qa-engineer` optional gate.
- Task-signing override: On 2026-12-03, the operator explicitly authorized the
  architect to populate the task metadata manually because Harpia MCP was
  unavailable. The metadata was checked against the task body; this is not
  represented as a cryptographic signature.
- Promotion disposition: The operator approved promotion on 2026-12-03 while
  accepting all findings as limitations. The operator explicitly prohibited a
  corrective cycle. This is approval with accepted findings, not correction.
  The operator also emphasized that the Low findings are more important to
  them than the Medium finding; taxonomy labels remain unchanged, while this
  operator priority is recorded separately.
- Deprecation decision: The operator subsequently requested correction of
  MED-001, LOW-001, and LOW-002. This later explicit request supersedes the
  earlier prohibition on a correction cycle for these findings only.
- Origin task: none
- Replacement task: `HARPIA-OLLAYA-IPV4-PORT-001-CORR-001`

## Objective

Allow an operator to enter a bare IPv4 address for an existing Ollaya endpoint.
When no port is supplied, use Ollaya's existing default port, `11435`. Preserve
explicit ports and existing supported full-URL behavior, while rejecting IPv6.

## Context and approved decisions

- `.harpia/context/current_state.md`, `.harpia/context/architecture.md`, and
  `.harpia/context/decisions.md` describe Ollaya-only onboarding and the existing
  `http://127.0.0.1:11435` default.
- `OllayaEndpoint.from_url` in `src/harpia/install/contracts.py` currently
  requires absolute HTTP(S) URLs.
- `install.onboarding` prompts for an existing endpoint and passes the entered
  value to `OllayaEndpoint.from_url`.
- The operator clarified that the newly supported bare address is IPv4 only and
  selected `qa-engineer` as the sole optional gate.

## Scope and non-goals

### Included

- Normalize bare IPv4 input to `http://<IPv4>:11435` when no port is present.
- Preserve an explicitly supplied port on bare IPv4 input.
- Keep existing full HTTP(S) URL parsing and normalization for non-IPv6
  endpoints.
- Reject IPv6 literal endpoints, including bracketed IPv6 URLs.
- Update the interactive prompt to say that an IPv4 address or URL can be
  entered.
- Add deterministic tests for normalization, explicit ports, invalid input,
  IPv6 rejection, and the endpoint passed to probing.

### Excluded

- Changes to Ollaya readiness, model selection, installation, or local endpoint
  defaults.
- Support for bare hostnames, other providers, API keys, or IPv6.
- Changes to `install.sh`, configuration schema, or network probing policy.

## Permitted files

- `src/harpia/install/contracts.py`
- `src/harpia/install/onboarding.py`
- `tests/test_install_paths.py`
- `tests/test_install_onboarding.py`

## Acceptance criteria

- [ ] Bare IPv4 `100.84.71.9` normalizes to
  `http://100.84.71.9:11435`.
- [ ] Bare IPv4 with an explicit port retains that port.
- [ ] Existing supported HTTP(S) URL normalization remains unchanged for
  non-IPv6 endpoints.
- [ ] IPv6 literals are rejected, including when expressed as bracketed HTTP(S)
  URL hosts.
- [ ] Invalid bare inputs are rejected without a network request.
- [ ] Onboarding probes the normalized endpoint selected by the operator.
- [ ] The prompt explicitly identifies IPv4 or a full URL as valid input.

## Verification

- `python -m pytest tests/test_install_paths.py tests/test_install_onboarding.py`
- `python -m pytest`
- `ruff check .`
- `mypy src/harpia`
- `git diff --check`

## Optional gate selection

- Selected by the operator: `qa-engineer` only.
- No other optional gate is selected.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available to the selector: `qa-engineer`
- Ollaya gate answers: operator explicitly selected `qa-engineer`; no automated
  gate classification was requested.
- Suggested gates: `qa-engineer`
- Operator confirmation for unclear results: not applicable
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. The change is bounded to endpoint parsing, onboarding prompt
text, and focused tests.

## Risks and open decisions

- No open decisions remain. The operator specified IPv4 only and the default
  port behavior.
- Rejecting IPv6 URL literals tightens the existing endpoint parser to match the
  operator's explicit IPv4-only requirement.

## Completion evidence

Implemented in the four permitted application/test files. Architect fresh
verification completed:

- `.venv/bin/python -m pytest tests/test_install_paths.py tests/test_install_onboarding.py`
  — exit 0, 33 passed.
- `.venv/bin/python -m pytest` — exit 0, 383 passed.
- `.venv/bin/ruff check .` — exit 0.
- `.venv/bin/mypy src/harpia` — exit 0, 79 source files.
- `git diff --check` — exit 0.

`reviewer` independently reported no findings and reran the focused tests and
`git diff --check`. `reviewer-2` independently reran the focused and full test
suites, Ruff, mypy, and `git diff --check`; it reported findings R2-F1 through
R2-F6. The selected `qa-engineer` gate reran all verification commands and
reported a Low finding for Unicode decimal digits accepted in a bare port.
The architect independently reproduced that Unicode-port behavior. No live
Ollaya service was contacted.

The final `context-reviewer` updated `.harpia/context/current_state.md`,
`.harpia/context/architecture.md`, and `.harpia/context/decisions.md` to reflect
the verified behavior and accepted unresolved findings. The architect reviewed
the context diff and confirmed it is factual and limited to context. The
context-reviewer could not inspect Git state or rerun tests because shell access
was denied; architect verification and independent review evidence above remain
the verification basis. `git diff --check` passed after the context changes.
The operator approved promotion with accepted findings and prohibited a
corrective cycle. The operator-authorized manual task-metadata override due to
unavailable Harpia MCP is recorded above; no cryptographic signature was
produced or claimed.

## Deviation report and operator disposition

Ordered findings; the operator accepted all as residual limitations for
promotion on 2026-12-03 and prohibited a corrective cycle. No corrective
changes have been made, and none of the findings is described as resolved.

### Medium

- **HARPIA-OLLAYA-IPV4-PORT-001-MED-001**
  - Source: `reviewer-2` (R2-F1); independent reproduction by the reviewer.
  - File and line: `src/harpia/install/contracts.py:171-172`.
  - Violated criterion: Acceptance criterion 4; IPv6 literal endpoints must be
    rejected.
  - Evidence: `OllayaEndpoint.from_url("http://2001:db8::1")` accepts
    `http://2001:db8::1`; likewise `http://2001:db8::1:8080`. `urlsplit`
    interprets `.hostname` as `"2001"` for these malformed unbracketed URL
    authorities, so the current colon-in-hostname check does not detect them.
    Bare and bracketed IPv6 examples are rejected.
  - Cause: IPv6 detection checks only `parsed.hostname` and assumes URL-form
    IPv6 is bracketed.
  - Impact: A non-IPv4 literal escapes the explicit IPv4-only restriction and
    can reach the probe path as a malformed endpoint.
  - Potential solution: Reject unbracketed colon-containing authorities (and
    validate URL ports) and add regression cases for both examples.
  - Disposition: Accepted by the operator as a residual limitation for
    promotion; not corrected.

### Low

- **HARPIA-OLLAYA-IPV4-PORT-001-LOW-001**
  - Source: `qa-engineer` and `reviewer-2` (R2-F2); reproduced by the architect.
  - File and line: `src/harpia/install/contracts.py:154`.
  - Violated criterion: Acceptance criterion 5; invalid bare inputs must be
    rejected before network probing.
  - Evidence: `OllayaEndpoint.from_url("100.84.71.9:١١٤٣٥")` returns
    `http://100.84.71.9:١١٤٣٥`; `str.isdecimal()` accepts Arabic-Indic digits.
    This finding is a duplicate observation from QA and reviewer-2 and is
    consolidated here.
  - Cause: Port validation accepts Unicode decimal characters and preserves
    them verbatim.
  - Impact: Invalid port syntax is accepted and can reach probing, where URL
    port parsing may fail later.
  - Potential solution: Require ASCII decimal digits and add contract and
    no-probe onboarding tests for Unicode-digit ports.
  - Disposition: Accepted by the operator as a residual limitation for
    promotion; not corrected.

- **HARPIA-OLLAYA-IPV4-PORT-001-LOW-002**
  - Source: `reviewer-2` (R2-F3).
  - File and line: `src/harpia/install/contracts.py:151-155`.
  - Violated criterion: No direct acceptance criterion; adjacent diagnostic
    behavior.
  - Evidence: `OllayaEndpoint.from_url("ftp://host:21")` raises
    `InstallError("Ollaya endpoint has an invalid port")`, whereas this input
    is an unsupported-scheme URL, not a malformed bare IPv4 port.
  - Cause: Every non-HTTP(S) input enters the bare-IPv4 fallback and is split at
    the first colon.
  - Impact: The error message misleads the operator about why the endpoint was
    rejected.
  - Potential solution: Detect URL-shaped input before the bare-address
    fallback and preserve the unsupported absolute-URL diagnostic.
  - Disposition: Accepted by the operator as a residual limitation for
    promotion; not corrected.

### Informational

- **HARPIA-OLLAYA-IPV4-PORT-001-INFO-001**
  - Source: `reviewer-2` (R2-F4); identified as pre-existing.
  - File and line: `src/harpia/install/contracts.py:150`.
  - Violated criterion: None; adjacent typed-error robustness observation.
  - Evidence: `OllayaEndpoint.from_url("http://[2001:db8::1")` raises raw
    `ValueError: Invalid IPv6 URL` from `urlsplit`, rather than `InstallError`.
  - Cause: `urlsplit` is not wrapped for malformed bracket syntax.
  - Impact: Callers relying specifically on `InstallError` may not handle this
    malformed input through the typed endpoint error path; current CLI catches
    `ValueError`.
  - Potential solution: Wrap `urlsplit` errors in `InstallError` and add a
    malformed-bracket test.
  - Disposition: Accepted by the operator as a residual limitation for
    promotion; pre-existing and not corrected.

- **HARPIA-OLLAYA-IPV4-PORT-001-INFO-002**
  - Source: `reviewer-2` (R2-F5).
  - File and line: `src/harpia/install/contracts.py:145-148`.
  - Violated criterion: None directly; diagnostic consistency.
  - Evidence: The non-string error still says the endpoint must be an absolute
    HTTP(S) URL, unlike the updated sibling errors that also mention IPv4.
  - Cause: The non-string validation branch was not updated with the new input
    form.
  - Impact: Inconsistent guidance in a rare invalid-input case.
  - Potential solution: Align this message with the IPv4-or-URL diagnostic.
  - Disposition: Accepted by the operator as a residual limitation for
    promotion; not corrected.

- **HARPIA-OLLAYA-IPV4-PORT-001-INFO-003**
  - Source: `reviewer-2` (R2-F6).
  - File and line: `tests/test_install_onboarding.py:574-577`.
  - Violated criterion: None directly; test precision.
  - Evidence: The new test asserts `pytest.raises(ValueError)`, which also passes
    for unrelated `ValueError` regressions; the contract test asserts the
    narrower `InstallError`.
  - Cause: Broad exception assertion in the onboarding regression test.
  - Impact: The test can pass without confirming the intended typed endpoint
    rejection.
  - Potential solution: Assert `InstallError` and optionally match the
    diagnostic.
  - Disposition: Accepted by the operator as a residual limitation for
    promotion; not corrected.

`reviewer` reported no findings. The optional QA gate did not pass because
LOW-001 violates the invalid-input/no-probe criterion. The operator approved
promotion with all findings accepted as residual limitations and prohibited a
corrective cycle; this approval does not convert them into resolved findings.
The operator emphasized the practical importance of Low findings; their formal
severity classification and required report ordering remain per the project
severity rubric. The final context-reviewer handoff completed, its context diff
was reviewed, and the task was promoted. The task was later deprecated by the
operator's request to correct only MED-001, LOW-001, and LOW-002. The other
three accepted informational findings remain outside the corrective scope.

*** Add File: .harpia/tasks/current.md
---
signature_version: 2
task_id: HARPIA-OLLAYA-IPV4-PORT-001-CORR-001
kind: corrective
status: active
date: '2026-12-03'
module: install
objective: Correct the accepted unbracketed IPv6, Unicode-port, and unsupported-scheme diagnostic findings.
scope_summary: Reject unbracketed IPv6 URL authorities, require ASCII digits in bare IPv4 ports, and preserve the unsupported-HTTP-scheme URL diagnostic.
keywords:
- endpoint
- ipv4
- ollaya
- corrective
origin_task: HARPIA-OLLAYA-IPV4-PORT-001
replacement_task: null
accepted_findings:
- HARPIA-OLLAYA-IPV4-PORT-001-MED-001
- HARPIA-OLLAYA-IPV4-PORT-001-LOW-001
- HARPIA-OLLAYA-IPV4-PORT-001-LOW-002
result_summary: null
verification_summary: null
source_path: src/harpia/install/contracts.py
---

# Task: Correct accepted Ollaya endpoint findings

## Lifecycle events

```yaml
events:
- type: operator_authorized_corrective_cycle
  date: '2026-12-03'
  authorization: The operator explicitly requested correction of the findings
    listed in this task, superseding the earlier no-correction instruction for
    these findings only.
  supersedes: HARPIA-OLLAYA-IPV4-PORT-001
- type: operator_bypass
  date: '2026-12-03'
  authorization: The operator previously authorized the architect to sign the
    task manually because Harpia MCP was unavailable; that authorization is
    applied to this replacement task.
  scope: Populate deterministic task metadata for this corrective task.
  skipped: Harpia MCP sign_task invocation; no cryptographic signature is
    produced or claimed.
```

## Status and authorization

- Status: active
- Type: corrective
- Authorization: The operator explicitly requested correction of
  `HARPIA-OLLAYA-IPV4-PORT-001-MED-001`,
  `HARPIA-OLLAYA-IPV4-PORT-001-LOW-001`, and
  `HARPIA-OLLAYA-IPV4-PORT-001-LOW-002` on 2026-12-03. This later request
  supersedes the earlier prohibition on correction for these findings only.
- Origin task: `.harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-IPV4-PORT-001.md`
- Replacement task: none
- Task-signing override: The operator authorized manual task signing because
  Harpia MCP is unavailable. This is deterministic YAML metadata, not a
  cryptographic signature.

## Objective

Correct only the three accepted findings named by the operator:

1. Reject unbracketed IPv6 literals expressed as HTTP(S) URL authorities.
2. Reject Unicode decimal digits in bare IPv4 port input before probing.
3. Give unsupported URL schemes the URL-scheme validation diagnostic, not an
   invalid-port diagnostic.

## Context and approved decisions

- The origin task implemented bare IPv4 input using HTTP and port `11435` by
  default, retaining explicitly entered ports.
- The operator clarified IPv4-only behavior and later explicitly requested
  correction of the three named findings. This supersedes the earlier
  no-correction instruction only for these three.
- The operator emphasized the practical importance of Low findings; the formal
  severity labels are retained.
- The operator selected `qa-engineer` as the sole optional gate for the related
  endpoint work; retain that selection for this correction.
- Findings `HARPIA-OLLAYA-IPV4-PORT-001-INFO-001`,
  `HARPIA-OLLAYA-IPV4-PORT-001-INFO-002`, and
  `HARPIA-OLLAYA-IPV4-PORT-001-INFO-003` remain accepted residuals and are
  explicitly outside this corrective scope.

## Scope and non-goals

### Included

- Detect/reject unbracketed IPv6 literals in HTTP(S) authorities without
  rejecting supported DNS or IPv4 URL hosts.
- Restrict bare IPv4 ports to ASCII digits `0` through `9` and the existing
  valid numeric range.
- Reject invalid Unicode-digit ports before invoking the probe collaborator.
- Reject unsupported `scheme://...` input with an absolute HTTP(S) URL error,
  rather than the invalid-port error.
- Add focused parser and onboarding regression tests for these cases.

### Excluded

- Changes to the bare IPv4 default port, existing explicit ASCII-port behavior,
  Ollaya readiness, model selection, or probing policy.
- Corrections to the three accepted informational origin findings:
  malformed bracketed URL exception type, non-string diagnostic wording, and
  broad exception assertion in the onboarding test.
- Any other endpoint parsing, URL policy, or installer behavior changes.

## Permitted files

- `src/harpia/install/contracts.py`
- `src/harpia/install/onboarding.py`
- `tests/test_install_paths.py`
- `tests/test_install_onboarding.py`

## Acceptance criteria

- [ ] `OllayaEndpoint.from_url("http://2001:db8::1")` and
  `OllayaEndpoint.from_url("http://2001:db8::1:8080")` reject the input with
  the endpoint's typed validation error before any probe.
- [ ] Existing supported DNS and IPv4 HTTP(S) endpoints remain accepted and
  normalized as before.
- [ ] Bare IPv4 ports accept only ASCII digits in the existing valid range;
  `"100.84.71.9:١١٤٣٥"` is rejected.
- [ ] Onboarding rejects a Unicode-digit port before the gateway's probe method
  is called.
- [ ] `ftp://host:21` is rejected with a diagnostic identifying the required
  absolute HTTP(S) URL form, not an invalid-port diagnostic.
- [ ] Existing bare IPv4 default-port and explicit-port tests continue to pass.
- [ ] No changes occur outside the permitted files.

## Verification

- `.venv/bin/python -m pytest tests/test_install_paths.py tests/test_install_onboarding.py`
- `.venv/bin/python -m pytest`
- `.venv/bin/ruff check .`
- `.venv/bin/mypy src/harpia`
- `git diff --check`

## Optional gate selection

- Selected by the operator for this endpoint correction: `qa-engineer` only.
- No other optional gate is selected.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gate: `qa-engineer` only.
- Context reviewer: required after implementation, tests, and review, before
  promotion.

## Worktree plan

Not parallelized. This correction shares one parser and focused test files.

## Risks and open decisions

- No open decisions remain for the three findings explicitly named by the
  operator.
- Three accepted informational findings remain unresolved and out of scope.

## Completion evidence

Pending implementation, independent verification, review, and operator
disposition.

## Deviation report and operator disposition

Pending.

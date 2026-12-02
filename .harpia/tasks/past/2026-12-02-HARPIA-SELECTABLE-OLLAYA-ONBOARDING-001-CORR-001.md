---
signature_version: 2
task_id: HARPIA-SELECTABLE-OLLAYA-ONBOARDING-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-02'
module: install
objective: Correct the six accepted onboarding review findings from the original onboarding cycle.
scope_summary: Fix retry choice behavior, add deterministic interactive coverage, and tighten the onboarding module boundary and shared endpoint constant.
keywords:
- corrective
- installer
- onboarding
- ollaya
- retry
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-SELECTABLE-OLLAYA-ONBOARDING-001.md
replacement_task: null
accepted_findings:
- harpia-onboarding-medium-001
- harpia-onboarding-medium-002
- harpia-onboarding-medium-003
- harpia-onboarding-low-001
- harpia-onboarding-low-002
- harpia-onboarding-low-003
result_summary: >-
  Corrected the six accepted onboarding review findings. The operator approved
  promotion with three recorded residuals accepted; they remain unresolved and
  are not described as fixed. Final context handoff completed and reviewed.
verification_summary: >-
  Focused installer suite: 45 passed; full suite: 282 passed; Ruff, mypy
  (73 source files), and git diff --check passed. Reviewer-2 independently
  reran all five; QA independently reran all five; security-reviewer ran the
  onboarding tests (13 passed) and diff check; reviewer independently checked
  diff check. Context reviewer could not run shell checks; architect reviewed
  the context diff and git diff --check passed after handoff.
source_path: .harpia/tasks/past/2026-12-02-HARPIA-SELECTABLE-OLLAYA-ONBOARDING-001.md
---

# Task: Correct selectable Ollaya onboarding review findings

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator requested a corrective cycle on 2026-12-02 to correct the findings identified in the onboarding review cycle.
- Origin task: `.harpia/tasks/past/2026-12-02-HARPIA-SELECTABLE-OLLAYA-ONBOARDING-001.md`
- Replacement task: none
- Accepted findings: `HARPIA-ONBOARDING-MEDIUM-001`,
  `HARPIA-ONBOARDING-MEDIUM-002`, `HARPIA-ONBOARDING-MEDIUM-003`,
  `HARPIA-ONBOARDING-LOW-001`, `HARPIA-ONBOARDING-LOW-002`, and
  `HARPIA-ONBOARDING-LOW-003`.

## Objective

Correct only the six accepted findings from the origin task's review cycle:
restore accurate retry choices across interactive onboarding paths, provide
deterministic coverage of the changed behavior, and remove the identified
untyped/cyclic onboarding boundary and duplicated local endpoint constant.

## Context and approved decisions

- The original task, completion evidence, and full review deviation report are
  preserved in `.harpia/tasks/past/2026-12-02-HARPIA-SELECTABLE-OLLAYA-ONBOARDING-001.md`.
- The operator clarified that an entered alternate URL is probed as the
  selected endpoint. If unavailable, report it and repeat the choice between
  localhost/local setup and another URL. Never silently fall back.
- If localhost responds, a failed alternate attempt must offer the available
  localhost again or another URL; it must not falsely report that localhost is
  unavailable or lead into local setup.
- If localhost does not respond, offer local setup or another URL. If the
  operator selects localhost from a retry and that endpoint is still
  unavailable, report the failure and offer local setup or another URL before
  starting setup.
- Preserve separate explicit authorization for the official Ollaya installer,
  local model download, and selecting Harpia's default model.
- Preserve `/api/tags` model discovery and typed `/api/decide` readiness before
  configuration persistence. Alternate endpoints require an existing model;
  no remote model download/load, credentials, authentication, or other
  providers.
- The original cycle passed the focused suite (40), full suite (277), Ruff,
  mypy (73 source files), and `git diff --check`; review identified the
  accepted findings despite those results.
- The operator requested correction of the confirmed Medium and Low findings.
  Informational observations and expressly out-of-scope residuals are not
  included in this task.

## Accepted findings and correction scope

### HARPIA-ONBOARDING-MEDIUM-001

When localhost responds but an entered alternate is unavailable, repeat the
choice with localhost still available. Avoid the false “local unavailable”
message and do not enter local setup unless explicitly selected.

### HARPIA-ONBOARDING-MEDIUM-002

When an alternate is unavailable and the operator chooses localhost but the
local probe fails, report that failure and repeat with accurate local-setup or
another-URL options rather than exiting the choice loop.

### HARPIA-ONBOARDING-MEDIUM-003

Add deterministic injected-prompt/gateway/runner tests for the interactive
localhost-available and localhost-unavailable branches, unavailable-alternate
retry, and existing-CLI local setup, including authorization and no-setup-
before-choice assertions.

### HARPIA-ONBOARDING-LOW-001

Use the same retry behavior in the later setup/bootstrap fallback so an
unavailable entered alternate does not terminate the interaction after a
single attempt.

### HARPIA-ONBOARDING-LOW-002

Replace the `Any` coordinator arguments and calls to `Installer` private
members with a small typed collaborator boundary; remove the deferred
installer/onboarding circular import without introducing a generic framework.

### HARPIA-ONBOARDING-LOW-003

Give `DEFAULT_OLLAYA_ENDPOINT` one canonical definition and import it from
both installer and onboarding code.

## Scope and non-goals

### Included

- Correct only the accepted findings listed above.
- Retain the previously approved endpoint-selection and authorization behavior.
- Add focused deterministic tests for each corrected retry path and selected
  local setup behavior.
- Run all verification commands declared below.

### Excluded

- Informational or out-of-scope findings from the origin report, including
  malformed/blank URL retry behavior, the pre-existing raw URL comparison, and
  leading-hyphen model identifiers.
- Changes to staging, continuation, rollback, persistence schema, uninstall,
  harness registration, model recommendation policy, or provider support.
- New dependencies, generic transaction/service/plugin abstractions, or live
  Ollaya/installer/model-download testing.
- Any changes to project context or unrelated tasks.

## Permitted files

- `src/harpia/install/onboarding.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/contracts.py`
- `tests/test_install_onboarding.py`
- `.harpia/tasks/current.md` for correction evidence and disposition only

Do not modify other application files, tests, context, catalogs, configuration
schemas, or task history. The origin task is archived and must not be rewritten
during this correction.

## Acceptance criteria

- [ ] If localhost responds and an entered alternate is unavailable, report
      that URL and repeat the choice with “Use local Ollaya” or another URL;
      selecting local uses the responding endpoint and its existing models.
- [ ] If localhost is unavailable, source choices accurately distinguish
      “Set up local Ollaya” from entering another URL.
- [ ] If the operator chooses local on a retry but its endpoint is unavailable,
      report that and repeat with local setup or another URL; do not silently
      install, bootstrap, or abandon the alternate-URL option.
- [ ] The later setup/bootstrap fallback also retries after unavailable
      alternate URLs.
- [ ] Retry paths remain explicit and preserve separate installer, model
      download, and default-model authorization.
- [ ] Selected models still pass typed readiness before configuration
      persistence, and remote endpoints still cannot download/load models.
- [ ] Deterministic tests cover the interactive paths listed in
      HARPIA-ONBOARDING-MEDIUM-003 and prevent regression of the accepted retry
      findings without contacting live services.
- [ ] The onboarding coordinator has typed collaborators and no dependency on
      `Any`-typed `Installer` private members or circular imports.
- [ ] The default localhost URL has one canonical definition.
- [ ] No changes are made outside this task's whitelist.

## Verification

```bash
uv run pytest tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

Record exact commands, exit codes, warnings, and limitations in completion
evidence. The origin task's results do not substitute for fresh correction
verification.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator for this corrective cycle:
  `qa-engineer` and `security-reviewer`.
- Optional gates declined: none.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and review, before
  promotion.

## Worktree plan

Single corrective task; not parallelized. One implementer owns the whitelist.
Re-run implementation and review only for this correction scope. No additional
corrective cycle may start without a new explicit operator decision.

## Risks and open decisions

- Keep every selected endpoint authoritative through retry, discovery,
  readiness, and persistence.
- Do not let a failed probe trigger setup, installer execution, download, or
  fallback unless the corresponding option and authorization are explicit.
- No unresolved scope decisions were recorded before implementation; review
  findings and operator disposition are documented below.

## Completion evidence

The Harpia MCP `sign_task` tool was unavailable in the exposed tool catalog;
the task header uses the repository's existing version-2 format. No signing
result is claimed.

- `uv run pytest tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py`
  — exit 0; 45 passed.
- `uv run pytest` — exit 0; 282 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues in 73 source files.
- `git diff --check` — exit 0; clean.
- `reviewer-2` independently reran all five commands with the same results.
  `security-reviewer` independently ran the onboarding tests (13 passed) and
  `git diff --check`. `qa-engineer` independently reran all five commands with
  the same results. `reviewer` independently checked `git diff --check`; it
  was clean.
- No live Ollaya call, official installer execution, or model download was
  performed by the review agents. No review agent modified files.
- Review-family limitation: `reviewer-2` reported MiMo
  (`mimo-v2.6-pro`); the implementer and `reviewer` model families are
  unknown. Cross-family diversity for the complete review set is not claimed.
- Context reviewer updated `.harpia/context/current_state.md`,
  `architecture.md`, `modules.md`, and `decisions.md`; no new context document
  or index change was warranted. The architect inspected the complete context
  diff and confirmed the reported ownership and residuals match the
  implementation, tests, and operator disposition. Context review could not
  run shell commands; the architect reran `git diff --check` after the handoff
  and it exited 0. Application/test code was unchanged after the fresh test
  run.

## Deviation report and operator disposition

### Medium

#### HARPIA-CORR-001-MEDIUM-001 — Interactive local availability can become stale before selection

- **Source:** `reviewer-2`, with an independent injected runtime reproduction.
- **File and line:** `src/harpia/install/onboarding.py:58-61, 92-96`.
- **Violated criterion:** Corrective acceptance criterion 3 and accepted
  finding `HARPIA-ONBOARDING-MEDIUM-002`: if the operator chooses localhost
  on retry but it is unavailable, report that and repeat with local setup or
  another URL.
- **Evidence:** In the interactive `endpoint_url is None` path, a successful
  initial local probe sets `recheck_local_on_selection=False` for the whole
  helper loop. If the endpoint becomes unavailable before the operator chooses
  local after an alternate fails, the code skips a second probe and discovery
  fails instead of reporting local unavailability and re-prompting.
- **Cause:** The optimization that avoids a duplicate first probe remains
  disabled for subsequent selections.
- **Impact:** A reachable race in endpoint availability aborts onboarding with
  a generic discovery error and does not offer setup/another URL again. It
  fails closed without setup, download, or persistence.
- **Potential solution:** Re-probe localhost when selected on a retry; if it
  fails, report it and continue with accurate local-setup/another-URL options.
  Add a deterministic flaky-local gateway test for this interactive branch.
- **Disposition:** Accepted residual risk by operator on 2026-12-02. The
  operator characterized this as excessive defensive behavior and approved
  promotion.

### Low

#### HARPIA-CORR-001-LOW-001 — Bootstrap fallback presents a setup option it cannot execute

- **Source:** `reviewer-2`, with an independent injected runtime reproduction.
- **File and line:** `src/harpia/install/onboarding.py:146-154`.
- **Violated criterion:** Accepted finding `HARPIA-ONBOARDING-LOW-001` and
  correction acceptance criteria for accurate retry choices after setup or
  bootstrap has failed.
- **Evidence:** The fallback receives the setup-selected result from
  `_choose_existing_endpoint`, discards it, and raises
  `RealInstallError("No local Ollaya decider is available")`. The choice
  “Set up local Ollaya” therefore does not perform setup or give a truthful
  next step.
- **Cause:** The fallback reuses the ordinary source helper but ignores its
  setup result after a prior setup attempt.
- **Impact:** A dead option and misleading terminal error on an edge path;
  it fails closed before persistence.
- **Potential solution:** Offer only another URL after setup has already
  failed, explicitly rerun setup with its existing authorizations, or report
  the failure and re-present valid choices. Add a deterministic test.
- **Disposition:** Accepted residual risk under the operator's 2026-12-02
  approval to promote the reviewed task with its remaining findings.

#### HARPIA-CORR-001-LOW-002 — Test fake cannot detect premature official installer invocation

- **Source:** `qa-engineer`.
- **File and line:** `tests/test_install_onboarding.py:19-36, 446-488`.
- **Violated criterion:** Corrective acceptance criterion for deterministic
  coverage of setup authorization and no setup before explicit choice.
- **Evidence:** The fake records `run()` calls but its `run_shell()` does not
  record invocation. Assertions that the runner was unused therefore cannot
  detect a premature official-installer call. The added existing-CLI setup
  test checks model/download prompts but does not exercise denial/approval of
  the official installer authorization branch.
- **Cause:** The test double omits observation of the shell-runner boundary.
- **Impact:** A regression that invokes the official installer before
  explicit setup selection, or despite denied authorization, could escape
  these tests. No runtime failure was reproduced; implementation ordering
  appeared correct on inspection.
- **Potential solution:** Record `run_shell()` calls; add deterministic tests
  proving no call before setup selection, denial prevents invocation, and
  explicit approval permits the fixed installer command.
- **Disposition:** Accepted residual verification gap under the operator's
  2026-12-02 approval to promote the reviewed task with its remaining findings.
  No scope expansion or further correction was started.

### Informational and out-of-scope observations

- `reviewer-2` confirmed the six accepted origin findings are substantively
  corrected, except for the residual paths above; `reviewer` and
  `security-reviewer` reported no remaining security finding among them.
- `reviewer-2` reported cosmetic prompt wording, an ad-hoc request fake in a
  test, and a literal URL in CLI help. These are not accepted findings and
  outside this correction task's whitelist.
- Malformed/blank URL retries, raw URL comparison, leading-hyphen model
  identifiers, and review-family diversity remain excluded or process
  limitations as recorded in the origin report.
- The archived origin task appears untracked because it was archived from the
  ignored `.harpia/tasks/current.md` path as required when opening this
  corrective cycle. This is architect task-history bookkeeping, not an
  implementer scope deviation.

**Operator disposition:** The operator approved promotion on 2026-12-02 after
reviewing the deviation report. `HARPIA-CORR-001-MEDIUM-001` was explicitly
accepted as excessive defensive behavior. The two Low findings
`HARPIA-CORR-001-LOW-001` and `HARPIA-CORR-001-LOW-002` are accepted residual
risks under the overall promotion approval; they are not described as fixed.
The required context-reviewer handoff completed and its diff was reviewed by
the architect. No further corrective cycle was authorized.

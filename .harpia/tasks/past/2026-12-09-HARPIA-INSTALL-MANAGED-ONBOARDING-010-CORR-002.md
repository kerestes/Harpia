---
signature_version: 2
task_id: HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-002
kind: corrective
status: promoted
date: '2026-12-09'
module: installer-lifecycle
objective: Restore the pre-migration interactive prompt channel for managed onboarding
  and correct the remaining diagnostic-category, endpoint-validation, and test-fixture
  findings
scope_summary: Inherit terminal stdin/stderr for prompts, move commit/abort to a dedicated
  control pipe, and fix bounded diagnostic and fixture defects
keywords:
- corrective
- diagnostics
- installer
- interactive
- managed-runtime
- onboarding
- provider-selection
origin_task: .harpia/tasks/past/2026-12-09-HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-001.md
replacement_task: null
accepted_findings:
- harpia-install-managed-onboarding-010-corr-high-001
- harpia-install-managed-onboarding-010-corr-low-001
- harpia-install-managed-onboarding-010-corr-low-002
- harpia-install-managed-onboarding-010-corr-med-001
- harpia-install-managed-onboarding-010-corr-med-002
- harpia-install-managed-onboarding-010-corr-med-003
- harpia-install-managed-onboarding-010-corr-med-005
result_summary: >-
  Restored inherited terminal interaction for managed onboarding (dedicated
  control pipe, protocol-only stdout), corrected diagnostic categories and
  endpoint pre-validation, and made legacy provider fixtures explicit.
  Promoted with documented accepted residuals for the MVP interactive scope.
verification_summary: >-
  Focused 217 and complete suite 839 tests passed; Ruff, mypy (89 files), and
  git diff check passed. Operator manual install.sh --apply registered Jev
  successfully. Independent reviews completed (Security gate cleared).
source_path: .harpia/tasks/past/2026-12-09-HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-002.md
---

## Lifecycle events

```yaml
events:
  - type: canonical-cycle-authorized
    date: '2026-12-09'
    summary: >-
      The operator promoted CORR-001 and explicitly authorized this corrective
      cycle with the approved plan: restore the inherited interactive prompt
      channel instead of reopening /dev/tty, fix the listed Medium findings,
      and apply the anti-overengineering exclusions below.
  - type: gate-selection
    date: '2026-12-09'
    summary: >-
      The operator directly selected qa-engineer and security-reviewer as the
      optional gates and assigned review models while the Harpia MCP namespace
      is unavailable. No automated selector or signing result is claimed.
    selected_gates:
      - qa-engineer
      - security-reviewer
    reviewer_models:
      reviewer: openai/gpt-5.6-luna
      reviewer-2: mimo/mimo-v2.6-pro
      qa-engineer: openrouter/meta/muse-ember-1.1:free
      security-reviewer: openrouter/meta/muse-ember-1.1:free
    skipped_validation:
      - Harpia MCP sign_task and select_gates were unavailable because the tool
        namespace is not present in the current tool catalog.
  - type: pipeline-test
    date: '2026-12-09'
    summary: >-
      After the Harpia MCP was reinstalled, the operator authorized signing this
      task header and testing the full pipeline. sign_task produced the signed
      frontmatter now at the top of this file; select_gates then returned status
      selected with qa-engineer=yes and security-reviewer, mcp-specialist,
      database-reviewer, and design-reviewer=no. This was a provider/pipeline
      test only: the operator-selected QA and Security gates and their assigned
      models remain authoritative for this cycle.
  - type: operator-promotion
    date: '2026-12-09'
    summary: >-
      The operator approved promotion of CORR-002 with accepted residuals for
      the MVP interactive-terminal scope. HIGH-001 (no-controlling-terminal Jev
      secret prompt) is accepted as a documented residual to reopen when
      harness-launched installs without a controlling terminal become supported;
      LOW-001 is deferred hardening; LOW-002/LOW-003 are opportunistic fixes for
      the next managed-session touch; LOW-004 evidence wording is narrowed in
      this record. No CORR-003 is opened.
```

## Status and authorization

- Status: promoted.
- Type: corrective.
- Authorization: The operator explicitly authorized this cycle on 2026-12-09
  after promoting CORR-001.
- Origin task: `.harpia/tasks/past/2026-12-09-HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-001.md`.
- Replacement task: none.

## Objective

Make production managed onboarding prompts work through the same inherited
terminal channel that worked before the managed-session migration, instead of
reopening `/dev/tty` inside the child. Keep stdout reserved exclusively for the
machine-readable protocol, move commit/abort control to a dedicated pipe,
and correct the bounded diagnostic, endpoint-validation, and test-fixture
findings carried from CORR-001.

## Context and approved decisions

- Before the migration, production onboarding ran in the installer process and
  `ConsolePrompt` read/write the inherited terminal stdin/stdout directly.
- The migration spawned the child with piped stdin/stdout and `DEVNULL`
  stderr; prompts then depended on opening `/dev/tty`, which fails with
  `ENXIO` when the session has no controlling terminal. This is the confirmed
  cause of the operator's live `install.sh --apply` failure before any
  provider prompt appeared.
- The approved fix restores inherited terminal interaction:
  - the child inherits stdin for prompt answers and stderr for prompt output;
  - stdout remains a pipe used only for protocol JSON (`ready`/`error`);
  - prompts must not write to stdout;
  - provider noise stays suppressed by redirecting Python-level stdout/stderr
    to the existing discarding sink during onboarding, with the prompt output
    stream preserved before redirection;
  - commit/abort moves to a dedicated `os.pipe()` control channel whose read
    end is passed with `pass_fds` and whose fd number is passed as a
    non-secret `--control-fd` argument;
  - prompt answers are read without buffered prefetch (for example byte-wise
    reads on a duplicated stdin fd) so later parent prompts cannot lose
    type-ahead input;
  - Jev secret entry needs no `secret_store` change: `getpass` falls back to
    the inherited stdin when `/dev/tty` is unavailable.
- Staging still precedes onboarding; runtime preparation, wheel installation,
  dependency validation, package-origin validation, and the managed MCP import
  check still complete before the managed session starts.
- Diagnostic corrections are intentionally bounded:
  - unsupported-provider errors classify as `selection`;
  - only JSON/protocol-boundary decoding errors classify as `protocol`;
    domain validation/provider errors must not be swallowed by the broad
    `ValueError` branch;
  - a fixed `terminal` category/diagnostic is added as a safety net;
  - a child commit failure surfaces the fixed `commit` diagnostic from the
    parent instead of only a generic session failure.
- Endpoint credentials must not enter subprocess argv: validate
  `request.endpoint_url` in the parent with the existing
  `OllayaEndpoint.from_url` before spawning the child.
- The operator-only test variable used during early Jev development must not
  appear in application code, tests, or live context. Do not add code that
  names, reads, or removes it. Generic environment allowlist hardening is
  deferred as a separate security task.
- Tests remain deterministic unit tests only: mock prompts, subprocesses,
  filesystem paths, environment access, and provider boundaries. No test may
  depend on HOME/XDG, a real TTY, a real subprocess, a network service, real
  credentials, an installed managed root, or external programs.

## Scope and non-goals

### Included

- Replace `/dev/tty` prompt access with inherited stdin/stderr streams.
- Add the dedicated control pipe (`pass_fds` + `--control-fd`) and route
  `commit`/`abort` through it; keep stdout protocol-only.
- Preserve provider-noise suppression and the deferred `SecretCommit`
  lifecycle.
- Fix unsupported-provider and protocol misclassification; add the `terminal`
  category; surface parent-side commit diagnostics.
- Validate the endpoint in the parent before spawning.
- State `provider="ollaya"` explicitly in the remaining legacy fixtures that
  silently drifted to the `none` branch.
- Replace the real-subprocess protocol test with a fake-process test.
- Keep `ManagedOnboardingSession.start(interpreter, request, *, cwd)`
  signature-compatible so `installer.py` needs no change.

### Excluded

- Prompt RPC over the protocol pipes, pseudo-terminal allocation,
  `setsid`/`TIOCSCTTY` handling, or any new interactive protocol framework.
- Structural exception-category refactoring across installer contracts.
- Generic environment allowlist/unification across staging, onboarding, and
  continuation subprocesses.
- Changes to `installer.py` staging order, secret-store behavior, provider
  HTTP contracts, retry policies, endpoint semantics, continuation state,
  registration, or uninstall behavior.
- Dependency metadata (`pyproject.toml`, `uv.lock`) changes.
- Live provider calls, real credentials, a real TTY, network access, external
  programs, or integration tests. The operator's manual
  `./install.sh --apply` run remains the final acceptance check for the
  interactive channel.

## Permitted files

- `.harpia/tasks/current.md`
- `src/harpia/install/managed_session.py`
- `tests/test_install_onboarding.py`
- `tests/test_install_real.py`
- `tests/test_install_mcp_resilience.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_mcp_runtime_corrections.py`

No other application, test, context, or dependency file may be changed without
an explicit scope decision.

## Acceptance criteria

- [ ] Managed onboarding prompts read from inherited stdin and write to the
      inherited terminal stderr; no production code opens `/dev/tty` for
      prompts.
- [ ] Stdout carries only protocol JSON; provider progress and raw exception
      text never reach stdout or the parent.
- [ ] Commit/abort travel over the dedicated control pipe; the terminal stdin
      is never consumed by the control channel after `ready`.
- [ ] Provider selection, `none`, Jev, and Ollaya dispatch behave as in
      CORR-001, with lazy provider-specific imports after selection.
- [ ] Unsupported provider input maps to the `selection` diagnostic; domain
      validation/provider-response errors are not mislabeled `protocol`;
      interactive-terminal failures map to the `terminal` diagnostic.
- [ ] A credential-bearing endpoint is rejected in the parent before any
      child process is spawned.
- [ ] A failed child commit surfaces the fixed `commit` diagnostic from the
      parent.
- [ ] The three drifted legacy fixtures state `provider="ollaya"` explicitly.
- [ ] No focused test launches a real subprocess or depends on the host
      environment, HOME/XDG, a TTY, the network, or installed paths.
- [ ] The operator-only test variable name appears nowhere in `src/`,
      `tests/`, or live context files.
- [ ] Focused tests, the complete suite, Ruff, mypy, and `git diff --check`
      pass.

## Verification

### Implementer task-perimeter tests

```text
.venv/bin/python -m pytest tests/test_install_onboarding.py tests/test_install_real.py tests/test_install_mcp_resilience.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py
```

### Architect full-suite gate

```text
.venv/bin/python -m pytest
```

### Other checks

```text
.venv/bin/python -m ruff check src tests
.venv/bin/mypy
git diff --check
```

### Post-suite boundary

- Reviewers and gates do not rerun repository suites unless the architect
  authorizes an exact command in this task.
- Supplemental checks belong in isolated
  `/tmp/opencode/HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-002/` workspaces.
- Any application/test change after the architect's passing suite requires a
  fresh full-suite run before promotion.
- The interactive-channel fix can only be finally accepted by the operator's
  manual `./install.sh --apply` run; unit tests prove the mocked contract,
  not a real terminal.

## Optional gate selection

- Operator-selected gates: `qa-engineer`, `security-reviewer`.
- Reviewer models: `reviewer` uses `openrouter/openai/gpt-5.6-luna`;
  `reviewer-2` uses `openrouter/xiaomi/mimo-v2.6-pro`; both gates use
  `openrouter/meta/muse-ember-1.1:free`.
- The Harpia MCP `sign_task`/`select_gates` tools are unavailable in this
  session; operator selections are recorded directly and no automated result
  is claimed.
- `mcp-specialist` and `catalog-curator` were not selected because public MCP
  schemas and catalog manifests/templates are unchanged.

## Finding analysis

- Finding-analysis status: human_review_required.
- Finding-analysis results: Advisory `harpia_review_findings` call completed
  with overall status `human_review_required`; all five submitted findings
  returned `finding_malformed` diagnostics (submitted object shape did not
  match the expected finding-content schema), so no per-dimension analysis
  was produced. Original findings were preserved; automatic correction and
  automatic promotion are false. This advisory outcome changes nothing: the
  consolidated reviewer/gate findings above remain the operative record,
  pending operator disposition.
- Finding-analysis limitations: The exact exception from the operator's live
  run remains unavailable by design (fixed categories only); the root cause
  was established by code-path analysis and isolated no-controlling-terminal
  reproduction.
- Automatic correction: false.
- Automatic promotion: false.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer` (`openai/gpt-5.6-luna`) and
  `reviewer-2` (`mimo/mimo-v2.6-pro`); initial reports isolated.
- Optional gates: `qa-engineer` and `security-reviewer`, both
  `openrouter/meta/muse-ember-1.1:free`.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. The implementer owns the whitelisted files in the current
repository; reviewers and gates are read-only after the architect gate.

## Risks and open decisions

- `pass_fds` requires the inherited control fd number to be known to the
  child; the pipe read end must be at least fd 3 at spawn time.
- Buffered stdin in the child must not prefetch input destined for later
  parent prompts; prompt reads should avoid buffered prefetch.
- `getpass` remains the only component that may still try `/dev/tty` first;
  with inherited stdin it falls back safely.
- No other operator decision remains open for this bounded correction.

## Completion evidence

- Implementer changed only whitelisted files (`managed_session.py` and the
  whitelisted test files that required changes).
- Architect focused command:
  `.venv/bin/python -m pytest tests/test_install_onboarding.py tests/test_install_real.py tests/test_install_mcp_resilience.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py`
  — exit code 0; 217 passed in 97.65 seconds; no warnings.
- Architect complete suite: `.venv/bin/python -m pytest`
  — exit code 0; 839 passed in 220.10 seconds; no warnings.
- `.venv/bin/python -m ruff check src tests` — exit code 0; all checks passed.
- `.venv/bin/mypy` — exit code 0; no issues found in 89 source files.
- `git diff --check` — exit code 0; no output.
- Confirmed by search: no `/dev/tty` prompt access remains in
  `managed_session.py`; no real-subprocess launch remains in
  `test_install_onboarding.py`; the operator-only test variable name appears
  nowhere in `src/`, `tests/`, live context, or this task.
- Tests added or changed by CORR-002 used mocked/synthetic boundaries only
  (fake processes/prompts/pipes; no real subprocess, TTY, network, HOME/XDG
  dependence, or credentials). The declared suites also run pre-existing
  tmp-isolated lifecycle tests outside this correction. The interactive-
  channel fix's final acceptance was the operator's manual
  `./install.sh --apply` run, which registered Jev successfully.

## Deviation report and operator disposition

Four independent reports were completed in isolation: `reviewer`
(`openai/gpt-5.6-luna`), `reviewer-2` (`mimo/mimo-v2.6-pro`),
`qa-engineer` and `security-reviewer` (both
`openrouter/meta/muse-ember-1.1:free`). Duplicate findings are consolidated
below. The Security gate clears; the QA gate does not clear unconditionally
because of HIGH-001. No finding has been corrected or promoted automatically.

Operator manual acceptance evidence: after CORR-002 implementation, the
operator reran `./install.sh --apply` successfully and registered Jev as the
provider; the protected credential file was written at promotion commit time
(mode `0600`). This proves the supported interactive Jev path in the
operator's terminal; it does not exercise the no-controlling-terminal
fallback in HIGH-001.

### High

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-HIGH-001 — Jev credential prompt is discarded by onboarding redirection in the no-controlling-terminal fallback

- **Source:** `reviewer-2` (High) and `qa-engineer` (Medium); consolidated.
- **File and line:** `src/harpia/install/managed_session.py:688-695`;
  `src/harpia/install/onboarding.py:93`;
  `src/harpia/secret_store.py:297-307`.
- **Violated criterion:** Managed prompts must write to the inherited terminal
  stderr. The approved premise that `getpass` safely falls back to inherited
  stdin is incomplete: reading works, but the prompt does not.
- **Evidence:** `_ManagedPrompt` preserves the captured pre-redirection
  stderr, but the Jev secret path calls `getpass.getpass(prompt)` without a
  stream. When `/dev/tty` cannot be opened, stdlib `getpass` writes its
  prompt to the current `sys.stderr`, which inside `_main` is the discarding
  sink, so `"Jev credential: "` never reaches the terminal. With non-TTY
  stdin, `read_secret_input` fails closed with a misleading authentication
  diagnostic. Both reviewers verified this by code inspection and isolated
  probes; with a controlling terminal present `getpass` uses it directly and
  the prompt is visible.
- **Cause:** Only the `_ManagedPrompt` output stream was preserved before
  redirection; the secret-input path was not plumbed through it.
- **Impact:** First-time or replacement Jev enrollment in a
  terminal-without-controlling-terminal session presents a blind credential
  prompt; buffered stdin can also strand later prompt answers. Stored-
  credential reuse, `none`, and Ollaya paths are unaffected. The operator's
  supported interactive terminal installation is unaffected.
- **Potential solution:** Pass the preserved prompt stream into secret input
  (for example a narrow `read_secret_input` stream seam) and/or read the
  secret through the same unbuffered fd. Files `secret_store.py` and
  `onboarding.py` were outside CORR-002 scope.
- **Disposition:** **Pending operator decision** — correct in a bounded
  CORR-003, or accept as a documented residual for the supported interactive
  terminal scope (no unattended installation is currently supported).

### Low

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-LOW-001 — Grandchild processes inherit terminal stdin

- **Source:** `security-reviewer` (SEC-CORR002-001).
- **File and line:** `src/harpia/install/managed_session.py:425`;
  `src/harpia/install/installer.py:261-310`.
- **Violated criterion:** Terminal stdin should be consumed only by prompt or
  control owners, not incidental subprocesses.
- **Evidence:** The managed child inherits stdin; `SubprocessRunner.run` and
  `run_shell` also leave stdin inherited, so Ollaya/GPU/installer
  grandchildren could consume type-ahead input. `run_streaming` already uses
  `DEVNULL` for stdin.
- **Cause:** `installer.py` predates the inherited-stdin design and was
  outside this task's whitelist.
- **Impact:** A local binary run between prompts could desynchronize later
  prompt answers. Exploitability is limited to operator-selected local
  binaries.
- **Potential solution:** Follow-up hardening: `stdin=DEVNULL` for
  non-interactive runner calls.
- **Disposition:** **Accepted residual, deferred.** Non-blocking.

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-LOW-002 — `readline()` failure bypasses child cleanup

- **Source:** `security-reviewer` (SEC-CORR002-002).
- **File and line:** `src/harpia/install/managed_session.py:437-438`.
- **Violated criterion:** Startup failures must route through bounded
  terminate/reap/close cleanup.
- **Evidence:** `process.stdout.readline()` sits outside a try block; a
  decode/OS error from a corrupt first protocol line propagates without
  `_startup_failure`, leaving the child and control fd to parent exit. The
  child remains abort-safe (it sees control-pipe EOF and does not commit).
- **Cause:** Only JSON/shape failures were routed through `_startup_failure`.
- **Impact:** Orphaned child/fd until parent exit; possible fragmentary
  exception text at the top level.
- **Potential solution:** Wrap `readline()` and route failures to
  `_startup_failure(..., category="protocol")`. Small bounded change in an
  already-whitelisted file.
- **Disposition:** **Open; recommended small follow-up fix.**

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-LOW-003 — Duplicate or contradictory fixed diagnostics

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/managed_session.py:384-396`,
  `529-536`, `713-737`, `742`.
- **Violated criterion:** Each supported category should map to one precise
  actionable diagnostic.
- **Evidence:** Because child stderr is now inherited, child-side fixed
  diagnostics are visible alongside parent-side emissions, sometimes twice
  or with adjacent categories (for example `control` then `commit`). All
  text is fixed and non-secret.
- **Cause:** Dual-sided emission after the stderr inheritance change; no
  single-owner emission rule.
- **Impact:** Cosmetic duplication/contradiction of terminal lines only.
- **Potential solution:** Emit from one side only (parent for
  startup/control/commit when a parent exists).
- **Disposition:** **Open (Low).**

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-LOW-004 — Verification evidence overstates mock-only isolation

- **Source:** `qa-engineer` (QA-CORR002-002) and `reviewer-2`; duplicate.
- **File and line:** `.harpia/tasks/current.md` criterion 9 and completion
  evidence; pre-existing sites in `tests/test_install_real.py`,
  `tests/test_install_mcp_resilience.py`, and
  `tests/test_install_lifecycle_stage1_stage2.py`.
- **Violated criterion:** Completion evidence must distinguish verified facts
  and limitations.
- **Evidence:** All tests added or changed by CORR-002 are mock-only, but the
  declared focused command also runs pre-existing tmp-isolated lifecycle
  tests that launch real subprocesses/programs (`uv`, venvs, import probes).
- **Cause:** The claim describes this task's tests, not the whole declared
  command.
- **Impact:** Evidence wording only.
- **Potential solution:** Narrow the record to this task's tests and name the
  pre-existing isolated lifecycle exception.
- **Disposition:** **Open (Low); documentation fix at promotion.**

### Informational

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-INFO-001 — Cumulative diff attribution (contracts/context)

- **Source:** `reviewer` (Medium as stated) and `security-reviewer`
  (SEC-CORR002-006, Informational).
- **File and line:** `src/harpia/install/contracts.py:141`;
  `.harpia/context/current_state.md`, `architecture.md`, `decisions.md`.
- **Violated criterion:** None for CORR-002 scope after attribution.
- **Evidence:** The working tree contains uncommitted CORR-001 changes
  (provider default) and the operator-ordered live-context cleanup. No
  commit separates the cycles, so a raw diff against HEAD mixes them.
- **Cause:** CORR-001 was promoted without a commit; context cleanup was a
  direct operator instruction during the review period.
- **Impact:** Traceability only; security effect is benign-to-positive.
- **Potential solution:** Record attribution (done here and in the promoted
  CORR-001 record).
- **Disposition:** **Resolved by attribution; not a CORR-002 deviation.**

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-INFO-002 — Discarding sink is Python-level only

- **Source:** `security-reviewer` (SEC-CORR002-003).
- **File and line:** `src/harpia/install/managed_session.py:57-61`, `691-694`.
- **Evidence:** Raw fd writes (`os.write(1/2)`) by a dependency bypass the
  Python-level redirection. Stdout corruption fails closed as a protocol
  diagnostic in the parent; no in-repo fd-level stdout/stderr writers were
  found.
- **Disposition:** **Accepted residual** consistent with the approved design.

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-INFO-003 — Full environment inheritance (generic)

- **Source:** `security-reviewer` (SEC-CORR002-004).
- **File and line:** `src/harpia/install/managed_session.py:64-69`.
- **Evidence:** The child copies the host environment minus `PYTHONPATH` /
  `PYTHONHOME`. Generic allowlist hardening was explicitly deferred by the
  operator for this stage.
- **Disposition:** **Accepted residual (operator-deferred).**

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-INFO-004 — Empty userinfo delimiter survives canonicalisation

- **Source:** `security-reviewer` (SEC-CORR002-005).
- **File and line:** `src/harpia/install/contracts.py:193-199`.
- **Evidence:** `https://@provider.test` keeps the `@` because the credential
  check is truthiness-based. No credential material is involved.
- **Disposition:** **Accepted residual.**

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-INFO-005 — Prompt coverage and cosmetic residuals

- **Source:** `qa-engineer` (QA-CORR002-003/004/005) and `reviewer-2`
  observations.
- **File and line:** `tests/test_install_onboarding.py` EOF cases for
  `confirm` only; `managed_session.py` `text()` colon rendering; domain
  validation wording under `selection`.
- **Evidence:** Supplemental probes verified correct EOF/category behavior
  beyond the suite. `text()` can render a double colon for colon-ending
  messages (no current child caller does). Domain validation maps to the
  `selection` diagnostic wording. String-heuristic classification residuals
  remain within the approved bounded design (no `protocol` mislabels).
- **Disposition:** **Informational.**

### Review summary and limitations

- `reviewer` (`openai/gpt-5.6-luna`): no confirmed behavioral findings; one
  Medium scope-attribution observation, consolidated as INFO-001 above.
- `reviewer-2` (`mimo/mimo-v2.6-pro`): HIGH-001 and LOW-003/LOW-004 above.
- `qa-engineer` (`openrouter/meta/muse-ember-1.1:free`): not cleared
  unconditionally due to HIGH-001; LOW-004 and informational items above.
- `security-reviewer` (`openrouter/meta/muse-ember-1.1:free`): **clears**;
  LOW-001/LOW-002 and INFO-002/INFO-003/INFO-004 above.
- Architect verification independently recorded 217 focused tests and 839
  complete-suite tests passing, Ruff passing, mypy passing for 89 source
  files, and `git diff --check` passing. Reviewers/gates did not rerun
  repository suites.
- No live provider, credential, network, or external program was used by
  automated verification. The operator's manual Jev registration is the only
  real-terminal evidence.
- Cross-family review is now factual: reviewer used an OpenAI-family model,
  reviewer-2 a Xiaomi-family model, and both gates a Meta-family model.
  The implementer's model family is not confirmed.

## Operator disposition

Promoted by explicit operator decision on 2026-12-09 with accepted residuals:
HIGH-001 is accepted for the currently supported interactive-terminal scope
(no unattended or harness-launched installation without a controlling
terminal is supported yet) and reopens when that support becomes a
requirement; LOW-001 is deferred hardening; LOW-002 and LOW-003 are
opportunistic fixes for the next managed-session change; LOW-004 evidence
wording is narrowed in Completion evidence; Informational items remain
deferred. No CORR-003 is opened.

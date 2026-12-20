---
signature_version: 2
task_id: HARPIA-TEST-SUITE-QUALITY-019
kind: standard
status: promoted
date: '2026-12-19'
module: tests
objective: Review and improve the complete test suite by removing unjustified skips,
  measuring coverage and runtime, and strengthening behavioral test quality without
  weakening evidence.
scope_summary: Analyze all tests; restore skipped tests where supported; improve speed,
  determinism, fixture reuse, and behavior-focused assertions; record measured inventory
  and remaining decisions.
keywords:
- behavioral-testing
- coverage
- performance
- skipped-tests
- test-suite
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: 'Operator approved as-is with unresolved reviewer findings: incomplete
  quality classification, cleanup masking and platform limits, and projected-registry
  diagnostic residuals; restored 71 skipped cases and improved one focused test.'
verification_summary: 'Architect suite exit 0: 1895 passed, 0 skipped, 2 FastMCP deprecation
  warnings, 84.85% line coverage; two independent reviewer submissions, requested
  models unattested; QA and performance specialized gates bypassed by operator; final
  context handoff validated.'
source_path: .harpia/tasks/future/019-test-suite-quality-and-performance-review.md
---

# Task: Test-suite quality, cost, and determinism review

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: active
- Type: standard
- Authorization: The operator requested a complete test-suite review, correction of skipped tests where supported, runtime and coverage measurement, and behavior-focused quality improvements on 2026-12-19.
- Origin task: .harpia/tasks/future/019-test-suite-quality-and-performance-review.md
- Replacement task: none

## Objective

Produce an evidence-based inventory of the complete repository test suite, restore skipped tests that are unjustified and supported by the current contracts, and apply bounded test-only improvements that reduce unnecessary cost or brittle implementation coupling without weakening observable behavioral evidence.

## Context and approved decisions

- `AGENTS.md` requires English repository content, TDD for behavior changes, independent review, and a final context-reviewer handoff.
- `.harpia/context/index.md`, `current_state.md`, `architecture.md`, `modules.md`, `decisions.md`, and `objectives.md` are the governing project context.
- `.harpia/tasks/future/019-test-suite-quality-and-performance-review.md` is the operator-provided scope reference; it is not itself authorization.
- Initial collection observed 1,890 tests across 88 test files. Existing skip markers are concentrated in reviewer-model, skill-binding, diagnostics, stack-integration, agent-routing, CLI, CLI-model, and one platform-permission scenario; the exact executed skip inventory remains to be measured.
- Tests must remain simulations using synthetic data, isolated temporary roots, and bounded subprocess/timeout cleanup. No live network, external provider, real-user-home, or arbitrary repository mutation is in scope.

## Scope and non-goals

### Included

- Inspect every `tests/test_*.py` file and test configuration.
- Measure collected test count, skipped/xfail outcomes and reasons, per-file and slowest-test runtime, and source coverage using the complete suite.
- Classify heavy tests, duplicated scenarios, brittle prose/implementation assertions, value-only assertions, and potentially unnecessary environment/concurrency simulations.
- Remove or rewrite unjustified skip markers where the current implementation and contracts support execution; preserve and document skips that require an unresolved operator decision, unsupported platform guarantee, or distinct integration boundary.
- Apply bounded test/helper/pytest-configuration changes under the permitted-file list to improve fixture reuse, determinism, runtime, and behavioral assertions without changing production behavior.
- Define a measured tiered workflow proposal for focused implementer checks, the architect full gate, and explicitly costly integration tests.

### Excluded

- Production behavior changes, new product features, database additions, live provider/network tests, real-user-home tests, and changes to the separate hermetic-isolation task unless a test exposes a real production defect that must be reported rather than silently fixed here.
- Deleting a test or moving a real integration test out of the default suite without an equivalent observable contract and explicit operator decision.
- Inventing a target duration, coverage threshold, exact prose contract, or policy for hypothetical concurrency/FIFO scenarios; unresolved choices must be reported for disposition.

## Permitted files

- `tests/test_*.py`
- `tests/conftest.py` if needed
- Shared test fixtures/helpers under `tests/`
- `pyproject.toml` only for approved pytest markers/configuration and test-tier settings
- `.harpia/tasks/current.md` for lifecycle and evidence records
- `.harpia/context/**` only through the final context-reviewer handoff

## Acceptance criteria

- [ ] A repeatable complete-suite inventory reports collected, passed, failed, skipped, xfailed/xpassed tests, skip reasons, per-file durations, and the slowest tests.
- [ ] Source coverage is measured for the complete suite and its limitations are recorded without treating coverage as proof of behavioral correctness.
- [ ] Every executed skip is classified as restored, justified/preserved, or blocked by an explicit unresolved decision; no skip is silently ignored.
- [ ] Unjustified supported skips are converted into active behavioral tests, and the focused perimeter tests for every change pass.
- [ ] Heavy, duplicated, brittle, value-only, and environment/concurrency tests have a file/test-level classification with evidence-based rationale; no distinct public contract is removed.
- [ ] Any approved test-only optimization preserves deterministic isolation, bounded subprocess/timeout cleanup, and behavioral coverage intent.
- [ ] A measured tiered workflow is documented in the task and final report, including exact commands and limitations.

## Verification

### Implementer task-perimeter tests

- Run focused tests for each changed test/helper/config area only, for example `uv run pytest <changed-test-files> -q -rs`, plus any narrow selection needed to validate a fixture or assertion refactor. The implementer must not run the complete repository suite.
- Run `uv run ruff check <changed-test-files> tests` and `git diff --check` after test changes.

### Architect full-suite gate

- Run exactly once after the implementer's perimeter evidence: `uv run pytest -q -rs --durations=25 --cov=src/harpia --cov-report=term-missing --cov-report=json:coverage.json`.
- Record command, exit code, collected/passed/failed/skipped/xfail/xpass counts, skip reasons, slowest tests, coverage totals, warnings, duration, and limitations. This is the architect-owned hard gate and must complete before review launch.

### Other checks

- Baseline and post-change collection: `uv run pytest --collect-only -q`.
- If a bounded diagnostic or profiling command is needed, use an explicit external timeout and record the exact command and reason; do not treat supplemental runs as the architect full-suite gate.
- Reviewers and gates do not rerun the repository suite by default after the architect gate.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not rerun repository test suites unless explicitly authorized in this task.
- Any later test/application change invalidates the full-suite evidence and requires a new architect-owned full-suite run before promotion.

## Optional gate selection

The architect will call `select_gates` with only currently available registered optional gate IDs after this signed task body is present. A pending result will be handled manually; no gate will be inferred from pending. The independent reviewer pair and final context-reviewer remain required unless the operator explicitly bypasses them.

## Finding analysis

- Finding-analysis status: pending
- Finding-analysis results: pending review
- Finding-analysis limitations: none recorded yet
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: backend-developer (test-only scope; no production changes authorized)
- Independent reviewers: reviewer and reviewer-2; initial reports are isolated
- Optional gates available to the selector: currently registered specific-13 gates, subject to live availability
- Ollaya gate answers: pending selector result
- Suggested gates: pending selector result
- Operator confirmation for unclear results: pending
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

Not parallelized. The implementer works in the current task instance; no additional worktree or branch authority was requested.

## Risks and open decisions

- Whether real installer/packaging integration tests remain in the default full suite or move to a named integration tier is not decided by this request.
- No acceptable focused/full-suite duration target was supplied; report measured baselines and improvements without inventing a threshold.
- Exact prose fragments that are public contracts must be identified from current context and implementation before changing text assertions.
- Hypothetical concurrency/FIFO scenarios remain in scope for classification, not automatic deletion; supported lifecycle behavior must determine their value.
- Coverage may expose unexecuted code but cannot establish assertion strength or correctness by itself.

## Completion evidence

Signed by Harpia MCP before task-file body append: task_id `HARPIA-TEST-SUITE-QUALITY-019`, outcome `created`, resolved root `/home/kerestes/Documentos/EmporioB2B/Emporio_git/Harpia`, header hash `0cf720fd8b3cb95b70c0d9be91fa8a7f131e4d05f0b36a99b6cf66ac92bcfbb2`, coordination `registered`.

Initial inspection: `uv run pytest --collect-only -q` collected 1,890 tests in 2.06s; 88 test files were present. No pre-existing `.harpia/tasks/current.md` existed before signing. Full execution, coverage, skip classification, implementation evidence, review receipts, and final disposition are pending.

## Deviation report and operator disposition

No review findings yet.

### Gate-selection receipt

- Harpia MCP `select_gates` resolved the exact instance `/home/kerestes/Documentos/EmporioB2B/Emporio_git/Harpia` with status `selected`.
- Answers: `http-api-reviewer: no`, `mcp-protocol-reviewer: no`, `dba-reviewer: no`, `screen-design-reviewer: no`, `system-design-reviewer: no`, `qa-regression-reviewer: yes`, `auth-and-secrets-reviewer: no`, `cli-reviewer: no`, `performance-reviewer: yes`, `concurrency-reviewer: no`, `observability-reviewer: no`, `filesystem-reviewer: no`, `security-reviewer: no`.
- Suggested and authorized launch set: `qa-regression-reviewer`, `performance-reviewer`. No unclear answers or additional operator confirmation were required.

## Operator-approved continuation and implementation contract — 2026-12-19

The operator approved the test-suite analysis and requested a test-only implementation cycle, with detailed developer instructions, architect inspection of the Git diff and implemented behavior, and additional append-and-delegate iterations on this same task as needed before launching the two standard reviewers. This continuation preserves the signed task identity; it does not authorize application-code changes. The earlier creation of this task and gate selection preceded explicit cycle authorization and were architect errors; the operator subsequently authorized this continuation. No implementer or reviewer was launched before this authorization.

### Lifecycle event: optional specialized gates explicitly bypassed

```yaml
- type: operator-bypass
  authorized_at: "2026-12-19"
  authorized_by: operator
  scope: "This test-only cycle; no optional specialized gates are launched."
  skipped_stages:
    - qa-regression-reviewer
    - performance-reviewer
    - optional-specialized-gates
  reason: "The operator explicitly requested only the standard reviewer pair and no specialized gates for this cycle."
```

The `select_gates` receipt above is preserved as history: it suggested QA and performance, but the operator has now explicitly overridden both. Neither gate is represented as performed or passed. Standard `reviewer`, `reviewer-2`, advisory analysis, operator disposition, and final context handoff remain required. The previously recorded description of these selected gates as an authorized launch set is superseded by this explicit bypass.

### Verified baseline; not a post-change gate

- `uv run pytest --collect-only -q`: exit 0, 1,890 collected from 88 files.
- `uv run pytest -q -rs --durations=25 --cov=src/harpia --cov-report=term-missing` with `COVERAGE_FILE` in `/tmp/opencode/harpia-test-suite-analysis/`: exit 0, 1,819 passed, 71 skipped, two warnings, 479.46 s pytest / 480.75 s wall; line coverage 84% (15,326 statements, 2,525 missed). This is instrumentation-bearing diagnostic evidence, not the clean post-change architect gate. Coverage does not establish correctness or subprocess coverage.
- The 71 unconditional skips expand to: `test_diagnostics.py` 26; `test_reviewer_model_resolution.py` 20; `test_skill_binding_mcp.py` 17; `test_agent_routing_phase3.py` 3; `test_stack_integration_phase4.py` 3; `test_cli.py` 1; `test_cli_models.py` 1. Reasons refer to the removed global harness.
- Temporary external pytest plugin removed collected skip marks at runtime only, without modifying repository tests. Focused run: 70 passed, one failed, 146 deselected, 53.91 s. The failing `test_live_resolver_filters_project_declarations_by_global_harness` expects the old global harness to override the project. Current `decisions.md` and engine use case make the persisted project harness authoritative; the fixture uses project Codex with a Codex project model and OpenCode installation, so verify Codex / project-source selection, with a meaningful independent oracle. Do not mask an actual product failure by changing expected values.
- Environment-conditional unreadable-target test `tests/test_task_signing.py::test_sign_task_refuses_unreadable_target_even_with_overwrite` passed locally. It conditionally skips as root because root can read mode-000 files. Do not remove that guard simply to claim zero skips on all environments; preserve OS evidence and, if worthwhile, separately add a deterministic failure-path test without pretending it proves kernel permission semantics.
- Baseline `uv run ruff check .`: exit 0; `uv run mypy`: exit 0, 132 source files; `git diff --check`: exit 0.
- Slow diagnostic examples: real managed-venv lifecycle 22.96 s; dev setup preserve models 15.90 s; two refresh cases 11.83 s / 11.70 s; stack idempotency 9.99 s. Coverage profiling and the simultaneous skip-focused diagnostic may affect these timings; do not claim clean standalone benchmark or guaranteed improvement.

### Developer work package — explicit boundaries

1. Restore all 71 obsolete unconditional skips in the seven named files. Preserve each distinct safety, failure, CLI, MCP, integration, and behavioral oracle. Update the one obsolete harness-precedence test to the accepted project-harness contract and name it accordingly. Report any newly exposed product defect or unsupported contract; do not edit production, suppress failures, add xfails, or silently weaken assertions.
2. Improve suite cost and determinism without sacrificing behavioral evidence: inspect the measured heavy paths, reduce genuinely redundant full-tree copying / repeated registry loads where safe, and use minimal synthetic, per-test mutable roots or demonstrably immutable shared resources. Sharing must never leak mutable state, alter order sensitivity, or make tests target a real user home, installation, or mutable checkout. Do not mandate a performance number or claim a speedup without comparable measurements.
3. In `tests/test_remote_installation.py`, replace timing-dependent readiness based solely on sleeps where feasible with an explicit bounded observable handshake, and ensure the owned child/descendants are terminated and reaped even if startup assertion, signal, or `communicate` times out. Preserve real signal forwarding and cleanup evidence. Do not replace real OS semantics with a fake that cannot prove them.
4. Identify and improve brittle or redundant text/value-only tests only when the exact wording/order/value is not an accepted public, protocol, safety, packaging, security, or governance contract. Give a per-change rationale and an equivalent independent behavioral oracle. A literal expected value is not by itself a defect. Do not blanket-delete tests, assertions, coverage, or distinct layer boundaries.
5. Retain the normal full-suite set. Optional pytest markers may classify expensive integration tests, but no default deselection or movement out of the full gate is authorized. Do not add a dependency merely to parallelize tests. Document focused/full/integration commands and assumptions as recommendations, not new policy or invented duration/coverage thresholds.
6. Identify remaining test gaps by risk, especially skipped safety and current low-coverage bind/diagnostics boundaries, subprocess cleanup, and integration/provider limitations. Do not expand production or the separate hermetic-isolation correction task. Classify `install/manifest.py` as legacy/dormant per context rather than adding arbitrary tests or hiding it from coverage.
7. Deliver an evidence-based inventory and classification across the test suite: identify expensive files/tests and cost sources, concrete duplication candidates with distinct contracts protected, brittleness candidates and recommended treatment, subprocess/FIFO cleanup concerns, and unresolved decisions. Do not misrepresent sampling or static scans as a complete per-test audit. Existing diagnostic baseline is available to the architect; the developer must not run a full-suite measurement.

### Whitelist and stop conditions

Writable implementation files are `tests/test_*.py`, test-owned helpers and fixtures under `tests/`, and `pyproject.toml` only for explicit pytest marker/configuration changes consistent with the requirements above. No `src/**`, production scripts, release files, canonical libraries, local harness files, context, task header, or unrelated files may be changed by the developer. The architect alone appends task evidence; context-reviewer may edit context only at final handoff. No worktree, branch, commit, or external provider is authorized. Stop and report if a product fix, irreversible change, unclear contract, or altered default suite is required.

### Verification and handoff contract

- Developer: run focused changed-file/perimeter pytest selections, including all seven formerly skipped files, and focused remote-signal and any fixture-affected tests. Record exact commands, counts, exit codes, durations, warnings, skipped reasons, behavior/oracles preserved, and evidence for any optimization. Developer must not run the complete repository suite.
- Developer: run targeted `uv run ruff check tests` and `git diff --check`; report exact output, changes and limitations. Full-suite/per-file coverage is owned by the architect.
- Architect: inspect `git status`, `git diff --stat`, full relevant `git diff`, source/test contracts, focused test evidence, and claimed performance improvement after each developer turn. If insufficient, append exact corrective instructions to this same task and re-delegate the same named implementer; do not start a separate corrective cycle at this pre-review phase. Do not launch reviewers until satisfied.
- Architect complete-suite gate (supersedes the earlier command solely to collect per-test/per-file timing and keep artifacts outside the checkout): `env COVERAGE_FILE=/tmp/opencode/harpia-test-suite-analysis/post/.coverage uv run pytest -q -ra --durations=0 --durations-min=0 --junitxml=/tmp/opencode/harpia-test-suite-analysis/post/junit.xml --cov=src/harpia --cov-report=term-missing --cov-report=json:/tmp/opencode/harpia-test-suite-analysis/post/coverage.json`. Create that temporary output directory first. Run once after focused evidence and architect satisfaction; record exact exit, warnings, duration, skips, coverage, and slowest/per-file aggregate; any later test change invalidates this evidence. Report instrumentation overhead, and do not compare profiled runs made under materially different conditions as a precise speedup.
- After a passing gate, freeze tests and application files, resolve reviewer models live, launch `reviewer` and `reviewer-2` independently with isolated initial reports and participant submissions, and follow `resume_findings`, advisory analysis, operator disposition, and final context-reviewer handoff. No specialized gates. If reviewer model identity cannot be attested, disclose it; no unsupported diversity claim.

### Architect inspection and developer continuation 1

The developer returned a partial implementation, not gate-ready: `git diff --stat` showed changes only to `tests/test_remote_installation.py` and `tests/test_reviewer_model_resolution.py`; `git diff --check` exited 0. I inspected both diffs: the project-harness expectation now matches the approved contract; the signal readiness markers are installed after the traps, but cleanup must be assessed further as below. Focused developer evidence: 47 passed, 19 skipped in 4.76 s for those two files, targeted Ruff and diff check passed. Only one of 71 skipped instances was restored, and the required inventory and optimization work remain incomplete. No full post-change suite or review has run.

Continue the existing authorized task, without waiting for another approval:

1. Restore the remaining 70 unconditional skipped cases across all seven specified files, preserving distinct oracles; run the task-declared focused set of all seven files with isolated HOME/XDG and no checkout cache. Record actual passed/skipped counts and blockers. Retain the distinct root-only platform skip.
2. Finish the approved bounded performance/quality review and implement justified test-only improvements where demonstrated; report a concrete per-file/test classification and candidate changes, and use comparable focused before/after evidence for any actual speedup claim. Do not equate parallel execution or a different test selection with optimization.
3. Reassess the new `owned_process` finalizer: it unconditionally signals the numerical process group after a successful `communicate` reaped its leader, potentially allowing process-group ID reuse. Use a cleanup approach that avoids signaling an unrelated/reused group, keeps direct child and owned descendants bounded on exceptions, and preserves real forwarding. Add isolated tests that exercise startup failure and cleanup failure/timeout paths if they can do so without unreliable process assumptions; disclose exactly what is and is not proved. Run the remote signal tests repeatedly using an external bound, reporting command, duration, and child cleanup evidence.
4. Return the complete changed-file list, per-change rationale, suite inventory/classification, focused results and any residuals. Do not run full suite or modify production, task, or context files.

### Architect inspection and developer continuation 2

The developer restored the remaining 70 obsolete skip instances. Inspection of the full diff confirms the seven formerly skipped files changed only by removing skip decorators, except for the separately verified project-harness expectation. Focused evidence: seven files 217 passed with zero skips, 112.83 s, two FastMCP deprecation warnings; remote file 18 passed, 1.63 s; five repeated signal selections 5 passed each, 2.70 s total. Targeted Ruff and diff check passed. No full post-change suite or review has run.

This iteration remains incomplete: the developer explicitly reports that the new group-wide SIGKILL cleanup can orphan zombies; its own test permits a zombie, and the task calls for bounded cleanup without leaving orphan processes. The suite-wide classification and concrete runtime improvement investigation are also incomplete. Continue:

1. Redesign the test-owned signal fixtures to favor cooperative termination and waiting: ensure the test-owned child traps termination and waits for its own children, while a bounded fallback exists for abnormal failure. Exercise readiness-failure and timeout paths, and observe direct child and test-owned descendant disappearance/reaping where the OS and test parent can actually prove it. Do not rely on unrestricted kill of reused process groups. If demonstrable orphan-free cleanup is not achievable within safe bounded test ownership, stop and give a precise proposed alternative and its trade-off rather than presenting zombie acceptance as complete.
2. Complete a useful test-suite-wide inventory at file level: cover every collected test file in a compact grouped table or machine-readable artifact outside the checkout; classify by testing boundary and candidate cost/quality category, explicitly distinguish source inspection, static indicators and measured evidence, and highlight actual high-value duplication/brittleness candidates without declaring all literals bad.
3. Investigate at least one hot path from baseline (`test_dev_setup.py` or `test_agent_materialization.py`): measure an isolated, repeated, representative focused selection and identify cost source; propose and implement a safe test-only optimization if measurement and isolation establish one, or explain a concrete blocker and leave it unchanged. Preserve all behavior/integration contracts. Record exact comparable before/after commands, methodology and observed times; no unsupported performance claim.
4. Provide exact tiered command proposals, ensuring full suite remains default and no new suite-selection policy is imposed. Run all relevant affected focused tests, Ruff and diff check, then report complete limitations. No full suite, production changes, task/context edits or review.

### Operator decision and developer continuation 3 — 2026-12-20

The operator delegated the choice of process cleanup approach to the architect and explicitly authorized investigating alternative cheaper expressions of existing tests, rather than preserving every test implementation. Architect decision: keep bounded cooperative cleanup and bounded escalation, with the forced-escalation orphan/descendant-reaping limitation explicitly disclosed; do not introduce a Linux subreaper/supervisor solely to eliminate a theoretical test-harness residual. This replaces the earlier absolute orphan-free requirement for forced escalation; it does not claim that cleanup is proven in that case. Preserve actual OS signal forwarding evidence and safe process ownership. The operator also authorizes replacing or consolidating tests where the same independently verifiable behavioral contract is maintained; do not delete distinct safety, integration, or protocol evidence, and do not alter default full-suite membership without a separate explicit decision.

Investigate parallel alternative test designs for at least one measured expensive dev-setup/materialization scenario. Compare the same behavioral contract and inputs, controlled environmental assumptions, and repeated comparable non-instrumented timing. Possibilities include a minimal synthetic but complete registry/resource set for narrower scenarios, separate focused behavior from a small number of real full-resource integration checks, reuse immutable parsed resources only if that does not alter production behavior or cross-test state, and consolidate genuinely duplicate multi-layer scenarios only when independent contracts remain protected. These are hypotheses, not mandates to mock the boundary being tested or remove real integration. Specify which layer is real and which is substituted, record baseline and after timings and sample size, retain failure/ownership checks, and implement the best evidenced safe alternative when justified. If no safe improvement exists, supply the examined alternatives, concrete reasons and limitations; do not invent a speedup. The approved command set remains focused tests only for the implementer. Review and improve brittle textual assertions where concrete equivalence is demonstrable, not simply because they use literals.

Re-evaluate and report cleanup edge cases and isolated test results without asserting unproven forced descendant reaping. Complete the previously requested 88-file grouped inventory and tiered command proposals, and provide full verification and rationale for each change. No specialized gates, production changes, new dependency, default full-suite deselection, worktree or commit is authorized.

### Operator representative-coverage clarification and architect inspection 3

The operator clarified that a good representative projection is sufficient; exhaustive combinations are not required. This permits appropriately justified consolidation while retaining meaningful distinct behavioral, negative/security, and real integration boundaries. The implementer ultimately removed no parameter cases.

Architect inspected the current nine-file Git diff and `git diff --check` (exit 0). The seven skip-bearing files remove the obsolete decorators and preserve their assertions except for the approved project-harness precedence correction. The remote-signal fixture uses bounded readiness and cooperative cleanup with the operator-selected forced-escalation limitation; no unconditional orphan-free claim is made. The dev-setup reference-refresh test keeps real CLI, registry loader and filesystem behavior but projects the synthetic skill registry to agent-bound skills and relationship closure. The separate full-resource profile and agent-refresh checks remain; the exact reference-refresh case no longer exercises all 75 entries together, an explicit evidence limitation. No production files were modified.

Developer focused evidence: seven previously skipped files 217 passed, no skips, two existing FastMCP deprecation warnings, 112.83 s; remote test file 20 passed, 3.66 s; reference-refresh plus retained full-resource profile/refresh 3 passed, 22.07 s; `uv run ruff check tests` and `git diff --check` exited 0. For the reference-refresh case, three isolated non-coverage pytest runs before projection were 11.22/11.15/11.34 s (mean 11.24 s), after 6.27/6.10/6.27 s (mean 6.21 s), approximately 45% on that test only. The separate instrumented profile attributed overlapping cumulative time to registry/YAML loading; tree copying was small. No suite-wide speedup is claimed. A filename/AST heuristic inventory covering 88 files is available at `/tmp/opencode/harpia-suite-inventory/file-inventory.json`; it is not a per-test quality audit or duration inventory. Developer reports no defensible assertion-text substitution identified. Exact requirements for arbitrary descendant reaping after forced escalation are not established; the operator delegated selection of the simpler limited alternative. Conditional root-permission and missing-pytest-asyncio skip paths remain possible outside this environment.

Architect accepts the implementation for the post-change suite gate, subject to independent review and operator disposition. The proposed tiers are: implementer `uv run pytest <changed-test-files> -q -rs`; costly integration diagnosis by exact named case and timeout; complete architect gate below, without default deselection. The complete suite and independent reviews have not yet run on the final diff.

### Architect-owned complete-suite hard gate — 2026-12-20

Executed after final implementation and diff inspection with isolated HOME/XDG/TMPDIR under `/tmp/opencode/harpia-test-suite-analysis/post/`, `UV_NO_SYNC=1`, `PYTHONDONTWRITEBYTECODE=1`, and the declared command:

`env COVERAGE_FILE=/tmp/opencode/harpia-test-suite-analysis/post/.coverage uv run pytest -q -ra --durations=0 --durations-min=0 --junitxml=/tmp/opencode/harpia-test-suite-analysis/post/junit.xml --cov=src/harpia --cov-report=term-missing --cov-report=json:/tmp/opencode/harpia-test-suite-analysis/post/coverage.json`

Exit 0: 1,895 passed, 0 skipped, 0 failed, 2 warnings; pytest reported 537.60 s, shell `/usr/bin/time` reported 529.02 s, user 482.95 s, system 27.35 s, max RSS 228144 KB. The two differing timing sources are recorded as returned; no single precise duration or suite speedup is inferred. Warnings are FastMCP deprecations at `tests/test_stack_integration_phase4.py:57,77` (`inputSchema` / `outputSchema`). Line coverage: 13,004/15,326 statements, 2,322 missing, 84.849% (displayed 85%); this measures the instrumented process, not all subprocess execution or branch coverage, and does not prove assertions detect faults. Five extra cases relative to the 1,890 baseline come from the new process cleanup tests. Root-only and missing-dependency conditional skips can still occur in other environments.

JUnit file summed per-test setup/call/teardown durations (instrumented, not standalone wall times): `test_dev_setup` 197.73 s/67 cases; `test_agent_materialization` 91.17 s/60; `test_agent_routing_phase3` 81.04 s/49; `test_install_real` 30.16 s/45; `test_init` 27.46 s/48; `test_skill_binding_mcp` 14.78 s/20; `test_stack_integration_phase4` 12.39 s/11. JUnit and full duration log are in the `/tmp/opencode/harpia-test-suite-analysis/post/` workspace. Post-suite `uv run ruff check tests` and `git diff --check` exited 0. Application/test files are frozen; any change invalidates this suite result.

### Reviewer-model launch resolution

Live MCP `resolve_reviewer_models` for the exact instance returned semantics `distinct`, materialized drift `false`: `reviewer` = `openai/gpt-5.6-luna`, installation source, matched; `reviewer-2` = `mimo/mimo-v2.6-pro`, installation source, matched. These are resolved assignments, not attested launched identities. The harness tool permits passing a model parameter only when the operator explicitly asks for a particular model; explicit authorization for these model IDs is pending. No reviewer has launched and no cross-family diversity is claimed.

Operator explicitly authorized the resolved reviewer model IDs `openai/gpt-5.6-luna` and `mimo/mimo-v2.6-pro` for the two standard reviewers. Both exact IDs were confirmed active by the harness model catalog before launch. Requested identities are launch parameters only; session-attested identities are unknown unless the harness returns them. No claim of actual cross-family execution is made.

Independent initial review sessions launched after passing suite: `reviewer` session `ses_d6dc0a09effel8vk4YimQ03Mf0`, requested `openai/gpt-5.6-luna` (installation, matched, unattested); `reviewer-2` session `ses_d6dc0a096ffeBwRbyvkZH7W6kq`, requested `mimo/mimo-v2.6-pro` (installation, matched, unattested). The harness returned session IDs but no model attestation. Reports/submissions are pending; no claim of actual cross-family execution. No specialized gates launched per operator override.

### Independent review and advisory analysis — 2026-12-20

Both independent reviewer participant submissions returned `created`: `reviewer` hash `2d74351988e7e98adcbe96ddc41f6ae051c96e169a738915fb7cba24e5f88a39` (1 finding) and `reviewer-2` hash `cce1704a2dc98e6327aac5afc78bece86dc82aa1118880b564de05f8d2376865` (4 findings). `resume_findings` returned these two participants. Requested reviewer models were not attested by session metadata. No specialized gates ran.

Severity-ordered initial findings, disposition pending operator decision:

- Medium `REVIEW-019-001` (reviewer), overlapping duplicate `R2-TESTSUITE019-01` (reviewer-2): the full-suite quality classification criterion is not met by the 88-file static heuristic inventory; candidate duplication, brittle/value-only assertions and protected contracts do not have evidence-based individual dispositions. Relevant task lines 84–90, 204, 254 and `/tmp/opencode/harpia-suite-inventory/file-inventory.json`. Evidence gap, not an observed test behavior defect.
- Low `R2-TESTSUITE019-02` (reviewer-2): `tests/test_remote_installation.py:55,85`, cleanup's final `communicate` can mask the original exception if a detached descendant retains a pipe; reviewer reports an isolated synthetic probe. Impacts failure diagnostics; escaped-descendant reaping limitation was already disclosed, but masking was not.
- Informational `R2-TESTSUITE019-03` (reviewer-2): `tests/test_dev_setup.py:886,898`, malformed/dangling registry relationships can yield opaque `KeyError` in the projected fixture; current registry has no such dangling relation according to reviewer. Loud failure, hypothetical future maintainability issue.
- Informational `R2-TESTSUITE019-04` (reviewer-2): `tests/test_remote_installation.py:61,94,132`, `/proc`/`waitid` evidence is Linux-specific; `/proc` absence on other POSIX systems makes absence assertions vacuous. Current gate ran on Linux; do not claim portable reaping evidence.

Participant-front-matter System One dispositions: first four findings `human_review_required` with no triage tags (reviewer-2 first three have `review_context_unavailable`; reviewer finding has no diagnostics); `R2-TESTSUITE019-04` `consistent`, no tags/diagnostics. Severity is unchanged; disposition and triage remain advisory.

After consolidation, canonical advisory `harpia_review_findings` was called on all five structured findings, directory exact instance, no participant_id. Aggregate `human_review_required`; each of `REVIEW-019-001`, `R2-TESTSUITE019-01`, `R2-TESTSUITE019-02`, `R2-TESTSUITE019-03`, `R2-TESTSUITE019-04` returned `human_review_required`, diagnostic `review_context_unavailable`, no alerts, no automatic correction or promotion. This advisory result cannot accept/reject findings or change severity. Full participant reports remain in the findings bundle. Operator disposition pending.

### Operator disposition — 2026-12-20

After presentation of the consolidated review report, the operator requested promotion. This is approval as-is with the presented findings and limitations unresolved, not authorization or evidence of correction. The two Medium inventory-classification findings overlap; the Low cleanup-diagnostic masking finding and both Informational observations remain residual. The previously disclosed forced-escalation cleanup limitation, Linux-only process-reaping evidence, representative-registry scope, conditional environment skips, two FastMCP deprecations, and unattested reviewer model identities remain disclosed. Final context-reviewer handoff launched; its result and architect validation are pending. Promotion requires a Harpia MCP receipt and is not yet claimed.

### Final context handoff and architect validation — 2026-12-20

The `context-reviewer` updated only `.harpia/context/current_state.md`, documenting restored test areas, projected registry evidence, Linux-specific reaping and cleanup-masking limitations, and the unresolved inventory-classification gap. The architect inspected the exact context diff against the task, review findings, and test changes; `git diff --check` exited 0. No application or test files changed after the passing full-suite gate. The handoff did not rerun tests. The operator-approved disposition remains approval with unresolved residuals, not correction; promotion receipt pending.

---
signature_version: 2
task_id: HARPIA-CORRECT-REVIEWER-MATERIALIZATION-AND-FOCUSED-COVERAGE
kind: corrective
status: promoted
date: '2026-12-01'
module: legacy-archive
objective: 'Correct only the accepted High and Medium findings from the origin task:
  Codex native reviewer rendering, YAML-safe model materialization, and the missing
  focused regression tests for the reviewer materialization contract.'
scope_summary: correct reviewer materialization and focused regression coverage
keywords:
- accepted
- and
- codex
- contract
- correct
- coverage
- findings
- focused
- for
- from
- high
- materialization
- medium
- missing
- model
origin_task: .harpia/tasks/past/2026-12-01-HARPIA-PORTABLE-AGENT-REVIEW-AND-GOVERNANCE-REPORT.md
replacement_task: null
accepted_findings:
- harpia-current-high-001
- harpia-current-medium-001
- harpia-current-medium-002
result_summary: null
verification_summary: null
source_path: null
---
# Task: correct reviewer materialization and focused regression coverage

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator authorized this corrective cycle on 2026-12-01
  after the independent reviewer and reviewer-2 reports.
- Origin task:
  `.harpia/tasks/past/2026-12-01-portable-agent-review-and-governance-report.md`
- Replacement task: none

## Objective

Correct only the accepted High and Medium findings from the origin task:
Codex native reviewer rendering, YAML-safe model materialization, and the
missing focused regression tests for the reviewer materialization contract.

## Origin findings and accepted scope

- `HARPIA-CURRENT-HIGH-001`: Codex reviewer artifacts emit `instructions`
  instead of the native `developer_instructions` field.
- `HARPIA-CURRENT-MEDIUM-001`: OpenCode and Claude Code model values are
  interpolated as unquoted YAML scalars.
- `HARPIA-CURRENT-MEDIUM-002`: focused tests do not cover the complete declared
  materialization and initialization acceptance surface.

The origin task's Low and Informational observations are explicitly outside this
correction and must not be described as resolved:

- duplicated architect availability wording;
- identical reviewer frontmatter descriptions;
- omitted permission-authority sentence;
- unquoted future description hardening.

## Context and approved decisions

- Preserve all canonical agent text, hierarchy, registry, permission profiles,
  catalog decisions, and database-specialist behavior from the origin task.
- Preserve the project-first and installation-fallback model precedence.
- Preserve omission of `model` when no model source exists.
- Preserve bounded no-overwrite materialization and initialization rollback.
- Use the native Codex key `developer_instructions`.
- Model identifiers must remain strings when emitted in OpenCode and Claude Code
  YAML frontmatter.
- Tests must verify behavior and native format contracts rather than only
  searching for model substrings.
- All maintained content remains in English.

## Scope and non-goals

### Included

- Correct Codex reviewer TOML instruction-key rendering.
- Correct YAML string serialization for OpenCode and Claude Code model values.
- Add focused tests for:
  - reviewer and reviewer-2 contract presence and semantic-equivalence markers;
  - project-model precedence over installation preferences;
  - one-model distribution to both reviewers;
  - two-model declaration order;
  - omission of model fields in all supported native formats;
  - native schema keys for OpenCode, Codex, and Claude Code;
  - preservation of existing reviewer targets;
  - initialization with zero model sources and no decider-model synthesis.
- Preserve all existing passing behavior outside these findings.

### Excluded

- Any change to canonical reviewer, gate, architect, or database-specialist
  wording.
- Any change to the agent hierarchy or registry membership.
- Any change to the model-preference schema or provider translation.
- Any change to planner materialization.
- Any change to permissions, installer behavior, MCP behavior, catalog
  implementation, or project policy.
- Fixes for the origin task's Low or Informational observations.
- New agents, skills, data reviewers, Big Data reviewers, or optional gates.
- Automatic promotion, commit, or push.

## Permitted files

- `.harpia/tasks/current.md`
- `src/harpia/agents/materialization.py`
- `tests/test_agent_materialization.py`
- `tests/test_agent_registry.py`
- `tests/test_init.py`

No other file may be changed.

## Acceptance criteria

- [ ] Codex reviewer artifacts contain `name`, `description`, optional `model`,
      and native `developer_instructions` fields.
- [ ] Codex artifacts no longer emit the non-native `instructions` field.
- [ ] OpenCode and Claude Code preserve model identifiers as YAML strings,
      including YAML-special string values.
- [ ] Project model declarations take precedence over installation preferences.
- [ ] One model is assigned to both reviewers.
- [ ] Two models are assigned in declaration order.
- [ ] No model field is emitted in any supported format when both sources are
      empty.
- [ ] Existing reviewer files and symlinks remain preserved without overwrite.
- [ ] Tests verify the canonical reviewer pair's required contract markers and
      textual distinction without changing either resource.
- [ ] Initialization with no project or installation models emits no reviewer
      model and does not synthesize the Ollaya decider model.
- [ ] Existing tests and unrelated materialization behavior remain green.
- [ ] Origin Low and Informational findings remain outside scope and unresolved.

## Verification

- `uv run pytest tests/test_agent_materialization.py tests/test_agent_registry.py tests/test_init.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The implementer must record exact commands, exit codes, warnings, and
limitations. The architect will run fresh verification before launching the
independent review pair.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports must
  remain isolated.
- Optional gates selected by the operator: none
- Context reviewer: required after implementation, verification, and review,
  before promotion.

The correction cycle reviews only this correction scope. The implementer report
is not proof of completion.

## Worktree plan

Not parallelized. Renderer corrections and their focused tests share the same
small correction boundary.

## Risks and open decisions

- YAML serialization must preserve the exact configured identifier while
  producing a valid native scalar.
- Codex TOML escaping must remain correct for instruction text and model values.
- Tests must not weaken existing assertions or make the unsupported Low and
  Informational observations appear resolved.

## Completion evidence

The implementer must record changed files, exact verification evidence,
warnings, and limitations here.

## Deviation report and operator disposition

No corrective deviation report exists yet. The architect will consolidate only
correction-scope review findings and wait for operator disposition.

## Implementer completion evidence

Changed files within the correction whitelist:

- `src/harpia/agents/materialization.py` — Codex now emits the native
  `developer_instructions` key; OpenCode and Claude Code model values use
  explicit YAML scalar serialization.
- `tests/test_agent_materialization.py` — added focused reviewer contract,
  native schema, model precedence/distribution, YAML-special identifier,
  omission, and existing-target preservation tests.
- `tests/test_init.py` — added zero-model initialization coverage confirming no
  reviewer model and no synthesized decider agent.
- `.harpia/tasks/current.md` — recorded this completion evidence.

Verification commands (repository root), exact results:

- `uv run pytest tests/test_agent_materialization.py tests/test_agent_registry.py tests/test_init.py` — exit 0; 32 passed.
- `uv run pytest` — exit 0; 195 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues found in 60 source files.
- `git diff --check` — exit 0; no output.
- `uv build --wheel` — exit 0; built `dist/harpia_framework-0.1.0-py3-none-any.whl`.

Warnings and limitations: the working tree contained pre-existing changes and
untracked files outside this corrective whitelist; they were preserved and not
modified. No canonical agent text, hierarchy, registry, permissions, planner,
installer, catalog, MCP, or Low/Informational origin finding was changed. No
agents, reviews, gates, context handoff, commit, push, or promotion was
performed.

## Corrective review authorization

- Status: under-review
- Authorization: The corrective implementation is complete and the operator's
  corrective-cycle authorization includes the independent review pair.
- Review scope: only the accepted High and Medium correction findings and their
  focused tests. The origin task's Low and Informational observations remain
  outside scope.
- Independent reviewers: `reviewer` and `reviewer-2`.
- Optional gates selected: none.
- Initial reports must remain isolated; no reviewer may receive the other
  reviewer's report before completing its own review.
- Context reviewer: required only after operator approval of the corrective
  deviation report.

### Fresh architect verification

The architect reran the corrective verification after implementation:

- `uv run pytest tests/test_agent_materialization.py tests/test_agent_registry.py tests/test_init.py` — exit 0; 32 passed in 1.09 seconds.
- `uv run pytest` — exit 0; 195 passed in 12.62 seconds.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues found in 60 source files.
- `git diff --check` — exit 0; no output.
- `uv build --wheel` — exit 0; built `dist/harpia_framework-0.1.0-py3-none-any.whl`.

No warnings were emitted by the fresh architect verification. Pre-existing
out-of-scope working-tree files remain preserved. No optional gate was launched.

## Promotion evidence

- The operator approved promotion with the Medium focused-coverage residual
  accepted as non-blocking.
- The final `context-reviewer` handoff completed after implementation,
  verification, and corrective review.
- The context reviewer changed only:
  - `.harpia/context/current_state.md`
  - `.harpia/context/architecture.md`
  - `.harpia/context/modules.md`
  - `.harpia/context/decisions.md`
- `.harpia/context/index.md` was inspected and required no change.
- The architect reviewed the context-only diff and found it factual, scoped to
  verified implementation and approved disposition, and consistent with the
  repository state.
- `git diff --check -- .harpia/context` — exit 0; no output.
- Accepted residuals remain explicitly documented:
  `HARPIA-CORRECTION-MEDIUM-001`, `HARPIA-CORRECTION-LOW-001`, and
  `HARPIA-CORRECTION-INFO-001`.
- The Low and Informational origin findings remain deferred and unresolved.
- No commit or push was performed.

The corrective task is promoted. No further corrective cycle or promotion
action may begin without a new explicit operator decision.

## Corrective review reports and consolidated deviation report

### Review execution

- `reviewer` and `reviewer-2` completed independent corrective-scope reviews.
- `reviewer-2` used the configured `mimo/mimo-v2.6-pro` model.
- Reviewer-family diversity is not claimed because the implementer and
  `reviewer` model families were not exposed.
- No optional gates were launched.
- No reviewer modified files, delegated, committed, pushed, promoted, or
  performed context handoff.
- Both reviewers independently reproduced the focused and full verification
  results: 32 focused tests, 195 full tests, Ruff, mypy, and diff checks passed.
- `reviewer-2` additionally parsed all three native formats and probed
  YAML-special model identifiers.

### Reviewer independent report

- `HARPIA-CORRECTION-MEDIUM-001` — Medium: native regression coverage remains
  incomplete. Codex tests do not assert `name` or `description`, and target
  preservation is not parameterized across Codex and Claude Code.
  Source: `tests/test_agent_materialization.py:49-55,112-127`. Current behavior
  is correct in the reviewer's probes, but the missing assertions leave
  regressions undetected.
- Origin Low and Informational findings were verified as unchanged and
  correctly outside the corrective whitelist.
- No Critical or High corrective-scope finding was reported.

### Reviewer-2 independent report

- `R2C-01` — Medium: Codex required `name` and `description` keys remain
  unasserted in focused tests. Source:
  `tests/test_agent_materialization.py:49-55`. Current artifacts contain the
  keys, but a regression could pass the suite.
- `R2C-02` — Low: `_toml_string` does not escape carriage return and other
  control characters. Source: `src/harpia/agents/materialization.py:33-34`.
  The current canonical resources contain no such characters; this is a latent
  hardening gap.
- `R2C-03` — Informational: the zero-model initialization test uses a raw
  `model:` substring check rather than parsed frontmatter. Source:
  `tests/test_init.py:440-443`.
- Additional Informational observations: empty-string models are treated as
  absent, and malformed canonical descriptions could raise `KeyError`; both
  predate the correction and are outside the accepted scope.
- No Critical or High corrective-scope finding was reported.

### Consolidated findings

#### Medium

##### HARPIA-CORRECTION-MEDIUM-001 — Native regression coverage remains incomplete

- **Source:** Both independent reviewers; `reviewer-2` supplied the narrower
  Codex evidence.
- **File and line:** `tests/test_agent_materialization.py:49-55,112-127`.
- **Violated criterion:** The correction requires focused native-schema and
  preservation coverage for all supported harnesses.
- **Evidence:** Codex tests verify the corrected instruction key but not
  `name` or `description`; preservation coverage is not parameterized for all
  three harnesses. Independent probes confirm the current behavior is correct,
  but these regressions would pass the suite.
- **Cause:** Tests were added around the original defects without enumerating
  every required native key and harness preservation path.
- **Impact:** A future Codex metadata regression or preservation failure could
  reintroduce a non-functional reviewer artifact without failing tests.
- **Potential solution:** Assert Codex `name`, `description`, `model`, and
  `developer_instructions`; parameterize existing-file and symlink preservation
  for OpenCode, Codex, and Claude Code.
- **Disposition:** Confirmed residual deviation; operator decision pending.

#### Low

##### HARPIA-CORRECTION-LOW-001 — TOML control-character escaping is incomplete

- **Source:** `reviewer-2` (`R2C-02`).
- **File and line:** `src/harpia/agents/materialization.py:33-34`.
- **Violated criterion:** Correct Codex TOML escaping for future instruction and
  model content.
- **Evidence:** Probes show CR and some control characters produce invalid TOML.
  Current canonical reviewer resources contain no such characters.
- **Cause:** `_toml_string` escapes only backslash, quote, and LF.
- **Impact:** Latent future-format failure, not triggered by current resources.
- **Potential solution:** Extend escaping or use a TOML encoder.
- **Disposition:** Confirmed hardening observation; outside the accepted
  High/Medium correction scope and not corrected.

#### Informational

##### HARPIA-CORRECTION-INFO-001 — Zero-model test uses raw text absence

- **Source:** `reviewer-2` (`R2C-03`).
- **File and line:** `tests/test_init.py:440-443`.
- **Violated criterion:** Tests should verify native contracts rather than rely
  only on substring checks.
- **Evidence:** The test searches for `model:` in complete Markdown files while
  parsed frontmatter tests already cover substantive omission behavior.
- **Cause:** The initialization assertion was implemented as a text scan.
- **Impact:** Minor future test fragility; no current behavior failure.
- **Potential solution:** Parse frontmatter and assert the model key is absent.
- **Disposition:** Confirmed informational observation; outside accepted scope.

### Origin residual findings

The origin task's Low and Informational findings remain unchanged and outside
this correction:

- duplicated architect availability wording;
- identical reviewer descriptions;
- omitted permission-authority sentence;
- unquoted future description hardening.

They are not described as resolved.

### Rejected, duplicate, and environmental observations

- `R2C-01` and the first reviewer's Medium coverage finding are one consolidated
  residual, not separate deviations.
- Current behavior passing the focused probes is not proof that missing test
  assertions are unnecessary.
- Real Codex, OpenCode, and Claude Code CLIs were not invoked; native parsing,
  probes, and repository verification were used.
- The uncommitted origin and correction changes cannot be cryptographically
  separated by Git; this remains an environmental limitation.
- No Critical or High corrective deviation remains.

### Operator disposition required

The correction fully resolves the original High and YAML Medium behavior
findings. One Medium test-coverage deviation remains, along with non-blocking
Low and Informational observations. The operator must approve, request another
correction limited to selected findings, or provide another disposition.
No context handoff or promotion has occurred.

## Operator approval and context handoff authorization

- Authorization: On 2026-12-01, the operator approved promotion with
  `HARPIA-CORRECTION-MEDIUM-001` accepted as non-blocking residual risk because
  the remaining issue is test coverage, not incorrect current behavior.
- Accepted residual risk: the focused suite does not assert every Codex
  metadata field or parameterize preservation across every harness, while
  independent probes verified the current generated artifacts and behavior.
- Deferred observations: `HARPIA-CORRECTION-LOW-001`,
  `HARPIA-CORRECTION-INFO-001`, and the origin task's excluded Low and
  Informational findings remain deferred and are not described as resolved.
- Context reviewer: authorized and required as the final handoff.
- Promotion: permitted only after the architect reviews the context-reviewer
  result and confirms that the context diff is factual and context-only.

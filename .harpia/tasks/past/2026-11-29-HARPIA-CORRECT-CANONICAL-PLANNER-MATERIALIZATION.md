---
signature_version: 2
task_id: HARPIA-CORRECT-CANONICAL-PLANNER-MATERIALIZATION
kind: corrective
status: promoted
date: '2026-11-29'
module: legacy-archive
objective: Correct the policy-degradation boundary, native skill metadata rendering,
  preserved-target reporting, missing renderer/integration evidence, and the canonical
  skill syntax from the origin task.
scope_summary: correct canonical planner materialization
keywords:
- and
- boundary
- canonical
- correct
- degradation
- evidence
- from
- integration
- materialization
- metadata
- missing
- native
- origin
- planner
- policy
origin_task: .harpia/tasks/past/2026-11-29-HARPIA-CANONICAL-PLANNER-MATERIALIZATION.md
replacement_task: null
accepted_findings:
- harpia-planner-correction-001
- harpia-planner-high-001
- harpia-planner-high-002
- harpia-planner-medium-001
- harpia-planner-medium-002
result_summary: null
verification_summary: null
source_path: null
---
# Task: correct canonical planner materialization

## Status and authorization

- Status: completed; promoted
- Type: corrective
- Authorization: operator requested a corrective cycle (2026-11-29)
- Origin task: `.harpia/tasks/past/2026-11-29-canonical-planner-materialization.md`
- Replacement task: none

The original task was deprecated without rewriting its implementation or review
history. This task contains only its four confirmed acceptance-blocking
findings:

- `HARPIA-PLANNER-HIGH-001`
- `HARPIA-PLANNER-HIGH-002`
- `HARPIA-PLANNER-MEDIUM-001`
- `HARPIA-PLANNER-MEDIUM-002`
- `HARPIA-PLANNER-CORRECTION-001`

## Objective

Correct the policy-degradation boundary, native skill metadata rendering,
preserved-target reporting, missing renderer/integration evidence, and the
canonical skill syntax from the origin task.

## Scope

### Included

- Model the planner's harness-enforceable policy capabilities.
- Calculate unsupported planner restrictions for the selected harness.
- Report degradation and require explicit operator confirmation before
  materialization when a requested restriction cannot be enforced.
- Validate the canonical skill metadata and copy the portable `SKILL.md`
  unchanged to each supported harness.
- Preserve and report pre-existing planner and skill targets through
  `harpia init`.
- Add parser and shape assertions for OpenCode, Codex, and Claude Code planner
  and skill output.
- Add repository and installed-resource coverage.
- Add parametrized initialization, preservation, degradation-confirmation, and
  rollback coverage for the planner materialization boundary.
- Replace the Harpia-specific canonical `project-discovery` skill frontmatter
  with the portable Agent Skills frontmatter contract.
- Validate and copy the canonical skill source without dynamically rewriting
  its frontmatter.

### Excluded

- New planner behavior or conversation phases.
- MCP business tools or universal MCP directory validation.
- Catalog loading, stack manifests, stack ranking, or Ollaya decider behavior.
- Stack-selected agents or skills.
- Implementer, reviewer, QA, security, architect, or database-specialist
  generation.
- Ownership manifests, per-file digests, or managed-artifact tracking.
- Global harness configuration changes.
- Installer or uninstaller behavior outside planner initialization.
- Context updates before the final context-reviewer handoff.

## Approved corrective contracts

### Harness policy degradation

The effective planner policy remains:

```text
project_policy
intersect planner_policy
intersect harness_enforcement
```

The implementation must represent the selected harness's enforceable
capabilities. If a requested planner restriction is unsupported, the
materializer must return an explicit degradation and require an explicit
operator confirmation before writing planner files. No implicit confirmation
or default acceptance is allowed.

### Native skill metadata

The canonical `project-discovery/SKILL.md` must use the portable Agent Skills
contract:

```yaml
name: project-discovery
description: ...
```

`name` is required, must match the parent directory, and must use the
portable lowercase identifier rules. `description` is required. Harpia-specific
role, policy, and composition metadata must not be placed in the canonical
skill frontmatter.

The canonical skill file is the source of truth and is copied without dynamic
frontmatter rewriting to the selected harness's native skill location.

### Preservation reporting

Pre-existing planner and skill targets remain preserved without ownership or
digest tracking. Their paths must be carried through the initialization result
and presented to the CLI/user.

### Scope of verification

The correction must prove behavior through tests, not only static planner-plan
tests. Tests must cover all three renderers, installed resources, initialization
integration, preservation reporting, degradation confirmation, and rollback.

## Permitted files

- `src/harpia/planner/**`
- `libraries/skills/project-discovery/**`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/engine/requests.py` only for the explicit degradation-confirmation
  interaction boundary
- `src/harpia/adapters/cli/app.py` only for preservation/degradation reporting
- `tests/test_planner_materialization.py`
- `tests/test_init.py`
- focused planner/resource/renderer fixtures
- `pyproject.toml` only if required by corrected packaged resources
- affected `.harpia/context/**`

Do not modify MCP tools, catalog production files, installer lifecycle code,
future tasks, or unrelated harness registration behavior.

## Acceptance criteria

- [ ] Harness policy capabilities are modeled for each supported renderer.
- [ ] Unsupported planner restrictions produce explicit degradation records.
- [ ] Planner files are not written after degradation without explicit operator
      confirmation.
- [ ] A refusal to confirm degradation leaves the project write transaction
      unapplied and returns a deterministic initialization error.
- [ ] Effective planner policy never exceeds project policy.
- [ ] Native skill frontmatter uses supported native fields, including
      `name` and `description`.
- [ ] The canonical `project-discovery/SKILL.md` uses the portable Agent Skills
      contract and contains no Harpia-specific top-level frontmatter fields.
- [ ] The canonical skill name matches its parent directory and satisfies the
      portable lowercase identifier rules.
- [ ] Native skill files are copied from the canonical source without dynamic
      frontmatter rewriting.
- [ ] OpenCode, Codex, and Claude Code skill outputs are parseable and
      discoverable according to their approved fixture contracts.
- [ ] Pre-existing planner and skill targets remain unchanged.
- [ ] Preserved target paths are included in the initialization result and
      reported by the CLI.
- [ ] Renderer tests validate every generated planner and skill artifact.
- [ ] Tests cover repository resource lookup and installed-resource lookup.
- [ ] Tests cover planner generation through `harpia init` for all supported
      harnesses.
- [ ] Tests cover degradation confirmation acceptance and refusal.
- [ ] Tests cover rollback when planner materialization fails.
- [ ] No ownership or digest record is introduced.
- [ ] No MCP, catalog, or unrelated installer behavior is changed.

## Verification

- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The architect must record exact commands, exit codes, warnings, and
limitations after the corrective implementation.

## Agents, review, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator:
  - `qa-engineer`
  - `mcp-specialist`
  - `catalog-curator`
- Optional gate declined by the operator: `security-reviewer`.
- Reviewer and gate model-family availability must be disclosed; diversity
  must not be claimed when unknown or unavailable.
- Context reviewer: required after corrective implementation, tests, and
  independent review, before promotion.

## Worktree plan

Not parallelized. The corrective findings share the planner materialization and
initialization transaction boundaries.

## Risks and open decisions

- Native harness permission capabilities may differ from the current fixture
  contracts; unsupported restrictions must remain explicit degradations.
- The CLI confirmation wording must not imply that degraded restrictions are
  enforced.
- Installed-resource tests must use an isolated resource root without changing
  the production resource lookup contract.
- The portable skill contract must remain compatible with all selected
  harnesses; harness-specific skill behavior belongs outside the canonical
  source.

## Completion evidence

The first corrective loop implemented the four origin findings. The second
corrective loop implemented `HARPIA-PLANNER-CORRECTION-001` by normalizing the
canonical `project-discovery` skill to the portable Agent Skills format and
copying it without frontmatter rewriting.

Architect fresh verification after the second loop:

- `uv run pytest` — exit code 0; 111 passed in 10.29 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 45 source files.
- `git diff --check` — exit code 0.
- `uv build --wheel --out-dir /tmp/opencode/harpia-cycle-build` — exit code 2.

The wheel failure reports that
`libraries/skills/project-governance/SKILL.md` is missing. The working tree
contains intentional operator deletions of thirteen previously tracked generic
skills while `pyproject.toml` still references them. This was not changed by
the corrective implementer and remains an external packaging limitation.
An additional diagnostic used `python` directly and returned exit code 127
because this environment exposes Python through `uv run`; it was not a declared
verification command.

The reviewers and selected gates reported:

- policy degradation and explicit confirmation corrected;
- portable canonical skill metadata and byte-for-byte copying corrected;
- preservation propagation corrected;
- no MCP or catalog scope expansion;
- remaining findings listed below.

No context handoff was performed.

Post-review operator correction:

- The Claude Code renderer was manually updated to emit `name: planner` and
  `description` in the subagent frontmatter.
- Official Claude Code documentation confirms both fields are required for
  file-based subagents.
- `uv run pytest` — exit code 0; 111 passed in 15.51 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 45 source files.
- `git diff --check` — exit code 0.
- `uv build --wheel --out-dir /tmp/opencode/harpia-final-build` — exit code 0.

## Deviation report and operator disposition

The operator approved promotion after the manual Claude Code metadata
correction. The incomplete coverage gap was explicitly accepted as non-blocking
residual risk. The Low preservation-label defect is accepted as a non-blocking
residual observation. No further application changes are requested.

### High

#### HARPIA-CORRECTIVE-HIGH-001 — Wheel packaging was blocked by external skill deletions

- **Source:** `qa-engineer`, `mcp-specialist`, `reviewer-2`, and
  `catalog-curator` reports; architect verification.
- **File and line:** `pyproject.toml:44-56`; deleted
  `libraries/skills/*/SKILL.md` files.
- **Violated criterion:** Declared verification requires a successful
  `uv build --wheel`; packaged resources must exist for their data-file
  declarations.
- **Evidence:** The earlier `uv build --wheel --out-dir
  /tmp/opencode/harpia-cycle-build` exited 2 because
  `libraries/skills/project-governance/SKILL.md` and twelve other referenced
  skill files were absent. After the operator corrected `pyproject.toml`,
  `uv build --wheel --out-dir /tmp/opencode/harpia-final-build` exited 0.
- **Cause:** The operator intentionally removed generic tracked skills, but the
  existing package-data declarations were not synchronized.
- **Impact:** Before the operator correction, the repository could not produce a
  wheel and installed-resource validation was blocked.
- **Potential solution:** In a separately authorized scope, either restore the
  deleted skills or remove/update their package-data declarations and affected
  library indexes.
- **Disposition:** Resolved by explicit operator correction to `pyproject.toml`.
  The deleted generic skills remain an external workspace change and are not
  attributed to the corrective planner implementation.

### Medium

#### HARPIA-CORRECTIVE-MEDIUM-001 — Corrective integration coverage remains incomplete

- **Source:** `reviewer`, `reviewer-2`, and `qa-engineer`; duplicate findings
  consolidated.
- **File and line:** `tests/test_planner_materialization.py:7-74`;
  `tests/test_init.py:102-177, 233-246`.
- **Violated criterion:** Renderer parsing, installed-resource lookup,
  all-harness initialization, degradation acceptance/refusal, preservation
  reporting, and planner-specific rollback must be tested.
- **Evidence:** Current tests do not parse every OpenCode, Codex, and Claude
  Code planner/skill artifact; exercise installed-resource planner lookup;
  initialize all three harnesses; test degradation confirmation/refusal;
  assert CLI preservation output; or inject planner-write failure and verify
  native-file rollback. A manual native parser smoke test passed, but it does
  not replace the required deterministic tests.
- **Cause:** Coverage remains concentrated on planning helpers and one
  OpenCode initialization path.
- **Impact:** Native-format, installed-resource, confirmation-boundary, and
  rollback regressions may pass the suite.
- **Potential solution:** Add parser/shape fixtures, isolated installed-resource
  tests, parametrized initialization for all harnesses, confirmation
  acceptance/refusal tests, CLI reporting assertions, and planner-write
  rollback tests.
- **Disposition:** Confirmed acceptance gap; explicitly accepted by the
  operator as non-blocking residual risk. No correction requested in this
  cycle.

#### HARPIA-CORRECTIVE-MEDIUM-002 — Claude Code planner metadata is unverified

- **Source:** `reviewer-2` R2-CORR-002.
- **File and line:** `src/harpia/planner/materialization.py:183-186`.
- **Violated criterion:** Claude Code planner output must be parseable and
  discoverable according to its native contract.
- **Evidence:** Claude output emits only `description` frontmatter and no
  `name` field. No Claude-specific parser or discovery fixture exists.
- **Cause:** The renderer was implemented without a tested native Claude
  metadata contract.
- **Impact:** Claude Code may fail to discover or load the generated planner.
- **Potential solution:** Confirm the supported Claude Code subagent metadata,
  emit required fields such as `name: planner` without adding a model, and add
  a parser/discovery fixture.
- **Disposition:** Confirmed acceptance-blocking deviation. Official Claude Code
  documentation requires both `name` and `description` for file-based
  subagents; a corrective change is required before promotion.

### Low

#### HARPIA-CORRECTIVE-LOW-001 — Preserved skill is labeled as planner target

- **Source:** `reviewer-2` R2-CORR-003.
- **File and line:** `src/harpia/adapters/cli/app.py:160-162`.
- **Violated criterion:** Preserved planner and skill paths must be accurately
  reported.
- **Evidence:** Every preserved path is printed as `Preserved existing planner
  target`, including preserved `SKILL.md` paths.
- **Cause:** The presenter does not classify preserved planner versus skill
  paths.
- **Impact:** The path is reported, but the human-facing label is misleading.
- **Potential solution:** Use a neutral `Preserved existing target` label or
  classify the path as planner or skill.
- **Disposition:** Confirmed non-blocking reporting defect; pending operator
  decision.

### Informational

#### HARPIA-CORRECTIVE-INFORMATIONAL-001 — Cross-family review unavailable

- **Source:** `reviewer`, `reviewer-2`, and architect process evidence.
- **File and line:** Not applicable; review-process limitation.
- **Violated criterion:** None.
- **Evidence:** Implementer, reviewers, and gates used the available OpenAI
  GPT-5.6 Luna family. Distinct model-family diversity was unavailable.
- **Cause:** Environment/model availability.
- **Impact:** Independent reviews were performed, but cross-family diversity
  cannot be claimed.
- **Potential solution:** Use distinct model families in a future cycle when
  available.
- **Disposition:** Environment limitation; no correction requested.

### Resolved findings

- `HARPIA-PLANNER-HIGH-001`: policy capability/degradation confirmation
  implemented and verified.
- `HARPIA-PLANNER-HIGH-002`: native skill metadata translation corrected.
- `HARPIA-PLANNER-MEDIUM-001`: preserved target propagation implemented.
- `HARPIA-PLANNER-MEDIUM-002`: original renderer/integration coverage was
  expanded; the remaining gap is accepted as non-blocking residual risk.
- `HARPIA-CORRECTIVE-MEDIUM-002` Claude Code metadata: resolved by the manual
  `name: planner` correction and fresh verification.
- `HARPIA-CORRECTIVE-LOW-001`: accepted as non-blocking residual risk by the
  operator's promotion approval.
- `HARPIA-PLANNER-CORRECTION-001`: canonical portable skill source and
  byte-for-byte copying implemented and verified.

`mcp-specialist` confirmed no MCP boundary violation. `catalog-curator`
confirmed no catalog or stack scope violation.

## Operator promotion disposition

- Decision: approved for promotion with accepted non-blocking residuals.
- Accepted residuals:
  - incomplete corrective coverage;
  - generic skill source deletions remain an external workspace change;
  - preserved-skill CLI label is imprecise.
- No commit or push was authorized by this disposition.

## Promotion evidence

- Context reviewer completed the final handoff.
- The architect reviewed the context diff and found it consistent after the
  final context correction.
- No application or task changes remain pending for this cycle.
- No Git commit or push was performed.

## Corrective scope append

On 2026-11-29 the operator approved an additional corrective loop after
reviewing the generated skill syntax. The original four findings remain in
scope, and `HARPIA-PLANNER-CORRECTION-001` is added:

### HARPIA-PLANNER-CORRECTION-001 — Canonical skill source is not portable

- **Severity:** High
- **Evidence:** `libraries/skills/project-discovery/SKILL.md` uses `id` and
  Harpia-specific fields instead of the required portable `name` and
  `description` fields. VS Code reports that the skill must provide a name.
- **Required correction:** Use the portable Agent Skills frontmatter and copy
  the canonical file without dynamic rewriting.
- **Non-goals:** Do not add generic skills, change other skills, implement MCP
  tools, or broaden the planner behavior.

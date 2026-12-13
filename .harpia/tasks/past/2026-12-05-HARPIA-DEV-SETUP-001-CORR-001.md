---
signature_version: 2
task_id: HARPIA-DEV-SETUP-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-05'
module: agents-materialization-permissions
objective: Correct native harness materialization consistency in harpia dev setup.
scope_summary: Align generated OpenCode permissions with resolved agent plans and
  emit Claude Code native skill preload metadata for the curated developer profile.
keywords:
- claude-skills-preload
- developer-profile
- native-materialization
- opencode-permissions
origin_task: .harpia/tasks/past/2026-12-05-HARPIA-DEV-SETUP-001.md
replacement_task: .harpia/tasks/past/2026-12-05-HARPIA-DEV-SETUP-001-CORR-002.md
accepted_findings:
- harpia-dev-setup-med-004
- harpia-dev-setup-med-006
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# Task: Correct Harpia developer native materialization

## Lifecycle events

```yaml
events:
- type: corrective-cycle-authorized
  date: '2026-12-05'
  replacement_task: .harpia/tasks/current.md
  accepted_findings:
  - harpia-dev-setup-001-corr-med-001
  - harpia-dev-setup-001-corr-med-002
  - harpia-dev-setup-001-corr-low-001
  summary: >-
    The operator required another corrective cycle for backend edit authority,
    architect read-only Git inspection, and native enforcement of Git denials.
    These findings were grouped as OpenCode native permission fidelity.
```

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: The operator requested a corrective cycle on 2026-12-05 and required the OpenCode permission contradiction and Claude Code skill preload findings to be resolved, grouped as one native harness materialization consistency axis. The operator selected the `qa-engineer` and `security-reviewer` gates again.
- Origin task: `.harpia/tasks/past/2026-12-05-HARPIA-DEV-SETUP-001.md`
- Replacement task: `.harpia/tasks/current.md`

## Objective

Correct the two accepted Medium findings from the origin task so the curated
developer profile emits native harness artifacts consistent with Harpia's
resolved permission plans and skill selections.

## Accepted findings and logical axes

### Axis 1 — Permission-faithful native rendering

- Origin finding: `HARPIA-DEV-SETUP-MED-004`
- The generated OpenCode permission rules must not deny shell for an agent whose
  effective plan allows shell.
- The architect's role-level Git denials must remain effective in the rendered
  developer profile.
- Typed permission text and native OpenCode metadata must not contradict each
  other.

### Axis 2 — Native skill activation metadata

- Origin finding: `HARPIA-DEV-SETUP-MED-006`
- Claude Code agent frontmatter must include the resolved native `skills`
  preload metadata for each curated agent.
- The preload IDs must correspond exactly to the resolved role skill plan.
- Portable skill resources remain unchanged.

These two axes form one corrective scope: native developer-profile
materialization consistency. No other origin findings are accepted into this
corrective task.

## Scope and non-goals

### Included

- Correct OpenCode permission-rule rendering from the effective operation plan.
- Preserve the architect's denial of Git local mutations, remote writes,
  destructive operations, and worktree operations.
- Add Claude Code native skill preload metadata from each resolved skill plan.
- Add focused regression tests for shell-capable implementation agents, the
  architect Git restrictions, and Claude Code preload output.
- Re-run the relevant focused and full verification commands.

### Excluded

- Checkout marker hardening (`HARPIA-DEV-SETUP-MED-001`).
- Managed registry symlink hardening (`HARPIA-DEV-SETUP-MED-002`).
- Broad setup test-coverage expansion outside these two axes
  (`HARPIA-DEV-SETUP-MED-003`).
- Local metadata symlink handling (`HARPIA-DEV-SETUP-MED-005`).
- Special-file, core-validation, presentation, degradation-message, metadata
  rewrite, and permission-vocabulary findings from the origin task.
- Changes to the `harpia dev setup` registration flow, CLI command shape,
  project metadata, registry persistence, or normal `harpia init`.
- Changes to MCP adapters or MCP use cases.
- Changes to canonical agent Markdown, canonical skills, or registries.

## Permitted files

- `src/harpia/agents/materialization.py`
- `src/harpia/permissions/**` only if required to preserve the existing typed
  permission contract while fixing native rendering
- `tests/test_dev_setup.py`
- `tests/test_agent_materialization.py`
- `tests/test_agent_permissions.py`
- `.harpia/tasks/current.md`

Do not modify other application modules, MCP code, canonical libraries,
installer code, project context, or unrelated operator changes.

## Acceptance criteria

- [ ] OpenCode generated rules are derived from the resolved plan rather than
  applying unconditional shell denial to every curated agent.
- [ ] `backend-developer` retains native shell permission when its effective
  plan allows shell, and its generated instructions agree with the frontmatter.
- [ ] The architect retains Git inspection and coordination while
  `git.local_mutations`, `git.remote_writes`, `git.destructive`, and
  `git.worktree` remain denied, including under broader scopes.
- [ ] Claude Code generated agent frontmatter contains `skills` with exactly the
  resolved skill IDs for that agent.
- [ ] The Claude Code preload does not introduce unregistered or unrelated
  skills.
- [ ] OpenCode, Codex, and Claude existing materialization contracts outside the
  two accepted findings remain unchanged.
- [ ] Canonical agent bodies, skills, registries, MCP code, and normal
  initialization remain unchanged.
- [ ] Focused regression tests fail for each origin defect before the fix and
  pass after the fix.
- [ ] All declared verification commands pass.

## Verification

The implementer must record exact exit codes, warnings, and limitations for:

```bash
uv run --offline pytest -q tests/test_dev_setup.py tests/test_agent_materialization.py tests/test_agent_permissions.py
uv run --offline pytest -q
uv run --offline ruff check .
uv run --offline mypy src
git diff --check
```

The focused tests must inspect generated OpenCode and Claude Code artifacts,
not only typed plans.

## Optional gate selection

The operator explicitly selected `qa-engineer` and `security-reviewer` for this
corrective cycle. Automatic gate classification was attempted before launch
but could not resolve the project origin because the local developer metadata
is not currently registered. The operator's explicit selection is therefore
recorded as manual handling; the skipped selector is not represented as a
passing check.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available to the selector: `qa-engineer`,
  `security-reviewer`, `mcp-specialist`, `database-reviewer`, and
  `design-reviewer`
- Selected gates: `qa-engineer`, `security-reviewer`
- Automatic selector result: unavailable because project origin could not be
  resolved; manual operator selection recorded
- Operator confirmation for unclear results: not required because the operator
  explicitly authorized this gate set
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after corrective implementation, tests, and review,
  before promotion.

## Worktree plan

Not parallelized. Both accepted findings share the developer-profile native
materialization boundary and must be corrected and reviewed together.

## Risks and open decisions

- Native harness interoperability remains limited to the repository's existing
  deterministic materialization evidence; real harness CLIs are not introduced
  by this correction.
- No other origin finding may be silently fixed or reclassified as corrected.
- The origin task remains archived and deprecated without rewriting its review
  history.

No unresolved operator decision remains for this corrective scope.

## Completion evidence

Implementation report received from `python-implementer`: OpenCode shell rules
now derive from effective permissions; Claude Code developer agents emit exact
resolved skill IDs in `skills` frontmatter; and artifact-level regression tests
were added for backend shell access, architect Git restrictions, and Claude
preload metadata. The implementer reported RED with two expected failures and
GREEN with 56 focused tests.

Architect verification on 2026-12-05:

- `uv run --offline pytest -q tests/test_dev_setup.py tests/test_agent_materialization.py tests/test_agent_permissions.py` — exit 0; 56 passed.
- `uv run --offline pytest -q` — exit 0; 474 passed.
- `uv run --offline ruff check .` — exit 0; all checks passed.
- `uv run --offline mypy src` — exit 0; no issues in 82 source files.
- `git diff --check` — exit 0.

No direct harness CLI was exercised. The origin task's unrelated findings
remain excluded by the corrective whitelist. Independent reviews and selected
gates remain pending.

## Deviation report and operator disposition

The implementation, verification, independent reviewers, and selected gates
completed. Reviewer-family diversity was not independently verified from the
available session metadata; no cross-family diversity claim is made. The
initial reports remained isolated.

The `reviewer`, `qa-engineer`, and `security-reviewer` reports found no
objective findings. `reviewer-2` confirmed the two origin defects were fixed
but identified residual consistency issues within the same native rendering
axis. No Critical or High findings were reported.

### Medium findings

#### HARPIA-DEV-SETUP-001-CORR-MED-001 — Medium — OpenCode write instructions contradict native edit rules

- **Source:** `reviewer-2` (`R2-CORR-001`)
- **File and line:** `src/harpia/agents/materialization.py:215,218-226,380-392`;
  generated `.opencode/agents/backend-developer.md`
- **Violated criterion:** The backend agent's generated instructions must agree
  with its OpenCode frontmatter, and typed/native metadata must not contradict.
- **Evidence:** `backend-developer` renders `filesystem.write: allow` in its
  instructions, but its effective plan has no scoped write paths in this
  materialization call and the native frontmatter denies `edit: *` without an
  allow rule.
- **Cause:** Operation-level permission text and path-scoped native edit rules
  are derived from different aspects of the plan.
- **Impact:** The native backend agent cannot edit files while its instructions
  claim write authority.
- **Potential solution:** Derive the instruction text from path-scoped authority,
  render appropriate edit rules, or explicitly disclose the distinction.
- **Disposition:** Pending operator decision; confirmed residual within the
  corrective axis.

#### HARPIA-DEV-SETUP-001-CORR-MED-002 — Medium — Architect Git inspection is not available natively

- **Source:** `reviewer-2` (`R2-CORR-002`)
- **File and line:** `src/harpia/agents/materialization.py:210-217,380-392`;
  generated `.opencode/agents/architect.md`
- **Violated criterion:** The architect should retain Git inspection and
  coordination while denying Git mutations, remote writes, destructive
  operations, and worktrees.
- **Evidence:** The typed plan permits `git.inspection` and `coordinate`, but
  the native OpenCode rules deny `shell: *` and emit no read-only Git command
  allowance. Git inspection commands therefore cannot run through the native
  profile.
- **Cause:** Native rendering supports only aggregate shell rules and does not
  translate Git operation categories into command-resource rules.
- **Impact:** The generated OpenCode architect loses its intended Git
  inspection capability while its body states that inspection is allowed.
- **Potential solution:** Render read-only Git command patterns while denying
  mutation/remote/destructive/worktree patterns, or explicitly disclose the
  native limitation.
- **Disposition:** Pending operator decision; confirmed residual within the
  corrective axis.

### Low findings

#### HARPIA-DEV-SETUP-001-CORR-LOW-001 — Low — Git denials are not enforced for shell-capable agents

- **Source:** `reviewer-2` (`R2-CORR-003`)
- **File and line:** `src/harpia/agents/materialization.py:204-217`;
  generated `backend-developer` OpenCode artifact
- **Violated criterion:** Native metadata should not contradict the architect's
  typed Git denials.
- **Evidence:** A shell-wide allow permits commands such as `git push` or
  destructive Git commands even while the body lists those operations as deny.
- **Cause:** Only aggregate shell permission is rendered; Git operation
  subcategories are not translated into shell command resources.
- **Impact:** Typed Git denials are not enforced by the native artifact for
  shell-capable agents.
- **Potential solution:** Render command-specific Git allow/deny rules or
  explicitly state that the typed denials are not natively enforced.
- **Disposition:** Pending operator decision; low-priority residual subject to
  the native harness limitation.

#### HARPIA-DEV-SETUP-001-CORR-LOW-002 — Low — RED evidence is not independently reproducible

- **Source:** `reviewer-2` (`R2-CORR-004`)
- **File and line:** `.harpia/tasks/current.md:189-196`;
  `tests/test_agent_materialization.py:516-586`
- **Violated criterion:** Focused regression tests should fail before the fix and
  pass after the fix.
- **Evidence:** The task records two expected RED failures, but only the fixed
  uncommitted tree exists and no baseline output is preserved.
- **Cause:** Origin and correction share one working tree.
- **Impact:** TDD RED evidence relies on the implementer's report.
- **Potential solution:** Preserve RED output or use separate baseline/fix
  commits in future cycles.
- **Disposition:** Pending operator decision; evidence gap, not a confirmed code
  defect.

### Informational findings

#### HARPIA-DEV-SETUP-001-CORR-INFO-001 — Informational — No separate corrective baseline

- **Source:** `reviewer-2` (`R2-CORR-005`)
- **File and line:** Current Git status and combined origin/correction diff.
- **Violated criterion:** None.
- **Evidence:** Origin and corrective changes remain in one uncommitted working
  tree; containment was established through forensic diff inspection.
- **Cause:** The corrective cycle was applied before a separate baseline commit.
- **Impact:** Exact chronological attribution cannot be proven from Git history.
- **Potential solution:** Snapshot or commit origin and correction separately in
  future cycles.
- **Disposition:** Informational limitation; no corrective action in this task.

#### HARPIA-DEV-SETUP-001-CORR-INFO-002 — Informational — Support-agent Claude preload remains unchanged

- **Source:** `reviewer-2` (`R2-CORR-006`)
- **File and line:** `src/harpia/agents/materialization.py:271-277`
- **Violated criterion:** None within this corrective scope.
- **Evidence:** Init-path adopter/context-reviewer Claude artifacts still omit
  `skills` preload metadata.
- **Cause:** The corrective whitelist intentionally excluded normal
  initialization.
- **Impact:** Init and dev-setup Claude artifacts have different preload
  behavior.
- **Potential solution:** Open a separately authorized task if this behavior is
  desired for normal initialization.
- **Disposition:** Informational and out of scope; not corrected here.

The two accepted origin defects are corrected, but the new Medium findings
remain pending. The operator authorized another corrective cycle for
`HARPIA-DEV-SETUP-001-CORR-MED-001`,
`HARPIA-DEV-SETUP-001-CORR-MED-002`, and
`HARPIA-DEV-SETUP-001-CORR-LOW-001`, grouped as OpenCode native permission
fidelity. Other findings remain outside this corrective scope. This archived
task is deprecated; no promotion occurred.

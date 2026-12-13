---
signature_version: 2
task_id: HARPIA-DEV-SETUP-001-CORR-002
kind: corrective
status: promoted
date: '2026-12-05'
module: agents-materialization-permissions
objective: Correct OpenCode native permission fidelity for the Harpia contributor
  profile.
scope_summary: Align backend filesystem edit authority and architect read-only Git
  inspection with native OpenCode rules while preserving Git mutation denials.
keywords:
- filesystem-edit
- git-denials
- git-inspection
- opencode-permissions
origin_task: .harpia/tasks/past/2026-12-05-HARPIA-DEV-SETUP-001-CORR-001.md
replacement_task: null
accepted_findings:
- harpia-dev-setup-001-corr-low-001
- harpia-dev-setup-001-corr-med-001
- harpia-dev-setup-001-corr-med-002
result_summary: Corrected backend edit authority and architect OpenCode Git inspection
  rendering; promoted with explicit operator disposition of native-harness residuals.
verification_summary: 57 focused tests and 475 full-suite tests passed; Ruff, mypy,
  git diff check, independent reviews, QA, security, and final context handoff completed.
source_path: .harpia/tasks/current.md
---

# Task: Correct OpenCode native permission fidelity

## Lifecycle events

```yaml
events:
- type: context-review-completed
  date: '2026-12-05'
  summary: >-
    The context-reviewer updated current_state.md, architecture.md, modules.md,
    and decisions.md from the final repository state. No unresolved context
    conflict remained.
- type: operator-approval
  date: '2026-12-05'
  summary: >-
    The operator rejected the two High findings as promotion-blocking
    deviations under the approved contract: native command enforcement belongs
    to the harness, and when the harness cannot guarantee additional command
    protection, the generated Harpia permission boundary is sufficient. The
    operator authorized promotion with the remaining non-blocking observations
    recorded as accepted residual limitations.
  rejected_findings:
  - harpia-dev-setup-001-corr-003-high-001
  - harpia-dev-setup-001-corr-003-high-002
  accepted_residuals:
  - harpia-dev-setup-001-corr-003-low-001
  - harpia-dev-setup-001-corr-003-low-002
  - harpia-dev-setup-001-corr-003-info-001
  - harpia-dev-setup-001-corr-003-info-002
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator authorized another corrective cycle on 2026-12-05 for the two Medium findings and Low finding from the previous corrective task. The operator selected `qa-engineer` and `security-reviewer` after being asked to confirm the same gates for this cycle.
- Origin task: `.harpia/tasks/past/2026-12-05-HARPIA-DEV-SETUP-001-CORR-001.md`
- Replacement task: none

## Objective

Correct the OpenCode native permission fidelity problems that leave the
`backend-developer` without effective file-edit authority and prevent the
`architect` from performing permitted read-only Git inspection, while
preserving the architect's prohibitions on Git mutations, remote writes,
destructive operations, and worktrees.

## Accepted findings and logical axis

### OpenCode native permission fidelity

- `HARPIA-DEV-SETUP-001-CORR-MED-001`: backend operation text says
  `filesystem.write: allow` while native OpenCode edit rules deny all edits.
- `HARPIA-DEV-SETUP-001-CORR-MED-002`: typed architect Git inspection is allowed
  while native OpenCode shell rules deny all Git inspection.
- `HARPIA-DEV-SETUP-001-CORR-LOW-001`: shell-capable generated agents do not
  natively enforce the typed Git operation denials.

These findings are one coherent correction axis: the generated OpenCode
permission artifact must express the effective Harpia authority without
silently broadening or narrowing it.

## Scope and non-goals

### Included

- Give the curated `backend-developer` an effective, bounded native edit scope
  during developer setup and make its generated instructions agree with the
  native edit rules.
- Render native OpenCode read-only Git inspection for the `architect`.
- Preserve native denials for Git local mutations where denied, remote writes,
  destructive operations, and worktrees.
- Render command/resource rules for shell-capable developer agents so their
  native Git behavior agrees with the effective operation permissions.
- Add artifact-level regression tests for backend editing, architect Git
  inspection, and denied Git operations.
- Preserve the existing typed permission intersection and fail-closed behavior.

### Excluded

- Claude Code skill preload, already corrected by the origin corrective task.
- Checkout marker, managed-registry symlink, local metadata symlink, special
  file, core-validation, presentation, degradation-message, metadata rewrite,
  and permission-vocabulary findings from prior tasks.
- Changes to the CLI setup flow, project metadata, registry persistence, or
  normal `harpia init`.
- Changes to MCP adapters or MCP use cases.
- Changes to Codex behavior unless a directly shared rendering regression is
  demonstrated; no unrelated harness expansion is authorized.
- Changes to canonical agent Markdown, skills, registries, or project context.
- Real OpenCode CLI interoperability beyond the repository's existing
  deterministic artifact contract.

## Permitted files

- `src/harpia/agents/materialization.py`
- `src/harpia/agents/planning.py` only if required to provide the bounded
  developer materialization scope
- `src/harpia/permissions/**` only if required to preserve or expose the typed
  permission contract
- `tests/test_agent_materialization.py`
- `tests/test_agent_permissions.py`
- `tests/test_dev_setup.py` only if required for the corrective artifact path
- `.harpia/tasks/current.md`

Do not modify MCP code, canonical libraries, normal initialization, installer
code, project registry code, project context, or unrelated operator changes.

## Acceptance criteria

- [ ] Generated OpenCode `backend-developer` rules permit bounded repository
  editing under the approved developer setup scope.
- [ ] The backend artifact's native edit rules and effective permission text
  agree; it cannot report write authority while denying every edit.
- [ ] Generated OpenCode `architect` rules permit read-only Git inspection and
  coordination as declared by its effective plan.
- [ ] The architect's native artifact denies Git local mutations, remote writes,
  destructive operations, and worktrees.
- [ ] Shell-capable generated agents cannot use native Git command rules to
  perform an operation that the effective typed plan denies.
- [ ] The correction does not broaden authority through task, component,
  invocation, or project scopes.
- [ ] Artifact-level tests cover backend edit access, architect inspection,
  architect denials, and shell-capable Git denial behavior.
- [ ] Canonical agent/skill resources, MCP code, normal initialization, and
  unrelated origin findings remain unchanged.
- [ ] All declared verification commands pass.

## Verification

The implementer must record exact exit codes, warnings, and limitations for:

```bash
uv run --offline pytest -q tests/test_agent_materialization.py tests/test_agent_permissions.py tests/test_dev_setup.py
uv run --offline pytest -q
uv run --offline ruff check .
uv run --offline mypy src
git diff --check
```

Tests must inspect generated OpenCode artifacts and typed permission plans.

## Optional gate selection

The operator selected `qa-engineer` and `security-reviewer` for this cycle.
Automatic gate classification was attempted before launch but could not resolve
the project origin because the local developer metadata is not registered. The
explicit operator selection is recorded as manual handling; the skipped
selector is not represented as a passing check.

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
  explicitly selected this gate set
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after corrective implementation, tests, and review,
  before promotion.

## Worktree plan

Not parallelized. All accepted findings share the OpenCode native permission
renderer and must be corrected and reviewed together.

## Risks and open decisions

- The repository's native OpenCode rule vocabulary and precedence must be used;
  no unsupported harness contract may be invented.
- The typed permission model remains authoritative; native rendering may not
  broaden it.
- The origin and prior corrective findings remain archived and must not be
  silently reclassified as fixed.
- This is a new corrective cycle and must not be repeated without a new explicit
  operator decision.

No unresolved operator decision remains for this corrective scope.

## Completion evidence

Implementation report received from `python-implementer`: bounded repository
edit scope was added for `backend-developer`; OpenCode edit rules now match
typed filesystem authority; command-specific Git rules were added for
inspection and denied operation classes; and artifact-level regression tests
were added. The implementer reported RED with two expected failures.

Architect verification on 2026-12-05:

- `uv run --offline pytest -q tests/test_agent_materialization.py tests/test_agent_permissions.py tests/test_dev_setup.py` — exit 0; 57 passed.
- `uv run --offline pytest -q` — exit 0; 475 passed.
- `uv run --offline ruff check .` — exit 0; all checks passed.
- `uv run --offline mypy src` — exit 0; no issues in 82 source files.
- `git diff --check` — exit 0.

Independent review pair and selected QA/security gates completed. The
context-reviewer updated `.harpia/context/current_state.md`,
`.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
`.harpia/context/decisions.md`; no index or optional context document update
was warranted.

Real OpenCode runtime permission behavior was not exercised. The operator's
explicit override rejected the two High native command-pattern observations as
promotion blockers under the harness-responsibility contract; those static
limitations remain recorded and are not described as fixed.

## Deviation report and operator disposition

The implementation, independent reviewers, and selected gates completed. The
reports were kept isolated. Reviewer-family diversity was not independently
verified from available session metadata; no cross-family diversity claim is
made.

No Critical findings were reported. The following confirmed High findings were
rejected by the operator as promotion blockers under the explicit
harness-responsibility override.

### High findings

#### HARPIA-DEV-SETUP-001-CORR-003-HIGH-001 — Native Git command rules are bypassable

- **Sources:** `reviewer` (`HARPIA-DEV-SETUP-001-CORR-002-REV-001`),
  `security-reviewer` (`HARPIA-DEV-SETUP-001-CORR-002-SEC-001`), and
  `reviewer-2` (`R2-CORR-002-02`)
- **File and line:** `src/harpia/agents/materialization.py:182-232,273-312`;
  generated OpenCode developer artifacts; related tests
  `tests/test_agent_materialization.py:599-623`
- **Violated criterion:** Shell-capable generated agents must not perform Git
  operations denied by the effective typed plan.
- **Evidence:** Prefix and broad shell rules allow bypasses such as compound
  commands (`git status; git push`, `git diff && git reset --hard`), wrappers
  (`env git push`, `sh -c 'git push'`), and path-qualified executables
  (`/usr/bin/git push`). The unrestricted `shell: *` allow remains available
  when literal `git ...` patterns do not match.
- **Cause:** Native rules rely on literal command-prefix patterns over raw
  shell strings without a command-token boundary or wrapper/indirection
  boundary.
- **Impact:** Remote writes, destructive Git operations, and worktree commands
  can bypass the generated native denials.
- **Potential solution:** Use a command-aware deny-by-default boundary if
  supported; otherwise avoid unrestricted shell allow for affected agents and
  deny compound/wrapper/indirection forms explicitly. Add adversarial artifact
  tests for shell metacharacters, wrappers, and path-qualified commands.
- **Disposition:** Static observation confirmed; rejected by the operator as a
  promotion-blocking deviation under the approved harness-responsibility
  contract. Accepted as an explicit operator override; not described as
  runtime-verified.

#### HARPIA-DEV-SETUP-001-CORR-003-HIGH-002 — Read-only Git inspection permits side effects

- **Sources:** `security-reviewer` (`HARPIA-DEV-SETUP-001-CORR-002-SEC-002`)
  and `reviewer-2` (`R2-CORR-002-01`)
- **File and line:** `src/harpia/agents/materialization.py:182-213,302-312`;
  generated `.opencode/agents/architect.md`
- **Violated criterion:** Architect Git inspection must be read-only and must
  not broaden the typed permission model.
- **Evidence:** Broad patterns such as `git diff*`, `git log*`, and `git show*`
  allow options such as `--output`, `--no-index`, and `difftool`. Local probes
  confirmed `git log/show/diff --output=<file>` can overwrite files.
- **Cause:** Inspection commands are matched by broad verb-prefix globs with
  no argument or side-effect restrictions.
- **Impact:** The architect can write files or access paths outside its typed
  read-only authority while using a nominally read-only Git command.
- **Potential solution:** Permit only safe command/argument patterns, deny
  output/external-diff/no-index forms after allow rules, and add tests for
  side-effecting and external-path arguments.
- **Disposition:** Static observation confirmed; rejected by the operator as a
  promotion-blocking deviation under the approved harness-responsibility
  contract. Accepted as an explicit operator override; not described as
  runtime-verified.

### Medium findings

#### HARPIA-DEV-SETUP-001-CORR-003-MED-001 — Backend native Git behavior remains incomplete

- **Source:** `reviewer-2` (`R2-CORR-002-02`); the bypass portion is
  consolidated into `HARPIA-DEV-SETUP-001-CORR-003-HIGH-001`.
- **File and line:** `src/harpia/agents/materialization.py:273-312`
- **Violated criterion:** Native Git behavior must agree with effective
  operation permissions.
- **Evidence:** The backend's unrestricted shell allow falls through for
  unenumerated wrapper/path-qualified Git spellings.
- **Cause:** Literal command deny rules do not cover the open shell surface.
- **Impact:** Typed Git denials remain bypassable for the backend agent.
- **Potential solution:** Addressed by the High-001 command-boundary solution.
- **Disposition:** Duplicate of High-001; absorbed into that finding and not
  treated as an additional independent deviation.

### Low findings

#### HARPIA-DEV-SETUP-001-CORR-003-LOW-001 — Inspection allowlist is incomplete

- **Sources:** `qa-engineer` (`HARPIA-DEV-SETUP-001-CORR-002-QA-LOW-001`) and
  `reviewer-2` (`R2-CORR-002-03`)
- **File and line:** `src/harpia/agents/materialization.py:182-232,306`;
  generated architect artifact
- **Violated criterion:** Architect native rules should not silently narrow
  permitted read-only Git inspection.
- **Evidence:** Basic commands such as bare `git branch`, `git tag`, and
  `git remote`, plus other typed-allowed Git forms, fall through to the
  `git *: deny` rule.
- **Cause:** The closed command table enumerates only selected command forms.
- **Impact:** Valid inspection workflows are denied despite typed authority.
- **Potential solution:** Add safe exact inspection patterns and regression
  tests while preserving mutation denials.
- **Disposition:** Accepted by the operator as a residual limitation; not
  corrected and not a promotion blocker.

#### HARPIA-DEV-SETUP-001-CORR-003-LOW-002 — Rule precedence is not regression-pinned

- **Source:** `reviewer-2` (`R2-CORR-002-04`)
- **File and line:** `tests/test_agent_materialization.py:599-622`;
  `src/harpia/agents/materialization.py:302-305`
- **Violated criterion:** Artifact tests must protect denied Git behavior.
- **Evidence:** Tests assert rule membership but not relative ordering. The
  current deny-wins behavior depends on last-match precedence and emission order.
- **Cause:** No test evaluates overlapping allow/deny rule ordering.
- **Impact:** Reordering the tables could silently reopen destructive commands.
- **Potential solution:** Assert relative rule indices or test a small rule
  resolution helper.
- **Disposition:** Accepted by the operator as a residual test-hardening
  limitation; not corrected and not a promotion blocker.

### Informational and out-of-scope observations

#### HARPIA-DEV-SETUP-001-CORR-003-INFO-001 — Unruled native actions

- **Source:** `reviewer-2` (`R2-CORR-002-05`)
- **File and line:** `src/harpia/agents/materialization.py:255-311`;
  generated architect artifact
- **Violated criterion:** None within this corrective task.
- **Evidence:** Actions such as network or subagent operations are not rendered
  explicitly and may follow harness defaults.
- **Cause:** The renderer projects only the action vocabulary relevant to this
  correction.
- **Impact:** A broader typed/native discrepancy may exist.
- **Potential solution:** Open a separately authorized task if this boundary is
  to be hardened.
- **Disposition:** Out of scope and not counted as a CORR-002 deviation.

#### HARPIA-DEV-SETUP-001-CORR-003-INFO-002 — Backend self-edit boundary

- **Source:** `reviewer-2` (`R2-CORR-002-06`)
- **File and line:** `src/harpia/agents/materialization.py:249-252`;
  generated backend artifact
- **Violated criterion:** None; the approved developer scope includes the
  repository root.
- **Evidence:** The backend edit scope includes its own generated permission
  artifact.
- **Cause:** The approved bounded scope is repository-wide for development.
- **Impact:** Runtime enforcement relies partly on agent behavior and reload
  boundaries.
- **Potential solution:** Exclude native configuration paths if a narrower
  policy is later approved.
- **Disposition:** Accepted by the current scope; informational only.

#### HARPIA-DEV-SETUP-001-CORR-003-INFO-003 — Baseline and runtime evidence limits

- **Sources:** `reviewer-2` (`R2-CORR-002-07`) and QA/reviewer reports
- **File and line:** `.harpia/tasks/current.md` completion evidence and current
  working-tree state
- **Violated criterion:** None; limitation disclosure.
- **Evidence:** RED evidence is reported but not independently reproducible
  from the combined uncommitted origin/correction tree, and no real OpenCode
  CLI was exercised.
- **Cause:** The project cycles share one working tree and the environment has
  no verified live harness run.
- **Impact:** Native behavior is supported by artifact contracts and static
  evidence, not live CLI execution.
- **Potential solution:** Preserve separate baselines and run a real harness
  probe when available.
- **Disposition:** Informational limitation; not a new code finding.

Operator disposition on 2026-12-05:

- `HARPIA-DEV-SETUP-001-CORR-003-HIGH-001` and
  `HARPIA-DEV-SETUP-001-CORR-003-HIGH-002` are **rejected as
  promotion-blocking deviations** under the operator-approved contract. The
  static observations remain recorded, but native command enforcement is the
  responsibility of the harness; when the harness cannot provide stronger
  control, Harpia's typed/native boundary is sufficient. This is an explicit
  operator override, not evidence that real OpenCode runtime enforcement was
  verified.
- The Low and Informational observations are accepted as residual limitations,
  not corrected findings.
- The final `context-reviewer` handoff completed and the architect reviewed its
  context-only diff. Promotion is complete on 2026-12-05.
- This corrective task is promoted. Another corrective cycle requires a new
  explicit operator decision.

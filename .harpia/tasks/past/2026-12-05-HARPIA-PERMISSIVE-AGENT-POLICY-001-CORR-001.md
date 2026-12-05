---
signature_version: 2
task_id: HARPIA-PERMISSIVE-AGENT-POLICY-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-05'
module: permissions-and-agent-materialization
objective: Correct the bounded MVP permission deviations accepted from the
  permissive-agent policy review without attempting complete native harness
  enforcement.
scope_summary: Correct secret/system read guards, preserve semantic permissions
  when a harness lacks native enforcement, and fix overlapping OpenCode Git
  rule precedence. Execute the correction in three sequential reviewable axes.
keywords:
- permissions
- corrective
- secrets
- best-effort
- git-precedence
- native-materialization
origin_task: .harpia/tasks/past/2026-12-05-HARPIA-PERMISSIVE-AGENT-POLICY-001.md
replacement_task: null
accepted_findings:
- PERM-REV2-HIGH-001
- PERM-REV2-MED-002
- PERM-REV2-MED-001
- PERM-REV2-MED-004
result_summary: >-
  Promoted with the operator-accepted MVP residuals recorded in the corrective
  deviation report.
verification_summary: >-
  126 focused tests, 573 full-suite tests, Ruff, mypy, git diff check, and
  opencode debug agents passed.
source_path: .harpia/tasks/current.md
---

# Corrective task: MVP permission guard repairs

## Status and authorization

- Status: active.
- Type: corrective.
- Authorization: The operator authorized this corrective cycle on 2026-12-05
  after reviewing the consolidated origin deviation report.
- Origin task:
  `.harpia/tasks/past/2026-12-05-HARPIA-PERMISSIVE-AGENT-POLICY-001.md`.
- Accepted findings:
  - `PERM-REV2-HIGH-001`
  - `PERM-REV2-MED-002`
  - `PERM-REV2-MED-001`
  - `PERM-REV2-MED-004`

## Operator-approved MVP interpretation

This correction does not attempt perfect enforcement in every harness. The
goal is to prevent dangerous behavior without making ordinary project work
unnecessarily impossible.

- The permissive baseline remains authoritative.
- Secret, credential, installed-Harpia, and system-resource read protections
  are systemic guards, not ordinary project restrictions.
- A harness limitation is reported as best-effort degradation; it must not
  silently convert an otherwise allowed semantic operation into `deny`.
- Project-external writes still require confirmation.
- Task, component, and invocation scopes remain hard execution boundaries.
- Native runtime enforcement is not claimed without live evidence.

The origin task's other findings are accepted MVP residuals and are not
silently treated as corrected by this task.

## Three correction axes and ping-pong protocol

The implementer must stop after each axis. The architect reviews the diff and
verification before authorizing the next axis.

### Axis 1 — Secret and systemic read guards

Correct only the protected read boundary:

- restore secret and credential path protections in effective plans;
- apply protections to resolved symlink destinations;
- preserve installed-Harpia and system-resource denial;
- preserve permissive reads for ordinary project/external resources not covered
  by a systemic guard;
- render supported OpenCode secret/system denials where possible;
- disclose best-effort limitations where native absolute-path enforcement is
  unavailable.

Do not restore broad historical adopter/context restrictions such as denying
all `.harpia` metadata or all generated directories unless they are required
by the systemic secret/core guard.

After Axis 1, stop and report exact TDD and verification evidence.

### Axis 2 — Best-effort harness semantics

Correct only harness-capability handling:

- retain the semantic permission state selected by the baseline/project policy;
- do not downgrade `allow` or `requires_confirmation` to `deny` merely because
  Codex or Claude Code lacks native path/control enforcement;
- report the native limitation as a degradation;
- keep explicit systemic operation/path denials effective;
- keep Codex/Claude best-effort disclosures consistent across planner, support,
  reviewer, stack, and developer materialization.

After Axis 2, stop and report exact TDD and verification evidence.

### Axis 3 — OpenCode Git precedence

Correct only overlapping native Git rule projection:

- preserve the permissive unknown-Git baseline;
- ensure explicit project/system operation states cannot be reopened by a later
  overlapping command rule;
- preserve `allow`, `ask`, and `deny` semantics;
- add regression tests for overlapping commands such as `restore`, `reset`,
  `checkout`, and `branch --delete`.

After Axis 3, stop for final architect inspection. Only then may independent
reviewers and selected gates launch.

## Correction addenda protocol

The architect must not rewrite completed axis history. If an axis fails review:

1. append a dated `Correction addendum — Axis N`;
2. record only the accepted finding, evidence, permitted files, and required
   correction;
3. instruct the implementer to change only that addendum;
4. require the implementer to stop again;
5. rerun only the required axis verification.

## Non-goals

- Do not redesign the permissive baseline.
- Do not reintroduce broad role-specific read-only restrictions.
- Do not block ordinary project reads that are not systemic resources or
  secrets.
- Do not implement complete OpenCode, Codex, or Claude Code runtime enforcement.
- Do not correct the accepted native absolute-path projection residual unless
  it is required by the secret/system guard and supported by existing APIs.
- Do not correct init preview divergence, latent boundary defaults, cleanup
  observations, or unrelated informational findings.
- Do not modify MCP adapters, installer behavior, project schema, canonical
  agent prose, or skill content.
- Do not add a database, stack feature, dynamic loading, or unrelated workflow.

## Permitted files

- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `src/harpia/permissions/__init__.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/agents/planning.py` only if required by the shared effective plan
- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`
- `tests/test_planner_materialization.py`
- `tests/test_dev_setup.py` only if a directly affected regression requires it
- `tests/test_init.py` only if a directly affected regression requires it
- `.harpia/tasks/current.md` for correction addenda and phase reports only

No other tracked files may change without an appended correction addendum.

## Acceptance criteria

### Axis 1

- Secret and credential paths are denied after symlink resolution.
- Installed Harpia and systemic resources remain denied.
- Ordinary non-secret project/external reads retain the permissive behavior.
- OpenCode artifacts do not claim a protected secret path is readable where
  the harness can express the denial.

### Axis 2

- Harness capability gaps do not manufacture semantic denies.
- `allow` remains executable semantically.
- `approve` remains `requires_confirmation` semantically.
- Explicit systemic denies remain denied.
- Best-effort disclosures are consistent across all affected materializers.

### Axis 3

- Unknown Git commands retain the permissive baseline.
- Overlapping known Git command patterns resolve to the effective typed state.
- A later rule cannot reopen a denied command.
- OpenCode `allow`, `ask`, and `deny` outputs are covered by focused tests.

### Process

- Each axis stops for architect review before the next axis.
- Correction addenda preserve all prior axis history.
- All declared final verification commands pass before review launch or
  promotion.

## Verification

### Axis 1

```bash
uv run --offline pytest -q tests/test_agent_permissions.py
uv run --offline ruff check src/harpia/permissions tests/test_agent_permissions.py
uv run --offline mypy src/harpia/permissions
git diff --check
```

### Axis 2

```bash
uv run --offline pytest -q tests/test_agent_permissions.py \
  tests/test_agent_materialization.py tests/test_planner_materialization.py
uv run --offline ruff check src/harpia/permissions src/harpia/agents \
  tests/test_agent_permissions.py tests/test_agent_materialization.py \
  tests/test_planner_materialization.py
uv run --offline mypy src/harpia/permissions src/harpia/agents
git diff --check
```

### Axis 3 and final

```bash
uv run --offline pytest -q tests/test_agent_permissions.py \
  tests/test_agent_materialization.py tests/test_planner_materialization.py \
  tests/test_dev_setup.py tests/test_init.py
uv run --offline pytest -q
uv run --offline ruff check src tests
uv run --offline mypy src
git diff --check
opencode debug agents
```

## Agents and review

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer` and `reviewer-2`.
- Optional gates carried forward from the operator's explicit selection in the
  origin cycle: `qa-engineer` and `mcp-specialist`.
- Automatic gate selection remains unavailable because the checkout is not
  resolvable by the Harpia project-origin workflow; this carry-forward is
  recorded as an operator-authorized manual selection.
- Final context reviewer: `context-reviewer`.

## Risks and limitations

- Native runtime enforcement remains unverified.
- Absolute system-root denial may remain best-effort in OpenCode.
- Codex and Claude Code do not provide equivalent native path enforcement.
- The task intentionally does not pursue every review observation because the
  operator accepted an MVP residual set.

## Lifecycle events

```yaml
events:
- type: operator-decision
  stage: corrective-task-creation
  scope: "Accepted origin findings"
  decision: >-
    Correct only the three MVP axes: secret/system read guards including
    resolved symlinks, best-effort harness semantics, and OpenCode Git
    precedence. Treat remaining origin findings as accepted MVP residuals.
  status: "Authorized."
- type: operator-decision
  stage: optional-gate-selection
  scope: "Optional review gates"
  decision: "qa-engineer and mcp-specialist"
  status: "Carried forward from the origin cycle by explicit operator choice."
```

### Axis 1 approval

- Date: 2026-12-05.
- Architect review: approved.
- Evidence:
  - `uv run --offline pytest -q tests/test_agent_permissions.py` — exit 0; 48
    passed.
  - `uv run --offline ruff check src/harpia/permissions
    tests/test_agent_permissions.py` — exit 0.
  - `uv run --offline mypy src/harpia/permissions` — exit 0.
  - `git diff --check` — exit 0.
  - Additional permissions/materialization focused probe — exit 0; 85 passed.
- Scope disposition: systemic secret/credential read guards, resolved
  symlink matching, ordinary external reads, and typed system/installed-core
  denials are accepted. Native runtime enforcement remains best-effort.
- Next authorization: The implementer may begin Axis 2 only and must stop
  after its implementation report.

### Axis 2 approval

- Date: 2026-12-05.
- Architect review: approved.
- Evidence:
  - Focused Axis 2 suite — exit 0; 89 passed.
  - `uv run --offline ruff check src/harpia/permissions src/harpia/agents
    tests/test_agent_permissions.py tests/test_agent_materialization.py
    tests/test_planner_materialization.py` — exit 0.
  - `uv run --offline mypy src/harpia/permissions src/harpia/agents` — exit 0.
  - `git diff --check` — exit 0.
- Scope disposition: Semantic permissions remain permissive or
  confirmation-required when native harness controls are unavailable.
  Degradations and Codex/Claude disclosures are consistently propagated.
- Limitation: Native runtime enforcement remains unverified.
- Next authorization: The implementer may begin Axis 3 only and must stop
  after its implementation report.

## Independent review and gate reports

- `reviewer`: completed independently; no findings.
- `reviewer-2`: completed independently; reported one High, three Low, and
  three Informational observations.
- `qa-engineer`: completed independently; no applicable QA finding.
- `mcp-specialist`: completed independently; reported one Low finding.
- Initial reports remained isolated. Cross-family diversity is not asserted
  because implementer/reviewer family metadata was not independently verified.
- Fresh verification was reproduced: 126 focused tests, 573 full tests, Ruff,
  mypy, diff check, and `opencode debug agents` passed.

## Consolidated corrective deviation report

No Critical finding was reported.

### High

#### CORR-PERM-REV2-HIGH-001 — Native OpenCode secret rules miss root-level paths

- **Source:** `reviewer-2`; `src/harpia/permissions/resolver.py:24-63,295-331`;
  `src/harpia/agents/materialization.py:354-378`.
- **Violated criterion:** Axis 1 requires OpenCode artifacts not to claim
  protected secret paths are readable where the harness can express the deny.
- **Evidence:** Harpia's recursive `**` path matcher allows zero segments,
  while OpenCode uses whole-value wildcard matching. Rendered rules such as
  `**/.ssh/**`, `**/credentials/**`, `**/*.pem`, and `**/secrets/**` do not
  cover several repository-root forms under the documented OpenCode matcher.
- **Cause:** Portable Harpia segment-glob syntax is emitted directly without
  native OpenCode pattern translation.
- **Impact:** Some root-level secret paths can remain natively readable even
  though the typed plan denies them.
- **Potential solution:** Translate systemic secret patterns into OpenCode
  equivalents, including root and nested forms, with focused matcher
  simulations.
- **Disposition:** Confirmed and promotion-blocking unless explicitly accepted
  by the operator as an MVP native-enforcement residual.

### Low

#### CORR-PERM-REV2-LOW-001 — Corrective whitelist attribution gap

- **Source:** `reviewer-2`; `src/harpia/engine/use_cases/implement_stack.py`,
  `src/harpia/engine/use_cases/initialize_project.py`,
  `tests/test_agent_skill_bindings.py`.
- **Violated criterion:** Corrective task whitelist.
- **Evidence:** These files are modified in the cumulative uncommitted
  changeset but are not all listed in the corrective whitelist. The two
  use-case changes are necessary carry-over from the origin materialization
  work; the skill-binding test change corresponds to the accepted origin
  residual.
- **Cause:** Cumulative worktree attribution cannot be separated by commit.
- **Impact:** Process traceability only.
- **Potential solution:** Record a ratifying attribution addendum.
- **Disposition:** Confirmed process residual; no code correction required.

#### CORR-PERM-REV2-LOW-002 — Git command-table classification gaps

- **Source:** `reviewer-2`; `src/harpia/agents/materialization.py:235-291`.
- **Violated criterion:** Native known Git operation states should not be
  bypassable through alternate spellings.
- **Evidence:** Commands such as `git rm`, `git mv`, `git branch -d`, `git tag
  -d`, `git remote rm`, `git am`, and `git apply` remain under the permissive
  unknown-Git baseline. `git branch --delete` and `git branch -D` are not
  classified identically.
- **Cause:** The bounded command table does not enumerate every mutation
  spelling.
- **Impact:** Some Git mutations can remain native-permissive even when a
  related known category is denied.
- **Potential solution:** Expand and classify additional command spellings in a
  future hardening task.
- **Disposition:** Non-blocking MVP residual; accepted for this correction.

#### CORR-PERM-REV2-LOW-003 — Stack MCP degradation metadata omission

- **Source:** `mcp-specialist`; `src/harpia/engine/use_cases/implement_stack.py:78-86`
  and MCP result translation.
- **Violated criterion:** Axis 2 degradation reporting for the MCP-reachable
  stack path.
- **Evidence:** The selected harness is loaded but is not passed into
  `resolve_agent_plan`; Codex/Claude degradation metadata is therefore absent
  from the typed stack result.
- **Cause:** Harness propagation was incomplete in the stack use case.
- **Impact:** Generated disclosures exist, but the MCP result omits the typed
  degradation.
- **Potential solution:** Pass `harness=harness` to plan resolution and extend
  the result contract only with explicit approval.
- **Disposition:** Non-blocking and outside the corrective MCP whitelist;
  accepted for this MVP.

### Informational

- `CORR-PERM-REV2-INFO-001`: Degradation messages over-report or use
  inconsistent wording.
- `CORR-PERM-REV2-INFO-002`: Symlink loops do not necessarily raise the
  expected fail-closed `PermissionError`; the OS still rejects the eventual
  access.
- `CORR-PERM-REV2-INFO-003`: Accepted origin residuals remain preserved:
  init preview divergence, external-directory scope mismatch, latent
  boundary/default issues, dead code, schema wording, and temporary-workspace
  raw-path matching.
- `CORR-PERM-REV2-INFO-004`: The origin archive is untracked in the current
  worktree and must be included in the eventual promotion/commit operation to
  preserve corrective lineage.

### Gate disposition

- `reviewer`: no finding.
- `qa-engineer`: no applicable finding.
- `mcp-specialist`: one accepted Low residual.
- `reviewer-2`: one High blocking finding plus accepted Low/Informational
  residuals.

Promotion was blocked pending operator disposition of
`CORR-PERM-REV2-HIGH-001`; the operator later accepted it as an MVP residual.
No automatic correction was performed.

## Operator promotion disposition

- Date: 2026-12-05.
- Decision: Approve promotion with accepted residual findings.
- Accepted residual: `CORR-PERM-REV2-HIGH-001` — native OpenCode secret-pattern
  coverage will remain best-effort for this MVP; complete root-level pattern
  coverage is intentionally not required.
- Additional accepted residuals: `CORR-PERM-REV2-LOW-001`,
  `CORR-PERM-REV2-LOW-002`, `CORR-PERM-REV2-LOW-003`, and all Informational
  observations in the consolidated corrective report.
- Disposition: These findings are accepted residual risk, not corrected
  findings. No further corrective cycle is authorized by this decision.
- Next stage: final `context-reviewer` handoff before task promotion.

## Final promotion record

- Date: 2026-12-05.
- Status: promoted.
- Context reviewer: completed the final handoff and updated only:
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and `.harpia/context/decisions.md`.
- Context diff review: approved by the architect; the context accurately
  describes the permissive baseline, systemic guards, best-effort harness
  enforcement, Git precedence, and the explicitly accepted native OpenCode
  root-level secret-pattern residual.
- Final verification:
  - `uv run --offline pytest -q` — exit 0; 573 passed.
  - `uv run --offline ruff check src tests` — exit 0.
  - `uv run --offline mypy src` — exit 0; no issues in 76 source files.
  - `git diff --check` — exit 0.
  - `opencode debug agents` — exit 0.
- Promotion disposition: operator approved promotion with accepted residuals;
  no additional corrective cycle was started.

### Axis 3 approval

- Date: 2026-12-05.
- Architect review: approved.
- Evidence:
  - Focused correction suite — exit 0; 126 passed.
  - Full suite — exit 0; 573 passed.
  - `uv run --offline ruff check src tests` — exit 0.
  - `uv run --offline mypy src` — exit 0; no issues in 76 source files.
  - `git diff --check` — exit 0.
  - `opencode debug agents` — exit 0.
- Scope disposition: Overlapping Git command patterns are deduplicated and
  rendered with restrictive effective precedence while unknown Git commands
  remain permissive.
- Limitation: Native OpenCode runtime enforcement remains unverified.
- Next authorization: The mandatory independent reviewers and carried-forward
  `qa-engineer` and `mcp-specialist` gates may launch independently.

---
signature_version: 2
task_id: HARPIA-PERMISSIVE-AGENT-POLICY-001
kind: standard
status: deprecated
date: '2026-12-05'
module: permissions-and-agent-materialization
objective: Replace uniform restrictive permission intersection with a permissive agent
  policy model based on one systemic guard, project restrictions, and protected minimum-agent
  guards.
scope_summary: Build the systemic guard first, then protected minimum-agent guards,
  then reconstruct agent planning and native materialization. Work in three independently
  reviewed ping-pong phases.
keywords:
- agent-materialization
- dev-setup
- permissions
- permissive-policy
- project-policy
- systemic-guard
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-05-HARPIA-PERMISSIVE-AGENT-POLICY-001-CORR-001.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# Task: Permissive agent policy and materialization

## Status and authorization

- Status: active.
- Type: standard.
- Authorization: The operator explicitly authorized the canonical development
  cycle on 2026-12-05 after reviewing the current repository architecture.
- Origin task: none.
- Replacement task: none.

## Baseline architectural analysis

- The current checkout is clean at `9d3fe2b`
  (`refactor(architecture): consolidate planner materialization under agents`).
- The planner materialization boundary was moved from
  `src/harpia/planner/materialization.py` into
  `src/harpia/agents/materialization.py`, and initialization now consumes the
  canonical agent boundary.
- The architectural consolidation is retained as the baseline and must not be
  reverted.
- Baseline verification before this task:
  - `uv run --offline pytest -q tests/test_planner_materialization.py
    tests/test_agent_materialization.py tests/test_init.py tests/test_dev_setup.py
    tests/test_agent_permissions.py` — exit 0; 92 passed.
  - `uv run --offline pytest -q` — exit 0; 539 passed.
  - `uv run --offline ruff check src tests` — exit 0.
  - `uv run --offline mypy src` — exit 0; no issues in 76 source files.
  - `git diff --check` — exit 0.

## Operator-approved permission contract

The effective policy is permissive rather than deny-by-default:

```text
effective permission =
    permissive allow-all baseline
    - minimal systemic restrictions
    + applicable project restrictions, except when they conflict with a
      protected minimum-agent guard
    + project approval state, without exception
```

The following semantics are authoritative:

1. The absence of a permission declaration means allow.
2. `allow` from the project policy does not narrow or otherwise change the
   permissive baseline.
3. `approve` always becomes `requires_confirmation`, including when it affects
   an operation protected by a minimum-agent guard.
4. `deny` applies unless it conflicts with a protected minimum-agent guard.
   Such a conflicting deny is ignored and must be represented in diagnostics
   or verification evidence; it must not silently become a deny.
5. Minimal systemic restrictions always prevail over project policy and
   minimum-agent guards.
6. Every agent has basic Git inspection permission so it can inspect the
   current branch and changes.
7. An agent may write inside the project. Writing outside the project requires
   approval. System resources and the installed Harpia resources are denied.
8. The installed Harpia core is protected. The source checkout, including
   `src/harpia/**`, remains editable when the effective task/component scope
   authorizes it.
9. Task, component, and invocation scopes are execution scopes and remain
   hard boundaries. The permissive project-policy behavior must not let an
   implementation agent escape its authorized task or component.
10. The operator explicitly overrides the repository's former
    deny-by-default interpretation for omitted/unknown project-policy
    operations. This override applies only to this permission-policy task and
    must not be generalized to unrelated validation boundaries.

## Three-phase ping-pong protocol

This task is intentionally executed in three sequential phases. The
implementer must stop after each phase and wait for an architect review.

### Phase 1 — Systemic guard

Build only the common systemic permission guard.

The phase must establish:

- the permissive baseline;
- project containment for writes;
- approval for writes outside the project;
- denial of system resources and the installed Harpia core;
- the typed representation and path evaluation needed by later phases;
- focused positive and negative tests for the systemic guard.

Do not implement agent-specific minimum guards or reconstruct native agent
materialization in this phase.

At the end of Phase 1, the implementer must:

1. stop all implementation work;
2. report changed files, tests, exact commands, results, warnings, and
   limitations;
3. not begin Phase 2.

The architect then inspects the diff and runs the Phase 1 verification.

### Phase 2 — Minimum-agent guards

Implement only the protection layer that prevents applicable project `deny`
values from disabling an agent's minimum mission capability. Minimum guards do
not add a separate allow matrix because the baseline is already permissive.
They exist only to protect against project denials.

The phase must cover the canonical agent roles relevant to initialization and
developer setup, including at least:

- architect: project reading, shell, Harpia MCP, coordination, authorized
  delegation, Git inspection, and bounded governance writing;
- implementation agents: project reading, task/component-scoped writing,
  shell, Git inspection, and their approved implementation capability;
- context-reviewer: project reading, context-scoped writing, and Git
  inspection;
- planner/adopter, reviewers, and governance gates according to their
  registered mission contracts;
- Git inspection for every agent.

The phase must verify that:

- a project `deny` conflicting with a protected minimum is ignored;
- a project `approve` conflicting with a protected minimum becomes
  `requires_confirmation`;
- a project `deny` outside the protected minimum remains effective;
- task/component/invocation scopes still narrow implementation authority;
- omission of a permission does not create an implicit deny.

At the end of Phase 2, the implementer must stop and provide the same report
format. The architect must review the phase before Phase 3 begins.

### Phase 3 — Agent creation and materialization

Reconstruct the agent planning and creation flow around the Phase 1 systemic
guard and Phase 2 minimum-agent guards.

The phase must update the shared agent planning/materialization boundary used by:

- `harpia init`;
- `harpia dev setup`;
- approved stack agent materialization;
- planner, adopter, context-reviewer, reviewer, gate, and developer-profile
  materialization paths where the shared boundary applies.

Native output must be derived from the same effective typed plan:

- permissive native defaults;
- explicit systemic denials;
- applicable project denials;
- protected minimum-agent behavior;
- `approve` rendered as native confirmation where supported;
- documented best-effort behavior where the harness cannot enforce a rule.

The phase must not silently preserve stale Harpia-generated permissions when a
safe, recognized generated target can be refreshed. User-modified or unknown
native files must continue to require explicit replacement confirmation.

At the end of Phase 3, the implementer must stop for the architect's final
pre-review inspection. Only after that inspection may the mandatory independent
reviewers and selected optional gates launch.

## Correction addenda protocol

The architect must never rewrite a completed phase's history.

If a phase fails review:

1. append a dated `Correction addendum — Phase N` to this task;
2. record the exact finding, evidence, permitted files, and required correction;
3. instruct the implementer to implement only that addendum;
4. require the implementer to stop again after the addendum;
5. rerun only the phase verification needed for that correction.

If a phase passes review, append a dated phase-approval event and explicitly
authorize the next phase. Reviewers and gates must inspect these appended
decisions and reports together with the original contract.

## Non-goals

- Do not revert the planner-materialization consolidation under
  `src/harpia/agents/materialization.py`.
- Do not edit the installed Harpia core or global harness configuration.
- Do not add dynamic agent or skill loading.
- Do not add a database, stack, application feature, or unrelated CLI/MCP
  behavior.
- Do not change canonical agent or skill prose unless a direct contradiction
  with the approved permission contract is demonstrated.
- Do not broaden task/component/invocation scope into a bypass mechanism.
- Do not claim runtime permission enforcement for a harness without fresh
  runtime evidence.
- Do not replace project `approve` with an ignored or downgraded state.
- Do not turn the permissive project-policy override into a general
  fail-open rule for unrelated parsers, installers, registries, or filesystem
  writers.

## Permitted files

### Permission model

- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `src/harpia/permissions/__init__.py`
- `src/harpia/config/paths.py` only when required to identify the installed
  Harpia resource boundary

### Agent planning and materialization

- `src/harpia/agents/planning.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/agents/__init__.py` only for required public exports
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/engine/use_cases/dev_setup.py`
- `src/harpia/engine/use_cases/implement_stack.py` only when required to keep
  shared materialization consistent

### Tests

- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`
- `tests/test_dev_setup.py`
- `tests/test_init.py`
- `tests/test_planner_materialization.py`
- `tests/test_skill_materialization.py`
- `tests/test_approved_stack_planning.py`
- a new focused permission test file under `tests/` if required

No other tracked files may be changed without an appended correction addendum
approved by the architect.

## Acceptance criteria

### Systemic guard

- The effective baseline is permissive when no systemic or project restriction
  applies.
- Unlisted permission declarations do not become implicit denies.
- Project-contained writes are allowed by the baseline.
- Project-external writes require confirmation.
- Installed Harpia resources and system-reserved resources remain denied.
- The source checkout can remain editable under authorized task/component
  scopes.

### Project policy and minimum guards

- Project `allow` does not narrow the baseline.
- Project `approve` always becomes `requires_confirmation`.
- Project `deny` applies unless it conflicts with a protected minimum-agent
  guard.
- Conflicting project denials are observable in the effective plan or
  diagnostics.
- Git inspection is available to every agent.
- Architect, implementation, context-reviewer, planner/adopter, reviewers, and
  gates receive only the minimum-agent protections defined by their mission
  contracts; no redundant allow matrix is required.
- Task/component/invocation boundaries remain narrowing boundaries.

### Materialization

- `harpia init`, `harpia dev setup`, approved stack materialization, and shared
  planner/support-agent materialization consume the same effective permission
  model.
- Native rules are derived from the typed effective plan.
- Native defaults are permissive, with explicit systemic/project restrictions
  and minimum-agent guard precedence.
- `approve` is not silently converted to allow or deny.
- Existing user-modified native files are not overwritten without confirmation.
- Generated artifacts do not contradict typed plans.
- Codex and Claude Code limitations remain explicitly disclosed.

### Process

- Phase 1 is completed and reviewed before Phase 2 starts.
- Phase 2 is completed and reviewed before Phase 3 starts.
- The task contains phase reports, approvals, or correction addenda sufficient
  for independent reviewers and gates to reconstruct the complete history.
- All task-declared verification commands pass before review launch or
  promotion.

## Verification

### Phase 1

```bash
uv run --offline pytest -q tests/test_agent_permissions.py
uv run --offline ruff check src/harpia/permissions tests/test_agent_permissions.py
uv run --offline mypy src/harpia/permissions
git diff --check
```

### Phase 2

```bash
uv run --offline pytest -q tests/test_agent_permissions.py \
  tests/test_agent_skill_bindings.py
uv run --offline ruff check src/harpia/permissions tests/test_agent_permissions.py \
  tests/test_agent_skill_bindings.py
uv run --offline mypy src/harpia/permissions src/harpia/agents
git diff --check
```

### Phase 3 and final

```bash
uv run --offline pytest -q tests/test_agent_permissions.py \
  tests/test_agent_materialization.py tests/test_dev_setup.py \
  tests/test_init.py tests/test_planner_materialization.py \
  tests/test_skill_materialization.py tests/test_approved_stack_planning.py
uv run --offline pytest -q
uv run --offline ruff check src tests
uv run --offline mypy src
git diff --check
opencode debug agents
```

The smoke check verifies discovery and rendered metadata only. It is not proof
of complete runtime permission enforcement.

## Risks and limitations

- A permissive baseline increases the importance of the systemic guard and
  precise project-deny projection.
- Native harness rule precedence may differ from semantic plan precedence.
- Codex and Claude Code do not provide equivalent native per-agent path
  enforcement.
- Existing local native artifacts may be stale or user-modified; replacement
  evidence must distinguish generated content from user content.
- The active branch includes the committed planner-materialization
  consolidation; the task must preserve its public import and initialization
  behavior.

## Agents and review

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Proposed optional gates: `qa-engineer`, `security-reviewer`, and
  `mcp-specialist`. Automatic selection must be attempted after task creation;
  any manual selection or bypass must be recorded with the operator's decision.
- Final context reviewer: `context-reviewer`.

The phase ping-pong protocol is an operator-directed process override. It does
not skip implementation, testing, independent review, selected gates, or final
context handoff. It requires the additional stop-and-review boundaries
specified above.

## Lifecycle events

```yaml
events:
- type: environment-blocker
  stage: optional-gate-selection
  command: Harpia MCP select_gates
  result: "Unable to select gates for the supplied project"
  evidence: "The Launch checkout is not currently resolvable by the Harpia
    project-origin/gate-selection workflow."
  consequence: "No optional gates were selected and implementation delegation is
    blocked pending operator selection or bypass."
- type: operator-decision
  stage: optional-gate-selection
  scope: "Optional review gates"
  decision: "qa-engineer and mcp-specialist"
  status: "Selected manually after automatic Harpia MCP gate selection failed."

## Correction addendum — Phase 1

### Review status

Phase 1 implementation was inspected by the architect and its declared
verification commands were rerun successfully:

- `uv run --offline pytest -q tests/test_agent_permissions.py` — exit 0; 31
  passed.
- `uv run --offline ruff check src/harpia/permissions
  tests/test_agent_permissions.py` — exit 0.
- `uv run --offline mypy src/harpia/permissions` — exit 0.
- `git diff --check` — exit 0.

The phase is not approved yet. The implementer must apply only this addendum
and stop again.

### Findings

1. Confirmed-write behavior is not represented by the systemic guard. A plan
   with an external path evaluates it as `external`, but
   `can_write(path, confirmed=True)` remains false because the relative role
   scope is still matched against the external absolute path. This does not
   demonstrate the required "external writes require approval" state.
2. Supplying custom `system_roots` replaces rather than extends the default
   system roots. With a custom root, `/etc` is classified as `external`.
3. Project containment is checked after system-root classification. A project
   located below a configured system root would be denied even for paths inside
   the project, contradicting the project-contained write rule.
4. The path guard does not resolve symlinked descendants before classification.
   A project-relative symlink can therefore be classified as project-contained
   while resolving to an external or system resource.

### Required correction

- Keep the Phase 1 scope limited to systemic path classification and
  confirmation behavior.
- Make an external write eligible only after explicit confirmation, while
  preserving any hard task/component/invocation boundary.
- Preserve default system roots when caller-provided roots are supplied.
- Give the authorized project root precedence over generic system roots, while
  keeping the installed Harpia root protected.
- Resolve or reject symlink escapes before reporting a project-contained
  target.
- Add focused regression tests for all four findings.
- Do not implement Phase 2 project-policy/minimum-agent overlay behavior.
- Do not modify agent materialization or native files.

### Verification after correction

Rerun the Phase 1 commands above plus the new systemic-guard tests. Stop after
the correction report; no Phase 2 work is authorized yet.

### Phase 1 approval

- Date: 2026-12-05.
- Architect review: approved after the correction addendum.
- Evidence:
  - `uv run --offline pytest -q tests/test_agent_permissions.py` — exit 0; 34
    passed.
  - `uv run --offline ruff check src/harpia/permissions
    tests/test_agent_permissions.py` — exit 0.
  - `uv run --offline mypy src/harpia/permissions` — exit 0.
  - `git diff --check` — exit 0.
- Scope disposition: The systemic path guard and confirmation behavior are
  accepted. Project-policy permissive overlay and minimum-agent protection
  remain exclusively in Phase 2.
- Next authorization: The implementer may begin Phase 2 only and must stop
  after its implementation report.

## Correction addendum — Phase 2

### Review status

Phase 2 implementation and its declared verification commands were rerun:

- `uv run --offline pytest -q tests/test_agent_permissions.py
  tests/test_agent_skill_bindings.py` — exit 0; 49 passed.
- `uv run --offline ruff check src/harpia/permissions
  tests/test_agent_permissions.py tests/test_agent_skill_bindings.py` — exit 0.
- `uv run --offline mypy src/harpia/permissions src/harpia/agents` — exit 0.
- `git diff --check` — exit 0.

The phase is not approved yet. The implementer must apply only this addendum
and stop again.

### Findings

1. Omitted operations still fail closed. `PermissionPlan.permission_for()` at
   `src/harpia/permissions/resolver.py:99-102` returns `deny` for an operation
   absent from the permission map, and an existing test still asserts
   `unknown.operation == deny`. This contradicts the operator-approved
   permissive baseline where an absent declaration means allow.
2. Protected minimum capabilities are restored, but protected minimum paths are
   not. Project `filesystem: deny` can restore
   `filesystem.write: allow` while leaving `write_paths` empty. This makes the
   context reviewer unable to write `.harpia/context/**` and prevents the
   architect's bounded governance paths from being protected by the same rule.
3. The Phase 2 role contract explicitly includes architect governance writing
   and context-reviewer context writing, but `_MINIMUM_OPERATIONS` contains only
   operation IDs and no protected path overlay. The typed plan therefore
   exposes an allow state that `can_write()` cannot execute.

### Required correction

- Make an operation absent from the semantic permission map resolve to
  `allow`, while preserving the explicit systemic denials and explicit project
  denials for known operations.
- Add protected minimum path overlays for the approved role missions,
  including architect governance paths and context-reviewer context paths.
- Restore protected minimum write paths after project-policy narrowing and
  before task/component/invocation narrowing, so execution scopes remain hard
  boundaries.
- Add focused tests for omitted operations, architect governance writing and
  context-reviewer writing when project filesystem is denied, and preservation
  of implementation task/component scopes.
- Do not begin Phase 3 or modify native materialization.
```

## Correction addendum — Phase 2 baseline semantics

### Review status

The path and minimum-overlay correction now passes its focused verification,
but Phase 2 is still not approved because the effective capability baseline
remains role-restrictive.

### Finding

- **Confirmed deviation:** `build_effective_permission_plan()` still starts
  from each role's narrow `PermissionProfile.capabilities` and applies
  `denied_operations`. Consequently, an agent without a project policy does not
  begin with the operator-approved permissive baseline, and role-level denials
  remain effective even though the new contract says that the agent begins
  with only systemic denials. The minimum overlay currently restores selected
  capabilities but does not remove this residual role restriction.

### Required correction

- Make the effective capability baseline permissive for the known capability
  vocabulary.
- Keep only the approved systemic denials as unconditional capability/operation
  denials.
- Treat the role minimum table as protection against project `deny`, not as a
  second allowlist.
- Do not allow project `allow` to narrow the permissive baseline.
- Keep project `deny` and `approve` semantics from the approved contract.
- Preserve hard task/component/invocation path scopes.
- Preserve systemic installed-Harpia/system-resource path denials.
- Update focused tests that currently assert role-level read-only or unknown
  operation denial when those assertions contradict the operator-approved
  permissive model. Keep tests for systemic denials and hard execution scopes.
- Do not begin Phase 3 or modify native materialization.

## Correction addendum — Phase 2 policy-field projection

### Review status

The permissive capability correction passes its declared focused verification,
but Phase 2 remains unapproved because the project MCP field is projected
incorrectly in the capability overlay.

### Finding

- **Confirmed deviation:** `_apply_project_policy()` reads `project_policy.mcp`,
  while the project contract names the field `mcp_access`. As a result,
  `mcp_access: allow` is treated as a capability denial for roles whose
  minimum table does not restore MCP. This violates the rule that project
  `allow` does not narrow the permissive baseline.
- `PermissionPlan.permission_for()` still has a fail-closed docstring although
  its approved fallback is permissive. This is a contract clarity defect that
  must be corrected with the same focused change.

### Required correction

- Map `mcp_access` consistently in the coarse project-policy capability
  projection.
- Add a regression test proving `mcp_access: allow` remains executable for a
  profile whose minimum table does not need to restore MCP.
- Update the misleading fail-closed documentation for omitted operations.
- Do not begin Phase 3 or modify native materialization.

## Correction addendum — Phase 2 denial metadata

### Review status

The MCP projection correction passes its focused verification, but the
effective plan still exposes stale role-level denial metadata.

### Finding

- **Confirmed deviation:** `PermissionPlan.denied_operations` is populated from
  `role.denied_operations`, and the architect profile still carries the old Git
  mutation denials. Those denials are no longer applied to
  `permission_for()`, but they remain exposed as if they were unconditional
  restrictions. This contradicts the approved rule that only systemic
  denials are unconditional in the permissive baseline.

### Required correction

- Remove or neutralize obsolete role-level unconditional denials in the
  effective permissive plan.
- Expose only the approved systemic denied operations as unconditional denial
  metadata.
- Add focused assertions that architect Git mutation, remote, destructive, and
  worktree operations follow project policy rather than stale role metadata.
- Do not begin Phase 3 or modify native materialization.

### Phase 2 approval

- Date: 2026-12-05.
- Architect review: approved after the correction addenda.
- Evidence:
  - `uv run --offline pytest -q tests/test_agent_permissions.py
    tests/test_agent_skill_bindings.py` — exit 0; 55 passed.
  - `uv run --offline ruff check src/harpia/permissions
    tests/test_agent_permissions.py tests/test_agent_skill_bindings.py` — exit 0.
  - `uv run --offline mypy src/harpia/permissions src/harpia/agents` — exit 0.
  - `git diff --check` — exit 0.
- Scope disposition: The permissive baseline, systemic operation denials,
  project deny/approve overlay, minimum-agent protection, protected paths, and
  hard execution scopes are accepted. Native materialization remains
  exclusively in Phase 3.
- Next authorization: The implementer may begin Phase 3 only and must stop
  after its implementation report for final architect inspection.

## Correction addendum — Phase 3 shared native projection

### Review status

Phase 3 implementation passes its declared tests and static checks, but the
architect inspection found native projection gaps in planner and stack-agent
materialization. Phase 3 is not approved.

### Findings

1. `plan_planner_materialization()` builds an effective architect permission
   plan only for textual instructions. Its OpenCode planner frontmatter does
   not render the typed permission rules, so native metadata does not represent
   the effective plan.
2. Planner output still appends the legacy `PlannerPolicy` text, which can
   contradict the new effective plan. For example, project filesystem denial
   can be printed as denied while the protected architect governance path
   remains allowed.
3. Planner uses the architect profile as an implementation shortcut even
   though planner is a distinct canonical agent role. The shared permission
   model must resolve planner through an explicit role/profile contract rather
   than silently claiming planner is architect.
4. `_stack_agent_file()` adds textual permission instructions but does not emit
   OpenCode `permissions` metadata from the effective plan. Stack-materialized
   OpenCode agents therefore do not receive the same native projection as
   developer, support, and reviewer agents.

### Required correction

- Add an explicit planner permission-profile mapping or canonical planner
  profile compatible with the approved permissive/minimum model.
- Render OpenCode planner permissions from the same effective typed plan.
- Remove or reconcile legacy planner policy text so it cannot contradict the
  effective plan; retain only verified harness-degradation disclosures.
- Render OpenCode stack-agent permissions from the same effective typed plan.
- Add focused tests for planner and stack-agent OpenCode metadata, including
  project deny, protected minimum paths, approve state, and systemic denials.
- Preserve Codex/Claude best-effort disclosures and bounded replacement
  behavior.
- Do not start reviewers or gates until this correction is reviewed and Phase 3
  is approved.

## Correction addendum — Phase 3 filesystem approval projection

### Review status

The shared planner and stack native projection correction passes its declared
verification, but the OpenCode renderer still does not project filesystem
approval states.

### Finding

- **Confirmed deviation:** `_opencode_permission_rules()` emits `read: allow`
  whenever `filesystem.read` is present and emits `edit: allow` for writable
  paths whenever `filesystem.write` is present. It does not use
  `plan.permission_for("filesystem.read")` or
  `plan.permission_for("filesystem.write")`.
- Therefore a project `filesystem: approve` can produce typed
  `requires_confirmation` while OpenCode metadata grants native read/edit
  directly. This violates the approved `approve`-is-unrestricted semantic and
  the requirement that native artifacts agree with the effective typed plan.

### Required correction

- Render OpenCode read rules from the typed
  `filesystem.read` operation state.
- Render OpenCode edit rules from the typed `filesystem.write` operation state.
- Preserve deny-by-default path rules and protected minimum path precedence.
- Add focused tests for `filesystem: approve` on planner, stack, developer,
  reviewer, and support-agent materialization where applicable.
- Do not start reviewers or gates until this correction is reviewed.

## Correction addendum — Phase 3 permissive native defaults

### Review status

The filesystem approval correction passes its declared verification, but the
OpenCode renderer still contains unconditional deny-by-default rules that do
not belong to the approved permissive model.

### Findings

1. `_opencode_permission_rules()` always denies the native `grep` action even
   though no semantic `grep` restriction is part of the systemic guard and an
   omitted operation must mean allow.
2. The native Git renderer starts with `git *: deny`, so unknown Git commands
   remain denied even when the effective typed plan is permissive. This makes
   native output narrower than the typed plan.
3. The native `external_directory: deny` rule prevents the approved
   project-external write flow from reaching confirmation. External writes
   must be represented as confirmation-required, while system and installed
   Harpia resources remain semantically denied.

### Required correction

- Replace unconditional non-system `grep` denial with the permissive native
  default, unless a typed systemic guard explicitly requires a denial.
- Start native Git matching from `git *: allow` and apply project/system
  operation states only for known command groups; unknown Git commands must
  retain the permissive baseline.
- Render external-directory access as confirmation-required for external
  writes, while preserving systemic and installed-Harpia denial semantics.
- Add focused tests for unknown Git commands, omitted native actions, and
  project-external approval projection.
- Do not start reviewers or gates until this correction is reviewed.

## Independent review and gate reports

- `reviewer`: completed independently; reported one High and one Medium
  confirmed deviation.
- `reviewer-2`: completed independently; reported one High, four Medium, six
  Low, and five Informational observations.
- `qa-engineer`: completed independently; no applicable QA finding.
- `mcp-specialist`: completed independently; no confirmed MCP finding.
- Initial reports remained isolated. Cross-family diversity was not asserted
  because implementer/reviewer family metadata was not independently verified.
- Fresh review verification reproduced the task evidence: focused Phase 3
  suite 148 passed, full suite 561 passed, Ruff, mypy, diff check, and
  `opencode debug agents` passed. Native runtime enforcement was not exercised.

## Consolidated deviation report

No Critical finding was reported.

### High

#### PERM-REV-HIGH-001 — Native OpenCode rules omit systemic path denials

- **Source:** `reviewer`; `src/harpia/agents/materialization.py:317-365`.
- **Violated criterion:** System and installed-Harpia resources remain denied;
  native rules agree with the effective plan.
- **Evidence:** The typed plan denies `/etc/harpia.conf` and installed-core
  paths, but OpenCode rules contain broad read/edit/confirmation rules and do
  not render `system_roots` or `installed_harpia_root`.
- **Cause:** Native rendering projects operation states but not the systemic
  path classifications.
- **Impact:** A generated OpenCode agent may request confirmation for or allow
  a path that the typed plan unconditionally denies.
- **Potential solution:** Render supported explicit native path denials or
  route the operation through a mediated boundary and report any harness
  degradation.
- **Disposition:** Confirmed and promotion-blocking; pending operator decision.

#### PERM-REV2-HIGH-001 — Secret and credential read denials are dropped

- **Source:** `reviewer-2`; `src/harpia/permissions/resolver.py:720-723`,
  `:847`, and profile declarations around `:430-472`.
- **Violated criterion:** System/resource protections and existing role
  read-denial contracts must remain effective; permissive policy must not
  become a general fail-open filesystem rule.
- **Evidence:** `build_effective_permission_plan("adopter")` returns empty
  `read_denied_paths`; `.env` is readable; OpenCode receives no former
  secret/path deny rules.
- **Cause:** The permissive baseline resets `read_denied_paths` to `()` and
  never merges role protections.
- **Impact:** Adopter and other agents can read `.env`, SSH keys, credentials,
  and protected Harpia metadata from untrusted repositories.
- **Potential solution:** Restore role/system read-denial patterns as
  explicit systemic or role path protections, or obtain an explicit operator
  decision that the protections are intentionally removed and reconcile the
  role contracts.
- **Disposition:** Confirmed and promotion-blocking; explicit operator
  decision required.

### Medium

#### PERM-REV2-MED-001 — OpenCode Git overlap ordering reopens denials

- **Source:** `reviewer-2`; `src/harpia/agents/materialization.py:234-290`,
  `:368-379`.
- **Violated criterion:** Native rules must agree with typed Git operation
  states.
- **Evidence:** Overlapping patterns such as `git restore*` and
  `git branch --delete*` are emitted in multiple categories. With local
  mutations denied and destructive allowed, the later allow reopens the
  denied command under last-match-wins semantics.
- **Cause:** Fixed category emission order is not state-aware.
- **Impact:** Some project Git denials are bypassable in native metadata.
- **Potential solution:** De-duplicate patterns or emit deny/ask/allow rules
  in an explicit precedence order with regression tests.
- **Disposition:** Confirmed; pending operator decision or correction.

#### PERM-REV2-MED-002 — Harness limitations become semantic denials

- **Source:** `reviewer-2`; `src/harpia/permissions/resolver.py:783-804`.
- **Violated criterion:** The baseline remains permissive unless a systemic or
  project restriction applies; unsupported native enforcement is disclosed,
  not converted into an invented semantic deny.
- **Evidence:** Claude Code plans report `network: deny` and `secrets: deny`
  solely because native controls are unavailable.
- **Cause:** Harness capability handling removes capabilities from the typed
  plan when native path/control support is absent.
- **Impact:** Semantic plans contradict the approved permissive model and
  generated instructions claim denials that were not selected.
- **Potential solution:** Preserve semantic state and record a harness
  degradation, or obtain an explicit operator decision for fail-safe denial.
- **Disposition:** Confirmed; pending operator decision or correction.

#### PERM-REV2-MED-003 — Init preview and write plans diverge

- **Source:** `reviewer-2`; `src/harpia/engine/use_cases/initialize_project.py:460-489`.
- **Violated criterion:** All materialization paths must consume the same
  effective permission plan and operator confirmation must describe what will
  be written.
- **Evidence:** Pre-write adopter/context/reviewer degradation probes omit
  `config.policy`, while write planning passes it. Protected minimum conflicts
  therefore appear in the write plan but not in the displayed confirmation.
- **Cause:** Policy-aware arguments were added to the write path but not all
  preview/degradation calls.
- **Impact:** The operator confirms a different permission projection than the
  one materialized.
- **Potential solution:** Thread identical policy, root, and harness inputs
  through every preview and aggregate reviewer degradations.
- **Disposition:** Confirmed; pending operator decision or correction.

#### PERM-REV2-MED-004 — Read containment bypass through symlink spelling

- **Source:** `reviewer-2`; `src/harpia/permissions/resolver.py:114-125`.
- **Violated criterion:** Symlink escapes must not bypass project containment.
- **Evidence:** A project-relative symlink resolves as external, but
  `can_read("link.txt")` matches the raw relative string against `read_paths`
  and returns true; absolute access is denied.
- **Cause:** Classification uses the resolved path while scope matching uses
  the raw input for non-project paths.
- **Impact:** Agents can read arbitrary external files through repository
  symlinks.
- **Potential solution:** Deny or confirmation-gate non-project reads, or match
  the resolved path against a typed external scope.
- **Disposition:** Confirmed; pending operator decision or correction.

#### PERM-REV-MED-001 — Stack Codex/Claude disclosures are incomplete

- **Source:** `reviewer`; `src/harpia/agents/materialization.py:486-533`.
- **Violated criterion:** Codex and Claude path-enforcement limitations must be
  explicitly disclosed for every materialized agent family.
- **Evidence:** Stack-generated Codex/Claude agents include permission text but
  no best-effort path-enforcement disclosure.
- **Cause:** Stack rendering does not reuse the disclosure logic used by other
  materializers.
- **Impact:** Users may interpret semantic path descriptions as native
  enforcement.
- **Potential solution:** Add the disclosure and propagate harness
  degradations through stack materialization tests.
- **Disposition:** Confirmed; pending operator decision or correction.

### Low

#### PERM-REV2-LOW-001 — PermissionBoundary can re-add protected paths

- **Source:** `reviewer-2`; `src/harpia/permissions/resolver.py:735-745`.
- **Violated criterion:** A caller-supplied narrowing boundary must never grant.
- **Evidence:** Passing a `PermissionBoundary(write_paths=("src",))` as the
  project-policy argument re-adds `.harpia/tasks` for architect.
- **Cause:** Minimum paths are restored after a boundary that is treated as
  project policy.
- **Impact:** Latent callers can broaden a narrowed plan.
- **Potential solution:** Restore protected paths only for typed
  `ProjectPolicy`, or apply caller boundaries after all minimum restoration.
- **Disposition:** Confirmed latent finding; pending decision.

#### PERM-REV2-LOW-002 — External-directory ask ignores narrow scope

- **Source:** `reviewer-2`; `src/harpia/agents/materialization.py:343-351`,
  `src/harpia/permissions/resolver.py:154-159`.
- **Violated criterion:** Native artifacts must agree with hard execution
  scopes.
- **Evidence:** Narrow implementation scopes deny confirmed external writes,
  but OpenCode still emits `external_directory: ask`.
- **Cause:** Native rule checks only operation state, not external scope
  eligibility.
- **Impact:** Native confirmation suggests an operation the typed plan cannot
  execute.
- **Potential solution:** Render deny when the typed plan rejects confirmed
  external writes.
- **Disposition:** Confirmed; pending decision.

#### PERM-REV2-LOW-003 — Dead permission projection code remains

- **Source:** `reviewer-2`; resolver and materialization helper definitions.
- **Violated criterion:** None directly; maintainability observation.
- **Evidence:** Unused `denied_operations` parameter, unreachable
  `_project_boundary`, unused `_policy_text`, and duplicate planner escaping.
- **Cause:** Incremental phased corrections.
- **Impact:** Future policy drift and misleading maintenance surface.
- **Potential solution:** Remove dead code in a bounded cleanup correction.
- **Disposition:** Confirmed low cleanup; pending decision.

#### PERM-REV2-LOW-004 — Duck-typed policy defaults still deny

- **Source:** `reviewer-2`; `src/harpia/permissions/resolver.py:527-550`,
  `:646-668`.
- **Violated criterion:** Omitted permission declarations default to allow.
- **Evidence:** Non-`ProjectPolicy` objects missing fields receive `"deny"`.
- **Cause:** Duplicated field maps use deny defaults.
- **Impact:** Latent callers can observe non-permissive behavior.
- **Potential solution:** Centralize typed policy projection with allow defaults.
- **Disposition:** Confirmed latent finding; pending decision.

#### PERM-REV2-LOW-005 — Disclosure behavior is inconsistent

- **Source:** `reviewer-2`; multiple materialization and degradation-message
  paths.
- **Violated criterion:** Harness limitations must be disclosed consistently.
- **Evidence:** Some renderers append best-effort text unconditionally while
  developer renderers gate it; degradation messages label non-path conflicts as
  filesystem limitations.
- **Cause:** Separate renderer implementations.
- **Impact:** Inconsistent user-facing explanations.
- **Potential solution:** Centralize disclosure generation.
- **Disposition:** Confirmed low consistency issue; pending decision.

#### PERM-REV2-LOW-006 — Task whitelist omission

- **Source:** `reviewer-2`; `tests/test_agent_skill_bindings.py:268`.
- **Violated criterion:** No tracked files outside the task whitelist may change
  without an addendum.
- **Evidence:** The file changed to align the new permissive contract but was
  not listed in the permitted test files.
- **Cause:** The task authoring whitelist was not amended before the phase
  correction.
- **Impact:** Process traceability deviation only.
- **Potential solution:** Ratify the file in an addendum or revert the change if
  not required.
- **Disposition:** Confirmed process deviation; operator disposition required.

### Informational

- `PERM-REV2-INFO-001`: `.harpia/tasks/current.md:510` contains a stray closing
  code fence.
- `PERM-REV2-INFO-002`: Planner declares `policy_profile: planner` but the
  materializer maps it to architect without validating the mapping.
- `PERM-REV2-INFO-003`: Direct delegation-denial coverage was replaced, and
  `delegate()` has no explicit confirmation parameter for approved spawning.
- `PERM-REV2-INFO-004`: `unknown_operations: deny` and fixed `secrets: deny`
  remain in the project schema while the resolver intentionally uses the
  permissive override.
- `PERM-REV2-INFO-005`: Temporary-workspace matching uses raw rather than
  resolved paths.

### Report dispositions

- `qa-engineer`: no applicable QA finding.
- `mcp-specialist`: no confirmed MCP finding.
- No reviewer finding is treated as automatically accepted. Promotion is
  blocked pending operator disposition of the confirmed High/Medium findings.

## Lifecycle disposition

- type: corrective-cycle-authorized
  date: '2026-12-05'
  replacement_task: .harpia/tasks/current.md
  accepted_findings:
  - PERM-REV2-HIGH-001
  - PERM-REV2-MED-002
  - PERM-REV2-MED-001
  - PERM-REV2-MED-004
  summary: >-
    The operator accepted a bounded MVP corrective cycle in three axes:
    secret/system read guards including resolved symlink targets, preservation
    of semantic permissions when native harness enforcement is unavailable,
    and OpenCode Git overlap precedence.
- type: operator-disposition
  date: '2026-12-05'
  scope: "Origin findings outside the corrective whitelist"
  decision: >-
    Treat native absolute system-path projection, init preview divergence,
    external-directory native mismatch, latent boundary/default issues, cleanup
    observations, disclosure consistency, whitelist history, and informational
    observations as accepted MVP residuals unless the corrective task directly
    requires a related test or documentation change.
  status: "Accepted as residual limitations, not corrected findings."

### Phase 3 approval

- Date: 2026-12-05.
- Architect review: approved after the correction addenda.
- Evidence:
  - Focused Phase 3 suite — exit 0; 148 passed.
  - Full suite — exit 0; 561 passed.
  - `uv run --offline ruff check src tests` — exit 0.
  - `uv run --offline mypy src` — exit 0; no issues in 76 source files.
  - `git diff --check` — exit 0.
  - `opencode debug agents` — exit 0.
- Scope disposition: The shared effective permission plan and native
  materialization for initialization, developer setup, stack agents, planner,
  support agents, reviewers, and gates are accepted for independent review.
- Limitation: Native runtime enforcement was not exercised; the smoke check
  covers discovery and rendered metadata only.
- Next authorization: The mandatory independent reviewers and the selected
  `qa-engineer` and `mcp-specialist` gates may launch independently.

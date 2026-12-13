---
signature_version: 2
task_id: HARPIA-PERMISSION-AUTHORITY-REVIEW-001
kind: standard
status: deprecated
date: '2026-12-05'
module: permissions, agents, cli, project-policy
objective: Review and redesign Harpia's project permission and agent-authority model
  through operator-approved decisions before any implementation cycle.
scope_summary: Record the permission and agent architecture decisions incrementally,
  starting with repository/outside filesystem read and write authority and removal
  of agent baseline permissions.
keywords:
- agents
- authority
- filesystem
- governance
- init
- permissions
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-05-HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-001.md
accepted_findings:
- harpia-init-policy-high-001
- harpia-init-policy-high-002
- harpia-init-policy-medium-001
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# Task: Review permission and agent authority

## Lifecycle events

```yaml
events:
  - type: operator-governance-override
    date: '2026-12-05'
    summary: >-
      The operator explicitly authorized a governance-only task record and
      incremental updates to this current task while decisions are made
      point by point. The operator explicitly instructed that the canonical
      implementation cycle must not be launched yet.
    scope: >-
      Create and maintain this task record, archive the previously promoted
      current task without rewriting its history, and record approved design
      decisions and unresolved questions.
    skipped_stages:
      - task-authoring skill workflow
      - implementation delegation
      - application verification
      - independent reviewers
      - optional gates
      - context-reviewer handoff
  - type: canonical-cycle-authorized
    date: '2026-12-05'
    summary: >-
      The operator authorized the canonical development cycle for the
      harpia-init repository-policy simplification and selected qa-engineer
      and mcp-specialist as optional gates.
    scope: >-
      Implement only the user choices and stored repository policy produced by
      harpia init. Do not implement the broader runtime permission redesign,
      unknown-operation guards, or agent-authority architecture in this cycle.
    operator_process_override: >-
      After implementation, the architect must inspect the result before
      review. If incomplete, append the continuation scope to this task and
      resume the same implementer session until the architect verifies
      completion, then launch review.
  - type: implementation-continuation-requested
    date: '2026-12-05'
    summary: >-
      Architect pre-review inspection found that the approved fixed
      subagent_spawning deny was not registered by the implementation. The
      same implementer session is required to correct only that bounded
      policy-registration gap before review launch.
    scope: >-
      Store subagent_spawning as fixed deny without an init prompt, update
      focused expectations, and rerun every declared verification command.
  - type: operator-decision-update
    date: '2026-12-05'
    summary: >-
      The operator corrected the stored unknown-operation policy: it is
      approve, not deny. This is a fixed registered value for this cycle, not
      a new unknown-operation classification or guard system.
  - type: corrective-cycle-authorized
    date: '2026-12-05'
    summary: >-
      The operator authorized a corrective cycle for the filesystem
      repository/outside policy and the necessary shell-semantic correction,
      explicitly excluding the compatibility finding.
    replacement_task: .harpia/tasks/current.md
    accepted_findings:
      - HARPIA-INIT-POLICY-HIGH-001
      - HARPIA-INIT-POLICY-HIGH-002
      - HARPIA-INIT-POLICY-MEDIUM-001
    excluded_findings:
      - HARPIA-INIT-POLICY-HIGH-003
      - HARPIA-INIT-POLICY-HIGH-004
      - HARPIA-INIT-POLICY-INFO-001
```

## Status and authorization

- Status: deprecated; replaced by a correction-only task.
- Type: governance.
- Authorization: The operator first authorized governance-only decision
  recording, then explicitly authorized the canonical development cycle for
  the bounded `harpia init` repository-policy implementation on 2026-12-05.
- Origin task: none.
- Replacement task: none.
- Previous promoted task: `.harpia/tasks/past/2026-12-05-HARPIA-ARCHITECTURE-REORGANIZATION-001.md`.
- Canonical-cycle authorization: granted on 2026-12-05.
- Selected optional gates: `qa-engineer`, `mcp-specialist`.
- Implementer continuation override: same implementer session may be resumed
  after an architect inspection, with each continuation appended to this task
  before review launch.
- Replacement task: `.harpia/tasks/current.md`.
- Accepted corrective findings: filesystem policy, broad shell semantics, and
  the inconsistent shell preset default.
- Excluded from correction: Docker advanced-inspection representation,
  compatibility/migration, and focused coverage expansion.

## Objective

Implement the approved `harpia init` repository-policy interaction and stored
policy values while preserving the operator's bounded, best-effort decisions.
The earlier decision record remains in this task as history; this phase does
not implement the broader runtime agent-authority redesign.

## Context and approved decisions

- The current implementation gives agents role-based baseline capabilities in
  `src/harpia/permissions/resolver.py`.
- The current `ProjectPolicy.filesystem` value is translated into both
  `filesystem.read` and `filesystem.write`; it does not distinguish repository
  paths from outside paths.
- The current `harpia init` policy prompts contain fixed-value questions and
  a final all-policy confirmation. This task reviews that model rather than
  preserving its prompt shape.
- The previous permission-UX tasks changed presentation only and explicitly
  did not change permission semantics. They are historical context, not an
  approval to preserve the current semantics.
- The current task is allowed to accumulate operator decisions. Application
  edits are now authorized only within the implementation phase below; agent
  materialization, review, promotion, commit, and push remain separately
  controlled by the canonical lifecycle.

### Approved evolution block 1: remove implicit agent baseline authority

The operator approved the following first evolution block:

1. Agents must not have implicit baseline permissions.
2. Filesystem read authority must distinguish:
   - paths that are hard-blocked and cannot be read;
   - non-hard-blocked paths inside the repository, which may be `allow` by
     default but remain user-selectable;
   - non-hard-blocked paths outside the repository, which may be `approve` by
     default but remain user-selectable.
3. Filesystem write authority must use `approve` as its default baseline:
   - inside the repository, the user may choose `approve` or `allow`;
   - outside the repository, the user may choose `approve`, `allow`, or
     `deny`.
4. The user must be able to choose the applicable values; defaults are not
   decisions silently imposed by the system.

This block is a design decision for the future implementation. It does not
define the final hard-block path catalog, the exact prompt structure, the
authority-grant mechanism for agents without baselines, or native harness
enforcement.

### Operator decision: Git inspection

The operator approved keeping `git.inspection` as a separate semantic
permission and does not require a redesign of that group in this review.
Git inspection remains distinct from general shell authority. Its current
inspection command family is existing context, not a new shell design
decision.

`git.inspection` is fixed to `allow` and is not presented as an `harpia init`
question.

### Shell review status

The current model has one broad `shell` capability. It represents command
execution and is separate from semantic Git permissions, although a native
harness may render Git command patterns through its shell permission surface.
No decision has yet been made to keep `shell` as one group or divide it.

### Approved evolution block 2: shell authority

The operator approved the following shell design:

1. Normal project command execution is not presented as a user-facing shell
   permission question. Agents may run ordinary project commands, including
   tests, builds, and linting.
2. The user-facing shell permission is limited to one semantic group:
   `shell.environment_mutation`.
3. `shell.environment_mutation` covers installation or removal of tools,
   dependency changes outside normal project execution, environment
   configuration changes, and control of external processes.
4. `shell.environment_mutation` is configurable as `allow`, `approve`, or
   `deny`, with `approve` as the proposed default.
5. Privileged operations remain a fixed hard `deny` and are not presented as
   an `harpia init` question.
6. Scripts and interpreters are not given a separate prompt or represented
   as a hard security boundary; their protection is accepted as weak or
   best-effort.

The shell design is divided by protected effect, not by individual command
names or interpreter names.

### Docker review status

The operator rejected a fixed `deny` for sensitive Docker inspection. This is
a development environment, not a production-restriction profile. The approved
direction is:

1. Basic Docker inspection is `allow` and is not presented as an
   `harpia init` question.
2. Inspection beyond the basic metadata surface is `approve`, so end-to-end
   development and specialized gates can perform it after approval.
3. Docker build and run authority must remain available for end-to-end
   development and specialized gates; `approve` is the current proposed
   default for both.
4. The previously approved unconditional hard `deny` for privileged
   operations remains unchanged.

The final values for host mounts and destructive Docker operations remain open;
the phrase "the rest is always approve" must be reconciled with those two
categories before they are recorded as final decisions.

### Approved evolution block 3: Docker and fixed safety values

The operator approved the final Docker direction:

1. Basic Docker inspection is `allow` and is not presented as an
   `harpia init` question.
2. All non-privileged Docker operations beyond basic inspection use
   `approve` and require confirmation. This includes advanced/sensitive
   inspection, builds, runs, host mounts, and destructive operations.
3. Privileged Docker operations remain fixed `deny` and are not presented as
   an `harpia init` question.

The operator also approved these fixed project-policy values:

- `secrets: deny`, without a user prompt.
- `direct_agent_installation_access: deny`, without a user prompt.

The boundary between basic and advanced Docker inspection still needs an
explicit implementation definition; it must not be inferred from command
names alone.

### Harness MCP startup: current meaning

`harness_mcp_startup` is distinct from ordinary `mcp_access`. It is intended
to represent permission for the selected native harness to start or invoke
Harpia's registered MCP server process. `mcp_access` represents using MCP
tools after the server is available.

The current repository contains the field and semantic resolver entry, but no
separate runtime operation that an initialized project agent can use to start
the harness MCP server. Current role baselines deny this capability even
though the project-policy summary displays a fixed `allow`. Therefore its
meaning and whether it belongs in `harpia init` remain unresolved; it should
not be treated as an ordinary agent permission without an explicit decision.

### Approved evolution block 4: MCP core, subagents, and unknown operations

The operator approved the following direction:

1. No agent may modify the installed Harpia MCP core. The managed installation
   and its MCP runtime are outside agent authority and must remain protected
   without an `harpia init` choice.
2. `subagent_spawning` is `deny` by nature. Only explicitly designated agent
   rules may grant spawning authority; such a rule is an explicit exception,
   not a user-wide permission grant.
3. A spawned agent must not gain authority from its parent. Any child plan
   must remain bounded by the parent's effective authority and the explicit
   child rule.
4. Unknown operations must require an explicit question/confirmation rather
   than being silently allowed or silently treated as a successful operation.
5. A confirmation for an unknown operation must never override a hard-deny
   safety rule. Hard-deny evaluation occurs before user confirmation.

The exact representation of the unknown-operation confirmation in the
project policy remains to be finalized. The semantic target is
`requires_confirmation`/`approve`.

### Operator correction: best-effort policy control

The operator rejected a universal immutable-control-plane rule. The
architecture is best-effort and must not unnecessarily block the user's
pipeline. The architect is an explicit exception and may modify policy
definitions according to its authority. Any policy-control protection must
therefore distinguish ordinary agents from the architect and must not claim
that policy files are universally immutable.

### Approved architectural direction: permissions are security guards

The operator clarified the target architecture:

1. Permissions are security guards, not instructions that describe how an
   agent should work or which workflow it should follow.
2. Agents do not receive broad role-based baseline permissions. They have only
   the minimum non-overridable safety protections that the architecture defines.
3. Ordinary command execution is not a user-facing permission question.
   Agents may run normal project commands, including tests. The security model
   protects the effects of commands through filesystem, Git, network,
   secrets, privilege, container, and governance guards.
4. Script and interpreter execution is difficult to constrain reliably. The
   design may accept weak or best-effort protection for scripts, but must not
   describe that protection as a hard security boundary.
5. User-selected `allow` values must never remove the minimum non-overridable
   protections.
6. Privileged operations are an unconditional hard `deny`. They are not shown
   as an `harpia init` question and cannot be enabled through the project
   permission choices. Circumventing this protection would require directly
   altering the agent definition rather than selecting a normal policy value.

Therefore, the review should not split `shell` into a long list of command
prompts. It should divide authority by protected effect and treat ordinary
shell execution as an execution substrate. Candidate guard domains are:

- filesystem data access and mutation;
- Git inspection and state-changing operations;
- network egress;
- process, environment, package, and system mutation;
- Docker/container inspection, execution, privilege, mounts, and destruction;
- secrets and sensitive-value access;
- MCP, subagent, harness, and direct-installation governance.

For the current decision sequence, only the permissions stored from the
operator's `harpia init` choices are being reviewed. Filesystem decisions
recorded in evolution block 1 are not reopened here. The other domains above
are context for future decision points, not current open questions.

## Scope and non-goals

### Implementation phase: `harpia init` repository policy

This canonical cycle is limited to the command interaction and the
repository-local policy that `harpia init` stores. It does not implement the
broader runtime agent-permission redesign.

The implementation must:

- ask the user only for policy values that have more than one approved
  option;
- treat an empty response (`Enter`) as acceptance of that prompt's default;
- remove fixed-value permission prompts;
- preserve the approved filesystem decision model from evolution block 1
  without reopening it;
- keep `git.inspection: allow` fixed and unprompted;
- keep basic Docker inspection `allow` fixed and unprompted;
- store non-privileged Docker operations as `approve` and require confirmation
  when the operation is performed;
- keep privileged Docker operations `deny` fixed and unprompted;
- keep `secrets: deny` and `direct_agent_installation_access: deny` fixed and
  unprompted;
- keep `subagent_spawning: deny` fixed and unprompted;
- store `unknown_operations: approve` as a fixed policy value without adding a
  new init prompt or runtime unknown-operation guard;
- keep ordinary project command execution, including tests, outside the
  `harpia init` permission questions;
- keep unknown-operation guard design out of this implementation cycle.

The implementation must not invent new user choices. Fixed values are stored
without a prompt, and configurable values retain their approved defaults.

### Included

- Review and record the semantic permission vocabulary and boundaries.
- Decompose filesystem read and write authority by repository location.
- Update the `harpia init` interaction, project policy model, and focused tests
  needed to implement the approved repository-policy decisions.
- Verify that the policy persisted in `.harpia/project.yml` and the registry
  snapshot matches the selected values.

### Excluded

- The broader runtime permission resolver, role-baseline removal, and agent
  materialization architecture.
- Unknown-operation guards or a new operation-classification system.
- Changes to the installed MCP core, harness registration, or MCP protocol.
- Changes to Docker runtime enforcement beyond the stored repository policy and
  its confirmation values.
- Commit, push, promotion, or application-source generation.

## Permitted files for this implementation cycle

- `src/harpia/config/project_config.py`
- `src/harpia/adapters/cli/app.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `tests/test_cli.py`
- `tests/test_init.py`
- `tests/test_project_config.py`
- `.harpia/tasks/current.md`

No other application, test, agent, skill, context, harness, installer, or MCP
file is authorized for this implementation.

## Acceptance criteria

- [ ] Every permission group has an operator-approved semantic scope.
- [ ] Read authority distinguishes hard-blocked paths, repository paths, and
  outside-repository paths.
- [ ] Write authority distinguishes repository and outside-repository paths and
  records the approved selectable values for each.
- [ ] The final hard-block path catalog is explicit and does not rely on
  inferred examples.
- [ ] Every `harpia init` question corresponds to a real operator choice or is
  removed from the question flow.
- [ ] Defaults, `allow`, `approve`, and `deny` semantics are unambiguous.
- [ ] Fixed policy values are not presented as questions.
- [ ] `subagent_spawning` is stored as fixed `deny` without a user prompt.
- [ ] Empty input accepts each configurable prompt's declared default.
- [ ] The stored project policy and registry snapshot reflect the approved
  choices without changing global configuration.
- [ ] `unknown_operations` is stored as `approve` without introducing a new
  unknown-operation guard or broader runtime agent-permission redesign.

## Verification

- `.venv/bin/python -m pytest tests/test_init.py tests/test_cli.py tests/test_project_config.py`
- `.venv/bin/python -m pytest`
- `.venv/bin/python -m ruff check src/harpia/config/project_config.py src/harpia/adapters/cli/app.py src/harpia/engine/requests.py src/harpia/engine/use_cases/initialize_project.py tests/test_cli.py tests/test_init.py tests/test_project_config.py`
- `.venv/bin/python -m mypy`
- `git diff --check`
- Inspect the current repository and diff before review launch.
- Record exact commands, exit codes, warnings, and limitations.

## Optional gate selection

- Operator-selected optional gates: `qa-engineer`, `mcp-specialist`.
- The mandatory independent reviewer pair and final context-reviewer remain
  required.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates: `qa-engineer`, `mcp-specialist`.
- Context reviewer: required after implementation, tests, and review.

## Worktree plan

Not parallelized. CLI, policy model, engine interaction, and focused tests
share the same contract.

## Risks and open decisions

- Preserve the approved filesystem model without adding unapproved options.
- Do not reintroduce fixed-value prompts while simplifying the interaction.
- Keep runtime confirmation semantics separate from `harpia init` policy
  registration.
- The architect's requested continuation loop is a recorded operator process
  override; no review may start until the architect verifies the implementer
  result and all declared tests pass.

## Completion evidence

- Governance-only override and canonical-cycle authorization are recorded in
  the lifecycle events above.
- The previously promoted current task was moved to
  `.harpia/tasks/past/2026-12-05-HARPIA-ARCHITECTURE-REORGANIZATION-001.md`
  without rewriting its content.
- This task was created from the signed metadata returned by Harpia's task
  signing boundary.
- Before canonical implementation starts, no implementation, test, reviewer,
  gate, context handoff, commit, or push was performed.

## Architect pre-review inspection

- The implementer reported the bounded `harpia init` changes and passed the
  focused suite, full suite, Ruff, mypy, and diff checks.
- Architect inspection confirmed that the approved `subagent_spawning: deny`
  decision was not included: `ProjectPolicy.subagent_spawning` remained
  `allow`, and the CLI summary test still expected `allow`.
- Review launch is blocked until the same implementer session applies this
  continuation and all declared verification commands pass again.

## Implementation and architect verification evidence

- The initial implementer changed only the permitted CLI, project-policy,
  request/use-case, and focused test files. It removed fixed-value prompts,
  added the configurable shell environment-mutation prompt, stored approved
  Docker values, and preserved empty-input defaults.
- Architect pre-review inspection found the missing fixed
  `subagent_spawning: deny` registration and blocked review as required by the
  operator's continuation rule.
- The same implementer session then added fixed `subagent_spawning: deny` and
  fixed `unknown_operations: approve`, without adding an unknown-operation
  guard or classifier.
- Architect independently inspected the current repository and diff after the
  continuation. The application diff is limited to the permitted files; the
  separately archived prior task is governance history.
- `.venv/bin/python -m pytest tests/test_init.py tests/test_cli.py tests/test_project_config.py` — exit 0; 54 passed.
- `.venv/bin/python -m pytest` — exit 0; 539 passed.
- `.venv/bin/python -m ruff check src/harpia/config/project_config.py src/harpia/adapters/cli/app.py src/harpia/engine/requests.py src/harpia/engine/use_cases/initialize_project.py tests/test_cli.py tests/test_init.py tests/test_project_config.py` — exit 0; all checks passed.
- `.venv/bin/python -m mypy` — exit 0; no issues in 77 source files.
- `git diff --check` — exit 0; no output.
- No warnings, commits, or pushes were produced. Review launch is now
  authorized by verification evidence.

## Deviation report and operator disposition

## Consolidated deviation report

The independent reviewer pair and selected gates completed their available
reviews after the architect's fresh verification. The first reviewer and
selected-gate attempts using unavailable or unauthorized model references
failed before producing reports and are not evidence. The successful reviewer
pair and gates used `openai/gpt-5.6-luna` as explicitly directed by the
operator; model-family diversity is therefore not claimed.

### Critical

None.

### High

#### HARPIA-INIT-POLICY-HIGH-001 — Filesystem policy is not represented

- **Sources:** `reviewer` F1, `reviewer-2` F-001, `qa-engineer` QA-001;
  these reports are consolidated as one confirmed deviation.
- **File and line:** `src/harpia/config/project_config.py:43-50`;
  `src/harpia/adapters/cli/app.py:101-103`;
  `src/harpia/engine/use_cases/initialize_project.py:321-331`;
  `src/harpia/permissions/resolver.py:423-425`.
- **Violated criterion:** The approved filesystem model must distinguish
  hard-blocked paths, repository paths, and outside-repository paths, and
  persist the approved read/write choices.
- **Evidence:** `ProjectPolicy` still contains only
  `filesystem: Literal["allow"]`; initialization does not ask for or persist
  repository/outside read/write values; the resolver maps the one value to
  both `filesystem.read` and `filesystem.write`.
- **Cause:** The implementation removed the old fixed prompt but retained the
  previous single-field policy model.
- **Impact:** The user cannot choose or persist the approved filesystem
  policy, and downstream consumers cannot distinguish those boundaries.
- **Potential solution:** Add the explicitly approved repository/outside
  filesystem policy fields and hard-block representation, then update init,
  project/registry persistence, and focused tests. Do not broaden into the
  excluded runtime redesign without operator authorization.
- **Disposition:** Confirmed, blocking, pending operator decision. The
  repeated reviewer findings are duplicates, not separate deviations.

#### HARPIA-INIT-POLICY-HIGH-002 — Shell value still controls broad shell authority

- **Source:** `reviewer` F2.
- **File and line:** `src/harpia/adapters/cli/app.py:105-115,165-172`;
  `src/harpia/config/project_config.py:49-50`;
  `src/harpia/permissions/resolver.py:495-497`;
  `src/harpia/agents/materialization.py:291-294`.
- **Violated criterion:** The user-facing choice is
  `shell.environment_mutation`, while ordinary project commands and tests
  are outside that prompt.
- **Evidence:** The CLI stores the selection in the existing broad `shell`
  field; the resolver and native materialization continue to apply that value
  to the general `shell` operation.
- **Cause:** The implementation relabeled the existing shell field without
  separating environment-mutation policy semantics.
- **Impact:** `approve` or `deny` can affect ordinary shell execution despite
  the CLI description saying those commands are unrestricted.
- **Potential solution:** Either represent environment mutation separately,
  or explicitly revise the approved contract and prompt wording. Any runtime
  correction requires an operator scope decision because the current task
  excludes the broader permission redesign.
- **Disposition:** Confirmed semantic mismatch; pending operator decision on
  correction scope. No automatic correction started.

#### HARPIA-INIT-POLICY-HIGH-003 — Advanced Docker inspection is not stored

- **Source:** `reviewer` F3.
- **File and line:** `src/harpia/config/project_config.py:33-40`;
  `src/harpia/adapters/cli/app.py:141-147,185`.
- **Violated criterion:** Basic Docker inspection is fixed `allow`, while
  inspection beyond basic metadata is `approve`.
- **Evidence:** The policy has only `docker.inspection: allow`; it has no
  advanced/sensitive inspection value, while the CLI claims all
  non-privileged operations beyond basic inspection require confirmation.
- **Cause:** The implementation changed build/run, host-mount, and destructive
  defaults but did not add a stored value for advanced inspection.
- **Impact:** The persisted policy cannot express the approved confirmation
  requirement for advanced inspection.
- **Potential solution:** Define the basic/advanced inspection boundary and
  add the approved stored representation, or explicitly simplify the approved
  contract before correction.
- **Disposition:** Confirmed missing policy representation; pending operator
  decision because the exact basic/advanced boundary was left open in the task.

#### HARPIA-INIT-POLICY-HIGH-004 — Existing policy values no longer load

- **Source:** `reviewer` F4.
- **File and line:** `src/harpia/config/project_config.py:36-40,54-59`;
  project-policy validation/load paths around
  `src/harpia/config/project_config.py:195-207`.
- **Violated criterion:** The policy-model change must not regress existing
  initialized project configuration without an approved compatibility
  decision.
- **Evidence:** Previously valid values `docker.host_mounts: deny`,
  `docker.destructive: deny`, `subagent_spawning: allow`, and
  `unknown_operations: deny` are rejected by the new literal types.
- **Cause:** Allowed literal values changed without migration or compatibility
  handling.
- **Impact:** Existing projects using the prior schema cannot load after the
  change.
- **Potential solution:** Add an explicitly approved compatibility/migration
  strategy, or obtain an explicit decision accepting the breaking change;
  do not silently widen existing permissions.
- **Disposition:** Confirmed regression risk, accepted by the operator as a
  residual limitation. The operator is developing solo, no legacy project
  configurations need to be preserved, and the policy model may be rebuilt
  without migration in this task.

### Medium

#### HARPIA-INIT-POLICY-MEDIUM-001 — Preset shell default conflicts with init default

- **Source:** `qa-engineer` QA-002.
- **File and line:** `src/harpia/config/project_config.py:49-63`;
  `src/harpia/adapters/cli/app.py:105-115`.
- **Violated criterion:** Approved configurable defaults must be consistent.
- **Evidence:** The CLI defaults shell environment mutation to `approve`, but
  `ProjectPolicy.free_with_git_restrictions()` explicitly returns
  `shell="allow"`.
- **Cause:** The preset factory retained the previous shell value.
- **Impact:** Callers using the preset helper receive a different shell policy
  than the init default.
- **Potential solution:** Align the helper with the approved default or
  explicitly name and document a separate non-init preset.
- **Disposition:** Confirmed, pending operator decision; not corrected
  automatically.

### Low

None.

### Informational

#### HARPIA-INIT-POLICY-INFO-001 — Incomplete focused coverage

- **Source:** `qa-engineer` QA-003.
- **File and line:** `tests/test_cli.py:196-209`;
  `tests/test_init.py:479-508`.
- **Violated criterion:** None directly; this is a coverage gap against the
  task's verification expectations.
- **Evidence:** Tests cover empty defaults for Git, Docker, and network but do
  not directly assert empty shell input; persistence assertions do not compare
  the complete project policy with the registry snapshot.
- **Cause:** Focused tests were updated for the changed values but not for all
  new default/persistence combinations.
- **Impact:** Regressions in shell Enter/default handling or non-Git policy
  synchronization could pass the focused suite.
- **Potential solution:** Add direct shell-empty-input coverage and complete
  project/registry policy equality assertions if the operator includes them in
  correction scope.
- **Disposition:** Informational coverage gap; pending operator decision.

## Review results without findings

- `mcp-specialist`: no MCP boundary findings. The diff did not modify MCP,
  harness registration, protocol, or installed-core files.
- One independent `reviewer` report: no findings within its interpretation
  of the bounded scope.
- The other reviewer and QA reports supplied the confirmed findings above.

## Verification evidence

The architect independently ran:

- focused pytest — exit 0; 54 passed;
- full pytest — exit 0; 539 passed;
- focused Ruff — exit 0; all checks passed;
- mypy — exit 0; no issues in 77 source files;
- `git diff --check` — exit 0; no output.

No live native-harness enforcement, interactive subprocess end-to-end Docker
verification, or migration test was run. No commit or push was performed.

## Operator disposition

The operator authorized a corrective cycle for the accepted findings
`HARPIA-INIT-POLICY-HIGH-001`, `HARPIA-INIT-POLICY-HIGH-002`, and
`HARPIA-INIT-POLICY-MEDIUM-001`. The compatibility finding
`HARPIA-INIT-POLICY-HIGH-004` is explicitly excluded because no legacy
configurations exist in the operator's solo development environment; this is
an accepted residual, not a claim of compatibility.

The Docker advanced-inspection finding and the coverage gap remain deferred
residual observations and are not included in the corrective scope. This task
is deprecated without rewriting its historical findings.

---
signature_version: 2
task_id: HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-04'
module: agents-initialization-permissions-skills
objective: Correct the operator-accepted review findings from context-adoption bootstrap
  while excluding the rejected MCP tool-scope finding.
scope_summary: Fix adopter/context-reviewer read boundaries, skill README drift, CLI
  description, TOML escaping, init coverage gaps and stale comment; preserve generic
  MCP access and defer implement_stack.
keywords:
- adopter
- context-bootstrap
- corrective
- permissions
origin_task: .harpia/tasks/past/2026-12-04-HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001.md
replacement_task: .harpia/tasks/past/2026-12-04-HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-002.md
accepted_findings:
- harpia-context-adoption-bootstrap-001-info-001
- harpia-context-adoption-bootstrap-001-info-002
- harpia-context-adoption-bootstrap-001-info-003
- harpia-context-adoption-bootstrap-001-low-001
- harpia-context-adoption-bootstrap-001-low-002
- harpia-context-adoption-bootstrap-001-low-003
- harpia-context-adoption-bootstrap-001-med-002
- harpia-context-adoption-bootstrap-001-med-003
result_summary: Corrective implementation and review complete; additional findings
  await operator disposition.
verification_summary: Focused 76 passed, full 416 passed, Ruff, mypy (79 files), and
  diff check passed.
source_path: .harpia/tasks/current.md
---

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001
    origin_task: .harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001.md
    accepted_findings:
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-002
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-003
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-LOW-001
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-LOW-002
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-LOW-003
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-INFO-001
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-INFO-002
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-INFO-003
  - type: corrective-cycle
    root_task_id: HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001
    origin_task: .harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001.md
    accepted_findings:
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-MED-001
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-MED-002
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-MED-003
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-LOW-001
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-INFO-003
  - type: operator-bypass
    authorized_at: "2026-12-04"
    authorized_by: operator
    scope: "Codex and Claude per-agent native path enforcement"
    skipped_stages:
      - native-per-agent-enforcement-verification
    reason: >
      The operator explicitly accepted best-effort path instructions in
      harnesses without verified per-agent native enforcement. Materialized
      agent files must disclose that limitation; no enforcement claim is made.
```

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: The operator requested a corrective cycle on 2026-12-04,
  accepted all origin review findings except `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001`,
  and explicitly excluded that finding from correction.
- Origin task: `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001.md`
- Replacement task: `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-002.md`
- Accepted findings: `MED-002`, `MED-003`, `LOW-001`, `LOW-002`, `LOW-003`,
  `INFO-001`, `INFO-002`, and `INFO-003` from the origin review.
- Rejected finding: `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001`.
- Direct implementation override: the operator requires the architect to make
  the changes directly and not delegate implementation to a developer agent.
  This does not bypass verification, independent reviewers, or selected gates.

## Objective

Correct only the accepted review findings concerning adopter/context-reviewer
read boundaries, skill README consistency, native description escaping,
initialization test coverage, and a stale implementation comment. Preserve the
operator-rejected generic MCP capability finding unchanged. Do not implement
`implement_stack`.

## Context and approved decisions

- Origin task `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001.md`
  contains the implementation evidence and full review-cycle report.
- `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001` is explicitly rejected:
  retain generic MCP capability for planner/adopter readiness for the future
  `implement_stack` operation. Do not add a per-tool MCP capability or alter
  MCP tool contracts in this correction.
- `implement_stack` remains unimplemented and outside this correction.
- The operator authorized direct implementation by the architect; no developer
  implementer agent is to be called.
- `INFO-004` from the origin report is retained as a working-tree reminder and
  requires no Git staging or commit in this correction.

## Scope and non-goals

### Included

- Add role-level read-denial boundaries that preserve repository evidence reads
  while denying specified protected/secret-bearing paths for adopter and
  context-reviewer.
- Keep adopter filesystem writes denied and context-reviewer writes confined to
  `.harpia/context/**`.
- Update `libraries/skills/README.md` descriptions/classification to match the
  corrected canonical resources and registry.
- Make the cross-platform CLI skill description consistent with its
  distributable scope.
- Escape Codex TOML agent descriptions.
- Exercise the new planner degradation-confirmation path in init tests.
- Add starter-mode init integration assertions for planner/adopter/context
  reviewer selection and materialization.
- Correct the stale init-materialization comment.
- Preserve `tests/test_context_review_bootstrap.py` in the active changeset; no
  staging, commit, or push is authorized.

### Excluded

- `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001` and any tool-specific MCP
  permission model.
- The MCP `implement_stack` tool, schemas, stack persistence, or compatibility
  policy.
- Broader security hardening beyond the accepted protected-read-scope findings.
- Any other review observation not listed as accepted above.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001.md`
- `libraries/skills/README.md`
- `libraries/skills/cli-cross-platform/SKILL.md`
- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`
- `tests/test_init.py`
- `tests/test_context_review_bootstrap.py`
- `tests/test_skill_loader.py`

Do not modify other paths.

## Acceptance criteria

- [ ] Adopter and context-reviewer can read project evidence required for their
  roles while their typed plans deny the protected/secret-bearing paths defined
  by the approved permission contract.
- [ ] Adopter cannot write project files; context-reviewer can write only
  `.harpia/context/**`.
- [ ] Protected repository/harness paths and defined secret-bearing path
  patterns are denied while required project evidence remains readable.
- [ ] If the selected harness cannot enforce these read-denial boundaries, the
  effective plan fails closed and reports the degradation.
- [ ] `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001` remains unchanged:
  adopter retains generic `mcp` capability and no per-tool MCP restriction is
  introduced.
- [ ] Skill README descriptions and classifications match the canonical
  `SKILL.md` frontmatter and skill registry for the updated resources.
- [ ] The cross-platform CLI description matches the intended distributed
  scope.
- [ ] Codex agent descriptions are correctly escaped in TOML.
- [ ] Init tests exercise planner degradation confirmation acceptance and
  rejection, and starter-mode agent availability/primary selection.
- [ ] The stale init comment accurately describes replacement handling.
- [ ] No `implement_stack` tool or behavior is added.
- [ ] The original review report is preserved in the deprecated origin task;
  this correction addresses only the accepted findings listed above.

## Verification

- `uv run pytest -q tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_init.py tests/test_context_review_bootstrap.py tests/test_skill_loader.py` — 76 passed, exit 0.
- `uv run pytest -q` — 416 passed, exit 0.
- `uv run ruff check` — passed, exit 0.
- `uv run mypy` — passed, 79 source files, exit 0.
- `git diff --check` — passed, exit 0.

Record exact commands, exit codes, warnings, and limitations.

## Optional gate selection

- `select_gates` was called with the registered optional gates and this project
  directory but failed with “Unable to select gates for the supplied project.”
- The operator then explicitly selected `qa-engineer`, `security-reviewer`,
  and `mcp-specialist` on 2026-12-04.
- `select_gates` failure and the explicit manual gate selection are recorded;
  no gates beyond these three are selected.
- This manual selection applies only to this corrective task.

## Agents, reviewers, and context

- Implementer: architect, by explicit operator instruction; no developer agent.
- Independent reviewers: `reviewer` and `reviewer-2`, launched independently.
- Optional gates: `qa-engineer`, `security-reviewer`, `mcp-specialist`.
- Context reviewer: required after implementation, tests, and review.
- Model-family diversity: report only if identities are known.

## Worktree plan

Not parallelized. Permission model, agent materialization, and init tests share
contracts and require serial integration.

## Risks and open decisions

- Read-denial semantics must remain fail-closed and must not broaden file-write
  authority.
- Do not claim that generic MCP access is tool-bounded.
- Preserve the untracked bootstrap test in the working tree; no Git staging or
  commit is requested.

## Completion evidence

Architect implemented only accepted findings; `MED-001` remains unchanged.
Fresh verification passed: 76 focused tests, 416 full-suite tests, Ruff, mypy
for 79 source files, and `git diff --check`. Reviewer, reviewer-2, QA,
security, and MCP reports are complete. No context-reviewer handoff or
promotion was run because operator disposition is pending. MCP specialist also
ran its expanded focused suite (80 passed); reviewer-2 reproduced 76 focused
tests, Ruff, and `git diff --check`. Security reviewer did not rerun tests.
Reviewer-2 identified as Mimo; reviewer-1 and other agent model families are
unknown, so full reviewer-pair family diversity is not claimed.

## Deviation report and operator disposition

### Critical

None.

### High

None.

### Medium

- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-MED-001** — Source:
  `security-reviewer`. File/lines: `src/harpia/permissions/models.py:153-169`;
  `src/harpia/agents/materialization.py:164-184`. Criterion: effective
  read-denial boundaries must be enforced or fail closed for selected
  harnesses. Evidence: native agent output contains no path-denial config;
  `path_scopes` is declared supported for the harnesses, but no runtime
  consumer applying the resolved permission plan was found. Cause: semantic
  plans are not wired into harness enforcement. Impact: materialized agents
  may read paths denied by the typed plan. Potential solution: define and
  implement per-harness path enforcement, or accurately report a degradation
  and fail closed until available. Disposition: pending operator decision.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-MED-002** — Sources:
  `security-reviewer`, reviewer-2. File/lines:
  `src/harpia/permissions/resolver.py:252-275`. Criterion: defined
  secret-bearing paths must be denied. Evidence: names such as
  `secrets.json`, `credentials.yaml`, `.netrc`, and
  `service-account.json` are not matched by current directory/extension
  patterns. Cause: the denied pattern set is incomplete and not an
  operator-approved exhaustive contract. Impact: these files remain readable
  in the semantic plan. Potential solution: approve a bounded filename-pattern
  set and add corresponding tests, or explicitly accept the remaining risk.
  Disposition: pending operator decision.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-MED-003** — Source:
  reviewer-2. File/lines: `src/harpia/permissions/resolver.py:349-352`;
  `libraries/agents/adopter.md:74-76, 99-102`. Criterion: adopter must
  independently review the generated context read-only. Evidence: the
  adopter's profile denies all `.harpia/**`, including the context files it is
  instructed to review. Cause: protected metadata denial is broader than the
  peer-review need. Impact: adopter cannot inspect the resulting context
  through its typed plan. Potential solution: permit read-only
  `.harpia/context/**` while continuing to deny other protected `.harpia`
  paths, or define a bounded handoff that supplies the complete context
  content. Disposition: pending operator decision.

### Low

- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-LOW-001** — Source:
  `qa-engineer`. File/lines: `src/harpia/agents/materialization.py:41-42`;
  `tests/test_agent_materialization.py:196-220`. Criterion: Codex agent
  descriptions must be correctly escaped in TOML. Evidence: helper escapes
  slash, quote, and LF but not CR or other TOML-invalid control characters;
  parser round-trip fails for CR/control inputs. Cause: escaping handles only
  a subset of TOML basic-string characters. Impact: some otherwise valid
  descriptions produce invalid Codex agent files. Potential solution: escape
  all TOML controls or use a serializer and add round-trip tests. Disposition:
  pending operator decision.

### Informational

- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-INFO-003** — Source:
  reviewer-2. File/lines: `src/harpia/permissions/resolver.py:376-381`;
  `libraries/agents/context-reviewer.md:63-65`. Criterion: effective context
  read permissions should agree with the context-reviewer contract. Evidence:
  the role profile denies native harness directories, while the agent
  instructions permit reading relevant harness files as evidence. Impact: that
  prompt permission is not available in the typed plan. Potential solution:
  align the wording or allow only harness evidence paths needed for context
  maintenance. Disposition: pending operator decision; optional evidence path,
  not required for bootstrap's core evidence.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-INFO-001** — Source:
  `security-reviewer`. File/lines: `src/harpia/scaffolding/writer.py:166-228,
  245-263, 288-305`. A concurrent replacement of a validated parent path
  could create a TOCTOU redirection risk. This writer behavior was not changed
  and is outside the corrective whitelist/non-goals. Disposition: out of
  scope; no correction made.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-INFO-002** — Source:
  `mcp-specialist`. The combined worktree includes origin-task changes outside
  the corrective-only whitelist. Reviewer-2 verified the changed files belong
  to the union of the archived origin and corrective whitelists. This is
  inherited uncommitted origin work, not a confirmed corrective-scope
  deviation. Disposition: rejected as a corrective scope finding; Git has no
  commit boundary separating the origin and corrective changes.

### Rejected and confirmed unchanged

- Origin finding `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001` remains
  operator-rejected. Generic `mcp` capability is unchanged; no per-tool MCP
  permission or MCP adapter change was introduced.
- No `implement_stack` tool or behavior was added.

Operator disposition is pending for the three Medium and one Low finding above.
Do not begin another corrective cycle without a new explicit operator decision.

## Operator disposition — 2026-12-04

- The operator authorized a second corrective cycle for `CORR-002`, accepting
  `CORR-MED-001`, `CORR-MED-002`, `CORR-MED-003`, `CORR-LOW-001`, and
  `CORR-INFO-003`.
- The operator explicitly accepted best-effort agent permission instructions
  on Codex and Claude Code where per-agent native path enforcement is not
  available. This skips claiming native enforcement verification for those
  harnesses; generated agents must disclose the limitation and the task must
  not describe those path restrictions as enforced.
- Origin finding `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001` remains
  rejected. The generic MCP capability is retained; no per-tool restriction or
  `implement_stack` implementation is authorized.
- Replacement task:
  `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-002.md`.

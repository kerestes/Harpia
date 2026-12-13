---
signature_version: 2
task_id: HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-002
kind: corrective
status: promoted
date: '2026-12-04'
module: agent-permissions-and-materialization
objective: Enforce adopter/context-reviewer path permissions natively where supported,
  disclose and report best-effort behavior elsewhere, and correct remaining accepted
  permission and serialization findings.
scope_summary: Render per-agent OpenCode path rules; keep typed scopes semantic with
  explicit Codex/Claude best-effort warnings; allow adopter read-only context review,
  complete sensitive-path patterns and TOML escaping; no generic MCP narrowing or
  implement_stack.
keywords:
- adopter
- context-reviewer
- corrective
- native-permissions
origin_task: .harpia/tasks/past/2026-12-04-HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001.md
replacement_task: null
accepted_findings:
- harpia-context-adoption-bootstrap-001-corr-info-003
- harpia-context-adoption-bootstrap-001-corr-low-001
- harpia-context-adoption-bootstrap-001-corr-med-001
- harpia-context-adoption-bootstrap-001-corr-med-002
- harpia-context-adoption-bootstrap-001-corr-med-003
result_summary: Corrective cycle promoted with accepted unresolved permission and
  verification residuals.
verification_summary: Focused 74 passed, full 424 passed, Ruff, mypy (79 files), diff
  check passed; OpenCode debug config syntax check passed.
source_path: .harpia/tasks/past/2026-12-04-HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001.md
---

## Lifecycle events

```yaml
events:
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
  - type: operator-disposition
    authorized_at: "2026-12-04"
    authorized_by: operator
    decision: approved_with_accepted_residual_findings
    accepted_residual_findings:
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-HIGH-001
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-HIGH-002
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-LOW-001
      - HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-INFO-001
    scope: "Approve CORR-002 with these residual findings; complete the context-reviewer handoff before promotion."
    disposition: >
      The accepted findings remain unresolved and are not described as fixed.
      No third corrective cycle is authorized by this disposition.
```

## Status and authorization

- Status: promoted with accepted residual findings
- Type: corrective
- Authorization: The operator requested a second corrective cycle on 2026-12-04
  for the accepted findings in `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001`.
- Origin task: `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001.md`
- Replacement task: none
- Accepted findings: `CORR-MED-001`, `CORR-MED-002`, `CORR-MED-003`,
  `CORR-LOW-001`, and `CORR-INFO-003`.
- Rejected finding: origin `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001`;
  preserve generic MCP capability and do not add tool-specific restrictions.
- Direct implementation override: the operator requires the architect to
  implement this correction directly; do not delegate to a developer agent.
- Best-effort override: for Codex and Claude Code, the operator accepts
  instruction-level path boundaries when per-agent native path enforcement is
  unavailable. Disclose this limitation and do not claim those restrictions
  are natively enforced.

## Objective

Make the adopter and context-reviewer file boundaries accurate for each
supported harness:

- Generate actual per-agent path permissions for OpenCode.
- Preserve semantic path plans and clearly disclose best-effort behavior for
  Codex and Claude Code instead of pretending their agent files enforce
  per-agent paths.
- Let the adopter read `.harpia/context/**` for its assigned read-only review
  while protecting other Harpia metadata.
- Complete the accepted secret-path patterns and Codex TOML escaping.

Preserve the generic MCP capability and do not implement `implement_stack`.

## Context and approved decisions

- The origin task `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001.md`
  and immediate origin
  `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001.md`
  contain the implementation and review history.
- The operator rejected `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001`.
  The adopter must retain generic `mcp` capability to be ready for future
  `implement_stack`; do not add per-tool MCP permission rules.
- Official OpenCode V2 agent files support per-agent ordered `permissions`
  rules over `read`, `edit`, `shell`, and other actions:
  <https://opencode.ai/docs/agents> and <https://opencode.ai/docs/permissions>.
- Codex custom agents cannot override the parent sandbox; permission profiles
  apply to sandboxed local commands rather than individual custom-agent roles:
  <https://developers.openai.com/codex/permissions> and
  <https://developers.openai.com/codex/agent-configuration/subagents>.
- Claude Code subagent files can restrict tool lists and permission mode, but
  path rules are configured at session/project settings scope and are inherited
  rather than assigned as a distinct path profile to each subagent:
  <https://docs.anthropic.com/en/docs/claude-code/sub-agents> and
  <https://docs.anthropic.com/en/docs/claude-code/permissions>.
- `implement_stack` remains unimplemented and outside this task.

## Scope and non-goals

### Included

- Represent and test role-level read-denial patterns without allowing broader
  invocation scopes to remove those denials.
- Generate OpenCode-native permission rules for adopter and context-reviewer:
  adopter is read-only and cannot access protected paths; context-reviewer can
  read project evidence and can edit only `.harpia/context/**`.
- Mark per-agent native path-scope enforcement unsupported for Codex and Claude
  Code. Keep semantic permission plans available, add an explicit best-effort
  notice to their materialized agent instructions, and report the limitation
  during initialization. Do not emit unsupported native permission fields.
- Allow the adopter to read `.harpia/context/**` for its peer review while
  continuing to deny other protected `.harpia` metadata and task paths.
- Add tests for common secret-bearing filenames, nested paths, path-denial
  precedence, OpenCode permission serialization, best-effort harness
  materialization, initialization warnings, and Codex TOML controls.
- Align the context-reviewer read-boundary wording with the actual profile.
- Preserve the generic MCP capability and the previous initialization/agent
  behavior except for the explicit permission disclosure.
- Perform the final context-reviewer handoff only after the operator approves
  this corrective review result.

### Excluded

- Origin finding `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001`; no per-tool
  MCP capability or adapter/schema/transport change.
- `implement_stack`, stack persistence, stack-selection policy, and
  stack-selected skill loading.
- The existing scaffolding-writer TOCTOU observation
  `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-INFO-001`.
- Security behavior beyond the accepted path-permission and TOML findings.
- Commit, push, or Git staging.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001.md`
- `libraries/agents/adopter.md`
- `libraries/agents/context-reviewer.md`
- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`
- `tests/test_init.py`
- `tests/test_context_review_bootstrap.py`

Do not modify other paths.

## Acceptance criteria

- [ ] OpenCode adopter artifacts contain actual native `permissions` rules:
  allowed project reads, denied secret/protected paths, no writes, and no shell
  bypass. Generic MCP remains unchanged.
- [ ] OpenCode context-reviewer artifacts can read required project evidence,
  deny secret/protected paths, deny shell bypass, deny edits by default, and
  allow edits only under `.harpia/context/**`.
- [ ] Codex and Claude Code agent files contain no invented permission fields.
  Their generated instructions and `harpia init` output clearly state that
  per-agent file path restrictions are best-effort and not natively enforced.
- [ ] Typed permission plans continue to represent intended read/write
  boundaries and report `harness_enforced_path_scopes=false` for Codex and
  Claude Code without falsely removing the semantic boundary or claiming
  runtime enforcement.
- [ ] Adopter can read `.harpia/context/**` to review the context result but
  cannot read `.harpia/project.yml`, task history, native harness configuration,
  or protected secret-bearing paths.
- [ ] Context-reviewer can read project evidence, can write only
  `.harpia/context/**`, and its instructions no longer claim access to denied
  native harness directories.
- [ ] The permission model denies the accepted common secret-bearing file and
  directory patterns at the root and nested paths; tests cover patterns such
  as `.env*`, `secrets.*`, `credentials.*`, `.netrc`,
  `service-account*.json`, certificate/key files, and protected Harpia/harness
  paths.
- [ ] Broad read/write invocation scopes cannot remove the role's denied
  paths.
- [ ] Codex TOML description serialization round-trips quotes, slashes, CR,
  LF, and TOML-invalid control characters.
- [ ] The existing typed MCP capability is unchanged; no per-tool MCP boundary
  is introduced.
- [ ] No `implement_stack` tool or behavior is added.

## Verification

- `uv run pytest -q tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_init.py tests/test_context_review_bootstrap.py` — 74 passed, exit 0.
- `uv run pytest -q` — 424 passed, exit 0.
- `uv run ruff check` — passed, exit 0.
- `uv run mypy` — passed, 79 source files, exit 0.
- `git diff --check` — passed, exit 0.
- OpenCode `opencode --version` — `v2.4.4`.
- Generated temporary OpenCode adopter/context-reviewer artifacts passed
  `opencode debug config` parsing, exit 0. This verifies configuration syntax,
  not runtime permission denials.
- Codex and Claude CLI binaries were unavailable; their best-effort outputs
  were validated through materialization tests and official configuration
  documentation, not real runtime.

Record exact commands, exit codes, warnings, and limitations. No actual model
call was made to test OpenCode runtime permission behavior.

## Optional gate selection

- `select_gates` could not be called because the Harpia tool namespace was
  unavailable in the current tool catalog.
- The operator explicitly approved `qa-engineer` and `security-reviewer` as the
  minimum optional gates for this permission-focused correction.
- `mcp-specialist` is not selected because the generic MCP capability is
  intentionally unchanged and no MCP tool contract is in scope.

## Agents, reviewers, and context

- Implementer: architect, by explicit operator instruction; no developer agent.
- Independent reviewers: `reviewer` and `reviewer-2`, launched independently.
- Optional gates: `qa-engineer`, `security-reviewer`.
- Context reviewer: required after implementation, tests, and review, before
  promotion.
- Model-family diversity: report only if identities are known.

## Worktree plan

Not parallelized. Native agent materialization, path-denial semantics, and init
preflight are one shared boundary.

## Risks and open decisions

- Codex and Claude cannot express the same per-agent path policies in their
  custom-agent formats; their best-effort status is an operator-accepted
  residual, not an enforcement claim.
- File-name patterns cannot identify every possible secret in arbitrary source
  text; the agent instructions must still prohibit opening secret values.
- If an OpenCode permission rule or native verification is unavailable, report
  the boundary instead of claiming successful enforcement.

## Completion evidence

Architect implemented only accepted origin findings; rejected `MED-001`
remains unchanged. Fresh verification passed: focused 74 tests, full 424 tests,
Ruff, mypy for 79 source files, and `git diff --check`. OpenCode V2.4.4 was
available; generated temporary agent artifacts passed `opencode debug config`
parsing (exit 0), which verifies syntax but not runtime permission denials.
Codex and Claude CLIs were unavailable. Reviewer, reviewer-2, QA, and security
reports are complete; the operator approved CORR-002 with the unresolved
findings below accepted as residuals. The final context-reviewer handoff changed
`.harpia/context/current_state.md`, `architecture.md`, `modules.md`, and
`decisions.md`; the architect inspected that context diff and
`git diff --check -- .harpia/context` passed. No tests were run during the
context-only handoff. No commit or push was made.

## Deviation report and operator disposition

### Critical

None.

### High

- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-HIGH-001 — OpenCode path
  denials miss root-level protected paths.** Sources: reviewer-2,
  security-reviewer, QA. Files/lines:
  `src/harpia/agents/materialization.py:171-210`;
  `src/harpia/permissions/resolver.py:252-308, 351-381`. Criterion: AC1, AC2,
  AC5, AC7. Evidence: OpenCode uses whole-value wildcards, where `*` matches
  `/` and other characters are literal; emitted rules such as `**/*.pem`,
  `**/secrets/**`, and `**/.ssh/**` require a slash and fail to match root
  `cert.pem`, `secrets/`, and `.ssh/config`. The adopter rules also omit root
  `opencode.json`/`opencode.jsonc`. The typed matcher does match these cases,
  so typed and native rules diverge. Cause: internal globstar patterns are
  emitted verbatim and root harness configuration was not enumerated. Impact:
  sensitive root-level files remain readable under the harness advertised as
  natively enforcing path rules. Potential solution: compile internal patterns
  to OpenCode-compatible root/nested rules, explicitly deny root native config,
  and test with OpenCode's documented matching semantics or runtime.
  Disposition: accepted unresolved residual by operator on 2026-12-04; not
  corrected.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-HIGH-002 — Delegation can
  bypass OpenCode agent path boundaries.** Sources: security-reviewer and
  reviewer-2. File/lines: `src/harpia/agents/materialization.py:191-199`;
  `src/harpia/permissions/resolver.py:22-43, 351-389`. Criterion: AC1/AC2
  and the accepted role permission boundaries. Evidence: generated rules deny
  grep, shell, external directories, and edit paths but do not deny or constrain
  the OpenCode `subagent` action. The typed adopter profile lacks
  `subagent.spawn`, but that denial is not rendered natively. OpenCode
  subagents use their own permissions rather than inheriting the caller's
  rules; a less-restricted child could read protected paths or write files.
  Cause: the native rule renderer does not translate the subagent capability
  boundary. Impact: an OpenCode agent may bypass its own file restrictions by
  delegating. Potential solution: allow only explicitly bounded child agents
  whose own native permission rules are equally constrained, or deny
  delegation and redesign the handoff so it does not depend on child calls.
  Disposition: accepted unresolved residual by operator on 2026-12-04; not
  corrected.

### Medium

None separate from the two High acceptance failures above.

### Low

- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-LOW-001 — Context-reviewer
  wording still ambiguously includes denied harness output.** Source:
  reviewer-2. File/lines: `libraries/agents/context-reviewer.md:62-68`.
  Criterion: context-reviewer instructions must agree with the effective
  permission profile. Evidence: the agent says it may read relevant files in
  the listed areas, then states native harness output is denied. Cause: the
  broad sentence includes harness output before the qualification. Impact:
  the agent instructions remain internally ambiguous. Potential solution:
  exclude harness output from the readable-evidence sentence. Disposition:
  accepted unresolved residual by operator on 2026-12-04; not corrected.

### Informational

- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-INFO-001 — Runtime permission
  denial was not exercised.** Sources: security-reviewer and reviewer-2.
  Evidence: OpenCode V2.4.4 `opencode debug config` accepted generated
  artifacts, but this checks syntax only; no tool call tested an actual denied
  read/edit. Codex and Claude CLIs were unavailable. Disposition: accepted
  verification limitation; native runtime enforcement is not claimed as tested.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-INFO-002 — Existing writer
  TOCTOU observation.** Source: security-reviewer. File/lines:
  `src/harpia/scaffolding/writer.py:166-228, 245-263, 288-305`. This behavior
  was not modified and is outside the task whitelist/non-goals. Disposition:
  out of scope.

### Rejected and accepted override

- Origin finding `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001` remains
  operator-rejected. Generic `mcp` capability was not narrowed.
- Codex and Claude best-effort path instructions remain an explicit operator
  override; they are not described as native enforcement.
- No `implement_stack` tool or behavior was added.
- The MCP gate's worktree-scope observation was rejected as a new corrective
  deviation: reviewer-2 verified the combined uncommitted changes belong to the
  union of the origin and corrective whitelists.

Operator approved CORR-002 with accepted unresolved residuals. This is approval
with accepted findings, not another correction request; no additional
corrective cycle is authorized.

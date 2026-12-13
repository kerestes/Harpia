---
signature_version: 2
task_id: HARPIA-DEV-SETUP-001
kind: standard
status: deprecated
date: '2026-12-05'
module: cli-engine-agents-skills-permissions
objective: Add the CLI command harpia dev setup for preparing a curated Harpia contributor
  checkout.
scope_summary: CLI-only setup that validates the Harpia checkout, materializes curated
  agents and skills with dynamic permissions, creates ignored local project metadata,
  and registers the checkout in the Harpia core registry.
keywords:
- agent-materialization
- cli
- dev-setup
- permissions
- project-registration
- skill-materialization
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-05-HARPIA-DEV-SETUP-001-CORR-001.md
accepted_findings:
- harpia-dev-setup-med-004
- harpia-dev-setup-med-006
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# Task: Harpia contributor developer setup

## Lifecycle events

```yaml
events:
- type: corrective-cycle-authorized
  date: '2026-12-05'
  replacement_task: .harpia/tasks/current.md
  accepted_findings:
  - harpia-dev-setup-med-004
  - harpia-dev-setup-med-006
  summary: >-
    The operator required correction of the OpenCode permission contradiction
    and missing Claude Code skill preload, grouped as the native harness
    materialization consistency axis. Other findings remain recorded as
    residuals outside this corrective scope.
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator approved the final implementation plan and explicitly authorized launching the canonical development cycle with the security and QA gates on 2026-12-05.
- Origin task: none
- Replacement task: `.harpia/tasks/current.md`

## Objective

Add `harpia dev setup`, a simplified CLI workflow for preparing the current
checkout of Harpia for contribution. The command must create the local Harpia
project metadata required by existing project-aware operations, register the
checkout in the installed Harpia core registry, and materialize only the
approved curated agent and skill profile for the configured harness.

## Context and approved decisions

- Read `.harpia/context/index.md` and the relevant core context before acting.
- The normal `harpia init` flow is not being changed.
- No MCP adapter or MCP use-case implementation is changed by this task.
- Existing project-aware MCP operations consume local project metadata and the
  central registry; `dev setup` prepares those data as a CLI side effect.
- The local `.harpia/project.yml` is intentionally unversioned. The existing
  root `.gitignore` rule for it must remain effective.
- Canonical agent Markdown bodies and canonical skill resources are not edited.
- The curated agents are `architect`, `backend-developer`, `reviewer`,
  `reviewer-2`, `context-reviewer`, `qa-engineer`, `security-reviewer`, and
  `mcp-specialist`.
- Planner, adopter, frontend/design, database, and concept-testing agents are
  outside this setup profile.
- The `architect` effective permission plan permits repository inspection and
  coordination but denies Git local mutations, remote writes, destructive
  operations, and worktree operations. This is a typed permission/materialization
  concern, not a change to the architect resource body.
- The standard development policy remains available to implementation agents;
  role-level restrictions may narrow it and must not be broadened by project,
  task, component, invocation, or harness scopes.
- Native harness limitations already documented in project context must remain
  explicit; generated artifacts must not claim unsupported enforcement.

## Scope and non-goals

### Included

- Add the `harpia dev setup` CLI command and its typed application request/use
  case boundary.
- Validate that the invocation directory is the Harpia checkout using combined
  repository/resource markers before writing.
- Load the configured global harness and fail safely when the installed Harpia
  core is unavailable.
- Create or safely update `.harpia/project.yml` with normalized invocation
  address, Harpia project metadata, configured harness, standard development
  policy, and the curated agent inventory.
- Register the normalized checkout in the installation-local core registry at
  `<managed-root>/runtime/projects.yml`.
- Materialize the curated agents and their explicitly selected registry-backed
  skills for OpenCode, Codex, and Claude Code native destinations as applicable
  to the configured harness.
- Preserve unrelated existing native files and require explicit confirmation
  before replacing exact Harpia targets.
- Make repeated setup idempotent and prevent conflicting project registrations.
- Apply the architect's typed Git operation restrictions in dynamically built
  permission plans and native permission metadata where supported.
- Add focused tests and maintain the existing ignored-project-config behavior.

### Excluded

- Changes to `src/harpia/adapters/mcp/**` or MCP tool contracts/use cases.
- Changes to normal `harpia init` behavior or its planner/adopter workflow.
- Planner, adopter, stack decision, stack approval, or application source
  generation.
- Creation of `.harpia/context/**`, `.harpia/tasks/**`, `AGENTS.md`, or
  `.harpia/agents/` and `.harpia/skills/`.
- Materialization of all registered agents or all 73 skills.
- Changes to canonical agent bodies, canonical skill bodies, or their registries
  unless a separately approved contract correction is proven necessary.
- Database, frontend, design, or concept-tester contributor profiles.
- Changes to the Harpia installer lifecycle or registry temporary-file
  concurrency behavior.
- New MCP authentication behavior; the command only produces the local metadata
  and central registration consumed by existing code.

## Permitted files

- `src/harpia/adapters/cli/app.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/**` only for the developer-setup use case and
  directly required typed result/request exports
- `src/harpia/agents/**` only for curated developer-profile planning and native
  agent materialization
- `src/harpia/skills/**` only for curated developer-profile selection and native
  skill materialization
- `src/harpia/permissions/**` only for role-level operation restrictions and
  their resolution
- `src/harpia/config/project_config.py` and
  `src/harpia/config/project_registry.py` only when required to support the
  local metadata/central registration contract
- `.gitignore` only to preserve or narrowly extend ignores for generated local
  developer artifacts
- Existing focused test files and new focused tests under `tests/`

Do not modify canonical resources under `libraries/agents/` or
`libraries/skills/`, MCP adapters, unrelated installer code, or project context
documents during implementation.

## Acceptance criteria

- [ ] `harpia dev setup` is available as a CLI subcommand without changing
  normal `harpia init`.
- [ ] A non-Harpia directory is rejected before project, native, or registry
  writes.
- [ ] A missing managed Harpia core is reported as a controlled setup failure.
- [ ] A valid Harpia checkout receives `.harpia/project.yml` with a normalized
  invocation address and the configured harness.
- [ ] The checkout is registered exactly once in the installation-local core
  registry; an exact repeated setup is idempotent and a conflicting name or
  address fails without overwriting the existing record.
- [ ] Only the curated eight-agent profile is materialized; planner, adopter,
  database, frontend/design, and concept-tester agents are absent.
- [ ] Only the approved curated skill selection is materialized, with registry
  validation and no free-form skill inference.
- [ ] Native destinations are correct for OpenCode, Codex, and Claude Code, and
  unrelated existing files are preserved.
- [ ] Exact existing Harpia targets are replaced only after explicit
  confirmation; declined replacement produces no partial write.
- [ ] The generated developer setup does not create context, task, normal-init
  scaffold, `AGENTS.md`, `.harpia/agents/`, or `.harpia/skills/`.
- [ ] The architect permission plan permits Git inspection and coordination but
  denies `git.local_mutations`, `git.remote_writes`, `git.destructive`, and
  `git.worktree` even when broader project or invocation scopes are supplied.
- [ ] The architect's canonical Markdown body and canonical skill resources are
  unchanged.
- [ ] Existing MCP source files and MCP contracts remain unchanged.
- [ ] Setup writes are bounded and rollback behavior prevents an unsuccessful
  registration/materialization from leaving newly created local artifacts
  where the existing writer/transaction contract covers them.
- [ ] Generated local project configuration and native developer directories
  remain ignored without ignoring `.harpia/context/**` or `.harpia/tasks/**`.

## Verification

The implementer must run and record exact exit codes, warnings, and limitations
for:

```bash
pytest -q tests/test_dev_setup.py tests/test_agent_permissions.py tests/test_agent_materialization.py
pytest -q
ruff check .
mypy src
git diff --check
```

The focused command may include the nearest existing CLI, registry, project
origin, and materialization tests when the implementation uses those contracts.
Verification must also inspect that no MCP source or canonical library resource
was changed.

## Optional gate selection

The operator explicitly requested the `security-reviewer` and `qa-engineer`
gates. The automatic `select_gates` call was attempted before implementation
but could not resolve the repository origin because the local
`.harpia/project.yml` has been removed from the checkout as an operator-directed
preparatory change and the new `dev setup` command does not exist yet. The
operator's explicit gate selection is therefore recorded as manual handling for
this launch. Automatic Ollaya gate classification was skipped; this is not
evidence that the skipped selector passed. The mandatory independent reviewer
pair and final context review remain separate.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available to the selector: `qa-engineer`,
  `security-reviewer`, `mcp-specialist`, `database-reviewer`, and
  `design-reviewer`
- Ollaya gate answers: manual operator selection; selector unavailable before
  `dev setup`
- Suggested gates: `qa-engineer`, `security-reviewer`
- Selected gates: `qa-engineer`, `security-reviewer`
- Unselected gates: `mcp-specialist`, `database-reviewer`, `design-reviewer`
- Operator confirmation for unclear results: not applicable; the operator
  explicitly authorized the selected gate set
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. The implementation and review scope share the CLI, typed
permission, materialization, metadata, and registry contracts.

## Risks and open decisions

- Codex and Claude Code native per-agent enforcement remains limited by the
  documented harness capabilities; generated output must disclose best-effort
  behavior where applicable.
- Existing registry persistence concurrency limitations remain outside this
  task and must not be described as corrected.
- The working tree contains operator changes outside this task; the implementer
  must not revert or absorb unrelated changes.

No unresolved operator decision remains for the approved scope.

## Completion evidence

Implementation report received from `python-implementer`: the CLI command,
typed developer-setup use case, curated materialization, local metadata/core
registration, architect permission restrictions, ignore rules, and focused
tests were added. No MCP adapters, canonical resources, normal `harpia init`,
or context/task files were modified according to that report.

Architect verification on 2026-12-05:

- `pytest -q tests/test_dev_setup.py tests/test_agent_permissions.py tests/test_agent_materialization.py` — exit 127; the `pytest` executable is unavailable in the environment.
- `pytest -q` — exit 127; the `pytest` executable is unavailable in the environment.
- `ruff check .` — exit 127; the `ruff` executable is unavailable in the environment.
- `mypy src` — exit 127; the `mypy` executable is unavailable in the environment.
- `git diff --check` — exit 0.
- `uv run --offline pytest -q tests/test_dev_setup.py tests/test_agent_permissions.py tests/test_agent_materialization.py` — exit 0; 54 passed.
- `uv run --offline pytest -q` — exit 0; 472 passed.
- `uv run --offline ruff check .` — exit 0.
- `uv run --offline mypy src` — exit 0; no issues in 82 source files.

The direct commands were not relabeled as passed; their missing-executable
limitation is recorded. The offline `uv` invocations provided the passing
verification evidence. Review, gate, and context-review evidence remain
pending.

## Deviation report and operator disposition

The implementation, independent reviews, and selected gates completed with
independent reports. Reviewer-family diversity was not independently verified
from the available session metadata; no cross-family diversity claim is made.
The initial reports were kept isolated.

No Critical or High findings were reported.

### Medium findings

#### HARPIA-DEV-SETUP-MED-001 — Medium — Checkout recognition is spoofable

- **Source:** `security-reviewer` (`HARPIA-DEV-SETUP-SEC-001`)
- **File and line:** `src/harpia/engine/use_cases/dev_setup.py:65-74,181-188`
- **Violated criterion:** A non-Harpia directory must be rejected before writes.
- **Evidence:** Recognition checks only `.git`, `pyproject.toml`, `src/harpia/`,
  and registry path existence. A temporary directory with empty/arbitrary
  markers passed recognition in the security probe.
- **Cause:** No validation of Harpia package identity, strict registry contents,
  canonical resources, or marker safety.
- **Impact:** An arbitrary directory can receive local artifacts and a central
  project registration while being treated as Harpia.
- **Potential solution:** Validate the repository/package identity and strict
  canonical agent/skill registries/resources, with safe marker handling.
- **Disposition:** Pending operator decision; confirmed open finding.

#### HARPIA-DEV-SETUP-MED-002 — Medium — Managed registry path can be redirected

- **Source:** `security-reviewer` (`HARPIA-DEV-SETUP-SEC-002`)
- **File and line:** `src/harpia/engine/use_cases/dev_setup.py:195-221,273-285`;
  `src/harpia/config/project_registry.py:35-38,64-71`
- **Violated criterion:** Setup writes must remain bounded to the installed
  Harpia core registry.
- **Evidence:** A symlinked `runtime` directory under an existing managed root
  redirected the registry write outside the managed installation.
- **Cause:** Managed-root existence is checked with `is_dir()` without rejecting
  symlinked lexical components or validating the registry parent.
- **Impact:** Central project metadata can be written to an attacker-selected
  external location.
- **Potential solution:** Reject symlinked managed-root components and require
  the `runtime` parent to be a safe regular directory before access.
- **Disposition:** Pending operator decision; confirmed open finding. Existing
  registry temporary-file race limitations remain outside this finding.

#### HARPIA-DEV-SETUP-MED-003 — Medium — Insufficient deterministic acceptance coverage

- **Source:** `qa-engineer` (`QA-DEV-SETUP-001`), `reviewer-2`
  (`R2-DEV-001`)
- **File and line:** `tests/test_dev_setup.py:36-119`; related paths in
  `src/harpia/engine/use_cases/dev_setup.py:129-140,223-286` and
  `src/harpia/agents/materialization.py:412-516`
- **Violated criterion:** Focused deterministic coverage for idempotency,
  conflicts, rollback, replacement confirmation, preservation, all harnesses,
  skills, and ignore behavior.
- **Evidence:** The focused tests cover non-checkout rejection, one OpenCode
  success path, architect permissions, and missing core. They do not execute
  repeated setup, conflicts, declined replacement, registration rollback,
  Codex/Claude destinations, skill files, or all ignore assertions.
- **Cause:** The implementation added only a minimal setup test module.
- **Impact:** Regressions in several acceptance behaviors could pass the full
  suite.
- **Potential solution:** Add isolated tests for each omitted behavior and
  harness destination.
- **Disposition:** Pending operator decision; confirmed evidence gap, not a
  confirmed runtime defect.

#### HARPIA-DEV-SETUP-MED-004 — Medium — OpenCode rules contradict shell permissions

- **Source:** `reviewer-2` (`R2-DEV-002`)
- **File and line:** `src/harpia/agents/materialization.py:203-209,373-411`;
  `src/harpia/permissions/resolver.py:337-346`
- **Violated criterion:** Standard development permissions must remain available
  to implementation agents and generated artifacts must accurately represent
  enforcement.
- **Evidence:** `backend-developer` resolves `shell: allow`, but its generated
  OpenCode frontmatter unconditionally contains `shell: deny`; the same file
  therefore contains contradictory native metadata and typed permission text.
- **Cause:** The read-only support-agent OpenCode rule helper was reused for all
  developer-profile agents.
- **Impact:** The backend implementation agent may be unable to run tests or
  build commands in OpenCode despite its resolved development permission.
- **Potential solution:** Render shell rules from the resolved plan, retaining
  only restrictions actually applicable to the selected role.
- **Disposition:** Pending operator decision; confirmed contract inconsistency.

#### HARPIA-DEV-SETUP-MED-005 — Medium — Local project metadata symlink is accepted

- **Source:** `reviewer` (`HARPIA-DEV-SETUP-REV-001`)
- **File and line:** `src/harpia/engine/use_cases/dev_setup.py:85-87,223-231`
- **Violated criterion:** Local metadata must be safely created or updated
  through the bounded write boundary.
- **Evidence:** An existing `.harpia/project.yml` symlink is followed; if its
  target already contains the generated bytes, setup succeeds without creating
  local metadata.
- **Cause:** `read_bytes()` follows the symlink before deciding whether a write
  is needed.
- **Impact:** External changes to the symlink target can change the project's
  trusted metadata after setup.
- **Potential solution:** Reject symlinked metadata/parents or force a bounded
  no-follow replacement path.
- **Disposition:** Pending operator decision; confirmed open finding.

#### HARPIA-DEV-SETUP-MED-006 — Medium — Claude Code skill preload is omitted

- **Source:** `reviewer` (`HARPIA-DEV-SETUP-REV-002`)
- **File and line:** `src/harpia/agents/materialization.py:426-442`
- **Violated criterion:** Native skill materialization must honor the harness
  contract for the curated profile.
- **Evidence:** Generated Claude Code agent frontmatter contains only `name` and
  `description`; it omits the native `skills` preload metadata even though the
  existing renderer supports it.
- **Cause:** The developer-profile renderer duplicated native rendering without
  carrying over the Claude preload field.
- **Impact:** Claude Code receives skill files and textual references but does
  not automatically preload the curated role skills.
- **Potential solution:** Emit resolved skill IDs in Claude Code frontmatter and
  add native regression coverage.
- **Disposition:** Pending operator decision; confirmed open finding.

### Low findings

#### HARPIA-DEV-SETUP-LOW-001 — Low — Special files can block setup

- **Source:** `security-reviewer` (`HARPIA-DEV-SETUP-SEC-003`)
- **File and line:** `src/harpia/engine/use_cases/dev_setup.py:143-163,223-230`
- **Violated criterion:** Unsafe filesystem effects must fail safely.
- **Evidence:** A FIFO at an existing target caused `_changed_targets()` to block
  until an external timeout.
- **Cause:** Existing targets are checked for symlinks but not regular-file type
  before reads.
- **Impact:** A local special file can cause setup denial of service.
- **Potential solution:** Reject non-regular targets before inspection and use
  no-follow reads where required.
- **Disposition:** Pending operator decision; confirmed open finding.

#### HARPIA-DEV-SETUP-LOW-002 — Low — Existing managed directory is accepted as core

- **Source:** `security-reviewer` (`HARPIA-DEV-SETUP-SEC-004`)
- **File and line:** `src/harpia/engine/use_cases/dev_setup.py:195-199`
- **Violated criterion:** Missing managed core must fail before setup writes.
- **Evidence:** Any existing directory is accepted as an installed core; an
  empty directory allows setup to create registry state.
- **Cause:** Core validation checks only directory existence.
- **Impact:** A stale or empty directory can produce misleading setup success.
- **Potential solution:** Validate required managed-core artifacts safely.
- **Disposition:** Pending operator decision; confirmed open finding.

#### HARPIA-DEV-SETUP-LOW-003 — Low — Idempotent registration message is inaccurate

- **Source:** `reviewer-2` (`R2-DEV-003`)
- **File and line:** `src/harpia/adapters/cli/app.py:311-314`;
  `src/harpia/engine/use_cases/dev_setup.py:274`
- **Violated criterion:** Idempotent repeated setup must present an accurate
  result.
- **Evidence:** `register_project()` returns `False` for an exact existing
  record, but the CLI always prints that the project was registered.
- **Cause:** The result's `registered` flag is ignored by the presenter.
- **Impact:** Users are told a new registration occurred on a no-op rerun.
- **Potential solution:** Present separate registered/already-registered output.
- **Disposition:** Pending operator decision; confirmed presentation defect.

#### HARPIA-DEV-SETUP-LOW-004 — Low — Symlinked native target always fails

- **Source:** `reviewer-2` (`R2-DEV-004`)
- **File and line:** `src/harpia/engine/use_cases/dev_setup.py:143-163`
- **Violated criterion:** Idempotent setup should safely preserve unchanged
  targets.
- **Evidence:** A symlinked exact native target is rejected before identical
  content can be compared.
- **Cause:** Symlink rejection precedes content comparison.
- **Impact:** A safe no-op setup cannot complete when an exact target is a
  symlink.
- **Potential solution:** Compare safely first or explicitly classify all
  symlinked targets as preserved without following them.
- **Disposition:** Pending operator decision; fail-safe edge case.

#### HARPIA-DEV-SETUP-LOW-005 — Low — Degradation message mislabels capabilities

- **Source:** `reviewer-2` (`R2-DEV-005`)
- **File and line:** `src/harpia/engine/use_cases/dev_setup.py:166-176`
- **Violated criterion:** Harness limitations must be disclosed accurately.
- **Evidence:** Network or other capability degradations are printed as
  filesystem path restrictions.
- **Cause:** One message template is used for both capability and path
  degradations.
- **Impact:** The operator receives an inaccurate explanation of the limitation.
- **Potential solution:** Render messages according to degradation category.
- **Disposition:** Pending operator decision; confirmed wording defect.

### Informational findings

#### HARPIA-DEV-SETUP-INFO-001 — Informational — Missing-core diagnostic ordering

- **Source:** `reviewer-2` (`R2-DEV-006`)
- **File and line:** `src/harpia/engine/use_cases/dev_setup.py:190-199`
- **Violated criterion:** None beyond diagnostic clarity.
- **Evidence:** Global configuration is loaded before checking the managed root,
  so simultaneous absence can report a config error rather than missing core.
- **Cause:** Validation order.
- **Impact:** Less precise failure message in an atypical environment.
- **Potential solution:** Check the managed core first or combine diagnostics.
- **Disposition:** Pending operator decision; informational.

#### HARPIA-DEV-SETUP-INFO-002 — Informational — Existing metadata is rewritten

- **Source:** `reviewer-2` (`R2-DEV-007`)
- **File and line:** `src/harpia/engine/use_cases/dev_setup.py:101-114,223-231`
- **Violated criterion:** None if “safely update” permits deterministic setup
  normalization.
- **Evidence:** Existing valid metadata has policy/harness/agent declarations
  normalized without a separate confirmation.
- **Cause:** Setup writes a deterministic developer profile.
- **Impact:** Existing model declarations or policy choices may be discarded.
- **Potential solution:** Confirm or merge existing values, or explicitly retain
  the current replacement contract.
- **Disposition:** Pending operator decision; interpretation-dependent.

#### HARPIA-DEV-SETUP-INFO-003 — Informational — Permission vocabulary hardening

- **Source:** `reviewer-2` (`R2-DEV-008`)
- **File and line:** `src/harpia/permissions/resolver.py:65,84,522-523`
- **Violated criterion:** None; current values are valid.
- **Evidence:** `denied_operations` is a free string set and is not validated
  against the operation vocabulary.
- **Cause:** No model-level vocabulary validator.
- **Impact:** A future typo could silently fail to deny an operation.
- **Potential solution:** Validate denied operation IDs against the canonical
  operation map.
- **Disposition:** Pending operator decision; informational hardening.

#### HARPIA-DEV-SETUP-INFO-004 — Informational — Operator-directed staging change

- **Source:** `reviewer-2` (`R2-DEV-009`)
- **File and line:** Git status shows staged deletion of `.harpia/project.yml`.
- **Violated criterion:** None.
- **Evidence:** The deletion was operator-directed so the new ignored local file
  can be created by setup; it is outside the implementer's whitelist.
- **Cause:** Preparatory repository state change.
- **Impact:** The eventual commit must preserve attribution and staging intent.
- **Potential solution:** Keep the deletion attributed to the operator and
  review it separately before commit.
- **Disposition:** Informational; no implementation action.

The operator authorized a corrective cycle for the native harness materialization
consistency axis, limited to `HARPIA-DEV-SETUP-MED-004` and
`HARPIA-DEV-SETUP-MED-006`. The remaining findings are preserved in this
archived report and are outside the corrective scope. This archived task is
deprecated; no promotion occurred.

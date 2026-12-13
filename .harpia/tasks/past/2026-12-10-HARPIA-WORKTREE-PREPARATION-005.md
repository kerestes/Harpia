---
signature_version: 2
task_id: HARPIA-WORKTREE-PREPARATION-005
kind: standard
status: promoted
date: '2026-12-10'
module: engine worktree, cli and mcp adapters
objective: Extend generic worktree creation with optional Harpia preparation modes
  (none/recreate/copy) that derive destination identity server-side from the source
  instance
scope_summary: CreateWorktreeRequest preparation field; engine preparation transaction
  (derived identity, recreate from source inventory, copy of recognized native artifacts)
  with rollback of preparation artifacts only; best-effort coordination registration;
  CLI --prepare flag; MCP preparation parameter with compact receipt; focused tests
  incl. new test_worktree_preparation.py
keywords:
- coordination
- derived-instance
- preparation
- worktree
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: 'Implemented optional Harpia-prepared worktree derivation (none|recreate|copy):
  CLI --prepare, one optional MCP preparation parameter with compact receipt, server-side
  derived identity from the explicit source instance under the graph model, source-harness
  recreate/copy, Q4 fail-closed tracked identity file, preparation-only rollback,
  best-effort coordination registration. F-001 (adopter primary) corrected directly
  by the architect under explicit operator override; F-002 deferred (future mechanism
  to remove planner/adopter after initialization, design pending); F-003-F-012 accepted
  residuals.'
verification_summary: Implementer perimeter 141 passed; architect full suite pre-correction
  1159 passed exit 0 and post-F-001-correction 1160 passed exit 0, ruff/mypy/git diff
  --check clean; isolated reviewer pair (both Request changes on pre-correction code)
  + mcp-specialist PASS with findings; harpia_review_findings returned human_review_required
  with review_context_unavailable (unavailable advisory evidence, not a clearance);
  final context-reviewer handoff reviewed by architect before promotion. No live MCP-client
  or native-harness interoperability run.
source_path: .harpia/tasks/future/mcp_functions/005-harpia-worktree-preparation.md
---

# Task: Harpia-prepared worktree derivation (card 005)

## Lifecycle events

```yaml
events:
  - type: operator-authorized-direct-architect-correction
    date: '2026-12-10'
    finding: F-001
    scope: >-
      Architect corrects F-001 directly (pass primary=True for adopter in the
      recreate dispatcher, mirroring init adoption mode) plus one regression
      test. No implementer or other subagent is delegated for this correction;
      skipped stages are the corrective delegation/re-review round for this
      one-line change. Prior isolated reviewer reports remain the review
      evidence. F-002 is deferred by operator decision (future mechanism to
      remove planner/adopter after a repository is initialized; design not yet
      chosen); remaining findings F-003-F-012 are accepted residuals for this
      promotion.
    authorization: >-
      Operator instruction in conversation on 2026-12-10: correct F-001 directly
      without calling the developer or another subagent for it, then promote
      with the context-reviewer handoff.
```

## Status and authorization

- Status: promoted (2026-12-10) after final context-reviewer handoff reviewed
  by the architect
- Type: standard
- Authorization: Operator approved the implementation design in conversation on
  2026-12-10 and explicitly authorized launching the canonical development cycle
  ("pode lancar o ciclo canonico de dev"). Origin: planned future card
  `.harpia/tasks/future/mcp_functions/005-harpia-worktree-preparation.md`.
- Origin task: `.harpia/tasks/future/mcp_functions/005-harpia-worktree-preparation.md`
- Replacement task: none

## Objective

Creating a Git worktree with Harpia preparation (`recreate` or `copy`) leaves the
destination as a valid derived Harpia instance of the source instance — same
`family_id`, new `instance_id`, `derived_from_instance_id` set to the source
instance, native agents/skills present — while generic creation (`none`, default)
remains unchanged and needs no Harpia metadata anywhere. Identity, harness,
inventory, policy, and models are resolved server-side from the source instance;
callers never supply identity metadata.

## Context and approved decisions

- Governing records: the origin card above and
  `.harpia/context/architectural_migration.md` (temporary; cards 001–004 are
  implemented in substance: schema-v2 graph identity, coordination index, manual
  derivation in `init`/`dev setup`, `harpia reconcile`).
- **Q1 (superseded card wording, operator-approved):** the origin card's
  `instance_role: worktree` / master language is superseded by the implemented
  rootless derivation graph. There is no role field. The destination identity is
  `create_project_identity(family_name=source, family_id=source.family_id,
  derived_from_instance_id=source.instance_id)`, minting a new `instance_id` and
  `created_at`. The parent is the explicitly resolved source instance, never the
  newest-indexed instance used by the manual flows.
- **Q2 (operator-approved):** `recreate` renders fresh native artifacts for the
  agents in the **source instance's `agent_inventory`** (planner/adopter via their
  dedicated planning functions; reviewer pair and context-reviewer via theirs;
  all other agents via `resolve_agent_plan` + stack/skill planning), using the
  source policy, the source harness (Q3), and reviewer models from the copied
  source agent declarations. It does not substitute the canonical project set or
  the developer profile.
- **Q3 (operator-approved):** the harness for preparation is the source instance's
  `harnesses[0]`; it must contain exactly one entry or preparation fails before
  any write with an explicit error. The installation-wide global config is not
  consulted by this use case. CLI and MCP are thin adapters over the same shared
  resolution in the engine; the result/receipt reports the harness used.
- **Q4 (operator-approved, option A):** if the created destination already contains
  `.harpia/project.yml` (e.g. tracked in the branch), preparation fails before any
  preparation write, reports the surviving worktree and the conflicting path, and
  preserves the existing file byte-for-byte. No silent or confirmed replacement in
  this task; MCP has no confirmation channel.
- **Q5 (operator-approved):** in `copy` mode, a recognized artifact path missing
  in the source is skipped and reported in `skipped_files`; an unsafe source entry
  (symlink, non-regular, non-UTF-8) at a recognized path fails preparation during
  planning, before writes.
- **Q6 (operator-approved, revised):** minimal git-style input surface. MCP gains
  exactly one optional input, `preparation: none|recreate|copy = none`; no identity,
  harness, inventory, or index-path parameters exist. CLI gains one optional flag,
  `--prepare recreate|copy`. The MCP output is a compact receipt: `target_path` and
  `branch_name` always; when preparation is not `none`, additionally `preparation`,
  `family_id`, `instance_id`, `derived_from_instance_id`, `harness`,
  `coordination`, and `coordination_diagnostic` when present. Detailed created/
  preserved/skipped file lists stay in the internal engine result (printed by the
  CLI) and are not MCP output fields. Generic branch/path semantics
  (`branch_mode` explicit new/existing, explicit MCP target) are unchanged.
- Existing generic creation facts: `CreateWorktreeRequest` (engine/requests.py),
  `create_worktree` use case with pre-Git validation, confirmed/explicit target,
  structured Git argv and post-creation verification; CLI `worktree` command and
  MCP `create_worktree` tool over the shared dispatcher.
- Reusable boundaries: `resolve_local_instance` (single discovery path),
  `create_project_identity` / `ProjectConfig` v2, `register_or_reconcile_local_instance`
  + `coordination_outcome` + `coordination_index_path()` (best-effort pattern from
  `init`/`dev setup`: local commit first, registration never rolls back),
  bounded `write_project_files` transaction (plan validation, no-overwrite,
  rollback of own paths with recovery reporting), and the agents/skills planning
  functions in `agents/materialization.py`, `agents/planning.py`,
  `skills/materialization.py`.

## Scope and non-goals

### Included

- `CreateWorktreeRequest.preparation: Literal["none", "recreate", "copy"] = "none"`;
  CLI `--prepare` option; MCP `preparation` parameter (default `none`) with
  translator validation and compact-receipt payload/output schema.
- Pre-Git validation for preparation: resolve the source instance from the Git
  source root, require exactly one source harness, fail before branch/target
  side effects when the source is not a valid instance or metadata is invalid.
- Preparation transaction at the destination, in one bounded writer plan:
  `.harpia/project.yml` with the derived identity (all other `ProjectConfig`
  fields copied from the source) plus mode files:
  - `recreate`: fresh native agent/skill files planned from canonical sources for
    the source inventory (Q2), existing destination targets preserved and reported;
  - `copy`: contents of recognized native artifacts only — the paths the same
    planning functions target for the source inventory/harness — read from the
    source as regular non-symlink UTF-8 files; `.harpia/project.yml` and all other
    source files are never copied; missing recognized paths skipped+reported (Q5).
- Q4 pre-write collision check for an existing destination `.harpia/project.yml`.
- Rollback of preparation-created artifacts only on failure after Git creation,
  reporting the surviving worktree path and writer recovery paths; the Git
  worktree and branch survive.
- Best-effort coordination registration after the local transaction commits,
  reported as `registered|pending|unavailable` plus diagnostic on the result;
  never rolls back local preparation artifacts.
- `WorktreeResult` extension with safe defaults (preparation, derived identity
  fields, harness, coordination/diagnostic, created/preserved/skipped files) so
  existing constructions and generic behavior are unaffected; CLI prints the
  preparation summary when preparation is not `none`.
- Tests: new `tests/test_worktree_preparation.py` plus extensions to the existing
  worktree CLI/MCP/engine tests as needed, using disposable checkout copies and
  isolated index roots (isolated HOME/XDG), per repository testing rules.

### Excluded

- Changing generic Git branch/path semantics (explicit `branch_mode`, CLI target
  confirmation, MCP explicit absolute target).
- Manual derivation flows (card 003), review sessions/findings (cards 007–008),
  any MCP tool beyond extending `create_worktree`.
- Replacement/overwrite confirmation flows for tracked destination files (Q4).
- Reading the global config to select the harness (Q3), caller-supplied identity,
  harness, inventory, or index parameters (Q6).
- Changes to `git_worktree.py`, the writer internals, planning functions
  (reuse only), or the coordination index model.

## Permitted files

- `src/harpia/engine/requests.py`, `src/harpia/engine/dispatcher.py`,
  `src/harpia/engine/use_cases/create_worktree.py`
- `src/harpia/adapters/cli/` (worktree command area only),
  `src/harpia/adapters/mcp/contracts.py`, `translator.py`, `server.py`
- Reuse only: `src/harpia/agents/materialization.py`, `src/harpia/agents/planning.py`,
  `src/harpia/skills/materialization.py`, `src/harpia/scaffolding/writer.py`
- `src/harpia/config/` identity/index calls only (no model changes expected)
- Tests: `tests/test_worktree_engine.py`, `tests/test_cli_worktree.py`,
  `tests/test_mcp_worktree.py`, new `tests/test_worktree_preparation.py`

## Acceptance criteria

- [ ] Generic worktree creation works with no Harpia metadata anywhere, and its
      CLI/MCP contracts are unchanged when `preparation` is omitted/`none`.
- [ ] Prepared destination resolves via `resolve_local_instance` with the source
      `family_id`, a new `instance_id`, a minted `created_at`, and
      `derived_from_instance_id` equal to the source instance; no role field exists.
- [ ] `recreate` destination native artifacts match a fresh canonical render for
      the source inventory/harness/policy/models; two recreates produce identical
      native files (identity excepted); pre-existing tracked destination targets
      are preserved and reported, never overwritten.
- [ ] `copy` destination files are byte-identical to the recognized source
      artifacts; the source `.harpia/project.yml` identity is never carried over
      (destination has its own derived identity); unrecognized source files (e.g.
      harness config, `.harpia/**`) are never copied; missing recognized paths are
      skipped and reported.
- [ ] Source instance files and index entry are not silently altered;
      registration failure/corruption after local commit returns the worktree with
      `coordination: pending|unavailable` and the mapped diagnostic.
- [ ] Preparation with an absent/invalid source instance, a source harness list
      that is not exactly one entry, or an existing destination
      `.harpia/project.yml` fails without preparation writes; failures after Git
      creation report the surviving worktree path and roll back only
      preparation-created artifacts.
- [ ] No branch value influences identity, role, or derivation; callers cannot
      supply family/instance/harness/inventory/index parameters on either adapter.
- [ ] MCP `create_worktree` accepts only the one new optional `preparation`
      parameter and returns the compact receipt defined in Q6; invalid preparation
      values are rejected at translation.

## Verification

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py tests/test_worktree_preparation.py tests/test_dev_setup.py tests/test_agent_materialization.py tests/test_project_registry.py
```

Expected: all selected tests pass. The implementer runs only this perimeter (not
the complete repository suite).

### Architect full-suite gate

```bash
.venv/bin/python -m pytest -q
```

The architect runs the complete suite exactly once after the implementer's
perimeter evidence passes and before launching reviewers/gates, recording the
exact command, exit code, warnings, and duration. Any later application/test
change invalidates that evidence and requires a new architect full-suite run.

### Other checks

```bash
.venv/bin/python -m ruff check src/harpia/engine src/harpia/agents src/harpia/adapters src/harpia/config tests/test_worktree_preparation.py
.venv/bin/python -m mypy src/harpia/engine src/harpia/agents src/harpia/config
git diff --check
```

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect explicitly authorizes the
  exact command in the active task.
- Reviewers/gates may run supplemental task-specific custom tests only in
  isolated `/tmp/opencode/<task-id>/` workspaces without modifying the repository.
- Application/test changes after the architect's passing suite invalidate that
  evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

`select_gates` called by the architect after this file was written, with the
available registered optional gate IDs (`qa-engineer`, `security-reviewer`,
`mcp-specialist`, `database-reviewer`, `design-reviewer`) and the repository
directory. Result (definite, no `unclear`, no operator confirmation required):
`mcp-specialist: yes`; `qa-engineer`, `security-reviewer`, `database-reviewer`,
`design-reviewer`: `no`. Suggested/selected gates: [`mcp-specialist`]. The
independent reviewer pair and final context-reviewer remain separate.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: `harpia_review_findings` called by the architect with
  the 12 consolidated findings F-001–F-012 (model `jev-1.14.0`). Overall status
  `human_review_required`; every finding returned status
  `human_review_required` with empty alerts and diagnostic
  `review_context_unavailable`. No finding was auto-corrected, reprioritized, or
  promoted by this advisory call.
- Finding-analysis limitations: review context was unavailable to the analyzer,
  so its dimensions rest on compact finding/context only; this is recorded as
  unavailable advisory evidence, not a clearance. Operator disposition below is
  based on the reviewer/gate reports themselves.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer` (subject to availability check before delegation)
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports isolated
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `database-reviewer`, `design-reviewer`
- Ollaya gate answers: `mcp-specialist: yes`; `qa-engineer: no`;
  `security-reviewer: no`; `database-reviewer: no`; `design-reviewer: no`
- Suggested gates: [`mcp-specialist`]
- Operator confirmation for unclear results: not required (no unclear answers)
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

Not parallelized. Single task on the current checkout; no parent/child split.

## Risks and open decisions

- Open decisions: none. Q1–Q6 were closed by the operator in conversation on
  2026-12-10 (documented above).
- Implementation risks to verify during TDD: planner/adopter planning entry points
  for the recreate dispatcher; relativizing planned paths (some planning functions
  return root-absolute paths, `plan_stack_agent_materialization` returns
  root-relative ones) for copy source reads; MCP payload typing change from
  `dict[str, str]` for the compact receipt; fresh-worktree destinations normally
  lack `.harpia/project.yml` and native dirs (git-ignored in this repository) but
  tests must also cover the tracked-file cases (Q4, preserved targets).
- No live harness/MCP-client interoperability run is authorized or claimed.

## Completion evidence

- Implementer (`backend-developer`) perimeter, final code state:
  `.venv/bin/python -m pytest -q tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py tests/test_worktree_preparation.py tests/test_dev_setup.py tests/test_agent_materialization.py tests/test_project_registry.py`
  → 141 passed in 243.80s. Ruff and mypy (31 source files) clean; `git diff --check`
  clean. Full suite not run by the implementer, per the test-ownership boundary.
- Architect full-suite hard gate (run exactly once, before review launch):
  `.venv/bin/python -m pytest -q` → exit code 0, **1159 passed**, no warnings
  reported, pytest duration 399.31s (shell wall clock 393s). Architect also
  re-ran ruff (all checks passed), mypy (success, 31 files), and
  `git diff --check` (clean) after recording the suite result.
- Changed files are within the whitelist: `engine/requests.py`,
  `engine/use_cases/create_worktree.py`, `adapters/cli/app.py`,
  `adapters/mcp/contracts.py`, `adapters/mcp/translator.py`,
  `adapters/mcp/server.py`, `tests/test_mcp_worktree.py`, new
  `tests/test_worktree_preparation.py`. `dispatcher.py` unchanged.
- Application/test files are frozen from this point; any later change
  invalidates the suite evidence above and requires a new architect full-suite run.
- Limitations: no live MCP-client or native-harness interoperability run;
  planner degradations have no confirmation channel in this use case (declared
  by the implementer; reviewers to assess against criteria).
- Operator-authorized direct architect correction of F-001 (2026-12-10; see
  Lifecycle events): `plan_adopter_materialization(..., primary=True)` in
  `create_worktree.py` plus regression test
  `test_recreate_adopter_renders_as_primary` (passes standalone in 3.67s).
  Skipped for this one-line correction: implementer delegation and a re-review
  round, per explicit operator instruction. Ruff/mypy/`git diff --check` clean
  on the corrected state.
- Architect post-correction full-suite gate (run exactly once after the F-001
  change, invalidating the prior suite evidence):
  `.venv/bin/python -m pytest -q` → exit code 0, **1160 passed**, no warnings
  reported, pytest duration 729.32s (shell wall clock 704s).

## Deviation report and operator disposition

Reviewer verdicts (isolated initial reports): `reviewer` — Request changes;
`reviewer-2` — Request changes; `mcp-specialist` gate — PASS with findings.
Duplicates across reports were merged (REV1-001 ≡ R2-002; REV1-002 ≡ R2-003).
All items await operator disposition; nothing below is corrected or promoted.

#### F-001 — Medium — Adopter recreated as subagent, not canonical primary render
- Sources: reviewer REV1-001, reviewer-2 R2-002 (duplicate, merged).
- Location: `src/harpia/engine/use_cases/create_worktree.py:275-286`.
- Violated criterion: acceptance "recreate matches a fresh canonical render";
  Q2 dedicated-planner routing. Evidence: dispatcher omits `primary`, default
  `primary=False` yields `mode: subagent` (probe-confirmed both reviewers);
  `init` adoption passes `primary=True`. Cause: omitted argument. Impact:
  OpenCode adoption-sourced derived instances lose the primary onboarding agent.
  Potential solution: pass `primary=True`; add adopter recreate test.
- Disposition: corrected directly by the architect under explicit operator
  override (2026-12-10; see Lifecycle events). `primary=True` passed for adopter;
  regression test `test_recreate_adopter_renders_as_primary` added.

#### F-002 — Medium — Planner/other-agent policy degradations silently discarded
- Sources: reviewer-2 R2-001 (confirmed deviation); reviewer noted as
  out-of-scope observation (divergence recorded; consolidated as Medium because
  `decisions.md` requires explicit confirmation before writing planner files with
  unsupported restrictions, and criterion 3 requires the canonical render).
- Location: `create_worktree.py:259-348`; no degradation channel in
  `_PreparationPlan`/`WorktreeResult`.
- Evidence: canonical planners return degradations; `init`/`materialize_planner`
  require confirmation; probe with restrictive Claude policy wrote the planner
  silently. Impact: destination renders weaker than copied policy claims on
  Codex/Claude with non-default restrictive policies. Potential solution: collect
  degradations; fail preparation before writes when present (MCP has no
  confirmation channel, Q4 reasoning) or surface on result/CLI.
- Disposition: deferred by operator decision (2026-12-10) — not corrected in
  this cycle. The operator wants a future mechanism to remove planner/adopter
  after a repository is actually initialized; that design is not yet chosen.
  Accepted as a recorded residual for this promotion.

#### F-003 — Low — Copy is not byte-identical for CRLF/CR artifacts
- Sources: reviewer REV1-002, reviewer-2 R2-003 (duplicate, merged).
- Location: `create_worktree.py:423-424`, writer `scaffolding/writer.py:295`.
- Violated criterion: acceptance "copy files byte-identical". Evidence:
  universal-newline read normalized probe CRLF/CR bytes to LF. Impact: checksum/
  diff drift on hand-edited CRLF artifacts only. Potential solution:
  `read_bytes().decode("utf-8")`; add CRLF copy test.
- Disposition: accepted residual for this promotion by operator instruction
  (2026-12-10: correct F-001 directly, then promote with context-reviewer).

#### F-004 — Low — Tracked destination reported as skipped when source missing
- Source: reviewer REV1-003. Location: `create_worktree.py:393-395` before `:432-434`.
- Evidence: probe showed tracked destination file preserved byte-for-byte but
  listed in `skipped_files`, not `preserved_files`. Impact: reporting only.
  Potential solution: destination-preserved classification before missing-source
  skip (source unsafe checks remain first); add test.
- Disposition: accepted residual for this promotion by operator instruction
  (2026-12-10: correct F-001 directly, then promote with context-reviewer).

#### F-005 — Low — Symlinked parent + missing file skipped instead of fail-closed
- Source: reviewer REV1-004. Location: `create_worktree.py:385-395` vs `:412-422`.
- Violated criterion: Q5 unsafe-entry fail-closed. Evidence: probe D with
  `.opencode/agents` symlinked to an empty outside dir succeeded with all paths
  skipped. Impact: limited (nothing read/copied unsafely) but contradicts the
  intended fail-closed posture. Potential solution: walk parent components before
  the missing-file skip; add test.
- Disposition: accepted residual for this promotion by operator instruction
  (2026-12-10: correct F-001 directly, then promote with context-reviewer).

#### F-006 — Low — MCP receipt schema lacks enum value sets
- Source: mcp-specialist MCP-005-001. Location: `adapters/mcp/server.py:466-472`.
- Evidence: stubbed out-of-contract values passed validation in probe. Impact:
  clients cannot schema-validate receipt values; engine currently emits only
  valid literals. Potential solution: add `enum` for `preparation`
  (emitted set) and `coordination` (and optionally diagnostics).
- Disposition: accepted residual for this promotion by operator instruction
  (2026-12-10: correct F-001 directly, then promote with context-reviewer).

#### F-007 — Low — MCP receipt copies nullable fields unconditionally
- Source: mcp-specialist MCP-005-002. Location: `translator.py:504-510`.
- Evidence: partial prepared result would emit nulls and fail structured-content
  validation, losing the receipt; currently unreachable in engine paths.
  Potential solution: omit None fields (mirror diagnostic pattern) or validate;
  add partial-result test.
- Disposition: accepted residual for this promotion by operator instruction
  (2026-12-10: correct F-001 directly, then promote with context-reviewer).

#### F-008 — Informational — Translator raises TypeError for unhashable preparation
- Source: mcp-specialist MCP-005-003. Location: `translator.py:475-477`.
- Unreachable at the MCP boundary (FastMCP validation + server catch). Potential
  solution: isinstance guard or tuple membership.
- Disposition: accepted residual for this promotion by operator instruction
  (2026-12-10: correct F-001 directly, then promote with context-reviewer).

#### F-009 — Informational — MCP tool docstring does not describe preparation
- Source: mcp-specialist MCP-005-004. Location: `server.py:487`.
- Potential solution: one docstring sentence on none|recreate|copy, prerequisites,
  server-side derivation, and the compact receipt.
- Disposition: accepted residual for this promotion by operator instruction
  (2026-12-10: correct F-001 directly, then promote with context-reviewer).

#### F-010 — Informational — Reviewer-only skills not materialized/recognized
- Sources: reviewer observation, reviewer-2 O-1 (concurring). Location:
  `create_worktree.py:299-324`. Matches `init` canonical behavior; differs from
  `implement_stack` sources. Pre-existing behavior, noted only.
- Disposition: accepted residual for this promotion by operator instruction
  (2026-12-10: correct F-001 directly, then promote with context-reviewer).

#### F-011 — Informational — Recreate rewrites inventory; copy preserves verbatim
- Sources: reviewer observation, reviewer-2 O-2 (concurring). Location:
  `create_worktree.py:472-482`. Assessed intentional/self-consistent; task text
  ambiguous; no criterion violated as written.
- Disposition: accepted residual for this promotion by operator instruction
  (2026-12-10: correct F-001 directly, then promote with context-reviewer).

#### F-012 — Informational — Exotic post-Git error paths lose surviving-worktree wording
- Source: reviewer-2 O-3. Location: `create_worktree.py:492-505,629-631`.
- Identity mint/YAML dump sit outside the wrapped try; unexpected coordination
  exceptions map to `pending` without diagnostic. Demonstrated paths are wrapped
  and tested; risk note only.
- Disposition: accepted residual for this promotion by operator instruction
  (2026-12-10: correct F-001 directly, then promote with context-reviewer).

### Operator disposition

Operator disposition (2026-12-10): the operator approved the design (Q1–Q6 as
recorded), then — after the consolidated deviation report — explicitly
instructed: correct F-001 directly by the architect without calling the
developer or another subagent for that correction, then promote with the
context-reviewer handoff. Scope actually corrected: the one-line `primary=True`
adopter fix plus its regression test, revalidated by the post-correction
architect full suite (1160 passed). F-002 is deferred, not corrected: the
operator wants a future mechanism to remove planner/adopter after a repository
is initialized and has not yet designed it. F-003–F-012 are accepted residuals
for this promotion, none described as corrected. Approval is not a correction
of the accepted findings; no further correction cycle is authorized by this
promotion. The final context-reviewer handoff (`.harpia/context/**` only) was
reviewed by the architect before promotion.

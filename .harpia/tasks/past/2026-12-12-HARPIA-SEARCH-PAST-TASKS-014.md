---
signature_version: 2
task_id: HARPIA-SEARCH-PAST-TASKS-014
kind: continuation
status: promoted
date: '2026-12-12'
module: past-search
objective: Port search_past_tasks from the dev/skills worktree WIP onto current main
  and reconcile it with the reviewer-model resolver and specific gate palette
scope_summary: Transfer uncommitted search_past_tasks implementation from ../Harpia_Skills
  (dev/skills at 125b6ca) via stash apply without committing there; resolve conflicts
  in MCP seams, architect text, and context facts by architect direct reconciliation
  under operator instruction; adapt to current resolver/palette; then architect suite
  hard gate and independent review cycle
keywords:
- mcp
- reconciliation
- search-past-tasks
origin_task: HARPIA-SPECIFIC-GATE-PALETTE-013
replacement_task: null
accepted_findings: []
result_summary: 'search_past_tasks ported from the dev/skills worktree WIP onto current
  main by architect direct reconciliation (stash transfer, no commit on dev/skills):
  conflicts resolved in MCP server schemas, context modules/decisions with resolver
  and specific-13 palette seams intact; architect gained Past-task search guidance
  and the two-gate launch rule (at most two suggested gates launch automatically;
  more than two stop and ask the operator to launch all or choose a subset, without
  ranking or recommendation). Consolidated Low findings (stale 153/1376 evidence counts
  transplanted from card-010) corrected by the final context-reviewer handoff to this
  tree 163/1444 with card-010 disambiguation. Card-010 accepted residuals (TOCTOU,
  prompt-injection relevance steering, probability-range and test-blindness notes)
  remain accepted, not fixed.'
verification_summary: Architect perimeter (search/MCP/resolver/registry/bootstrap)
  163 passed; ruff clean; mypy success 47 files; complete suite 1444 passed exit 0
  before the Markdown-only gate-rule text edit in architect.md, followed by focused
  architect-text tests 22 passed and git diff --check clean; reviews consolidated
  via resume_findings (reviewer, reviewer-2, qa-regression-reviewer one duplicate
  Low each; mcp/system/filesystem/security gates zero findings), advisory jev-1.14.0
  recorded; final context-reviewer handoff completed, stale counts grep-verified absent,
  diff validated by architect.
source_path: ../Harpia_Skills/.harpia/tasks/past/2026-12-11-HARPIA-SEARCH-PAST-TASKS-010.md
---

# Task HARPIA-SEARCH-PAST-TASKS-014: reconcile search_past_tasks onto current main

## Authorization and governing records

- Continuation of promoted HARPIA-SPECIFIC-GATE-PALETTE-013 (commit dcdb753,
  local, no push). `sign_task` receipt: outcome `created`, header_sha256
  `b6a3be64c7eb3081926a2b8be182ba1c708c384a600426b0739e78f575371744`,
  coordination `registered`, instance inst_fcdde3ecbb114856b2296cc61e4cd3e6.
- Operator instruction (2026-12-12): after finishing 013, create this
  reconciliation task, perform the reconciliation MYSELF (architect direct),
  then launch an independent review cycle. Skipped stage: backend-developer
  delegation for the port itself (recorded override); review cycle and
  architect suite hard gate are NOT skipped.
- Source WIP: worktree ../Harpia_Skills on branch dev/skills at 125b6ca with
  uncommitted search_past_tasks implementation (suggested commit message
  there was "feat(mcp): add search_past_tasks keyword search over past task
  archives"). Transfer method chosen: `git stash push -u` in that worktree,
  then `git stash apply` here WITHOUT committing on dev/skills and without
  dropping the stash until the port is verified. No push anywhere.
- Pre-existing unrelated dirty .harpia/tasks/future/README.md in this
  worktree stays untouched and uncommitted by this task.

## Included

- Port the complete search_past_tasks feature: past-task search core
  (src/harpia/tasks/past_search.py), engine use case, typed request,
  dispatcher route, MCP contracts/translator/server tool + closed output
  schema + validation middleware registration, architect Past-task search
  text, and its tests (test_search_past_tasks, test_mcp_search_past_tasks).
- Reconcile conflicts against current main facts: runtime
  resolve_reviewer_models resolver, specific-13 gate palette and renamed
  explorers, model_absent MCP schema, Command recognition table (add
  search_past_tasks to named MCP operations), and context documentation.
  Main-current facts win where the WIP text predates 012/013; search facts
  are added, not substituted.
- Archived task/findings from the skills worktree (HARPIA-SEARCH-PAST-TASKS-010)
  come over as historical record only; its old participant IDs inside past
  findings are historical and never rewritten.
- After port: architect perimeter verification, complete-suite hard gate,
  freeze, then independent review cycle (reviewer pair + select_gates gates).

## Non-goals / excluded

- No commit on dev/skills and no push; no deletion/reset of the skills
  worktree in this task (operator decides its cleanup later).
- No changes to resolver precedence/semantics, gate palette IDs/scopes, or
  promote_task behavior beyond additive search seams.
- No live provider calls in tests beyond existing fake/stub patterns;
  search relevance service behavior stays as ported unless conflicts force
  a documented adaptation.

## Permitted files

- New ported files and the MCP/engine seams listed above (contracts.py,
  translator.py, server.py, dispatcher.py, requests.py, new use case,
  past_search.py, search tests)
- libraries/agents/architect.md (Past-task search section + command table)
- .harpia/context/** only for conflict-resolved search facts (final
  context-reviewer at promotion revalidates)
- Directly related tests; this task body's architect-owned sections

Prohibited: src/harpia/install/**, .harpia/tasks/past/** (other than the
ported 010 archive arriving via stash), .harpia/tasks/future/**.

## Acceptance criteria

- [ ] search_past_tasks works end-to-end (engine + MCP closure) on current
  main with required keywords, paging, sanitized errors, read-only behavior.
- [ ] No conflict markers or lost 012/013 seams: resolver, palette,
  model_absent schema, and command-recognition routing all still verified
  by their tests.
- [ ] Architect text includes Past-task search guidance consistent with the
  command-recognition table and canonical cycle.
- [ ] Context facts mention search without contradicting palette/resolver.
- [ ] Stash retained until port verified; skills worktree left intact for
  operator cleanup decision; nothing pushed.

## Verification

Architect-direct perimeter (ported feature + affected seams):

```bash
.venv/bin/python -m pytest -q tests/test_search_past_tasks.py tests/test_mcp_search_past_tasks.py tests/test_mcp_gate_selection.py tests/test_reviewer_model_resolution.py tests/test_agent_registry.py tests/test_context_review_bootstrap.py
.venv/bin/python -m ruff check src/harpia/agents src/harpia/config src/harpia/engine src/harpia/adapters/mcp src/harpia/tasks
.venv/bin/python -m mypy src/harpia/agents src/harpia/config src/harpia/engine src/harpia/adapters/mcp src/harpia/tasks
git diff --check
```

Architect complete-suite hard gate after perimeter: `.venv/bin/python -m pytest -q`
(run once, before review cycle; any later change invalidates and reruns).

## Roles

- Reconciliation: architect direct (operator override above).
- Review cycle after freeze: reviewer + reviewer-2 (models resolved live via
  resolve_reviewer_models) + gates returned by select_gates for this task.
- Final context-reviewer handoff required before any promotion.

## Gate selection result (2026-12-12)

`select_gates` with the 13 registered IDs: status `selected`, no unclear.
Yes: mcp-protocol-reviewer, system-design-reviewer, qa-regression-reviewer,
filesystem-reviewer, security-reviewer. No: the other eight. Review cycle
launches those five gates plus the general reviewer pair.

## Reconciliation evidence (architect direct, 2026-12-12)

- Transfer: `git stash push -u` in ../Harpia_Skills (dev/skills, no commit
  there), `git stash apply stash@{0}` on main. Conflicts only in
  src/harpia/adapters/mcp/server.py (both output schemas kept),
  .harpia/context/modules.md (resolver + search clauses merged), and
  .harpia/context/decisions.md (both residual bullets kept). All other
  files auto-merged; architect Past-task search section auto-merged and
  search_past_tasks added to the Command recognition MCP row.
- Perimeter: search/MCP/resolver/registry/bootstrap subset 163 passed;
  ruff clean; mypy success (47 files).
- Architect complete suite: `.venv/bin/python -m pytest -q` exit 0,
  1444 passed in 701.29s. Stash dropped after verification; skills
  worktree clean and intact for operator cleanup decision. Nothing pushed.
- Code frozen for the review cycle from this point.
- Live resolve_reviewer_models (2026-12-12): semantics distinct, source
  installation both slots, materialized matched both, drift false.
  Launch assignments: reviewer -> mimo/mimo-v2.6-pro (catalog-valid form of
  mimo/mimo-V2.6-pro), reviewer-2 -> openai/gpt-5.6-luna; attested unattested.
- Review participants: reviewer, reviewer-2, mcp-protocol-reviewer,
  system-design-reviewer, qa-regression-reviewer, filesystem-reviewer,
  security-reviewer (per select_gates above).

## Review consolidation (resume_findings + advisory, 2026-12-12)

Persisted: reviewer (Low REV-014-CTX-EVIDENCE-001), reviewer-2 (Low
R2-014-CONTEXT-001), qa-regression-reviewer (Low QA-014-001) — all three
the same duplicate-related stale-counts finding in current_state.md
(153/1376 source-cycle figures vs this tree 163/1444), plus reviewer’s
"this cycle" disambiguation wrinkle. Zero findings, no submission:
mcp-protocol-reviewer, system-design-reviewer, filesystem-reviewer,
security-reviewer. All models unattested. Advisory (jev-1.14.0): all
dominant aligned/within/proportionate, status human_review_required —
advisory only.

Proposed disposition: approve; the sole Low is corrected by the final
context-reviewer handoff (reconcile counts to 163/1444 or attribute
153/1376 to card-010, disambiguate "this cycle"), no corrective cycle.
Operator also directed the gate-limit rule text (stop and ask when >2
gates suggested; launch all when <=2; no ranking/recommendation) to be
edited into architect.md before the context-reviewer handoff.

---
signature_version: 2
task_id: HARPIA-CONTEXT-DISTRIBUTION-001
kind: governance
status: deprecated
date: '2026-12-29'
module: context, skills, agents
objective: Reorganize .harpia/context by domain with an alert-based size policy and
  update the context-reviewer agent plus the context-review/context-maintenance skills
  so future refreshes automatically audit size alerts, decision lifecycle, creation
  conditions, and stale content.
scope_summary: 'Governance-only, architect-implemented per operator approval: edit
  libraries/agents/context-reviewer.md, libraries/skills/context-review/SKILL.md,
  libraries/skills/context-maintenance/SKILL.md, docs governance/development-cycle
  (en/pt-BR/fr), and reorganize .harpia/context (delete the closed cli-mcp-adapter-evolution
  trail document after durable-fact transfer; retire task-scoped decision records;
  collapse the current-state implemented log; split architecture by justified domain
  seams; trim modules density; add the index alert-policy section and catalog entries).
  No application code, tests, or project templates change; the operator replaces the
  materialized context-reviewer agent after review approval.'
keywords:
- alert-policy
- architecture
- context
- context-reviewer
- current-state
- decisions
- reorganization
- skills
origin_task: null
replacement_task: HARPIA-CONTEXT-DISTRIBUTION-001-CORR-001
accepted_findings: []
result_summary: Context distribution reorganization and context-reviewer alert-policy
  mechanism implemented by the architect under the recorded governance override; independent
  review found 1 Medium (reviewer) and 4 Medium + 3 Low (reviewer-2), system-design
  gate no findings. Evidence findings closed by the completion ledger appended before
  deprecation; corrective cycle CORR-001 addresses R2-001 (header wording), R2-003,
  R2-004, R2-006. Final context handoff validated and applied one factual modules.md
  correction.
verification_summary: 'Perimeter 21 passed; architect full suite uv run pytest -q
  exit 0: 2294 passed, 1 skipped, 2 pre-existing FastMCP deprecation warnings (4233s).
  Implementation triage unavailable (manual comparison recorded). Advisory finding
  analysis human_review_required/finding_malformed on all positions (limitation recorded).
  Reviewer models distinct by request, unattested. Deprecated in favor of corrective
  task per operator disposition 2026-12-30.'
source_path: null
---

# Task: Context distribution optimization and context-reviewer automation

## Lifecycle events

```yaml
events:
- type: operator-bypass
  authorized_at: "2026-12-29"
  authorized_by: operator
  scope: "Primary implementation of governance files (libraries/agents/context-reviewer.md, libraries/skills/context-review, libraries/skills/context-maintenance, docs governance/development-cycle, .harpia/context/**) directly by the architect"
  skipped_stages:
    - delegated-implementer
  reason: "Operator decision: the change is non-code governance content and the architect holds the full design discussion. backend-developer is named as the correction implementer via append-only amendment if the full suite fails. Review stages (reviewer pair, optional gates, final context handoff) are not skipped."
- type: operator-bypass
  authorized_at: "2026-12-30"
  authorized_by: operator
  scope: "Optional gate selection for this task"
  skipped_stages:
    - filesystem-reviewer
    - security-reviewer
  reason: "Operator decision 2026-12-30 ('chama so o system design'): launch only the system-design-reviewer gate; the decider-suggested filesystem-reviewer and security-reviewer gates were declined by the operator."
```

## Status and authorization

- Status: active
- Type: governance
- Authorization: Operator, 2026-12-29 — "pode lancar o ciclo de dev. pode criar uma
  task atual para tal tarefa", after accepting the proposed sequence: architect-direct
  governance implementation; suite hard gate; reviewer pair + automatic gate selection;
  operator replaces the materialized context-reviewer agent via command after review
  approval.
- Origin task: none
- Replacement task: none

## Objective

Reorganize `.harpia/context/` per domain under an alert-based size policy and update
the context-reviewer mechanism (agent + context-review/context-maintenance skills +
docs) so future refreshes automatically audit size alerts, decision lifecycle,
creation conditions, and stale content.

## Plan objectives

- OBJ-001: Update the context-review and context-maintenance skills with the alert-based
  size audit, semantic split procedure, decision-lifecycle classification, creation-condition
  audit, and growth-justification rule.
- OBJ-002: Update the context-reviewer agent definition with the compaction/audit duty in
  refresh mode, preserving all test-asserted phrases.
- OBJ-003: Reorganize the context per domain: delete `cli_mcp_adapter_evolution.md` after
  verifying durable-fact transfer; retire task-scoped decision records; collapse the
  current-state implemented log; split architecture at justified seams; trim modules
  density; update the index (alert-policy section + catalog).
- OBJ-004: Update `docs/governance.md` and `docs/development-cycle.md` (en/pt-BR/fr) to
  describe the alert policy and the automatic audit duty.
- OBJ-005: Full suite passes; verify-no-loss dispositions and cross-reference checks are
  recorded.

## Context and approved decisions

Operator-approved decisions from the 2026-12-29 planning discussion:

1. Size limits are advisory alerts, not hard rules: crossing a threshold triggers a
   documented semantic review, never automatic splitting. Proposed lines: index ~100
   lines, core ~500, domain ~300, trail ~300.
2. Reorganization is always per domain, with a three-element justification recorded per
   split: domain seam, access pattern (a session working domain A does not need domain B
   in the same turn), and why the existing document cannot absorb the content.
3. `decisions.md` keeps only forward-impact decisions (test: could a future contributor
   violate this by following the obvious path, or re-litigate the trade-off without the
   record?). Task-scoped promotion records (~48 bullets) are removed completely; live
   constraints migrate to "Accepted residual risks"/"Open". Each kept decision states
   decision, motivation, and validity.
4. The cli-mcp-adapter-evolution trail is finished; its context document is deleted after
   verifying durable-fact transfer to the core documents.
5. `current_state.md` grows by necessity, not accumulation: new work adjusts/replaces
   capability text; verification history lives in `.harpia/tasks/past/`.
6. The architect implements directly (governance override recorded above);
   backend-developer is the named correction implementer via append-only amendment if the
   full suite fails.
7. The operator replaces the materialized `.opencode/agents/context-reviewer.md` via
   `harpia project agents update` (or fallback) after review approval — outside this
   task's file scope.
8. Review = independent reviewer pair + `select_gates` automatic selection; final
   context handoff before promotion as usual.

Evidence baseline (measured 2026-12-29): `current_state.md` 2490 lines/176KB
(`## Implemented` = 69 bullets over 1774 lines); `decisions.md` 2223 lines/157KB
(Confirmed 133 bullets, ~48 task-scoped; Accepted residual risks 52; Open 19);
`architecture.md` 1767 lines/105KB (38 H2 sections, 16 "Implemented X flow");
`modules.md` 190 lines/39KB (dense table cells); `index.md` 86 lines;
`cli_mcp_adapter_evolution.md` 166 lines (trail finished). 45 cross-references to
`decisions.md`/`current_state.md` exist across context, docs, and agents.

## Scope and non-goals

### Included

- Mechanism: `libraries/agents/context-reviewer.md`,
  `libraries/skills/context-review/SKILL.md`,
  `libraries/skills/context-maintenance/SKILL.md`.
- Docs: `docs/governance.md`, `docs/development-cycle.md` + pt-BR/fr counterparts.
- Context reorganization: `.harpia/context/index.md`, `decisions.md`,
  `current_state.md`, `architecture.md`, `modules.md`; deletion of
  `cli_mcp_adapter_evolution.md`; creation of justified new domain documents under
  `.harpia/context/`.

### Excluded

- Application code (`src/`), tests, project templates, engine/MCP operations.
- Materialized `.opencode/` output (operator action after approval).
- Content changes to `windows_portability.md` (active trail), `objectives.md`,
  `observability.md`, `design.md` unless a dangling reference requires repointing
  (record an amendment if needed).
- Hard size enforcement, new tests, CI changes.

## Permitted files

- `libraries/agents/context-reviewer.md`
- `libraries/skills/context-review/SKILL.md`
- `libraries/skills/context-maintenance/SKILL.md`
- `docs/governance.md`, `docs/governance.pt-BR.md`, `docs/governance.fr.md`
- `docs/development-cycle.md`, `docs/development-cycle.pt-BR.md`,
  `docs/development-cycle.fr.md`
- `.harpia/context/**` (existing documents, justified new domain documents, deletion of
  `cli_mcp_adapter_evolution.md`)
- `.harpia/tasks/current.md` (architect appends lifecycle/completion evidence only; the
  signed header is never edited)

## Acceptance criteria

- [ ] The context-reviewer agent preserves every phrase asserted by
  `tests/test_agent_registry.py` ("Bootstrap mode", "Refresh mode", "context-review",
  "context-maintenance", "Do not require an index to exist", "inspect the repository
  read-only", "Do not modify application code, tests", "You may read relevant files in
  those areas as evidence.") and adds the audit/compaction duty: alert-based size check,
  semantic split with three-element justification, decision-lifecycle classification,
  creation-condition audit.
- [ ] Both skills describe the alert-based policy (advisory thresholds trigger a
  documented semantic review, never automatic splitting), the split/retirement/
  consolidation procedures, the forward-impact decision test, the growth-justification
  rule, and the verify-no-loss requirement.
- [ ] `index.md` adds the alert-policy section; preserves the catalog table header and
  every existing candidate document name asserted by the registry test; removes the
  `cli_mcp_adapter_evolution.md` entry; adds entries for any created domain document.
- [ ] `cli_mcp_adapter_evolution.md` is deleted only after verifying durable-fact
  transfer to the core documents; the deletion disposition is recorded.
- [ ] `decisions.md` removes task-scoped records; live constraints migrate to the
  residual/open sections; kept decisions state decision + motivation + validity;
  before/after sizes are recorded.
- [ ] `current_state.md` `## Implemented` is non-chronological capability facts;
  verification history removed; before/after sizes recorded.
- [ ] `architecture.md` splits only at justified domain seams; every new document has an
  index catalog entry; the core keeps boundaries/invariants/cross-cutting flows;
  before/after sizes recorded.
- [ ] `modules.md` table cells are capped (responsibility + key entrypoints); exhaustive
  file listings removed.
- [ ] Docs governance/development-cycle updated in all three languages.
- [ ] No dangling cross-references to deleted documents; verify-no-loss dispositions
  recorded for every removal/move.
- [ ] `uv run pytest -q` passes (architect full-suite gate).

## Verification

### Implementer task-perimeter tests

Implementer under override is the architect. Perimeter (focused structural contracts for
the changed governance files):

- `uv run pytest tests/test_agent_registry.py tests/test_skill_packaging.py
  tests/test_skill_content_contract.py tests/test_architect_cycle_contract.py -q` —
  agent registry, skill packaging, skill content, and cycle-contract phrases; expected:
  all pass.

### Architect full-suite gate

- `uv run pytest -q` — complete suite; the architect runs it exactly once after the
  perimeter passes and before launching reviewers/gates; records exit code, warnings,
  duration, and limitations.

### Other checks

- No Python changes: ruff/mypy not applicable. Markdown structural validation is covered
  by the packaging/registry tests above.

### Post-suite boundary

- After the architect records a passing full suite, the changed governance/context files
  are frozen. Reviewers and gates do not rerun the repository suite unless the architect
  explicitly authorizes the exact command and records the reason.
- Reviewers/gates may run supplemental custom checks only in isolated
  `/tmp/opencode/HARPIA-CONTEXT-DISTRIBUTION-001/` workspaces.
- Any later authorized change to permitted files invalidates the suite evidence and
  requires a full-suite rerun before promotion.

## Optional gate selection

- Available registered optional gate IDs passed to the selector: cli-reviewer,
  filesystem-reviewer, mcp-protocol-reviewer, qa-regression-reviewer, security-reviewer,
  system-design-reviewer.
- Gate answers (select_gates, 2026-12-29, status `selected`): cli-reviewer: no;
  filesystem-reviewer: yes; mcp-protocol-reviewer: no; qa-regression-reviewer: no;
  security-reviewer: yes; system-design-reviewer: yes.
- Suggested gates: filesystem-reviewer, security-reviewer, system-design-reviewer
  (3 suggested, no unclear gates). More than two suggested: launch paused pending the
  operator's choice of all-vs-subset.
- Operator choice (2026-12-30): launch with the system-design-reviewer gate only;
  the filesystem-reviewer and security-reviewer suggestions were declined by the
  operator ("chama so o system design"). Recorded as an operator-bypass lifecycle event.
- Operator confirmation for unclear results: not required (no unclear gates)

## Finding analysis

- Finding-analysis status: pending
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: architect (governance override, operator-authorized 2026-12-29);
  backend-developer is the named correction implementer via append-only amendment if the
  full suite fails.
- Independent reviewers: reviewer + reviewer-2 (models resolved via
  `resolve_reviewer_models` at launch; initial reports isolated).
- Final context-reviewer handoff: required before promotion (currently materialized
  agent; the operator replaces the materialized agent after approval).
- Severity vocabulary: Informational, Low, Medium, High, Critical.

## Worktree plan

Not parallelized.

## Risks and open decisions

- Registry/packaging tests pin exact phrases and the catalog table structure in
  `context-reviewer.md` and `index.md`; edits must preserve them (pinned phrases are
  listed in the acceptance criteria).
- Retiring decisions risks removing still-valid constraints; the verify-no-loss checklist
  and live-constraint migration mitigate this.
- The `architecture.md` "Target responsibilities" section (160 lines) may belong to the
  windows-portability trail; verify the seam before moving and do not move trail-owned
  content.
- Deleting `cli_mcp_adapter_evolution.md` requires verifying durable-fact transfer first.
- 45 cross-references must be repointed/verified after moves.

## Completion evidence

<appended by the architect: commands actually run, results, overrides, skipped checks, limitations>

## Deviation report and operator disposition

<appended after review consolidation>

## Architect notes — 2026-12-30

- Implementation (architect-direct under the recorded governance override):
  mechanism files (`libraries/agents/context-reviewer.md`,
  `libraries/skills/context-review/SKILL.md`,
  `libraries/skills/context-maintenance/SKILL.md`), docs
  (`docs/governance*`, `docs/development-cycle*` en/pt-BR/fr in all three
  languages), and the full context reorganization
  (`.harpia/context/**`: trail document deleted after durable-fact transfer
  verification; decisions register rewritten as forward-impact core plus
  `decisions_installation.md`, `decisions_skills_agents.md`,
  `decisions_task_engine.md`; `current_state.md` collapsed from a 69-bullet
  task log to capability facts; `architecture.md` split into core plus
  `installation.md`, `task_engine.md`, `skills_agents.md` by verbatim section
  moves with a heading-level no-loss check; `modules.md` density-trimmed
  with all 37 paths preserved; `index.md` gained the alert-policy section
  and six catalog entries). Context total: 7,440 lines / 537 KB before,
  4,734 lines / 325 KB after. No dangling references to the deleted
  document.
- Implementer task-perimeter tests (architect):
  `uv run pytest tests/test_agent_registry.py tests/test_skill_packaging.py
  tests/test_skill_content_contract.py tests/test_architect_cycle_contract.py -q`
  — 21 passed.
- Implementation triage: `implementation_triage` was called with the factual
  implementer report and returned an error ("Unable to assess implementation
  report for the supplied directory"). Triage is unavailable for this cycle;
  the architect manually compared plan objectives OBJ-001..OBJ-005 against
  the report and the working tree and confirms coverage. This manual check
  is recorded as a limitation, not as successful triage.
- Architect complete-suite hard gate: `uv run pytest -q` launched once;
  result to be appended on completion before any reviewer launch.
- Architect complete-suite hard gate (2026-12-30): `uv run pytest -q` exit 0 —
  2294 passed, 1 skipped, 2 pre-existing FastMCP deprecation warnings, duration
  4233.02s. Permitted files are frozen after this point. Reviewer-model
  resolution (live MCP, same session): `reviewer` requested
  `openai/gpt-5.6-luna` (source `project`), `reviewer-2` requested
  `mimo/mimo-v2.6-pro` (source `project`), semantics `distinct`,
  materialized status `model_absent` in both slots (decoupled evidence, not
  drift), overall materialized drift false. Requested assignments recorded;
  attested models recorded only where the harness returns session metadata,
  otherwise requested-but-unattested. Optional gate launched:
  `system-design-reviewer` only (operator choice 2026-12-30; filesystem and
  security suggestions declined and recorded as an operator-bypass above).
  Reviewer pair and gate instructed to submit independently through
  `harpia_review_findings` in participant mode without reading peer reports.

## Deviation report and operator disposition — 2026-12-30

Consolidated from `resume_findings` (participants actually present:
`reviewer` 1 finding, `reviewer-2` 7 findings; `system-design-reviewer`
reported no findings conversationally with no persisted batch — brevity is
not a persisted pass). Ordered by severity:

### Medium

1. `reviewer-context-retirement-evidence-001` (reviewer) — per-removal
   disposition ledger and per-document before/after sizes missing; remaining
   promotion/verification narratives in `decisions.md` should be
   reclassified/removed with pointers to archived tasks. System One:
   `consistent`, no triage tags.
2. `R2-001` (reviewer-2) — `decisions.md` residual bullets still carry
   promotion narratives/verification histories contradicting its new header.
   System One: `consistent`, no triage tags.
3. `R2-002` (reviewer-2) — verify-no-loss ledger and per-document sizes not
   recorded; only aggregate totals. System One: `human_review_required`
   (no alerts) — judge manually.
4. `R2-003` (reviewer-2) — dangling references to the deleted trail document
   in `tests/test_cli_layout.py:5` and `tests/test_mcp_layout.py:5`;
   recorded "no dangling references" claim is incorrect for tests.
   Architect-verified true. System One: `human_review_required` with
   `needs_attention` / `REACHABILITY_CONFLICT`.
5. `R2-004` (reviewer-2) — skills do not each describe all five required
   elements (`context-maintenance` lacks the forward-impact test;
   `context-review` lacks the consolidation procedure). System One:
   `consistent`, no triage tags.

### Low

6. `R2-005` (reviewer-2) — per-split three-element justification not recorded
   for the six new documents. System One: `consistent`.
7. `R2-006` (reviewer-2) — `modules.md` intro truncated mid-clause;
   architect-verified true; stray soft hyphen in
   `docs/development-cycle.pt-BR.md`. System One: `consistent`.
8. `R2-007` (reviewer-2) — eight delivered documents cross alert lines with
   no documented semantic verdict. System One: `consistent`.

### Advisory finding analysis

- Status: `human_review_required`; per-finding diagnostics
  `finding_malformed` for all eight positions — no substantive assessment.
  This is a recorded limitation, not a successful review. Automatic
  correction false; automatic promotion false. Severity, acceptance, and
  disposition were not changed by the advisory.

### Reviewer model attestation

- Requested: `reviewer` = `openai/gpt-5.6-luna`, `reviewer-2` =
  `mimo/mimo-v2.6-pro` (source `project`, semantics `distinct`).
- Attested: the harness returned no model metadata for the launched
  sessions in this record — both recorded as requested-but-unattested. No
  cross-family diversity claim is made from launch parameters alone.
- `reviewer-2` disclosed that a broad grep surfaced snippets of the peer
  report file before submission; it reports conclusions were formed from
  the tree, but full contamination exclusion cannot be claimed.

### Operator disposition

- Pending: approve / approve with accepted residual findings / corrective
  cycle.

## Completion ledger (appended 2026-12-30, before corrective cycle)

Per-document before/after (lines/bytes, measured):

| Document | Before | After | Disposition |
|---|---|---|---|
| `decisions.md` | 2223 / 157439 | 902 / 59834 | Rewritten as cross-cutting forward-impact register; task-scoped promotion records in `## Confirmed` retired to `tasks/past/`; live constraints migrated to the consolidated `## Accepted residual risks` register (verbatim-preserved bullets plus a "Migrated live constraints" block); `## Open` revalidated against the current tree (catalog merge to `main` confirmed present at 29 entities; legacy registry module still present, deletion still owed) |
| `current_state.md` | 2490 / 176067 | 582 / 38683 | 69-bullet implemented log collapsed into capability facts by domain; verification history retired to `tasks/past/`; limitations section summarized with pointer to the `decisions.md` register |
| `architecture.md` | 1767 / 105611 | 651 / 40161 | Core retains boundaries/ownership/invariants/cross-cutting flows; verbatim section moves to the three domain documents (heading-level no-loss check: no original heading missing) |
| `modules.md` | 190 / 39116 | 63 / 13904 | Table cells capped (responsibility first sentence + first entrypoints); all 37 paths preserved; prose condensed into ownership notes |
| `index.md` | 86 / 7080 | 109 / 9398 | Alert-policy section added; catalog entries for six new documents; trail entry removed |
| `cli_mcp_adapter_evolution.md` | 166 / 9185 | deleted | Trail closed (operator-confirmed); durable facts verified present in `architecture.md` (450-line budget), `decisions.md` (card-006 model rule), `current_state.md` (preservation/layout facts) before deletion |
| `decisions_installation.md` | new | 208 / 14588 | Verbatim move of installation-domain decisions from `decisions.md` |
| `decisions_skills_agents.md` | new | 310 / 21928 | Verbatim move of skills/agents/catalog decisions from `decisions.md` |
| `decisions_task_engine.md` | new | 221 / 15684 | Verbatim move of task-engine decisions from `decisions.md` |
| `installation.md` | new | 439 / 24245 | Verbatim move of installation flow sections from `architecture.md` |
| `task_engine.md` | new | 329 / 19943 | Verbatim move of task-engine flow sections from `architecture.md` |
| `skills_agents.md` | new | 402 / 23642 | Verbatim move of stack/skills/agents flow sections from `architecture.md` |

Alert-line verdicts for retained over-line documents (advisory policy):
`decisions.md` (902 vs ~500) retained-because-coherent — it holds the single
consolidated residual-risk register plus cross-cutting decisions; splitting
the register would create split-brain risk registers. `architecture.md`
(651 vs ~500) retained-because-coherent — core boundaries/invariants after
domain extraction. `installation.md` (439), `skills_agents.md` (402),
`task_engine.md` (329) retained-because-coherent single domains above the
~300 domain line; reading is selective by domain document.

Split justifications (seam / access pattern / absorption):
- `installation.md` + `decisions_installation.md`: seam = installer/updater/
  registration lifecycle; access = installer work never needs task-engine
  flows; absorption fails — the cluster (~640 lines combined) obscured core
  boundaries in both files.
- `task_engine.md` + `decisions_task_engine.md`: seam = task lifecycle tools;
  access = task-engine work never needs installation internals; absorption
  fails for the same combined-size reason.
- `skills_agents.md` + `decisions_skills_agents.md`: seam = distributable
  libraries/catalog/materialization; access = library work is independent
  of both other domains; absorption fails for the same reason.

Accepted findings for the corrective cycle (operator disposition 2026-12-30):
`R2-001` (header wording only; narrative retention in the register accepted
as residual), `R2-003`, `R2-004`, `R2-006`. Evidence findings
`reviewer-context-retirement-evidence-001`, `R2-002`, `R2-005`, `R2-007` are
closed by this ledger in the predecessor record.
- Final context handoff (2026-12-30, materialized context-reviewer): validated
  catalog/index consistency (15 files), heading-level no-loss across the
  architecture/decisions splits, durable-fact transfer of the deleted trail,
  and applied one factual correction in `.harpia/context/modules.md`
  (`install.sh` entrypoints are only `--dry-run`/`--apply`; the trim had
  inverted the obsolete-options note). Architect accepts the correction.
  The handoff postdates the recorded suite; the corrective cycle reruns the
  full suite. Operator disposition (2026-12-30): corrective cycle for
  `R2-001` (header wording), `R2-003`, `R2-004`, `R2-006`; this task is
  deprecated in favor of `HARPIA-CONTEXT-DISTRIBUTION-001-CORR-001`.

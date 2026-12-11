---
signature_version: 2
task_id: HARPIA-PROMOTE-TASK-009
kind: standard
status: promoted
date: '2026-12-11'
module: task-archive
objective: Add promote_task to archive the signed current task and findings bundle
  under past/ with declared finalization, without participant validation
scope_summary: promote_task use case and MCP adapter; narrow move confined to current
  task and findings bundle; architect.md promotion flow and failure playbook; directly
  related tests; no index changes
keywords:
- archive
- findings
- mcp
- promote_task
- task-lifecycle
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implemented promote_task archival confined to current task and findings
  bundle with architect promotion flow and failure playbook; reviewed with no Critical/High
  findings and approved by operator with accepted residuals deferred to card 011.
verification_summary: Perimeter pytest 148 passed, ruff and mypy clean, git diff --check
  clean; architect-owned complete suite 1283 passed exit 0 in 477s before freeze;
  five participants consolidated (4 persisted via MCP, reviewer relayed after session
  submission failure); final context-reviewer handoff completed with diff reviewed.
source_path: .harpia/tasks/future/mcp_functions/009-consolidate-promote-task-and-archive.md
---

# Task HARPIA-PROMOTE-TASK-009: promote_task and archive

## Authorization and governing records

- Operator explicitly launched this canonical cycle on 2026-12-11 after reading
  planned card 009 and redesigning it from the current repository state in this
  session. `sign_task` receipt: outcome `created`,
  header_sha256 `777a838893f1e7635bd0e455a3916dfcccb0014162eb402c754aecd04bb403c1`,
  coordination `registered` (this is sign_task's own identity registration, not
  part of promote_task).
- Source card: `.harpia/tasks/future/mcp_functions/009-consolidate-promote-task-and-archive.md`.
  Where the card text conflicts with the operator decisions below, the operator
  decisions in this task govern (cards 006-007 finalized; no session or
  expected-participant registry exists).
- Dependencies: cards 006-007 are finalized. Card 008 is skipped by explicit
  operator decision (see Lifecycle events); it is not a functional dependency
  of this engine/MCP work.
- Implementer: `backend-developer` (subject to availability in this harness).
- Independent reviewers: `reviewer`, `reviewer-2`. Relevant optional gates per
  the source card: `qa-engineer`, `mcp-specialist`, `security-reviewer`
  (final selection only through `select_gates`, recorded below).
- Final `context-reviewer` handoff is required before promotion of this task.

## Objective

Add a `promote_task` MCP operation that mechanically archives the signed
current task and its findings bundle under `.harpia/tasks/past/`, applying
declared finalization metadata, without validating participants and without
updating anything outside the current task and findings boundary.

## Approved operator decisions (2026-12-11)

1. **No participant validation of any kind.** No expected-participant set, no
   session completeness, no minimum report count, no requirement that
   reviewer/reviewer-2 or any gate submitted. Participants legitimately change
   mid-cycle (gate cancelled, reviewer bypassed by operator choice, reviewer
   with no findings submits nothing). The bundle is archived exactly as
   present; present participants may be echoed on the receipt only as
   information derived from the bundle that exists.
2. **Writes confined to the task/findings boundary.** promote_task reads only
   `.harpia/tasks/current.md` and `.harpia/tasks/findings/<task_id>/` under the
   exact resolved instance, and writes only
   `.harpia/tasks/past/<header-date>-<task_id>.md` and
   `.harpia/tasks/past/findings/<task_id>/`. It removes the sources only after
   verified copies exist. It does not read, write, or require the central
   coordination index in any way: no registration, no locator healing, no
   "archived" marking, no schema change (operator decision supersedes the
   source card's best-effort central-marking bullet and the Q7 identity-only
   index freeze stands unchanged).
3. **Finalization is declared by the caller.** The request carries the
   existing pure `finalize_task` fields (`status`, `result_summary`,
   `verification_summary`, `replacement_task`) supplied by the architect
   relaying the operator's disposition; tool metadata is declared, never
   authenticated identity. `status` for promotion is restricted to `promoted`
   or `deprecated` (deprecated requires `replacement_task`, per the existing
   finalize contract). The archived file contains the finalized serialized
   header followed by the original task body verbatim; signed identity
   (task_id, lineage) is preserved.
4. **Archive date is the signed header date.** Deterministic from the
   validated identity, consistent with the predecessor archiving already
   implemented by `sign_task` (`.harpia/tasks/past/<date>-<token>.md`).
5. **Post-success idempotent retry.** After a completed promotion the source
   `current.md` no longer exists, so a repeat call may supply an optional
   validated `task_id` used only to locate the archived header under `past/`,
   verify it strictly, and return the existing receipt without any writes.
   `task_id` is a lookup key, never a caller-chosen path.
6. **The tool never decides.** No automatic approval, correction, next-task
   creation, report deletion, or rewriting of prior archives. Documentation
   of the flow lives in `libraries/agents/architect.md` (see Included).

## Included

- Typed `promote_task` request, engine use case, dispatcher wiring, and thin
  MCP adapter with a closed output schema. The receipt carries at least:
  outcome (`created`/`identical`), task_id, resolved family/instance/root,
  archived task path, findings bundle path, the finalized header hash or
  equivalent content evidence, and a present-only informational participant
  echo (never a completeness claim). No path or task id is accepted from the
  caller except the decision-5 lookup key.
- Validation before any write: exact local instance resolution; strict
  version-2 signed header parse (the same definition participant submission
  and `resume_findings` use); declared finalization fields; destination
  collision classification. Unsafe targets (symlinked chain/target,
  non-regular files) are refused consistent with existing report/writer
  boundaries.
- A narrow, auditable move owner in the new archive/promotion module: the
  bounded writer creates/replaces but does not move, so move/verify/remove
  ordering and partial-state reporting live in this task's module, not in a
  generalized transaction framework. Order: write archived task
  (finalized header + verbatim body) exclusively; copy and verify the
  findings bundle exclusively; remove sources last. Pre-write validation
  failures change nothing. Partial failures report surviving paths and the
  resumable state in the typed result.
- Absent findings bundle is valid: the task archives alone with an empty
  participant echo.
- `libraries/agents/architect.md`: document `promote_task` as part of the
  canonical promotion step (after operator disposition and the final
  context-reviewer handoff), stating that the tool validates no participants
  and never approves, plus the failure playbook: pre-validation failure means
  nothing moved (correct declared fields, reconsult the operator if a
  disposition is missing, retry); divergent destination collision means stop
  and report paths without overwriting or deleting; partial move means do
  not hand-move or delete anything and re-call to resume idempotently, or
  stop and escalate with the reported surviving paths; a lost receipt after
  success is recovered through the decision-5 lookup; never edit `past/` by
  hand, never delete findings, never recreate `current.md`, and never claim
  promotion without a `promoted` receipt.

## Non-goals / excluded

- Any participant, session, or completeness validation; any expected-set
  derivation.
- Any central-index interaction or schema change; any update outside
  `.harpia/tasks/current.md`, `.harpia/tasks/findings/<task_id>/`, and their
  two `past/` destinations.
- Card 008 items (reviewer/gate permission narrowing, native materialization
  enforcement); changes to any other agent definition besides `architect.md`.
- `search_past_tasks` (card 010), automatic approval/correction/next task,
  database persistence, severity or finding-policy changes.

## Permitted files

- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/promote_task.py` (new)
- `src/harpia/tasks/promotion.py` (new archive/move module; or the single
  equivalent new home following existing use-case/task placement patterns —
  one home, not both)
- `src/harpia/tasks/__init__.py` (only if an export is required)
- `src/harpia/tasks/signing.py` (finalization reuse only; change only if a
  missing export genuinely blocks reuse)
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/adapters/mcp/server.py`
- `libraries/agents/architect.md`
- `tests/test_task_archive.py` (new)
- `tests/test_mcp_promote_task.py` (new)
- Existing tests only where this contract demonstrably interacts:
  `tests/test_task_signing.py`, `tests/test_mcp_task_signing.py`,
  `tests/test_resume_findings.py`, `tests/test_review_findings.py`,
  `tests/test_mcp_review_findings.py`, and — solely for `architect.md` body
  materialization assertions — `tests/test_agent_materialization.py` /
  `tests/test_agent_registry.py`.

## Acceptance criteria

- [ ] Promotion archives the signed current task to
      `.harpia/tasks/past/<header-date>-<task_id>.md` with finalized header
      and verbatim body, and the findings bundle to
      `.harpia/tasks/past/findings/<task_id>/`, with identity preserved.
- [ ] No participant condition can block promotion: it succeeds with a
      cancelled/absent gate, an operator-bypassed reviewer, a reviewer with
      zero findings (no submission), an empty bundle, or no bundle at all;
      the receipt echo lists only participants actually present.
- [ ] Invalid/missing finalization (including `deprecated` without
      `replacement_task`, or a status outside `promoted`/`deprecated`), an
      invalid signed header, or an unresolved instance fails before any
      write, leaving `current.md`, findings, and destinations untouched.
- [ ] Nothing outside the current task, its findings bundle, and the two
      `past/` destinations changes: a pre-seeded coordination index is
      byte-identical after promotion, and no context/source/registry file is
      modified.
- [ ] Destination collision with identical content is an idempotent
      `identical` outcome without rewrite; divergent content is rejected
      without overwriting; sources are removed only after verified copies.
- [ ] Partial-move failure reports surviving paths and resumable state, and
      a retry with the source present completes or verifies idempotently.
- [ ] Post-success retry with the optional validated `task_id` returns the
      existing receipt with zero writes; without a source and without
      `task_id` it fails typed with zero writes.
- [ ] No approval, correction, new task, report deletion, or prior-archive
      rewrite occurs; no caller-supplied path can redirect any read, write,
      or removal outside the resolved instance boundary.
- [ ] `libraries/agents/architect.md` documents the call in the promotion
      flow, the no-participant-validation boundary, and the complete failure
      playbook above, without claiming any capability the tool lacks.

## Verification ownership

Implementer perimeter (TDD loop; the implementer does NOT run the complete
repository suite):

```bash
.venv/bin/python -m pytest -q tests/test_task_archive.py tests/test_mcp_promote_task.py tests/test_task_signing.py tests/test_mcp_task_signing.py tests/test_resume_findings.py tests/test_review_findings.py tests/test_mcp_review_findings.py
.venv/bin/python -m ruff check src/harpia/tasks src/harpia/engine src/harpia/adapters/mcp tests/test_task_archive.py tests/test_mcp_promote_task.py
.venv/bin/python -m mypy src/harpia/tasks src/harpia/engine src/harpia/adapters/mcp
git diff --check
```

Architect-owned hard gate (run exactly once by the architect after perimeter
evidence, before reviewers/gates; reviewers rely on this recorded evidence
and do not rerun repository suites unless the architect authorizes an exact
command here):

```bash
.venv/bin/python -m pytest -q
```

## Risks

- Partial moves across the task file and the bundle (two destinations, source
  removal last) can leave a resumable intermediate state; the typed result
  must describe it exactly, and retries must converge without duplicating or
  deleting evidence.
- The post-success `task_id` lookup scans archived headers under `past/` of
  one instance; strict header validation must fail closed on malformed
  archives rather than guessing.
- Finalized-header serialization changes archived bytes relative to
  `current.md`; identical-content detection on retry must compare against
  the derived finalized content, never against the raw source naively.

## Lifecycle events

```yaml
- type: operator-bypass
  authorized_at: "2026-12-11"
  authorized_by: operator
  scope: "Planned card 008 (reviewer/gate permissions and agent contracts) skipped in the migration sequence; card 009 proceeds on finalized cards 006-007"
  skipped_stages:
    - task-008-reviewer-gate-permissions-and-agent-contracts
  reason: "Operator judged the restrictions-only card not worth a standalone task (over-restriction risk; native enforcement exists only for OpenCode); remaining delta may be revisited on real evidence in a later card"
- type: operator-decision
  authorized_at: "2026-12-11"
  authorized_by: operator
  scope: "Card 009 redesign: no participant validation, writes confined to current task and findings (no index update), archive date from signed header, optional validated task_id post-success receipt lookup, architect.md promotion flow and failure playbook in scope"
```

## Gate selection

`select_gates` result (all definite, no operator confirmation required):

- `qa-engineer`: yes
- `security-reviewer`: yes
- `mcp-specialist`: yes
- `database-reviewer`: no
- `design-reviewer`: no

Selected gates: `qa-engineer`, `security-reviewer`, `mcp-specialist`.
The independent reviewer pair (`reviewer`, `reviewer-2`) and the final
context-reviewer handoff remain outside optional gate selection.

## Reviewer models (operator instruction, 2026-12-11)

After the implementer finishes and the architect-owned full suite passes,
launch the reviewer pair with explicit per-launch models from their own
providers (both verified active chat models in the harness catalog):

- `reviewer`: `mimo/mimo-v2.6-pro` (provider `mimo`)
- `reviewer-2`: `openai/gpt-5.6-luna` (provider `openai`)

Do not route both reviewers through OpenRouter or the session default. Both
are distinct from each other and from the implementer's session model.

## Architect verification evidence

Implementer perimeter evidence (backend-developer report): new tests RED then
GREEN; perimeter pytest 148 passed; ruff clean; mypy clean (28 files);
`git diff --check` exit 0. Implementer did not run the complete suite.

Architect-owned complete-suite hard gate, run exactly once after inspecting
the diff and perimeter evidence, before launching reviewers/gates:

- Command: `.venv/bin/python -m pytest -q`
- Result: 1283 passed; pytest duration 477.24s (478s wall); exit code 0;
  no warnings reported.
- Limitations: suite evidence covers the frozen tree at run time only; any
  later application/test change invalidates it and requires a new
  architect-owned full-suite run before promotion. Application and test
  files are frozen from this point; reviewers/gates must not rerun
  repository suites (supplemental isolated `/tmp` checks only).

## Consolidated review outcome (architect, 2026-12-11)

- `resume_findings` returned 4 persisted participants (12 findings):
  `mcp-specialist` (4), `qa-engineer` (5), `reviewer-2` (2),
  `security-reviewer` (1). No Critical or High findings.
- `reviewer` (mimo/mimo-v2.6-pro): MCP participant submission never completed
  — the session entered a tool-calling loop (operator-visible) and was then
  cancelled without a receipt. Its complete 6-finding batch (F1-F6: 2 Medium,
  2 Low, 2 Informational) was relayed verbatim by the operator and is included
  in the deviation report attributed to `reviewer` with this limitation; it is
  NOT persisted evidence and has no `resume_findings` entry. The architect did
  not submit on the reviewer's behalf.
- System One triage inside the 4 persisted reports (advisory metadata only):
  consistent — QA-001, REVIEW2-001, REVIEW2-002, SEC-001, MCP-LOOKUP-001;
  human_review_required — QA-002 (finding_too_long), QA-003, QA-004, QA-005,
  MCP-ERROR-TEXT-002, MCP-STATUS-SCHEMA-003, MCP-TEST-CONSUMPTION-004;
  flagged — none. Reviewer-relayed findings have no persisted triage.
- Architect advisory re-analysis (`harpia_review_findings`, no
  participant_id) over the 13 consolidated clusters returned
  `human_review_required` with diagnostic `finding_malformed` for every
  position because the structured records lacked the advisory `content`
  alias; recorded as a limitation only — not a successful advisory review,
  and it changed no severity or disposition.
- Consolidated: 13 clusters (5 Medium, 4 Low, 4 Informational) from 18 raw
  participant findings, duplicates/related findings merged with attribution
  retained. All dispositions pending operator decision; no correction or
  promotion performed.

## Operator disposition and governance correction (2026-12-11)

- Disposition: **approve with accepted residual findings**. After the
  threat-model discussion, the operator accepted the reweighing of the five
  Medium clusters (M1-M5) to Low/Informational under the local same-user
  trust model; the remaining Low/Informational clusters are likewise accepted
  residuals. No corrective cycle. Residuals are recorded for opportunistic
  hardening at card 011 closure or the next archive-touching change.
- Governance-only override (direct meta-architectural edit by the architect,
  outside the implementer/reviewer cycle, per explicit operator instruction):
  correct the future task cards that the 009 analysis showed stale against
  the current repository (008 skip status; 009 superseded premises; 010
  archive corpus/ranking/cross-instance failure isolation; 011 derivation
  graph language, 012 sequencing, exact-whitelist and adoption
  preconditions; 012 009-cycle model evidence, session-failure procedure,
  model-ID casing, named updater tests, hard sequencing before 011).
  Skipped stages for these document edits only: implementer delegation and
  independent review (the 009 implementation cycle itself already completed
  with full review). Structural verification: targeted greps for stale
  phrases plus `git diff --check` over the edited cards, recorded in the
  final report. No application/test files change in this override, so the
  architect full-suite evidence above remains valid for the frozen tree.

---
signature_version: 2
task_id: HARPIA-LOCAL-MCP-CONTRACTS-006
kind: standard
status: deprecated
date: '2026-12-10'
module: mcp-contracts
objective: Rebind MCP functions to exact local instance resolution and evolve sign_task
  into controlled current.md creation with operator-consented overwrite
scope_summary: decide_stack project-independent; select_gates and implement_stack
  instance-bound; sign_task creates current.md via bounded writer with line-threshold
  overwrite gate; harpia_review_findings binding only; architect task-authoring contract
  evolved
keywords:
- decide_stack
- local-instance
- mcp-contracts
- overwrite
- select_gates
- sign_task
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-10-HARPIA-LOCAL-MCP-CONTRACTS-006-CORR-001.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/future/mcp_functions/006-local-mcp-contracts.md
---

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: deprecated (2026-12-10, body record; signed header above intentionally unchanged)
- Type: standard
- Authorization: Operator explicitly authorized launching the canonical development
  cycle for this card on 2026-12-10 ("pode lancar o ciclo canonico de dev"), after
  deciding the open questions recorded below. Bootstrap: this `current.md` itself was
  created with the pre-006 pure `sign_task` (returned header above, used verbatim as
  first content) plus local authoring, because the writing behavior is this task's
  deliverable. The architect pre-check found `.harpia/tasks/current.md` absent.
- Origin task: none
- Replacement task: HARPIA-LOCAL-MCP-CONTRACTS-006-CORR-001 (corrective)

## Objective

Rebind the project-scoped MCP functions to exact local instance resolution and global
Kernel resources, remove project requirements from functions that consume no project
context, and evolve `sign_task` into the controlled creation of `current.md`; evolve
the architect/task-authoring contract so the architect never writes `current.md`
itself, pre-checks its state, obtains operator consent before overwriting a written
task, and appends the task body without ever editing the signed header.

## Context and approved decisions

- Governing card: `.harpia/tasks/future/mcp_functions/006-local-mcp-contracts.md`;
  governing record `.harpia/context/architectural_migration.md` (temporary), as amended
  by the operator decisions below. Dependencies 001–005 are implemented equivalents
  (identity v2 graph model without stored role, `resolve_local_instance`,
  coordination index v2, derivation flows, reconciliation, worktree preparation).
- Operator decision Q1 (overwrite mechanism): **option 2** — the `sign_task` tool gains
  a boolean `overwrite` (default false). Supersedes the card's "refuse to overwrite"
  criterion: refusal remains the default, but `overwrite=true` is the consented path.
  The flag records declared operator consent relayed by the architect; it is not
  cryptographic authentication.
- Operator decision Q2 (pre-check states + line rule): literally line-based. The
  architect classifies the resolved instance's `current.md` before calling; the tool
  re-classifies authoritatively. A regular file with **at most 5 lines** (including
  empty/whitespace-only and placeholder notes such as "no task") is treated as empty:
  it is replaced without requiring `overwrite`. Content with **more than 5 lines**
  that is not byte-identical to the generated header requires `overwrite=true`,
  otherwise the tool refuses and writes nothing. Non-regular, symlinked, unreadable,
  or non-UTF-8 targets are refused regardless of the flag.
- Operator decision Q3 (skeleton/append): the created file contains **only** the
  serialized signed header (no template skeleton headings). The architect appends the
  first body text at EOF and never edits the header block. Header completion fields
  are out of scope here (body lifecycle events; promotion semantics belong to card 009).
- Operator decision Q4 (architect contract scope): the architect/task-authoring
  contract evolution is **in this task now**, not deferred to card 008. Card 008 remains
  responsible for findings-flow permissions/materialization topics.
- Operator decision Q5 (manual fallback): accepted narrow bypass — manual header/file
  creation only when the tool call was actually attempted and failed/unavailable, only
  with explicit operator authorization, recorded as an `operator-bypass` lifecycle
  event, never claimed as tool-signed evidence.
- Operator decision Q6 (`select_gates` inputs): accepted — keep caller-supplied
  `available_gate_ids`, validated against the canonical registry; the mixed
  valid/invalid filtering residual remains documented, not silently changed.
- Operator decision Q7 (coordination): **option 1** — the coordination index stays
  identity-only (schema unchanged, no task data, no task pointer/header hash stored).
  `sign_task`/`implement_stack` attempt best-effort identity registration after local
  success and report the derived coordination state on the receipt; index failure never
  rolls back local work. This supersedes the card's ambiguous "task/instance pointer
  or header hash" wording; final context handoff records it in permanent context.
- Superseded card wording: no stored `role` is disclosed — the graph model
  (`family_id`, `instance_id`, `created_at`, nullable `derived_from_instance_id`)
  supersedes it. `LocalInstance` gains convenience identity properties only.
- Overwrite guardrail (architect proposal, not vetoed by the operator): overwriting a
  predecessor with more than 5 lines preserves it verbatim, in the same bounded-writer
  transaction, at `.harpia/tasks/past/<date>-<previous_task_id>.md` (previous task_id
  parsed from its header, else `unknown-<sha256-12>` of its content; existing archive
  path ⇒ whole transaction aborts, nothing overwritten). The receipt reports outcome,
  previous task identity/hash, and archived path for the new task's lifecycle record.

## Scope and non-goals

### Included

- `decide_stack` project-independent end to end (input, engine request/result, MCP
  translator payload, server signature/description).
- `select_gates`, `implement_stack`, `sign_task`, `harpia_review_findings` bound to the
  exact resolved local instance via `resolve_local_instance` only.
- `LocalInstance` convenience properties for graph identity fields; MCP
  payloads/descriptions/errors disclose resolved identity and scope per tool.
- `sign_task` controlled creation of `.harpia/tasks/current.md` (serialized header
  only) through the bounded writer, with the 5-line/`overwrite` state machine,
  identical-retry idempotency, predecessor archival on overwrite, and best-effort
  identity coordination on the receipt. It never accepts a task body.
- Architect contract evolution: `libraries/agents/architect.md` canonical-cycle
  pre-check/consent/append rules, `libraries/skills/task-authoring/SKILL.md` header
  contract, and `.harpia/tasks/current.template.md` authoring instruction.
- Negative tests proving rejected targets write nothing.

### Excluded

- Findings persistence and `resume_findings` (card 007); reviewer/gate permission
  alignment beyond the architect sign_task contract above (card 008); `promote_task`
  and standardized promotion naming (card 009 — archive naming here is provisional
  preservation only); past-task search (card 010).
- Coordination-index schema changes or storing task data in the index (Q7 option 1).
- Cryptographic caller authentication from local metadata or from the `overwrite`
  flag; the flag is declared consent within the same-user local trust boundary.
- Header mutation after creation (status/result completion fields) in this card.

### Permitted files

- `src/harpia/config/project_origin.py`
- `src/harpia/engine/requests.py`, `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/decide_stack.py`, `select_gates.py`,
  `implement_stack.py`, `sign_task.py`, `review_findings.py` (binding only)
- `src/harpia/tasks/signing.py`, `src/harpia/scaffolding/writer.py` (reuse; edit only
  if strictly required inside these files)
- `src/harpia/adapters/mcp/contracts.py`, `translator.py`, `server.py`
- `libraries/agents/architect.md`, `libraries/skills/task-authoring/SKILL.md`,
  `.harpia/tasks/current.template.md`,
  `templates/project/.harpia/tasks/current.template.md` (prose sync only; architect
  amendment 2026-12-10 after implementer residual: shipped template still carried the
  old authoring instruction)
- Directly related tests: `tests/test_project_origin.py`, `tests/test_decide_stack.py`,
  `tests/test_mcp_decide_stack.py`, `tests/test_mcp_decision_cache.py`,
  `tests/test_gate_selection.py`, `tests/test_mcp_gate_selection.py`,
  `tests/test_mcp_implement_stack.py`, `tests/test_mcp_task_signing.py`,
  `tests/test_task_signing.py`, `tests/test_review_findings.py`,
  `tests/test_mcp_review_findings.py`, plus any test directly asserting a changed
  `DecideStackRequest`/`SignTaskRequest`/architect-contract string found by grep
  (list every such file in the implementation report).

Prohibited: `.harpia/context/**` (final context-reviewer handoff only),
`src/harpia/config/coordination_index.py` schema/APIs (import/reuse only),
`src/harpia/tasks/review_sources.py`, this `current.md` (architect-owned), `.opencode/**`.

## Acceptance criteria

- [ ] `decide_stack` works with no project directory, no local identity, and no
      central registration; signature/result carry no project origin.
- [ ] `select_gates` resolves sole via `resolve_local_instance` (invalid nearest
      marker fails before registry/decider use), works for a valid local instance
      with no central registration, validates supplied IDs against the canonical
      registry, and discloses resolved family/instance/root.
- [ ] `implement_stack` resolves and validates the exact local instance before
      planning/writes, anchors all writes at the resolved root, never substitutes a
      sibling master, and reports best-effort coordination without ever requiring
      central registration.
- [ ] `sign_task(directory, compact metadata, overwrite=false)` creates the exact
      instance's `current.md` containing only the serialized signed header through
      the bounded writer and never accepts a task body. Existing-file semantics:
      absent ⇒ create; regular file with ≤5 lines ⇒ replace as empty without the flag;
      byte-identical generated content ⇒ identical receipt, no rewrite; >5 lines and
      not identical ⇒ refuse with zero writes unless `overwrite=true`, in which case
      the predecessor is archived verbatim in the same transaction (collision aborts
      everything) and replaced; non-regular/symlink/unreadable/non-UTF-8 ⇒ refuse
      even with `overwrite=true`. Receipt carries task_id, header, resolved path and
      identity, outcome (`created`/`identical`/`replaced_empty`/`overwritten` or
      pinned equivalents), `header_sha256`, coordination state/diagnostic, and on
      overwrite the previous task identity/hash and archived path.
- [ ] Architect contract: canonical instructions state the architect never creates or
      writes `current.md` (narrow recorded bypass excepted), must classify the
      resolved file before calling (absent/≤5 lines proceed; byte-identical generated
      is a retry; anything more informs the operator with the existing
      task_id/objective/date and asks for overwrite consent — only an explicit yes
      sets `overwrite=true`, a no stops without a new-task call), and must append the
      first body text at EOF without editing the header. Task-authoring skill and task
      template state the same contract; no shipped instruction still tells the
      architect to write the returned header into a file it creates.
- [ ] `harpia_review_findings` resolves the exact instance/task for its read-only
      analysis (subdirectory resolves to its owning instance; invalid/sibling targets
      never read another instance's task nor call the decider) and still writes
      nothing in this card.
- [ ] MCP descriptions/errors disclose scope (project-independent vs instance-bound)
      and, for `sign_task`, creation + overwrite semantics as declared consent; errors
      remain sanitized.
- [ ] Coordination index schema and content classes are unchanged (identity/locator
      projection only); registration attempts are best-effort and never roll back
      local success.

## Verification

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q tests/test_project_origin.py tests/test_decide_stack.py tests/test_mcp_decide_stack.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_mcp_implement_stack.py tests/test_mcp_task_signing.py tests/test_task_signing.py tests/test_review_findings.py tests/test_mcp_review_findings.py
.venv/bin/python -m ruff check src/harpia/config src/harpia/engine src/harpia/adapters/mcp src/harpia/tasks
.venv/bin/python -m mypy src/harpia/config src/harpia/engine src/harpia/adapters/mcp
git diff --check
```

Use temporary local metadata and instance roots only; coordination-index tests must
use an injected isolated index path. The implementer does not run the full suite.

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — architect runs exactly once after implementer
  perimeter evidence passes and before reviewers/gates launch; any later app/test
  change invalidates it and requires a rerun.

### Other checks

- Grep evidence that no canonical instruction still directs the architect to create
  `current.md` from the returned header (report commands and hits).

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not rerun
  repository test suites unless the architect explicitly authorizes the exact command
  here. Supplemental custom tests only in isolated `/tmp/opencode/<task-id>/`
  workspaces without modifying the repository.

## Optional gate selection

- Optional gates available to the selector: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `database-reviewer`, `design-reviewer`
- Ollaya gate answers: qa-engineer: no; security-reviewer: yes; mcp-specialist: yes;
  database-reviewer: no; design-reviewer: yes (definite, no unclear)
- Suggested gates: security-reviewer, mcp-specialist, design-reviewer
- Operator confirmation for unclear results: not required (no unclear gates)

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: `harpia_review_findings` called once by the architect
  after consolidation (17 findings: 006-MED-001, 006-LOW-001..007,
  006-INF-001..009; model `jev-1.14.0`). Overall status
  `human_review_required`; every finding returned status
  `human_review_required`, alerts `[]`, diagnostic `review_context_unavailable`.
  `original_findings_preserved: true`.
- Finding-analysis limitations: the advisory result is inconclusive evidence, not a
  clearance — it changed no severity, corrected nothing, bypassed no reviewer/gate,
  and created no corrective task. Operator disposition below is required.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports are isolated
- Optional gates: only those returned by `select_gates` and authorized per cycle rules
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review, before
  promotion (final context-reviewer handoff; `.harpia/context/**` edits only there)

## Worktree plan

Not parallelized; single serial task in the main checkout per the migration sequence.

## Risks and open decisions

- Bootstrap: this task's own `current.md` was created by the pre-006 pure signing flow;
  writing `sign_task` applies from the next task onward. Post-promotion, rerunning
  `harpia dev setup` rematerializes the evolved architect locally (`.opencode/` is
  gitignored harness output).
- `overwrite=true` is declared consent relayed by the architect, not verified operator
  intent; the tool cannot authenticate the caller. The predecessor archive + receipt
  are the audit trail.
- Identical-retry byte equality uses the pure signing core's `date.today()`; a retry
  on a later day is a different generated header (>5 lines) and follows the overwrite
  path rather than idempotency.
- Archive naming in `.harpia/tasks/past/` is provisional preservation; standardized
  promotion naming belongs to card 009.
- Check-then-write races remain within the local same-user trust boundary; the bounded
  writer's no-replace creation and transaction rollback are the mitigations.

## Completion evidence

- Implementer (`backend-developer`) perimeter, TDD red→green per slice: focused
  pytest list (10 files) → 132 passed, exit 0; scoped ruff → all checks passed;
  scoped mypy → success (29 files); `git diff --check` → exit 0. Correction round
  (shipped-template prose sync + contract test extension): contract test file →
  3 passed; stale-instruction grep over `libraries/`, both templates → no hits.
- Architect-owned full-suite gate (run exactly once, after perimeter evidence and
  the correction round, before reviewers/gates):
  - Command: `.venv/bin/python -m pytest -q`
  - Result: 1193 passed in 451.20s; exit code 0; no warnings shown.
- Limitations: verification is deterministic with fake decider services and isolated
  temporary instance/index roots only; no live provider call and no native-harness
  MCP runtime exercise was performed. Application/test files are frozen from this
  point; any later authorized change invalidates the suite evidence above.

## Deviation report and operator disposition

Consolidated from five isolated reports: `reviewer` (approve-with-findings),
`reviewer-2` (approve with findings), `security-reviewer` (pass-with-residuals),
`mcp-specialist` (pass-with-residuals), `design-reviewer` (pass-with-residuals;
visual scope correctly not applicable). No Critical or High findings. Architect
verification evidence: full suite `.venv/bin/python -m pytest -q` → 1193 passed,
exit 0, 451.20s (recorded above; no reviewer reran the suite).

### Medium

- **006-MED-001** — Source: reviewer-2 F-01; architect-verified by grep.
  File/line: `libraries/agents/planner.md:22,33`. Violated criterion: `decide_stack`
  project-independent end to end. Evidence: planner instructs calls with `directory`,
  which the new MCP signature rejects (`server.py` decide_stack is `description`
  only; suite test proves `directory` rejected). Cause: `planner.md` outside the
  permitted-files list; stale-text greps targeted sign_task prose. Impact: canonical
  planner-led onboarding instructs an invalid MCP call on every run (loud failure, no
  silent wrong writes). Potential solution: amend whitelist and update `planner.md`
  (decide_stack without directory; implement_stack keeps directory), add contract
  assertion. Disposition: **confirmed — requires explicit operator disposition before
  promotion** (corrective cycle or accepted residual with follow-up). Not corrected
  automatically.

### Low

- **006-LOW-001** — Archive naming fallbacks diverge from the naming guardrail.
  Sources: reviewer LOW-001, reviewer-2 F-02, security SEC-006-04.
  File/line: `src/harpia/engine/use_cases/sign_task.py:123-174`. Evidence: unquoted
  YAML predecessor dates parse as `datetime.date` and fall back to the generation
  date; BOM predecessors archive as `unknown-*`; receipt `previous_task_id` echoes the
  raw parsed id (unbounded, possibly unsafe) while the archive token is the sanitized
  fallback. Cause: `_archive_identity` accepts string dates only and returns the
  parsed id independently of the safe token. Impact: provisional archive naming and
  receipt display only — content verbatim, containment and collision handling safe.
  Potential solution: accept validated `datetime.date`, strip BOM, bound/sanitize the
  receipt display id; fix with card 009 naming. Disposition: confirmed, non-blocking;
  accept as residual or include in a corrective round.
- **006-LOW-002** — Unbounded predecessor ingestion. Source: security SEC-006-01.
  File/line: `sign_task.py:104-120,232,249-252`. Evidence: `_read_existing` loads the
  whole `current.md` (bytes + text + line list, `yaml.safe_load` over the front-matter
  segment) before classification; no size ceiling. Cause: whole-file read design.
  Impact: local MCP-process memory/disk availability only; pattern pre-exists in
  adjacent readers. Potential solution: documented generous size ceiling checked via
  `stat` before reading, or streaming classification. Disposition: confirmed,
  non-blocking; accept as documented local-trust residual or fix in follow-up.
- **006-LOW-003** — Architect-contract doc test is brittle keyword matching. Source:
  reviewer LOW-002. File/line: `tests/test_architect_cycle_contract.py:33-88`.
  Evidence: whitespace-collapsed substring presence anywhere, loose disjunctions, a
  dead assert at line 73, asymmetric coverage; the documents themselves are correct.
  Impact: test strength only. Potential solution: section-scoped complete-phrase
  assertions. Disposition: confirmed, non-blocking follow-up.
- **006-LOW-004** — MCP signing test isolation monkeypatch uses `raising=False`.
  Source: reviewer LOW-003. File/line: `tests/test_mcp_task_signing.py:53-59`.
  Evidence: if `coordination_index_path` is renamed in the use-case module, the patch
  silently no-ops and tests could register into the real user index; isolation holds
  today. Potential solution: drop `raising=False`. Disposition: confirmed latent
  test-isolation risk, non-blocking follow-up.
- **006-LOW-005** — Architect contract internal friction. Source: reviewer-2 F-03.
  File/line: `libraries/agents/architect.md:49-50` vs `:143-148`; classification at
  `:125-130`. Evidence: planning section states absolute do-not-overwrite without the
  later consent/archive pathway; "byte-identical generated header" is told to the
  architect as a pre-call classification although only the tool can determine it
  ex ante (a >5-line identical file goes through inform-and-ask, then returns
  `identical`). Cause: older planning text unharmonized; tool states mirrored without
  actor ownership. Impact: documentation friction; failure direction safe. Potential
  solution: reword lines 49–50 to reference the consent flow; state byte-identity is
  tool-authoritative. Disposition: confirmed, non-blocking harmonization.
- **006-LOW-006** — README MCP table/text describes pre-006 contracts. Sources:
  design F-01, reviewer INF-003, reviewer-2 F-05; architect-verified.
  File/line: `README.md:537,540,554,798`. Evidence: "`decide_stack` … for a registered
  project", `sign_task` Writes "No" / "does not write task files" — opposite of the
  implemented behavior. Cause: README outside whitelist. Impact: readers trusting the
  table get wrong prerequisites; canonical instructions/tool descriptions are correct.
  Potential solution: separately authorized docs sync of those rows/lines, optionally
  extending the contract test's banned phrases to README. Disposition: confirmed,
  non-blocking; accept as residual with follow-up docs task.
- **006-LOW-007** — Completion-evidence traceability omission. Source: reviewer
  LOW-004. File/line: this task's completion evidence vs diff. Evidence: isolation-only
  edits to `tests/test_agent_materialization.py` and `tests/test_init.py` (monkeypatched
  isolated coordination index for direct `implement_stack` callers) were not enumerated
  in the recorded evidence; verified isolation-only, no assertion changes. Cause:
  reporting omission. Impact: traceability only. Disposition: **accepted with this
  record amendment** — both files are hereby recorded as directly related isolation-only
  test edits within scope.

### Informational

- **006-INF-001** — `str.splitlines()` line semantics (`sign_task.py:232`): Unicode
  boundaries (e.g. U+2028) count as lines; strictly conservative. The ≤5-line
  no-archive replacement is operator decision Q2 itself. Accept.
- **006-INF-002** — `harpia_review_findings` description overstates instance
  resolution for empty/all-malformed inputs, which return before resolution
  (`review_findings.py:409-420`); safety invariant holds (no read, decider call, or
  write). Sources: mcp INF-03, reviewer INF-002, reviewer-2 F-07. Accept/defer;
  qualify description or decide uniform resolution separately.
- **006-INF-003** — Check-then-write races on `replace_existing` branches: accepted
  pre-existing same-user local-trust residual (security SEC-006-02), already recorded
  in the task risks. Accept.
- **006-INF-004** — `overwrite` is declared, unauthenticated consent and the manual
  bypass is a process boundary: operator-approved Q1/Q5 model, explicitly disclaimed
  in all surfaces (security SEC-006-05). Accept; never describe as authenticated.
- **006-INF-005** — `implement_stack_payload` tolerates missing new identity fields via
  `getattr` (nulls instead of failing), unlike strict sibling payloads
  (`translator.py:141-154`; mcp INF-01). Accept/defer tightening.
- **006-INF-006** — `sign_task` MCP description omits that unsafe targets are refused
  even with `overwrite=true` (`server.py:553-565`; mcp INF-02). Failure direction is
  safe. Accept/defer one-clause prose fix.
- **006-INF-007** — Template consent paragraph is dense and prescribes no literal
  question wording (design F-02); the yes/no decision rule is pinned identically in
  all four documents. Accept (cosmetic).
- **006-INF-008** — `.harpia/context/**` still describes pre-006 contracts: expected,
  prohibited for the implementer, owned by the final context-reviewer handoff.
  Pending (process), not a deviation.
- **006-INF-009** — Bootstrap/materialization prerequisites (post-promotion
  `harpia dev setup` rematerialization; registered MCP serving new signatures) are
  recorded in this task but not in canonical contract texts; local `.opencode`
  architect copy remains pre-006 until rematerialized (reviewer-2 F-06). Pending:
  carry into permanent context at promotion handoff.

### Rejected / out-of-scope observations

- Writer rollback `recovery_paths` discarded by sanitized sign_task errors
  (reviewer-2 F-04): rejected as a defect — rollback verified complete by probe;
  optional indicator only.
- Vacuous-input resolution skip as a *safety* defect: rejected (see INF-002);
  signature breaks and additive receipt keys: task-mandated, rejected as deviations;
  `select_gates` mixed-ID filtering: operator-accepted Q6 residual.

### Disposition

Awaiting operator disposition: approve, approve with accepted residual findings
(named above), or request a corrective cycle. No finding has been corrected or
promoted automatically; any correction invalidates the recorded suite evidence and
requires a new architect-owned full-suite run in the corrective task.

Operator disposition (2026-12-10): the operator accepted the architect's proposal and
requested a corrective cycle. Accepted findings carried into the replacement task:
006-MED-001, 006-LOW-001, 006-LOW-004, 006-LOW-005, 006-LOW-006. All other findings
(006-LOW-002, 006-LOW-003, 006-LOW-007 record amendment, 006-INF-001..009) are
accepted residuals and are not corrected here. This original task is deprecated and
archived verbatim (signed header unchanged); its implementation remains in the working
tree and is corrected/reviewed only within the replacement task's scope.

Promotion closure (2026-12-10): the corrective task completed its cycle (architect
full suite on the corrected tree: 1200 passed, exit 0) and the operator approved
promotion with the recorded Informational residuals accepted. The origin
implementation is promoted as corrected through
`.harpia/tasks/past/2026-12-10-HARPIA-LOCAL-MCP-CONTRACTS-006-CORR-001.md`; this
origin record remains the deprecated predecessor.

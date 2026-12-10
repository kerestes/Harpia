---
signature_version: 2
task_id: HARPIA-LOCAL-MCP-CONTRACTS-006-CORR-001
kind: corrective
status: promoted
date: '2026-12-10'
module: mcp-contracts
objective: Correct the planner decide_stack instruction and accepted Low findings
  from the HARPIA-LOCAL-MCP-CONTRACTS-006 review
scope_summary: MED-001 planner directory removal; LOW-001 sign_task archive date/BOM/receipt-id
  sanitization; LOW-004 monkeypatch raising removal; LOW-005 architect contract harmonization;
  LOW-006 README contract sync
keywords:
- archive-naming
- corrective
- planner
- readme-sync
- sign_task
origin_task: .harpia/tasks/past/2026-12-10-HARPIA-LOCAL-MCP-CONTRACTS-006.md
replacement_task: null
accepted_findings:
- 006-low-001
- 006-low-004
- 006-low-005
- 006-low-006
- 006-med-001
result_summary: Corrected accepted findings 006-MED-001, 006-LOW-001, 006-LOW-004,
  006-LOW-005 and 006-LOW-006 from HARPIA-LOCAL-MCP-CONTRACTS-006; the origin implementation
  is promoted as corrected, with recorded accepted residuals.
verification_summary: Architect full suite .venv/bin/python -m pytest -q -> 1200 passed,
  exit 0, 404.06s on the corrected tree; reviewer approve, reviewer-2 and qa-engineer
  pass/approve with Informational residuals only; final context-reviewer handoff reviewed
  by the architect before promotion.
source_path: .harpia/tasks/past/2026-12-10-HARPIA-LOCAL-MCP-CONTRACTS-006.md
---

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-LOCAL-MCP-CONTRACTS-006
    origin_task: .harpia/tasks/past/2026-12-10-HARPIA-LOCAL-MCP-CONTRACTS-006.md
    accepted_findings:
      - 006-MED-001
      - 006-LOW-001
      - 006-LOW-004
      - 006-LOW-005
      - 006-LOW-006
```

## Status and authorization

- Status: promoted (2026-12-10, operator approval with Informational residuals accepted)
- Type: corrective
- Authorization: Operator accepted the architect's corrective proposal and
  authorized the canonical corrective cycle on 2026-12-10. The origin task was
  archived verbatim to `past/` (signed header unchanged), marked deprecated in its
  body, and recorded with this task as its replacement. Pre-check before signing:
  the origin `current.md` was archived (not overwritten), so no active `current.md`
  existed. Bootstrap: this corrective task is signed with the session's pre-existing
  pure `sign_task` header flow; the new writing contract in the working tree takes
  effect for tasks created after this implementation is promoted and rematerialized.
- Origin task: .harpia/tasks/past/2026-12-10-HARPIA-LOCAL-MCP-CONTRACTS-006.md
- Replacement task: none

## Objective

Correct only the accepted findings from the HARPIA-LOCAL-MCP-CONTRACTS-006 review:
the canonical planner's obsolete `decide_stack(directory)` instruction, the
`sign_task` predecessor-archive identity fallbacks and unbounded receipt id, the
test-isolation monkeypatch flag, the architect contract's internal friction, and the
README's stale MCP contract statements.

## Context and approved decisions

- Origin deviation report (preserved verbatim in the archived origin task):
  1 Medium (006-MED-001), 7 Low (006-LOW-001..007), 9 Informational (006-INF-001..009);
  verdicts approve/pass-with-residuals from both reviewers and all three selected
  gates; advisory `harpia_review_findings` inconclusive (`human_review_required`,
  diagnostic `review_context_unavailable` on all findings).
- Accepted into this corrective task (operator disposition 2026-12-10):
  006-MED-001, 006-LOW-001, 006-LOW-004, 006-LOW-005, 006-LOW-006.
- Accepted residuals, explicitly NOT corrected here: 006-LOW-002 (unbounded
  predecessor read, local availability), 006-LOW-003 (brittle doc-test strengthening
  beyond the new planner/README assertions), 006-LOW-007 (already record-amended),
  and 006-INF-001..009 as recorded in the origin deviation report.

## Scope and non-goals

### Included

- **006-MED-001**: `libraries/agents/planner.md:22,33` — `decide_stack` is
  project-independent (`description` only; no `directory`), while `implement_stack`
  keeps its `directory` requirement; add a contract assertion so this cannot regress
  silently.
- **006-LOW-001**: `sign_task` predecessor archive identity in
  `src/harpia/engine/use_cases/sign_task.py` — accept YAML `datetime.date`/`datetime`
  predecessor dates (validated calendar date) for archive naming; strip a leading BOM
  before front-matter delimiter detection for identity parsing only (archived bytes
  stay verbatim); receipt `previous_task_id` becomes the bounded archive-safe token
  whenever the parsed id is unsafe or overlong (safe parsed ids unchanged).
- **006-LOW-004**: remove `raising=False` from the coordination-index monkeypatch in
  `tests/test_mcp_task_signing.py` so a future rename fails loudly.
- **006-LOW-005**: harmonize `libraries/agents/architect.md` planning-step
  do-not-overwrite statement (lines 49–50 area) with the canonical-cycle
  classification/consent flow, and state that byte-identical generated content is
  determined authoritatively by the tool (mirroring that clarification only where
  the same phrasing attributes determination to the architect pre-call).
- **006-LOW-006**: sync `README.md` MCP statements (table rows and boundary prose
  around lines 537, 540, 554, 797–799) to the implemented contracts.

### Excluded

- Every non-accepted finding listed above, including any size ceiling for predecessor
  reads, payload/description polish items, and template-density changes.
- Any behavior change outside 006-LOW-001's archive-identity/receipt-id handling;
  findings persistence (007), promotion naming standardization (009), and other
  agent-contract topics (008) remain out of scope.
- `.harpia/context/**` (final context-reviewer handoff only) and the archived origin
  task file.

### Permitted files

- `libraries/agents/planner.md`, `libraries/agents/architect.md`
- `libraries/skills/task-authoring/SKILL.md`,
  `.harpia/tasks/current.template.md`,
  `templates/project/.harpia/tasks/current.template.md` (only for the 006-LOW-005
  byte-identical clarification where needed)
- `src/harpia/engine/use_cases/sign_task.py`
- `README.md`
- `tests/test_task_signing.py`, `tests/test_mcp_task_signing.py`,
  `tests/test_architect_cycle_contract.py`, `tests/test_mcp_decide_stack.py`

Prohibited: all other files, including `.harpia/context/**`, the archived origin task,
`.opencode/**`, and this `current.md` (architect-owned).

## Acceptance criteria

- [ ] 006-MED-001: no canonical planner instruction requires or includes `directory`
      for `decide_stack`; `implement_stack` keeps `directory`; contract test pins it.
- [ ] 006-LOW-001: unquoted-date and BOM predecessors archive under their parsed
      date/id; unsafe/overlong parsed ids yield receipt `previous_task_id` equal to
      the bounded archive token; safe ids and verbatim archived bytes unchanged.
- [ ] 006-LOW-004: the signing MCP tests' coordination monkeypatch uses default
      `raising` behavior and isolation still passes.
- [ ] 006-LOW-005: the architect planning section references the classification/
      consent flow instead of an absolute no-overwrite rule, and byte-identity is
      stated as tool-authoritative wherever classification is described.
- [ ] 006-LOW-006: README contains no stale claims that `decide_stack` needs a
      registered project/directory or that `sign_task` does not write files; rows
      match the implemented tool descriptions (grep evidence recorded).
- [ ] Non-accepted residuals are unchanged in behavior and remain recorded in the
      archived origin deviation report.

## Verification

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q tests/test_task_signing.py tests/test_mcp_task_signing.py tests/test_architect_cycle_contract.py tests/test_mcp_decide_stack.py
.venv/bin/python -m ruff check src/harpia/engine/use_cases/sign_task.py tests/test_task_signing.py tests/test_mcp_task_signing.py tests/test_architect_cycle_contract.py
.venv/bin/python -m mypy src/harpia/engine
git diff --check
```

Plus recorded grep evidence for the planner and README criteria. The implementer
does not run the full suite.

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — architect runs exactly once after correction
  perimeter evidence passes and before reviewers/gates launch; any later app/test
  change invalidates it and requires a rerun. This supersedes the origin task's
  1193-pass evidence for the corrected tree.

### Other checks

- Grep evidence that `planner.md` imposes no `directory` on `decide_stack` and that
  the stale README phrases are absent.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not rerun
  repository test suites unless the architect explicitly authorizes the exact command
  here. Supplemental custom tests only in isolated
  `/tmp/opencode/HARPIA-LOCAL-MCP-CONTRACTS-006-CORR-001/` workspaces.

## Optional gate selection

- Optional gates available to the selector: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `database-reviewer`, `design-reviewer`
- Ollaya gate answers: qa-engineer: yes; security-reviewer: no; mcp-specialist: no;
  database-reviewer: no; design-reviewer: no (definite, no unclear)
- Suggested gates: qa-engineer
- Operator confirmation for unclear results: not required (no unclear gates)

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: `harpia_review_findings` called once by the architect
  after consolidation (3 findings: CORR-INF-001..003; model `jev-1.14.0`). Overall
  status `human_review_required`; every finding returned status
  `human_review_required` with diagnostic `review_context_unavailable`.
  CORR-INF-001 additionally returned one alert (`CRITERION_MISMATCH`); the other two
  returned no alerts. `original_findings_preserved: true`.
- Finding-analysis limitations: advisory evidence is inconclusive, not a clearance —
  it changed no severity, corrected nothing, and bypassed no reviewer/gate. Operator
  disposition below is required.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer` and `reviewer-2` (correction scope only; initial
  reports isolated)
- Optional gates: only those returned by `select_gates` and authorized per cycle rules
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after correction, tests, and review, before promotion

## Worktree plan

Not parallelized. The origin task's uncommitted implementation remains in this working
tree; this corrective task edits only the accepted-findings scope on top of it.

## Risks and open decisions

- Any correction invalidates the origin full-suite evidence by design; the new
  architect-owned full-suite run is the promotion gate for the corrected tree.
- Archive naming remains provisional until card 009 standardizes promotion naming;
  006-LOW-001 makes predecessor-derived names faithful, not final.
- Post-promotion, rerunning `harpia dev setup` rematerializes the corrected
  planner/architect locally; the registered MCP server must serve the new signatures
  for the writing `sign_task` contract to be exercisable (recorded in origin INF-009).

## Completion evidence

- Implementer (`backend-developer`) correction perimeter, TDD red→green for
  006-LOW-001: focused pytest (4 files) → 54 passed, exit 0 (after ruff-required
  import hoist in `tests/test_task_signing.py`, refactor only); scoped ruff on
  `sign_task.py` + touched tests → all checks passed; `mypy src/harpia/engine` →
  success (16 files); `git diff --check` → exit 0. Grep evidence: planner imposes no
  `directory` on `decide_stack`; stale README phrases absent.
- Architect-owned full-suite gate on the corrected tree (exactly once, after
  perimeter evidence, before reviewers/gates):
  - Command: `.venv/bin/python -m pytest -q`
  - Result: 1200 passed in 404.06s; exit code 0; no warnings shown. This supersedes
    the origin task's 1193-pass evidence for the corrected tree.
- Limitations: deterministic fake/temporary-root evidence only; no live provider or
  native-harness runtime exercise. Application/test files frozen from this point;
  any later authorized change invalidates the suite evidence above.
- Final context-reviewer handoff: completed over `.harpia/context/**` only (5 files);
  architect reviewed the diff against code and operator decisions and accepted it
  before promotion.

## Deviation report and operator disposition

Consolidated from three isolated correction-scope reports: `reviewer` (**approve**,
no confirmed findings), `reviewer-2` (approve-with-findings, Informational only),
`qa-engineer` (pass-with-residuals, Informational only). All five accepted findings
verified satisfied; excluded residuals (origin 006-LOW-002, 006-LOW-003 beyond the new
assertions, 006-INF-001..009) confirmed behaviorally unchanged. Architect evidence:
full suite `.venv/bin/python -m pytest -q` → 1200 passed, exit 0, 404.06s on the
corrected tree (no reviewer/gate reran it).

### Critical / High / Medium / Low

None confirmed in correction scope.

### Informational

- **CORR-INF-001** — Exotic predecessor archive-identity fallbacks. Sources:
  reviewer-2 CORR-INF-001/002, reviewer CORR-001-INF-01 (rejected as deviation).
  File/line: `src/harpia/engine/use_cases/sign_task.py:123-175`. Evidence: invalid
  unquoted YAML dates (e.g. `2026-02-30`) fail `yaml.safe_load`, discarding the whole
  front matter including a safe id; double BOM and quoted datetime strings fall back
  to `unknown-*`/generation date. Impact: provisional archive filename/receipt display
  only — archived bytes verbatim, token collision-safe. Disposition: accepted
  residual, defer to card 009 naming; not a correction deviation.
- **CORR-INF-002** — Doc-contract tests remain whitespace-substring style, including
  the pre-existing dead assert. Source: reviewer-2 CORR-INF-003. File/line:
  `tests/test_architect_cycle_contract.py:33-73,89-123`. This is origin 006-LOW-003,
  explicitly excluded from this correction beyond the new planner/README assertions;
  documents manually verified coherent. Disposition: accepted residual (origin
  follow-up), non-blocking.
- **CORR-INF-003** — Archive-token boundary parametrization incomplete in repo tests.
  Source: qa-engineer QA-CORR-001. File/line: `tests/test_task_signing.py:368-385`;
  implementation `sign_task.py:177-188`. Evidence: traversal and 200-char ids are
  pinned (receipt == archive token), but the 128/129 boundary, `..` substring,
  trailing-dot and leading-non-alphanumeric shapes, and invalid string-date fallback
  are probe-verified only, not repo-pinned. Implementation logic inspected correct.
  Impact: test strength only. Disposition: accepted residual, optional follow-up
  parametrization.

### Disposition

Operator disposition (2026-12-10): approved — promote with CORR-INF-001..003 and
the origin task's accepted residuals (006-LOW-002, 006-LOW-003, 006-INF-001..009 as
recorded there) accepted and recorded. The corrective task is promoted together with
the corrected origin implementation; the origin remains in `past/` as the deprecated
record replaced by this task.

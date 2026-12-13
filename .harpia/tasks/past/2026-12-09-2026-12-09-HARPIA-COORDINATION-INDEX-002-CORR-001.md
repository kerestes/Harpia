---
signature_version: 2
task_id: 2026-12-09-HARPIA-COORDINATION-INDEX-002-CORR-001
kind: corrective
status: promoted
date: '2026-12-09'
module: src/harpia/config
objective: Correct DEV-002-001 (loader never raises on exotic corrupt YAML), DEV-002-002
  (canonicalize stored locators so alias forms are not misclassified as duplicate_copy),
  and DEV-002-003 (distinguishing tests for ancestor-climb heal, secondary write failures,
  exclusive temp).
scope_summary: Correction only for the three accepted findings of 2026-12-09-HARPIA-COORDINATION-INDEX-002
  in src/harpia/config/coordination_index.py and its tests; no model redesign, no
  wiring, no Informational findings.
keywords:
- coordination-index
- corrective
- reconciliation
origin_task: 2026-12-09-HARPIA-COORDINATION-INDEX-002
replacement_task: null
accepted_findings:
- dev-002-001
- dev-002-002
- dev-002-003
result_summary: "DEV-002-001/002/003 corrected and verified: loader never raises on\
  \ exotic corrupt YAML, stored locators canonicalized on load with NUL rejected,\
  \ distinguishing tests added. Origin coordination-index work promoted with Informational\
  \ residuals only (origin DEV-002-004\u2026011 and CORR-DEV-001\u2026008 deferrals)."
verification_summary: Architect complete suite .venv/bin/python -m pytest -q = 946
  passed exit 0 in 289.66s no warnings; implementer perimeter 76 passed with Ruff
  and mypy clean; three isolated corrective reviews found no findings above Informational;
  final context-reviewer handoff reviewed by architect before promotion.
source_path: .harpia/tasks/past/2026-12-09-2026-12-09-HARPIA-COORDINATION-INDEX-002.md
---

## Lifecycle events

```yaml
events:
  - type: previous-task-deprecated-and-archived
    task_id: 2026-12-09-HARPIA-COORDINATION-INDEX-002
    archived_at: .harpia/tasks/past/2026-12-09-HARPIA-COORDINATION-INDEX-002.md
    replacement_task: 2026-12-09-HARPIA-COORDINATION-INDEX-002-CORR-001
```

## Status and authorization

- Status: promoted corrective task. Origin task
  `2026-12-09-HARPIA-COORDINATION-INDEX-002` is archived at
  `.harpia/tasks/past/2026-12-09-HARPIA-COORDINATION-INDEX-002.md` as
  `deprecated`, with `replacement_task` pointing here and its full deviation
  report preserved. Do not rewrite its history. No promotion of the origin
  task occurred.
- Type: corrective
- Authorization: Operator (2026-12-09), after receiving the complete
  consolidated report for DEV-002-001…011, requested a punctual, delimited
  task and launch of the canonical development cycle ("pode escrever uma task
  bem pontual e delimitada e lancar o ciclo de dev canonico"). This authorizes
  only the three accepted findings below.
- Origin task: `2026-12-09-HARPIA-COORDINATION-INDEX-002`
- Replacement task: none

## Objective

Correct only the three accepted consolidated findings from the origin review
(DEV-002-001 Medium, DEV-002-002 Medium, DEV-002-003 Low) in
`src/harpia/config/coordination_index.py` and its tests, leaving every other
origin behavior, contract, and accepted residual unchanged.

## Context and approved decisions

- Origin evidence (preserved in the archived task): implementer perimeter
  62 passed; architect full suite `.venv/bin/python -m pytest -q` → 932 passed
  exit 0 before review; isolated `reviewer`/`reviewer-2`/`design-reviewer`
  reports consolidated as DEV-002-001…011 (0 Critical/High); advisory
  `harpia_review_findings` returned `human_review_required` with
  `review_context_unavailable` on all findings (recorded limitation, not used
  as review evidence).
- Canonicalization decision for DEV-002-002 (this task's bounded choice, from
  the reviewers' proposed solutions, keeping the origin contract): stored
  locators are canonicalized **on load** to the resolved absolute root string,
  so one physical root has exactly one in-memory locator form everywhere the
  already/heal/duplicate decisions compare it. Module-written locators are
  already canonical, so generated indexes are unaffected.

## Accepted findings (complete correction scope)

### DEV-002-001 (Medium) — Loader must never raise on exotic corrupt YAML

- `load_coordination_index` catches only `yaml.YAMLError` around
  `yaml.safe_load` (`coordination_index.py:239-244`) and only
  `ValidationError` around `model_validate` (`:256-261`). Reviewer probes
  raised `RecursionError` (2000-deep nested `families:` flow lists) and
  `ValueError` (5000-digit `schema_version`; Python int-string conversion
  limit), breaching the origin never-raise contract; registration inherits the
  raise via the loader call.
- Correction: also catch `ValueError` and `RecursionError` around both the YAML
  parse and `model_validate`, mapping to `unavailable` / `index_corrupt`
  (zero writes, file preserved). No other load classification changes.

### DEV-002-002 (Medium) — Canonicalize stored locators; reject NUL

- The locator validator (`:80-86`) accepts any non-blank absolute string;
  same-locator detection (`:337`) compares raw strings while the duplicate
  probe (`:279-293`) compares resolved paths. Trailing-slash, `/./`,
  `//`-prefixed, and symlink-alias forms of the same physical root (including a
  symlink left at the old path after `mv old new; ln -s new old`) load `ok`
  and are then misclassified as `duplicate_copy`, never canonicalizing; a
  NUL-containing locator also loads `ok`.
- Correction: in the locator validator, reject values containing NUL, strip as
  today, require absolute, then canonicalize with
  `Path(...).resolve(strict=False)` (converting `OSError`/`RuntimeError` —
  e.g. symlink loops — into validation errors) and store/return the resolved
  string. Generated canonical indexes must round-trip byte-identically (no
  rewrite on load; canonicalization is in-memory until any legitimate write).

### DEV-002-003 (Low) — Distinguishing tests for the untested guards/branches

- Add focused tests (implementation already probed correct by reviewers):
  1. ancestor-climb heal: handcrafted index whose locator is a **subdirectory**
     of the valid instance root (same `instance_id`) heals to the root locator
     (pins the `resolved.directory == indexed_root` guard);
  2. replace-failure on the **heal** branch and on the **name-change** branch
     returns `coordination_unavailable`/`index_write_failed` with the original
     preserved and no temp left;
  3. heal also updates the `family_name` snapshot (heal+rename);
  4. exclusive temp distinguished from a predictable temp: pre-plant a
     colliding candidate regular file and a symlinked candidate (deterministic
     via monkeypatched `uuid.uuid4` naming), assert the write succeeds via a
     different temp and the pre-planted files/targets are untouched.

## Scope and non-goals

### Included

- The three corrections above, in `coordination_index.py` only plus tests.
- Regression tests listed under DEV-002-001/002/003.

### Excluded (explicit non-goals)

- DEV-002-004…011 (Informational): accepted residuals/deferrals recorded in
  the archived origin report — no `coordination_state_for` semantic change, no
  forged-`LocalInstance` hardening, no diagnostic-code reclassification, no
  YAML dump formatting change, no diverging-values in conflict results, no
  empty-structure/textual-int rule change, no index-symlink policy change, no
  locking/durability change. Do not implement them here.
- No index model redesign (fields, invariants, outcomes unchanged), no
  `paths.py` change, no legacy-registry or consumer wiring (cards 003/006),
  no behavior change for canonical generated indexes.
- No second corrective cycle is authorized by this task.

## Permitted files

- `src/harpia/config/coordination_index.py`
- `tests/test_coordination_index.py`

Everything else is prohibited, including `paths.py`, `project_registry.py`,
`project_origin.py`, engine/CLI/MCP, other tests, the archived origin task,
future cards, and context documents. This task file is architect-owned.

## Acceptance criteria

- [ ] Deep-nesting YAML and oversized-integer `schema_version` inputs load as
      `unavailable`/`index_corrupt` (never raise), register returns
      `coordination_unavailable` with zero writes, file preserved; regression
      tests pin both shapes.
- [ ] Stored locators with trailing slash, dot segments, `//` prefix, or
      symlink-alias form of the same physical root load canonicalized and
      re-register as `already_registered` (not `duplicate_copy`); the
      move-plus-symlink-at-old-path case is not reported as a duplicate copy;
      a NUL-containing locator is rejected on load as corrupt.
- [ ] Canonical module-generated indexes are unaffected: existing idempotence,
      heal, duplicate, conflict, and serialized-bytes tests still pass
      unchanged in outcome.
- [ ] New distinguishing tests pass: ancestor-climb different-root heal,
      heal+rename snapshot update, replace-failure on heal and name-change
      branches, exclusive-temp collision/symlink pre-plant cases.
- [ ] No behavior outside DEV-002-001/002/003 changes: all other origin tests
      pass unmodified in expectation.

## Verification

### Implementer task-perimeter tests

- `.venv/bin/python -m pytest -q tests/test_project_registry.py tests/test_coordination_index.py tests/test_project_origin.py`
  — origin regression (legacy registry + origin unchanged) plus all
  coordination behavior incl. the new corrections. Expected: all pass. The
  implementer does **not** run the complete repository suite.

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — architect runs the complete suite exactly
  once after the implementer's perimeter evidence passes and before launching
  reviewers/gates; records exact command, exit code, warnings, and duration.
  (Origin-task evidence is invalidated by these changes and is not reused.)

### Other checks

- `.venv/bin/python -m ruff check src/harpia/config tests/test_coordination_index.py`
- `.venv/bin/python -m mypy src/harpia/config`
- `git diff --check` (architect, final diff)

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect explicitly authorizes the
  exact command in this task.
- Supplemental probes only in isolated
  `/tmp/opencode/2026-12-09-HARPIA-COORDINATION-INDEX-002-CORR-001/`.
- Any later application/test change invalidates the suite evidence and
  requires an architect rerun before promotion.

## Optional gate selection

- Selector: Harpia MCP `select_gates`, called by the architect after this
  signed task was written, with available registered optional gate IDs
  `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`,
  `design-reviewer` and the repository directory.
- Result: `selected` (definite; no `pending`, no `unclear`).
- Ollaya gate answers: `qa-engineer: yes`, `security-reviewer: no`,
  `mcp-specialist: no`, `database-reviewer: no`, `design-reviewer: no`.
- Suggested gates: `qa-engineer` only.
- Operator confirmation for unclear results: not required (no unclear gates);
  launch proceeds with only the `yes` gate(s) without another confirmation.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: Harpia MCP `harpia_review_findings` called by the
  architect after consolidation with all 8 structured findings
  (CORR-DEV-001…008) and the repository directory. Top-level status:
  `human_review_required`; per-finding status: all 8
  `human_review_required` (positions 0–7, originals preserved); alerts:
  CORR-DEV-003 `CRITERION_MISMATCH`, CORR-DEV-004
  `SCOPE_CLAIM_INCONSISTENCY` + `CRITERION_MISMATCH`, CORR-DEV-005
  `CRITERION_MISMATCH`, CORR-DEV-008 `SCOPE_CLAIM_INCONSISTENCY`, none on
  CORR-DEV-001/002/006/007; diagnostics: `review_context_unavailable` for
  every finding (model `jev-1.14.0`). Advisory only: corrected nothing,
  changed no severity, bypassed no reviewer/gate, created no task, promotes
  nothing.
- Finding-analysis limitations: `review_context_unavailable` on every finding
  (reachability mostly `evidence_missing`/`unreachable`); recorded as a
  limitation — disposition remains with the operator on the consolidated
  reviewer/QA evidence, not on this advisory result.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer` (delegate only if verified available and
  authorized in this project/harness at launch; otherwise report limitation)
- Independent reviewers: `reviewer`, `reviewer-2` (isolated initial reports;
  review only the correction scope against the archived origin report)
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `database-reviewer`, `design-reviewer`
- Ollaya gate answers: `qa-engineer: yes`, `security-reviewer: no`,
  `mcp-specialist: no`, `database-reviewer: no`, `design-reviewer: no`
- Suggested gates: `qa-engineer` only (definite result; no confirmation required)
- Operator confirmation for unclear results: not required (no unclear gates)
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion; may edit only `.harpia/context/**`.

## Worktree plan

Not parallelized. Single correction task chained to its archived origin. No
worktree/branch creation is authorized by this task.

## Risks and open decisions

- Residuals deliberately unchanged: DEV-002-004…011 (see Excluded) and the
  origin's accepted best-effort limitations (no locking, manual recovery).
- No unresolved operator decisions remain for this correction scope. Test
  mechanics for deterministic temp-collision setup are implementer detail
  locked by the new tests.

## Completion evidence

- Origin facts: archived deprecated task with full report preserved;
  origin architect suite (932 passed) predates these corrections and does not
  count as this task's evidence.
- Implementer (`backend-developer`) perimeter evidence: TDD RED (new tests:
  8 failed for the correct reasons — `RecursionError`/`ValueError` escaping
  the loader, non-canonical locators uncanonicalized, NUL locator loading
  `ok`; 6 DEV-002-003 pins passed pre-change), GREEN (14 passed), refactor
  (test-name E501 only), final perimeter
  `.venv/bin/python -m pytest -q tests/test_project_registry.py
  tests/test_coordination_index.py tests/test_project_origin.py` → 76 passed,
  exit 0, no warnings. Ruff all checks passed; mypy success (8 source files);
  `git diff --check` exit 0. Only the two permitted files edited; excluded
  DEV-002-004…011 untouched. Full suite not run by implementer.
- Architect full-suite hard gate (exactly once, before review):
  `.venv/bin/python -m pytest -q` (timed with `/usr/bin/time`) → **946 passed
  in 289.66s** (wall 290.90s), exit 0, no warnings in output. (932 origin
  tests + 14 new corrective items.)
- Application/test files are frozen after this passing suite. Any later
  authorized change invalidates this evidence and requires an architect rerun.
- Reviews: `reviewer`, `reviewer-2`, and `qa-engineer` (selected gate)
  independently found DEV-002-001/002/003 resolved with no findings above
  Informational (consolidated as CORR-DEV-001…008, all accept/defer);
  advisory `harpia_review_findings` returned `human_review_required` /
  `review_context_unavailable` (limitation recorded, not used as evidence).
- Final context-reviewer handoff: updated only `.harpia/context/**`
  (`current_state.md`, `modules.md`, `architecture.md`, `decisions.md`) to
  record the implemented-but-unwired coordination-index primitives, durable
  limitations (no locking, manual recovery, presence-only derived state),
  and corrected future-work boundary; `index.md`, `observability.md`, and the
  temporary `architectural_migration.md` intentionally unchanged. Architect
  reviewed the context diff (68 insertions, 19 deletions across 4 files;
  `git diff --check` exit 0) and accepted it before promotion. Sequencing
  note: `architectural_migration.md` sequence item 2's legacy-migration-read
  wording remains superseded by this cycle's no-V1 operator override
  (recorded in the archived origin task) and is to be reconciled before card
  003 relies on it / at card-011 transfer.
- Promotion (2026-12-09): operator approved; this corrective task is archived
  at `.harpia/tasks/past/2026-12-09-HARPIA-COORDINATION-INDEX-002-CORR-001.md`
  with `status: promoted`. The origin task remains archived `deprecated` at
  `.harpia/tasks/past/2026-12-09-HARPIA-COORDINATION-INDEX-002.md`. Changes are
  left uncommitted in the working tree (no commit/push was requested); skipped
  validation: none beyond the recorded limitations (no live install, network,
  or real user-data index exercised; reviewer model families not exposed).

## Deviation report and operator disposition

Consolidated by the architect from the three isolated initial reports
(`reviewer`, `reviewer-2`, `qa-engineer`); no report was shared before its own
completion. **Consensus: DEV-002-001, DEV-002-002, and DEV-002-003 are
correctly resolved; DEV-002-004…011 remain untouched. No Critical, High,
Medium, or Low findings.** Model-family limitation: harness does not expose
distinct reviewer model families; no cross-family diversity claimed.

### Informational (all non-blocking, accept/defer)

#### CORR-DEV-001 — `model_validate` never-raise handler not isolated by a repo test

- Sources: `qa-engineer` QA-CORR-INF-001
- File/line: `coordination_index.py:262-267`; `tests/test_coordination_index.py:773-814`
- Criterion: DEV-002-001 acceptance is satisfied behaviorally (both pinned
  shapes load `index_corrupt` without raising); relates to the correction text
  requiring catches around both parse and validate.
- Evidence: oversized-int test proves failure at the parse handler; deep-nesting
  test does not isolate which handler fires; supplemental probes (recursive
  alias, deep mapping, surrogate locator; reviewer: 82+20 shapes, zero raises)
  all returned `index_corrupt`.
- Impact: evidence gap only — regressing the validate tuple alone could pass
  the current suite if a reaching shape exists.
- Disposition: accept/defer.

#### CORR-DEV-002 — Exclusive-temp tests coupled to uuid naming; blind to fixed-name mutants

- Sources: `qa-engineer` QA-CORR-INF-002; `reviewer` INF-07; `reviewer-2`
  CORR2-INFO-002 (mutation-probed)
- File/line: `tests/test_coordination_index.py:1027-1084`;
  `coordination_index.py:452-463`
- Evidence: tests plant the exact uuid-derived candidate names. Mutation
  probes: removing `O_EXCL` or truncating open fails both tests (caught);
  a fixed-name `.coordination-index.{pid}.tmp` truncating mutant or a
  predictable `{pid}-{counter}` mutant passes both (alive); removing
  `O_NOFOLLOW` alone passes (redundant with `O_EXCL` on Linux for existing
  symlink final components). Implementation itself is correct
  (`O_CREAT|O_EXCL|O_NOFOLLOW`, pid+counter+uuid4, retry).
- Impact: regression risk only for a wholesale temp-naming redesign.
- Disposition: accept/defer; strengthen if temp naming ever changes.

#### CORR-DEV-003 — NUL-containing `path` argument still raises `ValueError` (out of contract)

- Source: `reviewer` INF-01
- File/line: `coordination_index.py:218-225`
- Evidence: `load_coordination_index(Path("/tmp/x\x00y.yml"))` raises
  `ValueError` from `os.lstat` (only `FileNotFoundError`/`OSError` caught).
- Impact: theoretical — NUL paths are unrepresentable on the filesystem and
  unreachable via `coordination_index_path()`; no corrective criterion breached.
- Disposition: accept/defer.

#### CORR-DEV-004 — Memory-exhaustion YAML shapes not covered (theoretical, unconfirmed)

- Source: `reviewer` INF-02
- File/line: `coordination_index.py:239,247,264`
- Evidence: 9⁵ anchor expansion correctly maps to `index_corrupt`;
  exhausting-scale expansion deliberately not probed (would resource-exhaust).
- Impact: theoretical; requires a same-user crafted multi-GB/expanding file.
  A file-size bound would be a future consumer-wiring decision.
- Disposition: accept.

#### CORR-DEV-005 — Hex oversized `schema_version` classifies as unsupported, decimal as corrupt

- Source: `reviewer` INF-03
- File/line: `coordination_index.py:257-260`
- Evidence: `0x`+5000 hex digits → `unsupported_schema_version` (value parses;
  power-of-2 bases exempt from int limit), vs decimal 5000 digits →
  `index_corrupt`. Safety outcome identical (unavailable, preserved, zero
  writes); under origin DEV-002-006's accepted diagnostic ambiguity.
- Disposition: accept.

#### CORR-DEV-006 — Canonicalization incomplete under permission-denied ancestor, safe heal outcome

- Source: `reviewer` INF-04
- File/line: `coordination_index.py:88-91`
- Evidence: alias symlink inside a `chmod 000` directory loads `ok` with the
  locator still lexical; registering the real project yields `locator_healed`
  (no raise, no false duplicate).
- Impact: benign — worst case is a correct-direction heal rewrite
  (`resolve(strict=False)` tolerates `EACCES` lexically).
- Disposition: accept.

#### CORR-DEV-007 — Alias resolution follows current symlink targets (repoint/retarget flips)

- Sources: `reviewer` INF-05; `reviewer-2` CORR2-INFO-001
- File/line: `coordination_index.py:80-92,285-299,343-359`
- Evidence: (a) handcrafted stored `link/project` retargeted to a live copy →
  registering the moved original reports `duplicate_copy` (probe legitimately
  finds identity live at the resolved old locator); (b) with index storing
  alias `A→root1` (`already_registered`, file unchanged), repointing `A→root2`
  between loads flips which registration is `already_registered` vs
  `duplicate_copy` with no index write — inherent to the approved
  "canonicalize in memory, no rewrite on load" decision; a legitimate write
  freezes canonical form. Genuine-copy protection intact whenever targets are
  stable. Same-user boundary, best-effort; no data loss.
- Disposition: accept consistent with the approved decision; note for card-003
  consumer wiring. Freezing canonical form on `already_registered` would
  contradict the recorded no-rewrite decision and need a new operator decision.

#### CORR-DEV-008 — DEV-002-005 boundary confirmed unchanged (scope evidence)

- Source: `reviewer` INF-06
- File/line: `coordination_index.py:343,369-373`
- Evidence: forged relative-directory `LocalInstance` still raises
  `ValidationError`; forged alias-absolute yields `duplicate_copy`. Supported
  `resolve_local_instance` callers canonicalize upstream; DEV-002-005 is an
  explicit exclusion.
- Disposition: accept per exclusion (scope-preservation evidence).

### Satisfied criteria (consensus of all three reports)

1. DEV-002-001 never-raise: satisfied — catches at `:247`/`:264`; reviewer-2
   probed 102 exotic shapes plus reviewer/QA supplemental shapes, zero raises,
   all preserved with zero writes.
2. DEV-002-002 canonicalization: satisfied — validator order
   NUL→strip→absolute→resolve(`strict=False`) with `OSError`/`RuntimeError`→
   validation error; alias forms re-register `already_registered`; move+symlink
   not a duplicate; symlink loops corrupt without raising; canonical generated
   indexes round-trip/idempotent unchanged.
3. DEV-002-003 distinguishing tests: satisfied as written — mutation probes
   confirm ancestor-guard removal, heal/name-change write-failure mishandling,
   and heal snapshot-update removal each fail their new tests; exclusive-temp
   loss of `O_EXCL` caught (fixed-name mutant blindness is CORR-DEV-002).
4. Scope discipline: satisfied — DEV-002-004…011 spot-checked unchanged;
   whitelist honored (tracked diff remains only the origin `paths.py` helper;
   corrective delta attested by content inspection + recorded evidence, as
   origin files are untracked); no suite rerun by any reviewer/gate.

### Operator disposition

Operator disposition (2026-12-09): **approved** ("pode aprovar") after the
complete consolidated corrective report. Approval covers promotion of the
origin-plus-correction work (origin `2026-12-09-HARPIA-COORDINATION-INDEX-002`
remains archived `deprecated`; this corrective task is the promoted
replacement) subject to the final context-reviewer handoff and architect
review of its context diff. CORR-DEV-001…008 Informational observations are
accepted/deferred exactly as dispositioned above; no further correction is
authorized or required. Promotion proceeds only with this recorded evidence
and disposition.

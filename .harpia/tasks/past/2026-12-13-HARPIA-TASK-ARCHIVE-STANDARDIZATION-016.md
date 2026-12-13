---
signature_version: 2
task_id: HARPIA-TASK-ARCHIVE-STANDARDIZATION-016
kind: governance
status: promoted
date: '2026-12-13'
module: task-archive
objective: Standardize every archived task record to canonical past filename and strict
  v2 header format
scope_summary: One-off deterministic migration of .harpia/tasks/past/*.md except README,
  preserving every body byte-for-byte; headers derived from existing header/body/filename/git
  facts only, no invented findings; operator waived dry-run approval
keywords:
- archive
- migration
- past-tasks
- standardization
- v2
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Standardized all 152 archived task records (excluding README) to canonical
  <date>-<task_id>.md filenames and strict-v2 headers with every body preserved byte-for-byte;
  search eligibility rose from 78 to 152 (README the only skip). Architect manually
  remapped dangling past-path header references (27 renamed-file references, 29 unique-successor
  placeholders, 6 source_path values). Operator approved promotion accepting the one-off
  script robustness findings and SR1-002 as residuals and ratifying SR1-001's generalized
  successor proof.
verification_summary: 'Implementer perimeter 181 passed. Architect hard gate: pytest
  1450 passed exit 0 in 665.64s onCompleted rerun (first attempt interrupted with
  no result), ruff check src/harpia tests clean, mypy src clean, git diff --check
  clean; post-manual-adjustment focused perimeter 181 passed and script verify 152/152
  with strict-v2 validation 152/152. Initial review: 8 findings (SFS-001 Medium, five
  Low, two Informational) about the temporary migration script plus SR1-001/SR1-002
  accepted/ratified by operator; reviewer-2 clean. Final-state reviewer pass: both
  reviewers passed all checks on the committed state; reviewer''s intended SR2-001
  (6 dangling source_path values) was corrected manually before promotion, its divergent
  resubmission rejection disclosed. Advisory human_review_required/review_context_unavailable
  recorded as limitation. Final context-reviewer handoff: no context update warranted,
  diff validated (context tree clean).'
source_path: null
---

# Task HARPIA-TASK-ARCHIVE-STANDARDIZATION-016: standardize archived task records

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-13"
    authorized_by: operator
    scope: "Pre-apply dry-run mapping approval gate for the past-archive standardization migration"
    skipped_stages:
      - dry-run-approval
    reason: "Operator approved proceeding without a dry-run review, conditioned on every task body remaining byte-identical; script-internal preflight/abort checks still required"
```

## Status and authorization

- Status: active
- Type: governance
- Authorization: operator request on 2026-12-13 to standardize all past tasks
  to the correct format (sign-and-rename or manual), without inventing
  findings; then explicit approval to proceed without a dry-run, conditioned
  on task bodies not changing. This expressly overrides for this migration
  the recorded preserve-v1/no-hand-edit-past practice: the rewrite is a
  single scripted, reviewed migration with body-byte proof, recorded here.
- Origin task: none

## Objective

Every task record directly under `.harpia/tasks/past/` (except `README.md`)
ends in canonical form: filename `<header-date>-<task_id>.md` and a strict
version-2 serialized header with all v2 fields present, while the body of
every file stays byte-identical to its pre-migration body.

## Context and approved decisions

- Inventory at authoring (clean committed tree on branch
  fix/integrative-review-015-corr-001): 153 `past/*.md` files including
  README; 95 finalized v2, 4 non-finalized v2, 2 v1, 51 task files with no
  top front matter (metadata may exist in an embedded Signature metadata
  block, title/status lines, filename, and git history). Findings bundles:
  7 directories under `past/findings/`, already task_id-keyed.
- Canonical shape is the signing core's (`src/harpia/tasks/signing.py`):
  TaskSignature fields in serialized order via `serialize_header`;
  result/verification summaries are both present or both null;
  valid statuses are the TaskStatus literals.
- `sign_task` per old task is NOT the mechanism: it would mint today's date
  and destroy original dates. Dates are preserved from existing facts.

## Scope and non-goals

### Included

- One-off deterministic migration script at
  `/tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py`
  with a no-write preflight mode and an apply mode. Preflight aborts with
  zero writes if any file is unresolved or any destination collides.
- Header derivation precedence per file: (1) existing top front matter;
  (2) embedded `## Signature metadata` YAML block in the body;
  (3) body facts (`# Task:` title as objective source, `- Status:` line,
  `## Objective`-style sections); (4) filename (date prefix if present,
  slug); (5) git history first-commit date for undated filenames only.
- task_id derivation: existing value verbatim if present; otherwise filename
  slug uppercased/hyphenated, `HARPIA-` prefixed when absent, safe-component
  checked (<=128 chars); abort list instead of guessing on any unsafe shape.
- Status mapping: valid TaskStatus values preserved; `authorized` ->
  `active`; `active` -> `deprecated` only when the same file/record proves a
  successor (replacement_task field, embedded lineage, or a -CORR-001 file
  whose origin_task is this task), otherwise preserved as-is and reported in
  the completion counts. Summaries: preserved when present; both null when
  absent (never synthesized prose). Scope/objective: preserved when present;
  otherwise deterministic extraction from title/first objective paragraph.
  Keywords/lineage/accepted_findings: preserved when present, else empty/null.
  Kind: preserved when valid; else corrective when filename/body proves a
  correction, else standard. Module: preserved when present, else
  `legacy-archive`.
- Renames to `<date>-<task_id>.md` using the header date/task_id. Bodies:
  for files with top front matter, every byte after the closing `---`
  delimiter; for files without, the entire original text. Verified by
  SHA-256 per file before/after inside the script.

### Excluded

- `README.md` and everything under `past/findings/` (untouched).
- Any body text change of any kind; any invented finding, summary, lineage,
  or date; any use of today's date for migrated records.
- Repository code changes (no new permanent CLI/script in src), test
  changes, context changes by the implementer (final context-reviewer may
  update references at handoff), and git history rewriting.

## Permitted files

- `.harpia/tasks/past/*.md` — rename and/or header replacement only, README.md excluded
- `/tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/` — migration script and reports
- This task record (architect appends only)

Anything else needed: STOP and report exact path/line to the architect.

## Acceptance criteria

- [ ] Every `past/*.md` except README matches `<YYYY-MM-DD>-<task_id>.md`
      with date/task_id equal to its header values.
- [ ] Every such file's header is strict-v2 valid per the signing core
      (all v2 fields present in serialized order; summaries both or neither;
      valid kind/status; header <=4096 bytes; safe task_id).
- [ ] Per-file body SHA-256 identical before/after (script-asserted); file
      count unchanged (excluding README); findings bundles untouched.
- [ ] No destination collisions; script preflight aborted cleanly rather
      than partially applying if any file was unresolved.
- [ ] Completion evidence lists counts by prior shape (v2 finalized,
      v2 non-finalized, v1, no-front-matter) and every status mapping applied.
- [ ] Repository code/tests unchanged by the implementer; only past/*.md
      renames/headers plus this task record differ.

## Verification

### Implementer task-perimeter tests

- Script preflight (no writes), then apply, then script postflight asserting
  filename/header/body-hash invariants for every file.
- `.venv/bin/python -m pytest -q tests/test_search_past_tasks.py tests/test_mcp_search_past_tasks.py tests/test_task_archive.py tests/test_mcp_promote_task.py tests/test_task_signing.py tests/test_mcp_task_signing.py`
- Implementer does NOT run the complete repository suite.

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` exactly once after implementer evidence.
- `.venv/bin/python -m ruff check src/harpia tests`
- `.venv/bin/python -m mypy src`
- `git diff --check` (rename/header-aware reading of the diff)

### Post-suite boundary

- Frozen after architect pass; any later data/code change requires a fresh
  architect full-suite run before promotion.

## Optional gate selection

- Ollaya gate answers: filesystem-reviewer yes; security-reviewer yes; all
  other eleven canonical IDs no. Unclear: none; confirmation not required.
- Suggested gates: filesystem-reviewer, security-reviewer.

## Finding analysis

- Status: human_review_required (advisory limitation recorded).
- Advisory (content shape) returned five-dimension results for all 8
  findings, every one human_review_required with diagnostic
  review_context_unavailable and no alerts; advisory changes nothing.
- Participant-stored System One: SFS-002 consistent/no_suspicion_detected;
  all other findings human_review_required. Presented separately from
  severity.
- Automatic correction: false. Automatic promotion: false.

## Agents, reviewers, and context

- Implementer: backend-developer
- Independent reviewers: reviewer and reviewer-2 (isolated initial reports)
- Context reviewer: final handoff before promotion (context/** only; update
  any permanent-context references to renamed past files if they exist)

## Worktree plan

Not parallelized; single instance, current branch
fix/integrative-review-015-corr-001 at the committed cycle state.

## Risks and open decisions

- Derivation ambiguity in the 51 no-front-matter files: script must abort
  unresolved cases with zero writes and report them; operator condition is
  body preservation, and guessing is not authorized.
- Renames may leave historical references pointing at old filenames;
  historical task records are not rewritten; permanent-context references
  are the context-reviewer's handoff concern.
- Search corpus grows as previously skipped records become strict-v2
  eligible (active-status ones included if preserved); counts reported.

## Completion evidence

- Pre-migration inventory recorded above (153 files incl. README).
- sign_task receipt: outcome created, header_sha256
  a8545a1bb22c6278e01fea472084fe4a9352dfae4f574d215a37d9daca8811ce,
  coordination registered (best-effort identity-only); current.md was absent
  before signing; branch fix/integrative-review-015-corr-001 clean.
- Implementer: script preflight/apply/verify at
  `/tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py`;
  152 task files standardized (52 renames), README and past/findings/*
  untouched, body SHA-256 asserted per file in-script and architect
  independently re-ran verify (152/152, failures [], past_search eligible
  152/skipped 1 README). Focused perimeter pytest: 181 passed.
- Architect hard gate: first full-suite attempt was interrupted by the
  operator with no result; rerun completed: `.venv/bin/python -m pytest -q`
  -> 1450 passed in 665.64s exit 0; ruff check src/harpia tests clean;
  mypy src clean (99 files); git diff --check exit 0. Past data and script
  frozen from here.
- Reviewer models reused within this session: reviewer requested
  mimo/mimo-V2.6-pro launched as catalog mimo/mimo-v2.6-pro; reviewer-2
  openai/gpt-5.6-luna; distinct/installation; attested unattested unless
  harness returns metadata.
- Architect manual final adjustment (2026-12-13, operator-authorized):
  header-only origin_task/replacement_task path references that still named
  pre-migration past filenames were remapped to the canonical renamed paths
  (27 dangling past-path references fixed; 76 header lines re-emitted in
  total, values otherwise unchanged). Bodies untouched. Post-adjustment
  verification: script verify 152/152 failures [], strict-v2 validation
  152/152, dangling past-path references 0, focused past/search/signing
  perimeter 181 passed. Remaining non-past historical references (old
  future/ paths, one missing successor task_id, current.md placeholders)
  predate this migration and were preserved verbatim.
- Architect context/reference pass (2026-12-13, operator-directed, final
  committed state only): maintained areas (.harpia/context, docs, src,
  tests, libraries) contain zero mentions of pre-migration past filenames.
  Header-only manual fix #2: 29 `replacement_task` placeholders
  (`.harpia/tasks/current.md`, incl. one suffixed variant) whose unique
  successor is proven by that successor's own origin_task were remapped to
  the successor's canonical past path. Remaining placeholders: 6 with no
  unique successor proof (preserved verbatim). Post-fix verification:
  strict-v2 152/152, filename/header agreement 152/152, past-path dangling
  references 0, script verify failures [], focused perimeter 181 passed.
  Final-pass reviewers are instructed to judge only the committed final
  state, not the intermediate migration script/algorithm.
- Final reviewer pass (operator-directed, final committed state only):
  reviewer-2 clean on all four checks, no submission. Reviewer passed all
  four checks but its one intended new finding SR2-001 (Low) could not be
  persisted (first-submission-wins rejection of a divergent second batch,
  disclosed by the session). SR2-001 identified 6 header `source_path`
  values naming pre-migration past filenames; architect manually remapped
  exactly those 6 header values to canonical paths (bodies untouched).
  Post-fix: strict-v2 152/152, dangling past-path references across
  origin_task/replacement_task/source_path = 0, focused perimeter 181
  passed. Remaining known historical pointers (8 old future/ paths, 6
  current.md placeholders without unique successor, 1 embedded-record
  replacement task_id) unchanged and documented above.

## Deviation report and operator disposition

Consolidated from resume_findings (present: reviewer, filesystem-reviewer,
security-reviewer; 8 findings). reviewer-2 completed clean with zero
findings and no persisted submission. Migration facts independently
confirmed by all: 152/152 bodies byte-identical to git HEAD, filename/header
agreement 152/152, README and past/findings untouched, search eligibility
152 eligible / 1 skipped (README). No Critical/High.

### Medium

- SFS-001 (filesystem-reviewer; overlaps SSEC-002) — One-off script staging
  uses predictable `.standardize-<pid>-<index>.tmp` via write_bytes, which
  follows a pre-planted symlink and can overwrite a file outside past/ and
  replace the destination with that symlink. Prerequisites: write access to
  past/ + PID prediction. Delivered tree: zero symlinks, no observed damage.
  Proportional fix only if the script is ever reused (mkstemp O_EXCL).

### Low

- SR1-001 (reviewer) — `active -> deprecated` for
  HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001 rests on its -CORR-002 successor's
  origin_task, outside the enumerated proof forms (other 3 cases compliant).
  Internally consistent; disposition should ratify the generalized
  successor-proof reading or revert this single record.
- SFS-002 / SSEC-002 (filesystem + security, overlap) — Script glob/reads
  *.md and the past chain without lstat regular-file/symlink checks:
  directories crash preflight with a traceback instead of a clean unresolved
  abort; symlinked sources are read from outside past/. Delivered tree clean.
- SFS-003 / SSEC-003 (filesystem Informational-equivalent overlap; filed
  Low + Informational) — Apply phase is per-file atomic but not
  transactional: mid-apply failure can leave a mixed old/new tree with
  duplicates, sources not rehashed at the write boundary, no rollback
  journal/fsync. Delivered run completed cleanly; bodies remain in git HEAD.
- SSEC-001 (security-reviewer) — Hostile legacy YAML (oversized int, deep
  nesting, non-UTF-8 header, anchor expansion, duplicate keys) can crash or
  exhaust the script before its structured zero-write abort; failures are
  pre-write, no code execution observed, actual corpus clean (max header
  2418 bytes).

### Informational

- SR1-002 (reviewer) — Forced signing-core normalizations: fallback keywords
  derived from objective+scope where the task rule said empty/null (empty is
  unachievable under strict-v2 validity), and accepted_findings case-folded
  in headers (original casing preserved in bodies). No findings, summaries,
  or dates invented. This paragraph records the forced normalizations for
  disposition, as the finding's potential solution requests.

Full evidence/cause/impact/solution per finding:
`.harpia/tasks/findings/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/`.

### Operator disposition

Operator disposition on 2026-12-13: approve and promote. The one-off script
robustness findings (SFS-001/002/003, SSEC-001/002/003) are accepted
residuals — the script is a temporary migration artifact, not committed
application code, and must be hardened before any reuse. SR1-002 forced
normalizations are accepted. SR1-001's generalized successor-proof reading
is ratified: HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001 remains deprecated with
replacement_task pointing to its CORR-002 successor. SR2-001 was corrected
manually before this disposition (6 source_path references remapped).

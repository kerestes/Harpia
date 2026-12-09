---
signature_version: 2
task_id: 2026-12-09-HARPIA-COORDINATION-INDEX-002
kind: standard
status: deprecated
date: '2026-12-09'
module: src/harpia/config
objective: Add a best-effort schema-v2 central coordination index with registration,
  reconciliation, conflict freeze, and derived pending state, without V1 retrocompatibility.
scope_summary: New narrow coordination module under src/harpia/config, durable path
  helper in paths.py, and focused tests; no init/dev_setup/MCP wiring and no legacy
  V1 read or migration.
keywords:
- best-effort
- coordination-index
- reconciliation
origin_task: null
replacement_task: 2026-12-09-HARPIA-COORDINATION-INDEX-002-CORR-001
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/future/mcp_functions/002-best-effort-central-coordination-index.md
---

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: active
- Type: standard
- Authorization: Operator approved the card-002 implementation proposal, then
  said "entao pode seguir para o ciclo canonico" on 2026-12-09. This authorizes
  only this task's scope below.
- Origin task: `.harpia/tasks/future/mcp_functions/002-best-effort-central-coordination-index.md`
- Replacement task: none

## Objective

Add a minimal, strict schema-version-2 central coordination index in the Kernel
that records family/instance relationships and current locators from validated
local identity (`resolve_local_instance`, card 001) — best-effort and
reconstructible, never an authorization gate — without any V1 retrocompatibility.

Observable outcomes: a new durable user-data index (outside the disposable
managed root) with safe registration/reconciliation primitives; explicit
`pending`/unavailable coordination derivation; duplicate-copy and moved-instance
handling; and a simple, deterministic conflict/error strategy (below).

## Context and approved decisions

- Governing record: `.harpia/context/architectural_migration.md` (§ "Central
  coordination index", lines 93-114; sequence item 2, lines 233-236).
- Dependency card 001 is implemented in HEAD (`a268c7a feat(identity): add clean
  schema-v2 local identity`): `ProjectIdentity` v2 (`fam_`/`inst_` + 32 lowercase
  hex, `master|worktree`, no branch) and `resolve_local_instance` with lexical
  nearest-marker semantics (non-regular nearest marker or non-directory
  `.harpia` is invalid at that ancestor and never climbed past).
- The index stores only: per family `family_id`, display-name snapshot,
  `master_instance_id` (`null` = unknown/pending); per instance `instance_id`,
  `instance_role`, current known locator. No branch, policy, agent snapshot,
  task body, or finding content. `derived_from_instance_id` is not stored.
- Master anchoring comes only from the local role fact; registration never
  promotes an instance, and a family known only through worktrees keeps
  `master_instance_id: null` until a master local identity registers.
- Reconciliation consumes only `resolve_local_instance` results for identity;
  `schema_version` is exact-integer typed everywhere (`2.0`, `"2"`, `true`, `1`,
  `3` are invalid), mirroring `ProjectConfig`'s before-validator.
- Writes use an exclusively created temporary file in the target directory
  (exclusive creation, no-follow) plus `replace`, with temp cleanup on failure.
- Local identity is the sole truth; the index is a reconstructible projection
  and never blocks, overrides, or replaces local resolution. Same-user local
  trust boundary only; nothing here is authentication.

### Operator overrides recorded for this task

1. **No V1 retrocompatibility.** The future card's legacy-migration bullet and
   its legacy acceptance criterion are superseded: the new module must not read,
   migrate, or trust the legacy flat registry (`<managed-root>/runtime/
   projects.yml`, schema 1) in any way, and must not import its models for
   identity. A schema-version-1 (or otherwise non-integer-2) file at the index
   path loads as `unavailable: unsupported_schema_version`, is preserved
   untouched, and is never converted or clobbered. The legacy registry code and
   its `init`/`dev setup` consumers stay untouched in this task (card 003 wires
   consumers and removes the legacy path); the orphaned V1 file is simply
   ignored. Consequently the new index's exclusive-temp write is the one closed
   in this card; the legacy predictable-temp residual remains only until card
   003 removes that writer, as an accepted interim residual.
2. **Conflict/error strategy (operator-approved): immutable divergence freezes,
   mutable facts follow local — except a live duplicate copy.** Registration
   never silently chooses a winner, rewrites family/role facts, or promotes or
   dethrones a master. See "Conflict and error contract" below.

## Scope and non-goals

### Included

- Strict v2 index model + invariants (below) in a new narrow module
  `src/harpia/config/coordination_index.py`.
- Durable path helper in `src/harpia/config/paths.py` only:
  `coordination_index_path()` returning `user_data_path() / "coordination-index.yml"`
  (pure path function, like `secret_directory_path()`; no directory creation or
  validation there).
- Public primitives in the new module, one local instance per call, taking a
  validated `LocalInstance` (never a raw path) for the instance being
  registered/reconciled:
  - `load_coordination_index(path)` returning a typed load result with state
    `ok | missing | unavailable`, the index (empty when `missing`), and a fixed
    diagnostic code when `unavailable`.
  - `register_or_reconcile_local_instance(path, local)` returning a typed result
    with outcome `registered | already_registered | locator_healed |
    duplicate_copy | conflict | coordination_unavailable`, a fixed diagnostic
    code, and the attempted/indexed locators where relevant (duplicate case).
  - `coordination_state_for(local, load_result)` deriving `registered |
    pending | unavailable` without any stored flag.
- Exclusive-temp atomic write for the new index (same directory as target),
  created exclusively/no-follow, mode `0600` on the temp (hence on the replaced
  file), temp cleaned up on any failure, original file preserved on failure.
- TDD-first implementation with focused tests in isolated `tmp_path` roots;
  never touch an installed registry/index or real user data in tests.

### Excluded

- Any use of the index for authorization or any consumer gating on it.
- Any `init` / `dev setup` behavior or wiring changes (card 003); any engine,
  CLI, or MCP adapter changes (card 006).
- Git-based reconciliation or any Git/branch fact (card 004).
- Reading/migrating/deleting the legacy V1 registry (override 1 above).
- Automatic repair, merge, salvage of corrupt entries, delete/rebuild commands,
  or a scanner over known checkouts; recovery is manual (delete the file) and
  re-registration from local identities, outside these primitives.
- Concurrency locking; last-writer-wins lost updates remain an accepted
  best-effort limitation (exclusive temp only prevents torn files; the next
  reconciliation heals from local truth).

## Permitted files

- `src/harpia/config/coordination_index.py` (new)
- `src/harpia/config/paths.py` (durable path helper only)
- `tests/test_coordination_index.py` (new)

`src/harpia/config/project_registry.py`, all engine/CLI/MCP files, and all other
tests are **not** permitted in this task (legacy registry regression tests are
run unchanged). This task file itself is architect-owned.

## Index model and invariants

```yaml
schema_version: 2
families:
  - family_id: fam_<32 lowercase hex>
    family_name: Example
    master_instance_id: inst_<32 lowercase hex> | null
    instances:
      - instance_id: inst_<32 lowercase hex>
        instance_role: master | worktree
        locator: /absolute/resolved/instance/root
```

- Strict models (`extra="forbid"` everywhere); `schema_version` validated in
  `mode="before"` as exact `int` `2` (`type(value) is int`, rejecting `2.0`,
  `"2"`, `True`).
- `family_name` non-blank after stripping (snapshot; never a matching key).
- `locator` is the string of the resolved local instance root
  (`LocalInstance.directory`), hence absolute; non-blank absolute path required
  on load.
- `family_id` unique; `instance_id` unique globally (an instance belongs to
  exactly one family).
- At most one `master`-role instance per family; `master_instance_id` equals
  that sole master's ID, or `null` when the family has no known master.
  Violation of any invariant on load makes the whole file `unavailable`.

## Conflict and error contract

Matching is by `instance_id` only (globally). Display names never match
anything: same name/different `family_id` are independent families; same
`family_id`/different name is a mutable snapshot update, not a conflict.

| Case | Outcome | Write? |
|---|---|---|
| Unknown `instance_id` | `registered` from local. New family via worktree => `master_instance_id: null`; via master => anchored to it. Known family + new worktree => appended, pointer untouched. Known family, pointer `null`, new master => registered and anchored | Yes |
| Known `instance_id`, same `family_id` and role, same locator | `already_registered`; update only `family_name` snapshot if it changed | Only if name changed |
| Same `instance_id`, same family/role, new locator; old locator (probed only via `resolve_local_instance`, requiring resolved root == old locator and same `instance_id`) still presents that identity | `duplicate_copy` (diagnostic includes indexed + attempted locators); indexed locator preserved, copy never adopted | No |
| Same `instance_id`, same family/role, new locator; old locator missing, invalid, resolves to a different root, or a different identity | `locator_healed` to the local locator (plus name snapshot update) | Yes |
| Same `instance_id`, different `family_id` | `conflict` / `identity_family_mismatch`; entry and families preserved | No |
| Same `instance_id`, same family, different role | `conflict` / `identity_role_mismatch` | No |
| Distinct master `instance_id` for a family whose pointer already names another master | `conflict` / `second_master_for_family`; pointer preserved, instance not added | No |

Errors (expected situations never raise out of the primitives; the caller's own
`resolve_local_instance` errors are the caller's contract, not swallowed here):

- Missing index file => load state `missing` (empty index); coordination for a
  valid local identity derives `pending`; registration creates parent
  directories and the file.
- Corrupt YAML/schema, invariant violation, undecodable content, or a
  non-regular/unreadable path => load state `unavailable` (`index_corrupt`);
  any register attempt returns `coordination_unavailable` and writes nothing;
  the existing file is preserved byte-for-byte. No partial salvage.
- Non-integer-2 `schema_version` (including V1) =>
  `unavailable: unsupported_schema_version`; preserved untouched, never
  converted/clobbered.
- Write failure (mkdir/temp/replace) => `coordination_unavailable:
  index_write_failed`; temp cleaned, prior file preserved if any. Local
  operations are unaffected in all cases.
- Probe exceptions from `resolve_local_instance(old_locator)`
  (`LocalInstanceNotFoundError` / `LocalInstanceInvalidError`) are not errors:
  they mean the old locator no longer presents the identity, i.e. the heal path.

## Acceptance criteria

- [ ] Missing index loads as empty (`missing`); coordination derives `pending`
      for a valid local identity; registering creates the durable file.
- [ ] Corrupt/unsupported/non-regular index yields explicit
      `coordination_unavailable` diagnostics, zero writes, file preserved, and
      local resolution via `resolve_local_instance` is unaffected.
- [ ] Registering the same instance twice (same locator) is idempotent; a name
      snapshot change is the only no-op-path write.
- [ ] Moved instance (old locator gone/invalid/different) heals its locator on
      reconcile, preserving `family_id`/`instance_id`/role.
- [ ] Second live locator presenting the same `instance_id` while the indexed
      locator still resolves to it is `duplicate_copy`: reported with both
      locators, indexed locator unchanged, copy not adopted.
- [ ] Immutable divergence (`family_id`, role, second master) returns the
      specified `conflict` diagnostics with zero writes; no promotion,
      dethroning, family move, or silent rewrite occurs.
- [ ] Worktree-first registration records `master_instance_id: null`; a later
      master registration anchors it; a worktree never sets the pointer.
- [ ] Same display name under different `family_id`s coexists independently.
- [ ] No V1 retrocompatibility: schema-1 content at the index path is
      `unsupported_schema_version`/`unavailable`, never read as identity,
      migrated, or overwritten; the new module does not import legacy registry
      models.
- [ ] Strict v2 only: `2.0`/`"2"`/`true`/`1`/`3`, extra stored fields (e.g.
      `branch`, `policy`), malformed IDs, duplicate family/instance IDs, and
      master-pointer invariant violations are all rejected on load.
- [ ] No stored record contains branch, policy, agent, task, or finding content;
      serialized keys are exactly the documented model fields.
- [ ] Atomic write: injected replace failure cleans the temp file and preserves
      the original index; temp creation is exclusive (no predictable shared
      temp name).
- [ ] `coordination_index_path()` lives under durable `user_data_path()` and
      never under the managed root.

## Verification

### Implementer task-perimeter tests

- `.venv/bin/python -m pytest -q tests/test_project_registry.py tests/test_coordination_index.py tests/test_project_origin.py`
  — legacy registry regression (unchanged), new coordination behavior
  (load/corrupt/unsupported, register/idempotent, heal, duplicate, conflicts,
  master anchoring, pending derivation, atomic-write failure cleanup, no-snapshot
  fields), and local-resolution regressions. Expected: all pass. The implementer
  does **not** run the complete repository suite.

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — architect runs the complete suite exactly
  once after the implementer's perimeter evidence passes and before launching
  reviewers/gates; records exact command, exit code, warnings, and duration.
  Expected: all pass. Any later application/test change invalidates this
  evidence and requires an architect rerun.

### Other checks

- `.venv/bin/python -m ruff check src/harpia/config tests/test_coordination_index.py`
  (implementer; architect confirms from recorded evidence/diff)
- `.venv/bin/python -m mypy src/harpia/config`
  (implementer; architect confirms from recorded evidence/diff)
- `git diff --check` (architect, on the final diff)

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect explicitly authorizes the
  exact command in this task.
- Reviewers/gates may run supplemental task-specific custom tests only in
  isolated `/tmp/opencode/2026-12-09-HARPIA-COORDINATION-INDEX-002/` workspaces
  without modifying the repository.
- Application/test changes after the architect's passing suite invalidate that
  evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

- Selector: Harpia MCP `select_gates`, called by the architect after this
  signed task was written, with available registered optional gate IDs
  `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`,
  `design-reviewer` and the repository directory.
- Result: `selected` (definite; no `pending`, no `unclear`).
- Ollaya gate answers: `qa-engineer: no`, `security-reviewer: no`,
  `mcp-specialist: no`, `database-reviewer: no`, `design-reviewer: yes`.
- Suggested gates: `design-reviewer` only.
- Operator confirmation for unclear results: not required (no unclear gates);
  per canonical cycle, launch proceeds with only the `yes` gates without
  another confirmation. The future card's note that a security gate is
  "relevant" does not override the definite selector result; locator-trust
  inspection remains part of the independent reviewer pair's scope.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: Harpia MCP `harpia_review_findings` called by the
  architect after consolidation with all 11 structured findings
  (DEV-002-001…011) and the repository directory. Top-level status:
  `human_review_required`; per-finding status: all 11
  `human_review_required` (positions 0–10, originals preserved); alerts:
  none for every finding; diagnostics: `review_context_unavailable` for every
  finding (reachability dimension `evidence_missing` on all; model
  `jev-1.14.0`). Advisory only: it corrected nothing, changed no severity,
  bypassed no reviewer/gate, created no corrective task, and promotes nothing.
- Finding-analysis limitations: `review_context_unavailable` on every finding
  (the analyzer did not have sufficient review context to reach `reachable`);
  this is recorded as a limitation and disposition remains with the operator
  on the consolidated reviewer evidence, not on this advisory result.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer` (delegate only if verified available and
  authorized in this project/harness at launch; otherwise report the limitation)
- Independent reviewers: `reviewer`, `reviewer-2` (isolated initial reports)
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `database-reviewer`, `design-reviewer` (registered optional
  gates; security relevance is expected by the future card)
- Ollaya gate answers: `qa-engineer: no`, `security-reviewer: no`,
  `mcp-specialist: no`, `database-reviewer: no`, `design-reviewer: yes`
- Suggested gates: `design-reviewer` only (definite result; no confirmation required)
- Operator confirmation for unclear results: not required (no unclear gates)
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion; may edit only `.harpia/context/**`.

## Worktree plan

Not parallelized. Single bounded task; dependency card 001 already in HEAD.
No worktree/branch creation is authorized by this task.

## Risks and open decisions

- Accepted residuals (operator-approved strategy): manual recovery only for
  corrupt/conflicted index files (delete + re-register from local truth);
  concurrent-writer lost updates (best-effort; next reconcile heals); legacy
  predictable-temp writer remains until card 003 removes it (override 1).
- No unresolved operator decisions remain for this task. Exact symbol-level
  result field naming beyond the outcomes/diagnostics above is implementer
  detail locked by the new tests.

## Completion evidence

- Pre-task facts: card 001 in HEAD `a268c7a`; no pre-existing
  `.harpia/tasks/current.md`; working tree clean at task authoring.
- Implementer (`backend-developer`) perimeter evidence: TDD RED
  (`ImportError: cannot import name 'coordination_index'`), then GREEN;
  `.venv/bin/python -m pytest -q tests/test_project_registry.py
  tests/test_coordination_index.py tests/test_project_origin.py` → 62 passed,
  exit 0, no warnings. `.venv/bin/python -m ruff check src/harpia/config
  tests/test_coordination_index.py` → all checks passed. `.venv/bin/python -m
  mypy src/harpia/config` → success, no issues in 8 source files.
  `git diff --check` → exit 0. Files: new
  `src/harpia/config/coordination_index.py`, new
  `tests/test_coordination_index.py`, `paths.py` helper only (+6 lines);
  legacy registry/engine/CLI/MCP untouched. Full suite not run by implementer.
- Architect full-suite hard gate (exactly once, before review):
  `.venv/bin/python -m pytest -q` (timed with `/usr/bin/time`) → **932 passed
  in 316.07s** (wall 317.50s), exit 0, no warnings in output. Limitations:
  synthetic/tmp-path tests only; no live install, network, or real user-data
  index was exercised.
- Application/test files are frozen after this passing suite. Any later
  authorized change invalidates this evidence and requires an architect rerun.

## Deviation report and operator disposition

Consolidated by the architect from the three isolated initial reports
(`reviewer`, `reviewer-2`, `design-reviewer`); no report was shared before its
own completion. All acceptance criteria were traced as satisfied by at least
two sources except the findings below. Model-family identity/limitation: the
harness does not expose distinct model families for this cycle, so no
cross-family diversity is claimed. No Critical or High findings.

### Medium

#### DEV-002-001 — Exotic corrupt YAML can raise out of the loader (never-raise breach)

- Sources: `reviewer` F-01; `reviewer-2` REV2-MED-001 (confirmed deviation)
- File/line: `src/harpia/config/coordination_index.py:239-244,256-261`
- Violated criterion: task conflict/error contract (expected corrupt
  situations return typed `unavailable`, never raise) and corrupt-index
  acceptance criterion.
- Evidence: probes raised `RecursionError` on 2000-deep nested `families` YAML
  and `ValueError` on a 5000-digit `schema_version`; registration inherits the
  raise via the loader call at `:309`.
- Cause: handlers catch only `yaml.YAMLError`/`ValidationError`.
- Impact: a crafted/corrupt index crashes the primitive instead of degrading
  to `coordination_unavailable`; bounded by same-user trust and no current
  production wiring, but card-003 callers would need defensive handling.
- Potential solution: also catch `ValueError`/`RecursionError` at the load
  boundary (parse and validate) mapping to `index_corrupt`; add deep-nesting
  and oversized-integer regression tests.
- Disposition: pending operator decision (correct vs accept residual).

#### DEV-002-002 — Non-canonical stored locators accepted, then misclassified as duplicate copy

- Sources: `reviewer-2` REV2-MED-002 (Medium); `reviewer` F-02 (Low) —
  consolidated as Medium because resolving it requires an explicit
  canonicalization decision (confirmed inconsistency)
- File/line: `coordination_index.py:80-86,337,348-353` (probe `:279-293`)
- Violated criterion: locator is the resolved instance-root string; idempotent
  same-locator handling; `duplicate_copy` reserved for a second live locator.
- Evidence: stored trailing-slash, `/./`, `//`, symlink-alias, and
  symlink-left-at-old-path forms of the same physical root load as `ok`, then
  re-registering that root returns `duplicate_copy` and never canonicalizes; a
  NUL-containing locator also loads as `ok`. Module-generated canonical locators
  are unaffected; no locator is wrongly adopted.
- Cause: load accepts any non-blank absolute string, "already registered"
  compares raw strings, while the duplicate probe compares resolved paths.
- Impact: false duplicate report and a permanently non-healing locator for
  hand-edited/aliased index content; misleading outcome, no data loss.
- Potential solution: choose one invariant — canonicalize (resolve) locators on
  load and/or compare resolved indexed vs attempted locators before duplicate
  classification (rewriting the canonical string when physically equal), reject
  NUL-containing locators; pin alias cases in tests.
- Disposition: pending operator decision (correct vs accept residual).

### Low

#### DEV-002-003 — Distinguishing-test gaps (ancestor-climb guard, exclusive temp, secondary write failures)

- Sources: `reviewer` F-03; `reviewer-2` REV2-LOW-006 (confirmed evidence gap)
- File/line: `tests/test_coordination_index.py:261-352,690-732`;
  implementation `coordination_index.py:279-293,340-360,405-457`
- Violated criterion: moved-heal acceptance (different-root branch) and
  exclusive-temp acceptance require distinguishing evidence.
- Evidence: no repo test covers old locator resolving to a different (ancestor)
  root, heal/name-change write-failure mapping, heal+rename, or pre-planted
  temp collision/symlink distinguishing `O_EXCL|O_NOFOLLOW` from a predictable
  temp. Supplemental probes by both reviewers showed current behavior correct;
  regressions there would pass today's suite.
- Cause: tests cover representative outcomes and replace-failure injection on
  the register path only.
- Impact: regression risk only; no current behavior defect observed.
- Potential solution: add the listed focused tests.
- Disposition: pending operator decision (correct with DEV-002-001/002 fixes,
  or accept).

### Informational

#### DEV-002-004 — `coordination_state_for` is presence-by-instance-ID only

- Sources: `reviewer-2` REV2-LOW-003 (proposed Low); `reviewer` O-02;
  `design-reviewer` DR-003 — consolidated as Informational because presence-only
  derivation matches the task's stated matching/derivation rule (observation)
- File/line: `coordination_index.py:265-276`
- Evidence: returns `registered` even when family/role diverges, while
  registration correctly returns `conflict` with zero writes; moved/duplicate
  instances also read `registered` until reconcile surfaces locator truth.
- Impact: a future consumer must not infer family/role/locator agreement from
  `registered`; document at consumer wiring (card 003).
- Disposition: accept/defer; no change in this task.

#### DEV-002-005 — Forged `LocalInstance` can raise on the new-entry path

- Sources: `reviewer-2` REV2-LOW-004 (proposed Low); `reviewer` O-03 —
  consolidated as Informational (out-of-precondition input)
- File/line: `coordination_index.py:363-367`; `project_origin.py:26-33`
- Evidence: relative-directory manually constructed `LocalInstance` raises
  `ValidationError` for a new instance; supported `resolve_local_instance`
  callers always pass absolute resolved roots.
- Impact: defense-in-depth only for hand-constructed inputs outside the stated
  validated-input contract.
- Disposition: pending operator decision only if hardening is desired now;
  otherwise accept/defer.

#### DEV-002-006 — Diagnostic classification unspecified for some unavailable shapes

- Sources: `reviewer-2` REV2-LOW-005 (proposed Low); `reviewer` O-01 —
  consolidated as Informational (safety behavior correct in all probed cases)
- File/line: `coordination_index.py:212-254,310-314`
- Evidence: empty/null/scalar/list documents → `index_corrupt`, but `{}` /
  missing / null `schema_version` → `unsupported_schema_version`; index path
  beneath a regular file → `index_corrupt` (load short-circuit) rather than
  missing + `index_write_failed`. All paths are non-writing and unavailable.
- Disposition: define/pin at consumer wiring if exact codes matter; accept here.

#### DEV-002-007 — YAML rendering is deterministic but folds/escapes long/non-ASCII values

- Source: `design-reviewer` DR-001 (Informational, accept/defer)
- File/line: `coordination_index.py:419-421`
- Evidence: gate probe showed byte-identical repeated writes and exact
  round-trip, but >80-column locators fold mid-path and non-ASCII names render
  escaped (`safe_dump` defaults: no `width`/`allow_unicode`/`indent`).
- Disposition: accept; revisit only if a later card makes the file operator-edited.

#### DEV-002-008 — Conflict results carry fixed codes without diverging values

- Source: `design-reviewer` DR-002 (Informational, accept/defer)
- File/line: `coordination_index.py:41-59,258-261,329-336,389-392`
- Evidence: all corrupt variants collapse to `index_corrupt` (underlying
  validation detail discarded); family/role/second-master conflicts return no
  indexed-vs-attempted values, unlike `duplicate_copy` which carries both
  locators. Fixed-code contract itself matches the task.
- Disposition: accept for this card; consumer layer (003/006) humanizes codes
  and may re-derive diverging values.

#### DEV-002-009 — Empty structures and textual YAML integer forms load (consistent with card-001 precedent)

- Source: `reviewer-2` REV2-INF-007 (Informational observation)
- File/line: `coordination_index.py:97,153,138-143,251`
- Evidence: `families: []` and a no-instance `null`-pointer family load `ok`;
  textual `02`/`0x2` decode to int `2` and load; duplicate YAML keys are
  last-wins. Task invariants do not forbid empty lists, and post-decode
  exact-int mirrors `ProjectConfig`.
- Disposition: accept; specify stricter textual rules only in a later card if wanted.

#### DEV-002-010 — Symlinked index path followed on load; write replaces the link itself

- Sources: `reviewer-2` REV2-INF-008; `reviewer` O-04 (Informational)
- File/line: `coordination_index.py:221-233,428`
- Evidence: symlink to a valid index loads and registration succeeds by
  replacing the link (target unchanged); broken/loop/directory/FIFO paths fail
  closed as unavailable and preserved. Within the same-user trust boundary; no
  task requirement rejects symlinked index paths.
- Disposition: accept; hardening is a later-card choice if desired.

#### DEV-002-011 — Accepted best-effort residuals: load-then-write race and rename durability

- Source: `reviewer-2` REV2-INF-009 (Informational; accepted residual per task)
- File/line: `coordination_index.py:309,425,428`
- Evidence: snapshot load + unconditional replace can lose a concurrent
  external update (and in that window could overwrite an externally written
  unsupported file); file `fsync` has no parent-directory `fsync` for rename
  durability. Both match the operator-approved best-effort/reconstructible
  model (next reconcile heals from local truth; loss degrades to derivable
  `pending`).
- Disposition: accepted residual; not a deviation.

### Satisfied criteria (consensus)

Whitelist/scope, strict v2 for specified variants, stored-field minimality,
durable path outside managed root, missing→pending/create, canonical
register/idempotent/name-snapshot, moved heal (missing/different-identity/
invalid probes), canonical live-duplicate handling, immutable-divergence
conflict freeze with zero writes, master anchoring incl. worktree-first `null`,
same-name/different-family coexistence, no V1 imports/reads, canonical corrupt/
unsupported preservation with local resolution unaffected, and implemented
exclusive-temp atomic write — satisfied on inspected evidence (see each
reviewer's criterion trace). Design gate: no visual/UI surface exists; adapted
contract-surface criteria satisfied, visual/accessibility/responsive criteria
N/A with reasons recorded.

### Operator disposition

Pending operator decision: approve, approve with accepted residual findings
(DEV-002-001…011 as applicable), or request a corrective cycle. No automatic
correction or promotion. Any authorized correction requires a new
corrective-only task after deprecating this one, plus an architect full-suite
rerun before re-review.

## Deprecation (corrective cycle)

- Status: deprecated. This task is archived here without rewriting its
  implementation, verification, review reports, or deviation history above.
- Operator disposition (2026-12-09): after receiving the complete consolidated
  report, the operator requested a punctual, delimited corrective task and
  authorization to launch the canonical development cycle for it ("pode
  escrever uma task bem pontual e delimitada e lancar o ciclo de dev
  canonico").
- Replacement task: `2026-12-09-HARPIA-COORDINATION-INDEX-002-CORR-001`
  (`.harpia/tasks/current.md` at correction launch).
- Accepted findings carried into the corrective task, and only these:
  DEV-002-001 (Medium, loader raises on exotic corrupt YAML), DEV-002-002
  (Medium, non-canonical locator misclassification), DEV-002-003 (Low,
  distinguishing-test gaps). DEV-002-004…011 (Informational) are accepted
  residuals/deferrals recorded above and are explicitly out of the corrective
  scope.
- No promotion of this origin task occurred; promotion, if any, follows the
  corrective cycle's own evidence and operator disposition.

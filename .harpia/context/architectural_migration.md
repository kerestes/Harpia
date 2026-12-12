# Architectural migration (temporary)

- Status: Temporary context document; owner: operator/architect.
- Lifetime: This document lives only while the architectural migration recorded
  here is in progress. When the migration sequence closes, transfer durable
  decisions to `decisions.md`, `architecture.md`, `current_state.md`, and
  `modules.md`, then delete this file together with its catalog entry in
  `index.md`. It is not a permanent source of current-state facts.
- Scope of the migration: replace path-bound project authorization with local
  project/family/instance identity and discovery, keep a lightweight
  best-effort central coordination index in the Kernel, revise every MCP
  function against that model, standardize task creation/promotion and review
  findings persistence, and sequence the work as recreated below.
- Card 000 (architecture decisions) is closed by the decisions in this file.
  Behavior changes still require their own activated tasks, TDD, review, and
  operator disposition per card.
- Update (2026-12-10): the 004-equivalent instance-reconciliation work is
  implemented under the superseding rootless derivation-graph model (no
  stored role, required `created_at`, nullable `derived_from` edges,
  newest-instance parent, index edge/snapshot healing, `harpia reconcile`).
  Card 005 (Harpia worktree preparation) is also implemented under that
  graph model: generic `none` creation is unchanged, while
  `recreate`/`copy` derive destination identity server-side from the
  explicit source instance (same `family_id`, new `instance_id` and
  `created_at`, `derived_from` set to the source, no role field), require
  exactly one source harness, and register best-effort after the local
  preparation transaction commits.
  Card 006 (local MCP contracts) is also implemented, plus corrective
  `HARPIA-LOCAL-MCP-CONTRACTS-006-CORR-001` (planner `decide_stack`
  instruction, archive date/BOM/receipt-id sanitization, and related
  contract syncs): `decide_stack` is project-independent (`description`
  only, no origin/instance); `sign_task` is Kernel-controlled header-only
  creation via the bounded writer with the ≤5-line/`overwrite` state
  machine, archive-verbatim predecessor handling, and a full receipt;
  `implement_stack` resolves first at the resolved root and `select_gates`
  and `harpia_review_findings` bind to the exact instance, with
  best-effort identity-only coordination from `implement_stack`/`sign_task`
  (operator Q7: index schema unchanged, no task data). Where the
  identity/index/creation target descriptions below describe a
  stored role model, the former smallest-instance fallback, or a
  schema-v1 `dev setup` peek, they are superseded by that model; durable
  current facts live in `current_state.md`, `architecture.md`,
  `decisions.md`, and `modules.md`.
  Card 007 (review findings submission and `resume_findings`) is also
  implemented, plus corrective
  `HARPIA-REVIEW-FINDINGS-SUBMISSION-007-CORR-001` (strict signed-header
  symmetry between submit and resume, architect disposition/triage
  vocabulary, multiline-safe grouped body rendering, mode-discriminated MCP
  output schemas with a compositional participant→resume test, engine
  id/position guards, and strict binary front-matter-only stored-report
  parsing): `harpia_review_findings` is dual-mode — write-free advisory, or
  one declared-participant complete batch analyzed through System One and
  persisted by Harpia as exactly one detailed Markdown report per
  participant under the resolved instance — and `resume_findings` returns
  front-matter summaries plus report paths for participants actually
  present. Operator decision superseding the session design below: there is
  no session establishment trigger and no expected-participant registry;
  report files present are the evidence of submission, so card 009's
  completeness premise was later superseded by operator decision (no
  participant validation). Stage 2 reviewer/gate/architect instructions
  match the frozen contract (one-batch structured submission, no direct
  report writes, resume consumption, disposition and triage presented
  separately from severity); reviewer/gate permission narrowing and
  materialization changes were card 008. Card 008 was
  then skipped by operator decision on 2026-12-11 (deferred; the Stage 2
  instructions from card 007 stand). Card 009 (`promote_task`) is
  implemented under operator decisions superseding the source card's
  completeness and central-index-marking premises: no participant
  validation, writes confined to the current task/findings boundary with
  no central-index interaction, and archive date taken from the signed
  header. Card 010 (`search_past_tasks`) is also implemented under operator
  decisions superseding the source card's optional-keyword, metadata-only,
  cross-instance, and return-all premises: required keywords, pure-Python
  non-recursive full-text retrieval over only the resolved instance's
  strict-v2 `past/*.md` children (no retrocompatibility, no family/sibling
  or coordination-index use), tier-first ranking in decider lots of 20 over
  a 200-candidate evaluated window with a labelled `decider_unavailable`
  keyword fallback, and `limit`/`offset` pagination (default 10, maximum
  50); only header metadata ever reaches the decider. The sequence now
  stands after card 010; card 011 remains, owning closure, and this
  document is not deleted until card 011.

## Governing principles decided

1. Harpia identity is independent of Git. Git remains authoritative only for
   Git facts (branches and worktrees) inside Git operations; it never defines
   Harpia identity, and Harpia operations must work with no Git repository.
2. There is no branch field in local identity and no branch fact in the central
   coordination index. Switching branches in a folder changes nothing for
   Harpia.
3. Local metadata in `.harpia/project.yml` is the primary identity source.
   The central registry is a reconstructible coordination index, never the
   sole identity authority and never an authorization gate for local work.
4. Central coordination is best-effort and lightweight: register when possible,
   degrade to an explicit `pending` coordination state when not, and never
   block a local operation because the index is absent, stale, or corrupt.
5. Paths are locators and may change. Moving a folder changes only its
   locator, never its `family_id` or `instance_id`.
6. Display names are non-unique and mutable. Identity keys are opaque IDs,
   never derived from a display name or a path.
7. Local resolution is localization/validation inside a same-user local trust
   boundary, not cryptographic authentication. Declared participants and local
   metadata must never be described as authenticated caller identity.

## Local identity model

Local identity lives in `.harpia/project.yml` (schema version 2 in the target
design) and carries at least:

- `family_id`: stable opaque identifier of the project family.
- `family_name`: display name, non-unique.
- `instance_id`: stable opaque identifier of this concrete instance.
- `instance_role`: `master` or `worktree`.
- `derived_from_instance_id`: for worktree instances, the instance this one
  was derived from; absent for the master.

Rules:

- The first instance created for a family is its `master`. Master status is a
  local identity fact recorded at creation; central registration records that
  fact and never promotes an instance to master by registration order.
- A copied folder containing local metadata presents a duplicate
  `instance_id`. Duplicate detection happens during central reconciliation;
  identities are never silently rewritten.
- A clone or manually created Git worktree normally carries no local Harpia
  identity (in this repository `.harpia/project.yml` is Git-ignored); it
  becomes an instance only through `harpia init`, `harpia dev setup`
  derivation, or Harpia-prepared worktree creation.
- `schema_version` is an exact integer (`2`); numeric forms such as `2.0` are
  invalid in the loader, and the `dev setup` replacement peek recognizes only
  integer `1`. There is no second, unvalidated discovery helper: local
  resolution always goes through `resolve_local_instance`.

## Discovery and resolution

`resolve_local_instance(directory)` is the single local resolution logic:

1. Normalize the supplied directory.
2. Climb ancestors to the nearest `.harpia/project.yml` (a reviewer or gate
   running in a subfolder resolves to its owning instance, and all derived
   paths are anchored at that resolved instance root). Presence is lexical:
   a nearest marker that exists but is not a regular file (directory, broken
   or dir-pointing symlink, unreadable entry), or a `.harpia` path that is
   not a directory, counts as invalid metadata at that ancestor.
3. If the nearest metadata is invalid, fail with a typed error at that
   instance; do not climb past it and do not fall back to path/name matching.
4. If no ancestor has metadata, the directory is not a Harpia instance for
   project-bound operations. Functions that need no project ignore the
   directory entirely.
5. Return the resolved root plus `family_id`, `instance_id`, and role; receipts
   disclose the resolved identity. Sibling instances (including a family
   master) are never substituted implicitly.

Fixed derived paths under the resolved root include
`.harpia/tasks/current.md` and `.harpia/tasks/findings/<task_id>/`. No
project-bound operation accepts a caller-supplied task/finding path.

## Central coordination index (Kernel, best-effort)

The index stores only the coordination map, in a durable user-data location
outside the disposable managed root (following the existing secret-store
precedent), schema version 2, strict fields:

- per family: `family_id`, display-name snapshot, `master_instance_id`
  (possibly unknown/pending when only derived instances are known);
- per instance: `instance_id`, `instance_role`, current known `locator`.

It does not store branches, policies, agent snapshots, task bodies, or finding
contents. Writes use a uniquely named temporary file plus replace. Registration
or locator healing is attempted at creation/derivation and opportunistically
during later local resolution:

- old locator missing when the same `instance_id` resolves elsewhere:
  treat as moved and update the locator;
- old locator still present with the same `instance_id`: report a duplicate
  copy conflict, do not silently choose a winner;
- index unavailable or corrupt: local operations continue, coordination
  features report `pending`/unavailable explicitly, and the next operation
  retries because pending is derivable (valid local identity, no index entry).

## Creation and derivation flows

### `harpia init`

- New project name with no known family of that display name: existing init
  flow, additionally minting family + master identity locally, then registering
  best-effort (local success remains `pending` if registration fails).
- Project name matching a known family: ask explicitly whether this new
  instance is a worktree (derived instance) of the existing project.
  - Yes: follow the derived-instance flow — inherit `family_id`, mint a new
    `instance_id` with `instance_role: worktree`, write the normal init
    artifacts, and register best-effort.
  - No: fail before writes for now; alternative same-name semantics are future
    work, not invented here.
- Multiple known families sharing the display name are an ambiguity to resolve
  explicitly in the implementing card, not a silent pick.

### `harpia dev setup` (Harpia contributor checkouts only)

- Specialized to the Harpia repository family (display name `harpia`).
- First setup for the family on this machine: no family is known to the
  coordination index, so this checkout creates the family and is registered
  as its `master`.
- Subsequent setup in another checkout/worktree: the family is already known,
  so this checkout is registered as a derived `worktree` instance of that
  family (inheriting `family_id`, minting or preserving its own
  `instance_id`). Rerunning setup in the same checkout preserves its instance.
- Bootstrap hints may locate the existing family (coordination index first;
  Git common-dir only as an optional locator hint when Git exists), but local
  identity remains authoritative and no Git is required for the model.
- Manual derivation is supported by running `dev setup` (or the init
  derivation flow) in the new folder; Harpia-prepared worktree creation derives
  automatically (below).

### Worktree creation

- Generic Git worktree creation needs neither local identity nor central
  registration and remains usable for non-Harpia repositories.
- Harpia preparation (`recreate` or `copy`) requires a valid source instance,
  inherits its `family_id`, mints a distinct `instance_id`
  (graph model, no role field; `derived_from_instance_id` set to the source
  instance), never copies path-bound local identity files
  into the destination, and registers the relationship best-effort.

## MCP function classification

Layers: **A** = Kernel global config/resources (catalog, decider, canonical
agents/skills); **B** = valid local instance identity; **C** = central
coordination index. “Central needed” below means layer C.

| Function | A | B | C | Target contract |
|---|---|---|---|---|
| `harpia_status` | — | — | — | Unchanged; version/status only. |
| `list_stack_catalog` | ● | — | — | Unchanged; already project-independent. |
| `check_stack_compatibility` | ● | — | — | Unchanged; already project-independent. |
| `search_skills` / `load_skill` | ● | — | — | Unchanged; canonical skill registry is layer A, not the project registry. |
| `decide_stack` | ● | — | — | Remove `directory` and result `origin`; description + catalog + global decider only. Works for any project description, registered or not. |
| `implement_stack` | ● | ● | ○ | Validate the resolved local instance before any write; central only opportunistically updates the locator / reports pending. |
| `create_worktree` | ○ prep only | ○ prep only | ○ | Default generic mode as today; explicit Harpia preparation mode derives identity as above. |
| `sign_task` | ● writer | ● | ○ | Implemented in card 006 (+ CORR-001): Kernel-controlled creation of `.harpia/tasks/current.md` containing only the serialized signed header (no skeleton) in the resolved instance via the bounded writer; `overwrite` boolean records declared operator consent (Q1, not authentication) under the ≤5-line/replace-as-empty, byte-identical-retry, >5-line refuse-or-archive-verbatim-then-replace, unsafe-always-refuse state machine (Q2/Q3); returns a full receipt (task/path/identity, outcome, header/predecessor hashes, archived path). Best-effort identity-only coordination, index unchanged with no task data (Q7). The task body is authored locally (architect appends at EOF, header immutable in card 006) and never sent to the tool. |
| `select_gates` | ● agent registry | ● | — | Resolve the local instance/task; validate gate IDs against the canonical agent registry. Family registration is not required. |
| `harpia_review_findings` | ● decider | ● | ○ | Implemented (007 + CORR-001), dual-mode: advisory (no `participant_id`) is write-free with the former flexible full result; participant mode takes one declared participant's complete mandatory-field batch, validates it all-or-nothing against the strict signed current task before decider calls/writes, analyzes it, and persists exactly that participant's detailed report (below) in the resolved instance/task, returning a compact receipt. `participant_id` is declared/registry-validated, never authentication; the mode discriminator keeps architect advisory use distinguishable. No session or expected-participant registry. |
| `resume_findings` | — | ● | — | Implemented (007 + CORR-001): read-only, exact-instance/signed-task scoped (no sibling aggregation); reads only binary front matter until the closing delimiter with fail-closed canonical validation and returns each participant actually present (level-ordered) plus report paths; the architect reads full reports on demand. Never claims expected/missing participants. |
| `promote_task` | ● writer/move | ● | — | Implemented in card 009: archives the signed current task to `past/<header-date>-<task_id>.md` (finalized header plus verbatim body) and any findings bundle present to `past/findings/<task_id>/`, removing sources only after verified copies; divergent collisions rejected, partial failures resumable, post-success `task_id` lookup returns the existing receipt with zero writes. Validates no participants and interacts with the central index in no way. Never automatic promotion or approval. |
| `search_past_tasks` | ● decider ranking | ● | — | Implemented in card 010: read-only, exact-instance only (no coordination-index use); required-keyword full-text retrieval over strict-v2 `past/*.md` children, tier-first deterministic order, decider lots of 20 (header metadata only, never bodies) over a 200-candidate window, whole-window `decider_unavailable` keyword fallback, and `limit`/`offset` pagination. Cross-instance/index-locator search from the source card was superseded by operator decision. |

Notes on individual evolutions:

- `sign_task` writing the file removes per-agent header emission variance and
  mechanical write tokens; content tokens for the task body itself remain the
  author's local work by design.
- Gate availability is two predicates: *registered* (canonical registry;
  used by `select_gates`) and *launchable* (registered + materialized +
  available in the harness; checked by the architect before delegation).
- Participant identity for findings is declared (`participant_id`, validated
  against the canonical registry only; no session or expected-participant
  list exists). It is recorded as declared, without claiming authentication.
  Idempotency is first-submission-wins on `(family_id, instance_id, task_id,
  participant_id)` plus the canonical `submission_sha256`: identical retry
  returns the existing receipt without rewrite/reanalysis, divergent
  resubmission is rejected without overwriting.

## Findings, summary, promotion, and search (Markdown-first)

- Detailed reports are Markdown files, one per participant, written by Harpia
  (not by reviewer/gate filesystem writes) under
  `.harpia/tasks/findings/<task_id>/<participant_id>.md` in the resolved
  instance where the current task lives. Reviewers and gates remain read-only
  for project files; the MCP participant operation is the controlled write
  boundary.
- Each report carries structured YAML front matter (participant, task/family/
  instance identity, `submission_sha256`, level-ordered summarized entries
  with compact `system_one_review`: raw status/alerts/diagnostics plus one
  closed disposition — `consistent`/`flagged`/`human_review_required` — and
  alert-derived triage tags kept separate from severity) followed by the
  complete detailed finding list in the body. Front matter is what
  `resume_findings` consumes (binary front-matter-only, fail-closed); bodies
  are fetched on demand. This Markdown-first shape can be indexed by a future
  database without adopting one now.
- There is no session record and no expected-participant registry (operator
  decision in card 007): whoever actually submits is recorded, report files
  present are the evidence of submission, and `resume_findings` never reports
  missing participants. Card 009 superseded its former completeness premise
  by operator decision: `promote_task` validates no participants (see
  below).
- `promote_task` (implemented in card 009) archives the signed current task
  to `past/<header-date>-<task_id>.md` with the finalized header and
  verbatim body, and preserves any findings bundle present under
  `past/findings/<task_id>/`, linked by `task_id`, so the review history
  remains traceable. Sources are removed only after verified copies;
  collisions and partial moves are reported and resumable; promotion never
  deletes detail and never interacts with the central index.
- `search_past_tasks` (implemented in card 010) exists so the architect does
  not open dozens of archived files: required keywords retrieve candidates by
  local full-text tiers over the resolved instance's strict-v2 archives, the
  decider ranks header metadata (never bodies) in lots of 20 for the
  architect's specific standalone question, and only one bounded ordered page
  (with paths) returns. Matches beyond the 200-candidate evaluated window are
  unreachable by pagination in v1 and disclosed; no database/persisted index
  exists. A future database may replace file scanning behind the same
  contracts.

## Recreated execution sequence (proposal, pending operator approval)

Card 000 is closed. Every following card is serial, TDD-first, with the
architect-owned full-suite run before isolated reviewer review, relevant
specialized gates, a final context-reviewer handoff, and operator disposition
between cards. No card authorizes the next by itself.

1. **001 — Local identity and discovery (config only).** Identity v2 model in
   `project_config.py` (no branch), `resolve_local_instance` with
   climb-to-nearest-valid-ancestor semantics, typed errors, explicit legacy-v1
   migration helper; legacy registry untouched. Old→new: split of old 001.
2. **002 — Best-effort central coordination index.** Durable user-data v2
   index, register/reconcile/self-heal, master anchoring from local role,
   duplicate/moved/stale reporting, pending derivation, legacy flat-registry
   migration read, exclusive-temp write. Old→new: split of old 001.
3. **003 — Creation and manual derivation flows.** `harpia init` (new master;
   same-name prompt: worktree → derived flow, no → fail) and `harpia dev
   setup` (first Harpia checkout registers master; later checkouts register
   derived worktrees; reruns idempotent), local success independent of index
   availability. Old→new: rest of old 001. Implemented with Q1 (multiple
   same-name families fail explicitly before writes) and Q2 (unavailable
   index proceeds locally and reports `coordination: unavailable`); the
   former Q3 smallest-known-instance fallback is superseded by the
   newest-instance parent under the graph model, and Q4 (Git common-dir
   hint) remains deferred. Explicit generic healing is now
   `harpia reconcile` for presented instances: rerunning `dev setup`
   retries its own checkout coordination, while `init` cannot re-register
   an initialized folder.
4. **004 — Instance metadata and reconciliation without Git dependency
   (implemented equivalent under the graph model).**
   `HARPIA-INSTANCE-GRAPH-RECONCILIATION-001` replaced stored-role identity
   with a rootless derivation graph and implemented the pure reconciliation
   report plus CLI `harpia reconcile` (family-scoped, heal-only
   moved/edge, no Git authority); locators/edges and
   stale/duplicate/pending reporting. Old→new: old 002, minus
   branch-as-fact. Next in sequence was 005.
5. **005 — Harpia worktree preparation (automatic derivation; implemented).**
   `HARPIA-WORKTREE-PREPARATION-005` extended the existing generic
   `create_worktree` with `none|recreate|copy` preparation under the graph
   model (explicit source instance, exactly one source harness,
   source-inventory `recreate` or recognized-artifact `copy`, tracked
   destination `.harpia/project.yml` fails before writes, rollback of
   preparation artifacts only, best-effort registration after local commit).
   Old→new: old 003. Next in sequence is 006.
6. **006 — Local MCP contracts (implemented).**
   `HARPIA-LOCAL-MCP-CONTRACTS-006` plus corrective
   `HARPIA-LOCAL-MCP-CONTRACTS-006-CORR-001`: `decide_stack`
   project-independent (`description` only, no origin/instance);
   `select_gates` resolved solely via `resolve_local_instance` with
   caller-supplied IDs validated against the canonical registry (Q6) and
   identity disclosed on selected/pending; `implement_stack` resolve-first
   at the resolved root with a coordination receipt; `sign_task` creates
   header-only `current.md` through the bounded writer under the
   ≤5-line/`overwrite` state machine with archive-on-overwrite and
   identity-only coordination (Q1–Q5, Q7 as recorded in `decisions.md`);
   `harpia_review_findings` exact-instance-bound (read-only at card 006;
   participant persistence added by card 007 below). Old→new: old
   004. Next in sequence was 007.
7. **007 — Review findings submission and `resume_findings` (implemented,
   plus CORR-001).** `HARPIA-REVIEW-FINDINGS-SUBMISSION-007` plus corrective
   `HARPIA-REVIEW-FINDINGS-SUBMISSION-007-CORR-001`: dual-mode
   `harpia_review_findings` (write-free advisory; one complete
   mandatory-field participant batch analyzed and persisted as one detailed
   Markdown report per declared participant, no session/expected-participant
   registry, first-submission-wins idempotency) and read-only
   `resume_findings` returning front-matter summaries plus paths for
   participants actually present; Stage 2 reviewer/gate/architect
   instructions aligned to the frozen contract. Old→new: old 005, plus the
   new resume function. Next in sequence was 008.
8. **008 — Reviewer/gate permissions and agent contracts (skipped by
   operator decision, 2026-12-11; deferred).** Canonical
   architect/reviewer/gate instructions and narrowest representable MCP access
   for the submission/resume flow; unsupported harness restrictions disclosed,
   never silently broadened. The Stage 2 instruction alignment from card 007
   stands; permission narrowing/materialization is deferred and may be
   revisited on real evidence in a later card.
   Old→new: old 006.
9. **009 — `promote_task` and archive (implemented).** The source card's
   completeness and central-index-marking premises are superseded by
   operator decision: no participant validation (no session or
   expected-participant registry exists; the bundle is archived as
   present) and no central-index interaction (identity-only schema
   unchanged). Archive date is the signed header date; the archived task
   carries the finalized header and verbatim body, and any findings bundle
   present is preserved under `past/findings/<task_id>/`; idempotent,
   collision- and partial-move-aware, with a zero-write post-success
   `task_id` receipt lookup. Old→new: old 007.
10. **010 — `search_past_tasks` (implemented).** Operator decisions
    superseded the source card's optional-keyword, metadata-only,
    cross-instance, and return-all premises: required keywords, pure-Python
    non-recursive full-text tiers over only the resolved instance's
    strict-v2 `past/*.md` children (no retrocompatibility, no index use),
    decider lots of 20 over a 200-candidate window with labelled fallback,
    and `limit`/`offset` pagination; conditional architect guidance sits
    outside the canonical cycle. New. Next in sequence is 011.
11. **011 — End-to-end verification, adoption, and migration closure.**
    Deterministic integration across all flows; adopt the model on this
    machine's Harpia checkouts (main checkout registers master first, then the
    existing worktrees derive); transfer durable facts to permanent context;
    delete this temporary document and its index entry. Old→new: old 008
    plus adoption/closure.

## Decisions still to close inside their cards

- Same-display-name `init` when several families match (selection UX).
- How the current task reaches reviewers running in a derived instance.

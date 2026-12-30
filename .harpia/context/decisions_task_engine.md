# Task engine decisions

Forward-impact decisions for the task-engine domain: task signing, gate
selection, finding review and submission, promotion, past-task search, and
Git worktree creation. Register rules and cross-cutting decisions live in
`decisions.md`, which also owns the consolidated accepted residual-risk
register; structure and flow detail live in `task_engine.md`.

## Confirmed

- Resolve `select_gates` solely through local instance resolution without
  consulting the installation registry or central coordination.
- Keep version-2 task-signature metadata pure and deterministic in the
  `tasks.signing` core. Normalize and validate caller-supplied task kind and
  lineage, cap explicit keywords at 15 values and 64 characters per value,
  and cap fallback keywords at 15 after deterministic deduplication. Reject
  serialized YAML front matter over 4096 UTF-8 bytes. Do not include the
  unused `corrective_loop_subject` field in version-2 headers; preserve
  archived version-1 task records unchanged. Finalization preserves task
  identity and remains non-writing. The engine/MCP `sign_task` use case
  reuses this pure core and writes: it supersedes the former pure/no-write
  `sign_task` contract. Corrective lineage remains in `kind`, `origin_task`,
  `replacement_task`, and `accepted_findings`; explicit operator bypasses and
  corrective-cycle lifecycle events are structured in the task body, outside
  the signed header. Neither the pure core nor the writing use case validates
  or structurally indexes those events; `search_past_tasks` keyword-searches
  archived bodies locally as plain text but does not structurally index
  lifecycle events.
- `sign_task` contract (card 006 Q1–Q3, Q5): boolean `overwrite` (default
  false) — refusal remains the default and `overwrite=true` is the consented
  path recording declared operator consent relayed by the architect, not
  cryptographic authentication. Literally line-based pre-check: the architect
  classifies before calling and the tool re-classifies authoritatively;
  absent means create; a regular file with at most 5 lines (including
  empty/placeholder) is replaced as empty without the flag; byte-identical
  generated content returns an identical receipt with no rewrite; more than 5
  lines and not identical refuses with zero writes unless `overwrite=true`,
  in which case the predecessor is archived verbatim in the same bounded-
  writer transaction at `.harpia/tasks/past/<date>-<token>.md` (an existing
  archive path aborts everything); non-regular, symlinked, unreadable, or
  non-UTF-8 targets are refused always. The created file contains only the
  serialized signed header (no skeleton headings); the architect appends the
  first body text at EOF and never edits the header. The narrow manual bypass
  applies only when the tool call was actually attempted and failed/
  unavailable, only with explicit operator authorization, recorded as an
  `operator-bypass` lifecycle event and never claimed as tool-signed evidence.
- The coordination index stays identity-only (schema unchanged, no task data,
  no task pointer/header hash stored): `sign_task`/`implement_stack` attempt
  best-effort identity registration after local success and report the
  derived coordination state on the receipt, and index failure never rolls
  back local work. `implement_stack` resolves first at the resolved root;
  `select_gates` discloses resolved identity on selected and pending results.
- Participant review-context loading requires a literal `## Acceptance
  criteria` heading in task bodies (`tasks/review_sources.py`); synonyms are
  rejected despite a valid signed header. The task-authoring skill mandates
  the literal heading.
- Use the configured System One provider to classify only the currently
  available, registered optional gates from the locally read current-task
  header, after sole `resolve_local_instance` resolution (before registry or
  decider use; central registration not required), with caller-supplied IDs
  validated against the canonical registry and resolved
  `family_id`/`instance_id`/`resolved_root` disclosed on selected and pending
  results. `yes` selects a gate, `no` omits it, and `unclear` is treated as
  yes. Launch follows the two-gate rule: at most two suggested gates launch
  without another confirmation; more than two stop for the operator to choose
  launching all or a subset, without ranking or recommending any subset.
  Pending outcomes require manual handling and never mean all or no gates.
  Keep the mandatory independent reviewer pair and final context review
  outside optional gate selection. No probability threshold or automated live
  provider call is approved.
- Enrich `select_gates` with per-gate scope/guardrail questions derived from
  the canonical gate descriptions (data in the use case, because `AgentEntry`
  carries no description), and append at most 4096 characters from the fixed
  `.harpia/context/objectives.md` after the signed header, with a separator
  guard so the excerpt never fuses with the closing `---`. Missing, empty,
  unreadable, invalid, symlinked (including symlink loops), or non-regular
  objectives fall back to header-only state and never fail or pend selection;
  only that fixed file is read, so the task body and credentials are never
  included. Existing `yes`/`no`/`unclear`/`pending` semantics are unchanged.
- `harpia_review_findings` is one combined MCP operation over a shared typed
  engine use case with two modes. Advisory mode (no `participant_id`):
  flexible agent-authored records, recognized ID/content/reference aliases
  normalized, extra JSON-safe fields preserved, missing IDs `null` at the
  original input position, isolated human-review fallback per malformed
  record, empty/all-malformed inputs returning before resolution without any
  read or decider call, exact-instance binding for valid inputs (subdirectory
  means owning instance; invalid/sibling targets never read another
  instance's task and never reach the decider), sequential five-dimension
  System One analysis, no writes, and no automatic correction/promotion.
  Participant mode (declared `participant_id` validated against the canonical
  agent registry, recorded as declared with no authentication claim) is the
  controlled write boundary: exactly one complete batch per participant;
  mandatory detailed fields per finding (unique normalized `id`,
  non-negative unique `position`, valid `level`, non-blank
  `summary`/`cause`/`impact`/`evidence`/`violated_criterion`/`detail`/
  `potential_solution`, at least one reference); all-or-nothing sanitized
  position/field rejection before decider construction/calls or writes;
  strict version-2 signed-header derivation of `task_id` (the same definition
  `resume_findings` uses; a loose header rejects participant submission); and
  persistence of exactly one deterministic Markdown report per participant at
  `.harpia/tasks/findings/<task_id>/<participant_id>.md` through the bounded
  writer (symlinked chain/target refused; no caller-supplied path or task id).
  There is no review-session record and no expected-participant registry or
  completeness claim: report files present are the evidence of submission.
  Front matter is a deterministic field-by-field projection of the payload
  (level-ordered summarized entries plus server-derived identity and
  `submission_sha256` bound to `(family_id, instance_id, task_id,
  participant_id)`); Harpia never summarizes prose, and the body carries the
  complete detailed finding list with grouped per-finding System One
  evidence. Idempotency is desired-state-first and first-submission-wins: an
  identical canonical retry returns the existing receipt without rewriting or
  reanalyzing, a divergent resubmission is rejected without overwriting, and
  provider-unavailable or ambiguous analysis still persists as
  `human_review_required`. The compact `system_one_review` preserves the raw
  status (`no_suspicion_detected`/`alert_detected`/`human_review_required`),
  alerts, and diagnostics, and derives exactly one `disposition` (`consistent`
  for `no_suspicion_detected`, `flagged` for `alert_detected`,
  `human_review_required` otherwise) plus `triage` tags from alert types only
  (`possibly_excessive`: `OVERENGINEERING_CANDIDATE`,
  `DEFENSIVE_ONLY_CANDIDATE`, `SOLUTION_SCOPE_EXPANSION`; `needs_attention`:
  `EVIDENCE_INCONSISTENCY`, `SCOPE_CLAIM_INCONSISTENCY`,
  `REACHABILITY_CONFLICT`, `CRITERION_MISMATCH`). No accept/mandatory
  decision is recorded: severity remains the declared `level`, and obligation
  remains the operator's disposition.
- `resume_findings` is a separate read-only MCP/engine operation:
  exact-instance and strict-signed-task scoped (no sibling aggregation),
  binary front-matter-only parsing with fail-closed canonical validation,
  returning each participant actually present (level-ordered within
  participant) with report path, `submission_sha256`, and compact summaries,
  never claiming missing participants and never parsing bodies. The closed
  `harpia_review_findings` output schema discriminates the two modes (`anyOf`).
  Reviewer/gate/architect instructions require the one-batch structured
  submission, `resume_findings` consumption with severity-first presentation
  keeping disposition and triage separate and unmerged, and write-free
  advisory analysis after consolidation; they claim no reviewer/gate
  permission narrowing.
- The finding-review gate diagnosis retains five dimensions in one compact
  decision call. The state contains objective, scope summary, acceptance
  criteria, and bounded included/excluded scope aggregates when available;
  the complete task body is never retried or sent to the decider. Finding and
  context budget overflow is distinct from context unavailability, produces a
  safe human-review result, and makes no provider call. `alert_detected`
  requires two confident alert dimensions at dominant probability `>=0.65`
  and margin `>=0.15`, or one strong alert dimension at `>=0.85` and `>=0.30`.
  `no_suspicion_detected` requires at least four of five benign dimensions at
  `>=0.55` and `>=0.10`, with no confident adverse non-alert dimension; all
  other outcomes are `human_review_required`. Batch aggregation gives alert
  precedence, then human review, then no suspicion. Automatic
  correction/promotion remain false, and severity/operator disposition remain
  outside System One. Do not add a global findings-count limit or registry
  authentication to this tool; participant validation checks declared registry
  membership only and claims no authentication.
- `promote_task` validates no participants of any kind — no expected-
  participant set, session completeness, minimum report count, or required
  reviewer/gate submission exists, and the findings bundle is archived exactly
  as present (absent/empty bundle valid; any receipt participant echo is
  present-only and informational). Writes are confined to the signed current
  task and its findings bundle and their two `past/` destinations; the tool
  does not read, write, or require the central coordination index. Finalization
  is declared by the caller (`status` `promoted`/`deprecated`, with
  `replacement_task` required for `deprecated`); the archived file is the
  finalized serialized header plus the verbatim body with signed identity
  preserved, and the archive date is the signed header date. After success,
  an optional validated `task_id` lookup key (never a path) returns the
  existing receipt with zero writes. The tool never decides: no automatic
  approval, correction, next-task creation, report deletion, or prior-archive
  rewrite.
- `search_past_tasks` is a read-only instance-bound MCP/engine operation: no
  family/sibling expansion and no coordination-index read or write. Keywords
  are required and never optional; retrieval is pure-Python, non-recursive,
  full-text grep over only the direct `.md` children of that instance's
  `.harpia/tasks/past/` (no shell/grep command), with no retrocompatibility:
  only strict version-2 parseable archives are eligible, and legacy/BOM/
  malformed/symlinked/non-regular/unreadable files are skipped with a
  disclosed count. Ordering is by match tier first (`header_keywords`, then
  other header fields, then body only), then decider relevance precision. The
  decider receives only compact header metadata — never task bodies — in
  bounded lots of 20 over an evaluated window of 200 candidates per call; any
  provider/service/malformed failure degrades the whole window to
  deterministic keyword order labelled `decider_unavailable` with null
  relevance fields, and only `relevant` candidates are rankable in decider
  mode. Results are paginated with `limit`/`offset` (default page 10, maximum
  `limit` 50); matches beyond the 200-candidate window are unreachable by
  pagination in v1 and are disclosed via counts/`truncated_evaluated`, and
  pagination is stateless. The bytes presence phase folds case for ASCII
  only. No signed current task is required, no database/persisted index/
  cache/cursor exists, and the operation writes nothing. Architect guidance is
  one conditional "Past-task search" section outside the numbered canonical
  cycle: deliberate, non-routine use only when a concrete question about
  prior work exists (never automatic per cycle, never discouraged when such a
  need exists), preferring this tool over manually searching `past/`.
- Keep generic Git worktree creation in one typed engine use case shared by
  CLI and MCP. Require explicit `new` or `existing` local-branch mode,
  validate before side effects, show and confirm the exact resolved target in
  CLI, and require MCP callers to pass the exact target without claiming
  Harpia verifies prior confirmation. Use structured Git argv, scope hook
  suppression and `DEVNULL` stdin to this operation, and normalize Git
  inspection/path failures at the CLI boundary.
- Generic worktree creation supports optional Harpia preparation (`none` by
  default, `recreate`, or `copy`): CLI `worktree --prepare
  none|recreate|copy`; MCP `create_worktree` gains exactly one optional
  `preparation` parameter and a compact receipt; no caller-supplied identity,
  harness, inventory, or index parameters exist. Preparation resolves the
  source instance server-side from the Git source root before Git side
  effects, requires exactly one source harness (`harnesses[0]`; the global
  configuration is not consulted), and mints graph-model derived identity from
  that source instance (same `family_id`, new `instance_id` and `created_at`,
  `derived_from_instance_id` set to the source; no role field and never the
  newest-indexed parent used by manual flows), using the source policy and
  reviewer models. When `recreate` generates an inventoried agent, use its
  recorded generation profile, not a guessed recipe or a substituted agent
  set; preserve the recorded profile when preserving the existing definition.
  `copy` copies only planner-recognized native artifacts, never the source
  `.harpia/project.yml` or unrecognized source files, skipping and reporting
  missing recognized paths and failing before writes on unsafe recognized
  source entries. A tracked destination `.harpia/project.yml` fails
  preparation before any preparation write; no replacement flow is provided.
  Failures after Git creation roll back preparation artifacts only and report
  the surviving worktree and branch. Central coordination registration is
  best-effort after the local preparation commit and never rolls it back.
  Generic branch/path semantics are unchanged.

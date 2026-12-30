# Task engine architecture

Task-lifecycle flow detail: task signing, optional gate selection, finding
review and participant submission, findings resume, task promotion,
past-task search, and generic Git worktree creation. Cross-cutting
boundaries stay in `architecture.md`; forward-impact decisions for this
domain live in `decisions_task_engine.md`; accepted residual risks are
consolidated in `decisions.md`.

Load this document only for work on the task engine or its MCP/CLI adapters.

## Implemented generic Git worktree flow

```text
CLI worktree / MCP create_worktree
  -> typed CreateWorktreeRequest
  -> shared engine create_worktree use case
  -> Git subprocess boundary
  -> CLI/MCP result presentation
```

The use case validates the source repository, branch mode/state, and destination
before creation. CLI confirms the resolved destination interactively; MCP requires
an explicit target path and relies on caller-side confirmation, which Harpia cannot
verify. Git commands use argv and the requested source repository, suppress hooks
for this operation, and receive no inherited stdin. The subprocess boundary removes
a named set of Git repository/discovery environment overrides, but does not remove
Git configuration injection variables (`GIT_CONFIG`, `GIT_CONFIG_PARAMETERS`,
`GIT_CONFIG_COUNT`, and indexed config variables); the operator accepted this
coverage uncertainty as a Low residual. Destination validation and Git's later
path-based creation are not atomic; the local parent/symlink race remains an
accepted Informational residual.

With explicit preparation `recreate` or `copy`, the same use case resolves the
source instance server-side from the Git source root before Git side effects
and requires exactly one source harness (`harnesses[0]`; the global
configuration is not consulted). Callers supply no identity, harness,
inventory, or index parameters: CLI adds `worktree --prepare`, and MCP adds one
optional `preparation` parameter returning a compact receipt, while detailed
created/preserved/skipped file lists stay in the internal engine result printed
by the CLI. The default `none` mode remains generic for a plain Git source, but
automatically enters the inheritance path when local-instance resolution finds
a valid Harpia project with exactly one supported persisted harness.
Destination identity is minted from the source (same `family_id`, new
`instance_id`/`created_at`, `derived_from_instance_id` set to the source;
graph model, no role field). In the working tree, `recreate` uses the
shared inventory renderer for missing agent targets, selecting the recorded
generation profile and applying the source project settings. Existing
destination agent definitions and their recorded profiles are preserved
without choosing a renderer. `copy` copies only planner-recognized native
artifacts, never the source
`.harpia/project.yml`, skipping and reporting missing recognized paths
and failing before writes on unsafe recognized source entries. In the automatic
path, destination identity is always derived from the source; each configured
native root is handled independently, an existing Git-materialized root is
accepted without inspection or replacement, and an absent parent root is copied
through the bounded writer. An existing destination marker is replaced only
after a no-follow, nonblocking regular-file snapshot supplies expected bytes to
the writer. Automatic source resolution still follows symlinked `.harpia`
metadata and can therefore adopt an external identity/harness; the operator
rejected that source-marker observation as excessive defensive development for
the currently reachable flow, but it remains a disclosed limitation rather
than a fixed guarantee. A valid source with multiple or unsupported harnesses
fails explicitly before Git side effects. An invalid zero-harness marker
combined with a project policy can still fall back to generic creation because
source-resolution invalidity is caught with the not-found case. The shared
reader also accepts `..` components in caller-supplied paths; its current
production caller supplies a fixed marker path, and the operator rejected this
observation as excessive defensive development. Failures after Git creation
roll back preparation artifacts only, report the surviving worktree and
branch, and are followed by best-effort central registration after the local commit
(`registered|pending|unavailable`), which never rolls back local files.

## Implemented finding-review flow

```text
MCP harpia_review_findings(directory, findings [, participant_id])
  -> mode: advisory (no participant_id)
       flexible translation, per-position sanitization, write-free full result
     | participant (declared participant_id)
       strict all-or-nothing batch validation (sanitized position/field)
       -> resolve_local_instance(directory) (exact instance binding)
       -> strict signed current-task header -> task_id (resume's definition)
       -> declared participant validated against the canonical agent registry
       -> canonical submission_sha256; identical retry -> existing receipt
       -> sequential keyed decisions through the configured System One provider
       -> deterministic front-matter projection + detailed body rendering
          (tasks/review_report.py)
       -> bounded-writer persistence of exactly one participant report
          .harpia/tasks/findings/<task_id>/<participant_id>.md
       -> compact receipt (mode/identity/path/hash/outcome/aggregate status)
  -> closed mode-discriminated MCP output schema (anyOf branches)

MCP resume_findings(directory)
  -> typed ResumeFindingsRequest -> engine resume_findings use case
      -> resolve_local_instance(directory) + strict signed header
      -> binary front-matter-only parse of reports actually present
         (fail-closed canonical validation; bodies never decoded/parsed)
  -> per-participant summaries + report paths; writes nothing
```

Advisory mode preserves the supported ID/content/reference aliases and
JSON-safe optional fields without a rigid finding schema. Missing IDs remain
nullable and the original array position is authoritative; malformed records
produce sanitized `human_review_required` results and do not abort later
records. For inputs with at least one valid finding, the advisory use case
resolves the exact local instance first (a subdirectory resolves to its
owning instance; an invalid nearest marker never climbs to a valid ancestor)
and reads only that resolved root's current task — never another instance's
task, reviewer reports, or registry state — and performs no writes or
automatic actions; invalid resolution uses the same sanitized fallback and
never reaches the decider. Empty or all-malformed advisory inputs return
before resolution, without reading a task or calling the decider.

Participant mode is the controlled write boundary: reviewers/gates never
write report files directly. One complete batch is validated before decider
construction/calls or writes (unique normalized `id`, non-negative unique
`position`, valid `level`, all mandatory text fields, ≥1 reference; sanitized
position/field errors only); the strict version-2 signed header — not the
loose advisory context loader — derives `task_id`, while review-criteria
context is still loaded for analysis. Analysis uses one sequential
five-dimension decision over bounded compact state: objective, scope summary,
acceptance criteria, and optional bullet-only included/excluded aggregates;
complete task bodies are never retried or sent. Finding/context overflow
produces distinct diagnostics without a provider call. An alert requires two
confident alert dimensions at `>=0.65`/`>=0.15`, or one strong alert at
`>=0.85`/`>=0.30`; no suspicion requires four benign dimensions at
`>=0.55`/`>=0.10` with no confident adverse non-alert dimension. Otherwise
human review is required, and batch aggregation gives alerts precedence.
`tasks/review_report.py` owns the
deterministic report: YAML front matter with server-derived identity,
`submission_sha256`, and level-ordered summarized entries copied
field-by-field, followed by the complete detailed body with grouped
per-finding System One evidence (multiline field text indented under its
bullet with structural markers escaped; headings carry level). The compact
`system_one_review` preserves raw status/alerts/diagnostics and derives one
closed `disposition` plus alert-derived `triage` tags; severity remains the
declared `level`, with no accept/mandatory decision and no automatic
correction or promotion. There is no session or expected-participant
registry: identical canonical retries return the existing receipt without
reanalysis, divergent resubmissions never overwrite, and provider-unavailable
or ambiguous participant batches still persist as `human_review_required`.

`resume_findings` reads only collected front-matter bytes until the closing
delimiter, so an invalid-UTF-8 body cannot block it, and rejects
non-canonical front matter fail-closed; alert status permits only the
explicitly informational budget diagnostics, while malformed-response
diagnostics remain subject to coherence validation. It is scoped to the resolved
instance (no sibling aggregation), returns only participants actually
present, and never claims expected/missing participants; the architect reads
full bodies on demand via the returned paths. Accepted alias-normalization,
diagnostic-coverage, rendering, parser, and test-coverage residuals remain
documented in `current_state.md` and `decisions.md`.

## Implemented task-signature flow

```text
MCP sign_task(directory, metadata, overwrite=false)
  -> typed SignTaskRequest(directory, TaskDraft, overwrite)
  -> resolve_local_instance(directory) (exact instance)
  -> pure task-signature normalization/serialization (tasks.signing core)
  -> existing-file state machine at .harpia/tasks/current.md
       absent -> create | <=5 lines -> replaced_empty
       byte-identical -> identical (no rewrite)
       >5 lines -> refuse unless overwrite (archive predecessor verbatim
                  in the same bounded-writer transaction, then replace)
       unsafe target -> refuse always
  -> bounded-writer creation of header-only file
  -> best-effort identity-only coordination (no rollback)
  -> SignTaskResult receipt via MCP translator
```

Task signing/finalization in the pure `tasks.signing` core still validate
caller-supplied kind and lineage, preserve task identity, cap explicit
keywords at 15 normalized values of at most 64 characters (fallback keywords
deterministically deduplicated and limited to 15), and reject serialized YAML
front matter above 4096 UTF-8 bytes; `finalize_task` remains non-writing.
The engine `sign_task` use case reuses that core and is Kernel-controlled
creation: it never accepts a task body, writes only the serialized signed
header (no skeleton) through the bounded writer, and applies the state
machine above authoritatively — byte-identical retry is determined by the
tool, `overwrite` is declared operator consent relayed by the caller (not
authenticated identity), an existing archive path aborts the whole overwrite
transaction, and non-regular/symlinked/unreadable/non-UTF-8 targets are
refused even with `overwrite=true`. The receipt carries task identity,
header, resolved path/root, outcome, `header_sha256`, coordination
state/diagnostic, and on overwrite the previous identity/hash and archived
path; predecessor archive identity accepts validated YAML `date`/`datetime`
dates and strips a leading BOM for parsing only, with unsafe/overlong ids
falling back to a bounded `unknown-*` token. The canonical architect
contract mirrors this flow: the architect never creates or writes
`current.md` itself, classifies the resolved file before calling, informs
the operator and obtains explicit consent before a >5-line overwrite (only
an explicit yes sets the flag), appends the first body text at EOF without
editing the header, and may use the narrow recorded `operator-bypass` only
when the tool was attempted and failed/unavailable under explicit operator
authorization.

## Implemented task-promotion flow

```text
MCP promote_task(directory, declared finalization, optional task_id lookup)
  -> typed PromoteTaskRequest
  -> resolve_local_instance(directory) (exact instance)
  -> strict signed current-task header + declared finalization validation
       (status promoted/deprecated; deprecated requires replacement_task)
  -> tasks/promotion.py archive_current_task (narrow move owner)
       write and verify archived task, copy and verify findings bundle,
       remove sources only after verified copies
  -> PromoteTaskResult receipt via MCP translator (closed output schema)
```

`promote_task` archives the signed current task to
`.harpia/tasks/past/<header-date>-<task_id>.md` (finalized header plus
verbatim body) and any findings bundle present to
`.harpia/tasks/past/findings/<task_id>/`. It validates no participants
(no session/expected-participant registry exists) and interacts with the
central coordination index in no way. Identical destinations are
idempotent, divergent collisions are rejected, partial failures report
surviving/resumable state, and a post-success validated `task_id` lookup
returns the existing receipt with zero writes. The canonical architect
contract carries the promotion flow and failure playbook.

## Implemented past-task search flow

```text
MCP search_past_tasks(directory, question, keywords, limit=10, offset=0)
  -> typed SearchPastTasksRequest (required keywords; non-blank question)
  -> engine search_past_tasks use case
       -> resolve_local_instance(directory) (exact instance only;
          no signed current task, no coordination-index read)
       -> tasks/past_search.py scan_past_tasks (read owner)
            non-recursive pure-Python grep of direct past/*.md children
            in name order; strict version-2 headers only, others skipped
            and counted; tiers header_keywords > header > body
       -> deterministic evaluation order, first 200 candidates evaluated
       -> DecisionService.answer_many in lots of 20 (header metadata only,
          never bodies) or whole-window decider_unavailable fallback
  -> one tier-ordered page via limit/offset (closed MCP output schema)
```

`search_past_tasks` is a read-only, instance-bound operation: it writes
nothing, reads no coordination index, never expands to family/sibling
instances, and accepts no caller-supplied corpus path, task id, or
whitelist. `tasks/past_search.py` owns the corpus scan — only strict
version-2 parseable direct `past/*.md` children are eligible (no
retrocompatibility for legacy/BOM/malformed files; symlinked, non-regular,
and unreadable files are skipped and counted), `past/findings/` is excluded
by non-recursion, an absent `past/` is an explicit empty result, and an
unsafe existing `past` chain fails closed sanitized. Keyword retrieval is
full-text locally (lowered-bytes presence phase, then exact casefolded
counting on matched files) with tiers `header_keywords`, `header`, then
`body`, followed by deterministic evaluation order (tier, distinct matched
keywords, total occurrences, header date desc, `task_id`, archive path).
The engine use case evaluates at most 200 candidates in lots of 20 against
the stripped standalone question, sending compact header metadata only as
untrusted data. In decider mode only `relevant` candidates return, ordered
tier-first then relevance probability, then deterministic tie-breaks; any
service/decider/malformed failure degrades the whole evaluated window to
deterministic keyword order labelled `decider_unavailable` with null
relevance fields. Pagination (`limit` 1..50, default 10; `offset` >= 0) is
stateless — each call re-evaluates — and matches beyond the 200-candidate
window are unreachable in v1, disclosed via `truncated_evaluated` and the
count fields. The canonical architect contract carries one conditional
"Past-task search" section outside the numbered canonical cycle:
deliberate, non-routine use only for a concrete question about prior work,
preferring this tool over manually searching `past/`, with required
keywords and a specific standalone question.

## Implemented optional gate-selection flow

```text
MCP select_gates(available_gate_ids, directory)
  -> typed SelectGatesRequest
  -> local instance resolution (resolve_local_instance; no registry)
  -> local current-task version-2 header validation at the resolved root
  -> registered optional-gate filtering
  -> enriched per-gate scope/guardrail questions
  -> bounded objectives excerpt append (<=4096 chars, separator-guarded)
     or header-only fallback
  -> configured System One multi-answer decision
  -> typed selected or manual-pending result
```

The selector resolves solely through `resolve_local_instance` before the
canonical registry or any decider is consulted (an invalid nearest marker
fails there; the installation registry and central registration are not
consulted or required), reads only that resolved root's current task YAML
front matter, does not send the task body to the configured provider, and
discloses `family_id`/`instance_id`/`resolved_root` on both selected and
pending results. Caller-supplied `available_gate_ids` are kept (operator
decision Q6) and validated against the canonical registry. Gate
availability is two predicates: *registered* (canonical registry; used by
`select_gates`) and *launchable* (registered, materialized, and available
in the harness; checked by the architect before delegation). Questions are
enriched per gate with scope/guardrail wording held in the use case (derived
from canonical gate descriptions; `AgentEntry` carries no description).
Canonical gate IDs and registry roles are the specific-13 palette
(`http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`,
`screen-design-reviewer`, `system-design-reviewer`, `qa-regression-reviewer`,
`auth-and-secrets-reviewer`, `cli-reviewer`, `performance-reviewer`,
`concurrency-reviewer`, `observability-reviewer`, `filesystem-reviewer`,
retained broad `security-reviewer`); question prefixes use the stage 5–7
tested descriptive labels/scopes (neutral suffix; D-pruned
observability/concurrency/filesystem scopes; broad security scope), with no
api-contracts or docs gate. Legacy participant reports under retired IDs
still resume; new submissions validate only canonical IDs. Decision state
appends at most 4096 characters from the
fixed `.harpia/context/objectives.md` after the header with a separator guard.
Missing, empty, unreadable, invalid, symlinked (including loops), or
non-regular objectives fall back to header-only state and never fail or pend
selection; only that fixed file is read. Header delimiters
must be complete `---` lines, and parsed metadata is checked against the
task-signing contract before use. An
empty available-gate list returns a valid empty selection. For eligible gates,
`yes` is suggested, `no` is omitted, and `unclear` is included in the suggested
set. Launch follows the architect contract's two-gate rule: at most two
suggested gates launch without another confirmation; more than two stop for
the operator to choose launching all or a subset, without ranking or
recommending any subset. Provider/configuration failures return `pending` for
manual handling rather than selecting all or no gates. A non-empty list containing
only ineligible IDs also returns pending without a provider call; however, mixed
valid and invalid IDs are filtered to the eligible subset and may still be sent
to the configured provider. This behavior remains an operator-accepted residual, not a fully
enforced reject-on-any-invalid-input contract. The operator also accepted
residual task-governance, distributable-template, test-coverage, and archived
metadata findings; their exact dispositions are recorded in the corrective task
archive.


# Architecture

Harpia is one Python application with separate CLI and MCP adapters over
shared application use cases. The current installer lifecycle is a Linux-only
bootstrap boundary; it is not a collection of internal services.

## Project-management design

```text
CLI syntax -> CLI translator ---\
                                  -> typed request -> engine/use case
MCP input -> MCP translator ----/                       |
                                              decider -> plan/result
                                              confirmation -> scaffolder
CLI presenter <---------------- result ---------------- MCP presenter
```

The CLI uses Typer with domain command registrations composed in `app.py`;
the MCP `server.py` registers domain modules on the shared `runtime.py`
FastMCP instance. Their managed entrypoints remain
`harpia.adapters.cli.app:main` and `harpia.adapters.mcp.server:main`.
Both adapter trees have a 450-physical-line module budget enforced by layout
tests, with no recorded exceptions. The tests also reject several syntactic
placeholder forms outside package initializers; they do not prove every
substantive helper has a production consumer.

The initial `harpia init` onboarding/reviewer materialization, canonical
project-agent materialization for approved stack implementation and developer
setup, and catalog-backed decision discovery, MCP `decide_stack`, project-independent
`check_stack_compatibility` support lookup, and approved-plan `implement_stack`
flow are implemented. Complete compatibility approval, complete stack
combinations, and application source generation are not.

## Harness registration reconciliation

CLI `harness reconcile` translates terminal interaction into a typed
`HarnessReconcileRequest`; the engine detects compatible harnesses, observes
adapter configuration before consent and registration, and attempts one final
global-config save. External registration and global persistence are separate
effects with bounded compensation, not an atomic transaction. It does not add
an MCP operation or establish live harness health. Current limitations and
operator dispositions are in `current_state.md` and `decisions.md`.

## Implemented stack implementation flow

```text
MCP implement_stack(plan, directory)
  -> typed ImplementStackRequest
  -> engine dispatcher / implement_stack use case
  -> resolve_local_instance(directory) (exact instance; before planning)
  -> persisted project-harness selection
  -> canonical base agents plus explicitly selected component agents
  -> resolve technology skills and validate effective recipients before writes
  -> selected-harness agent/skill write plans anchored at the resolved root
  -> bounded project writer and merged .harpia/project.yml inventory
  -> best-effort identity-only coordination registration (no rollback)
  -> structured MCP result (identity + coordination receipt fields)
```

The operation uses explicit catalog-backed selections and resolves the exact
local instance before selecting the one harness persisted in that project's
metadata; project-local harness metadata is the source of the materialization
target and caller-supplied overrides do not select it. Only `reviewer`/`reviewer-2`
definitions carry a model, via the shared project-over-installation assignment:
project snapshot declarations for the selected harness win, falling back to
installation preferences sliced `[:2]` or omission; model IDs remain opaque
with no format/catalog validation. The
same shared resolver also backs the live MCP `resolve_reviewer_models`
operation (see below), so materialization and launch-time resolution share
one precedence implementation. Developer setup uses that same resolver with
the materialization inputs to report configured reviewer assignment and
semantics; preserved native files may differ and are not assessed by that
setup report.
The plan is an ordered, nonempty `technology_ids` selection; component
agents are explicit. Each automatically selected skill must have a declared
recipient among selected component or canonical base agents, and unknown
recipients fail before writes. Explicit binding is independent of this
automatic routing. It writes agent and skill artifacts plus project
inventory metadata, not application source or starter files. This is not complete
stack compatibility approval or application scaffolding. Existing native
skill targets are preserved; verified pristine agent targets can be replaced
with expected-byte checks, and repeated inventory updates merge
selected entries while retaining unrelated entries. Claude Code carries native skill preload metadata; OpenCode and Codex
include required-skill instructions and the skill resources without claiming
equivalent automatic preload. `implement_stack` resolves and validates the
exact local instance before any planning or write, never substitutes a
sibling master, and its result payloads report created and preserved paths
plus `family_id`, `instance_id`, and `resolved_root`; after the local
transaction commits it attempts best-effort identity-only coordination
registration and reports `coordination`/`coordination_diagnostic` (failure
never rolls back local work and central registration is never required).
Replaced project-config paths are not currently included.

## Implemented selective agent discovery and materialization flow

```text
MCP list_agents(directory?) / materialize_agent(directory, agent_id)
  -> typed ListAgentsRequest / MaterializeAgentRequest
  -> engine dispatcher
  -> exact local-instance resolution for directory-bound calls
  -> registry discovery or resolved-agent/skill planning
  -> bounded native agent, skill, and inventory writes for materialization
  -> structured discovery/materialization result
```

`list_agents` is project-independent when no directory is supplied and reports
registered metadata only. With a directory it resolves the exact local instance,
uses its persisted project harness, and marks an agent materialized only when
the inventory, all resolved required skill package files, and renderer-owned
native agent definition match. Planner/adopter definitions use their dedicated
primary renderer for this comparison. `materialize_agent` adds one registered
agent and its resolved role/approved/bound skills without replacing existing
targets, verifies existing skill artifacts before and after the bounded write,
updates inventory through the bounded writer, and requires a harness restart
followed by selection of `architect`. Planner/adopter onboarding discovers
agents and skills after `implement_stack`, recommends optional additions without
implying removal on decline, and requires explicit operator confirmation
immediately before each optional write. No operation claims hot reload or
launchability from a file or inventory entry alone.

The additive `materialize_agent`, developer-pack materialization, stack
materialization, and directory-bound discovery paths use the shared
`bounded_materialization_scopes` projection. They therefore resolve `vibe-coder`
with bounded task and component write scopes while retaining systemic denies.
`implement_stack` also verifies every
existing required skill package artifact from `plan_skill_materialization`
against canonical package bytes before its bounded transaction commits
inventory. Existing targets must be regular, no-follow files with exact bytes;
unsafe, drifted, incomplete, symlinked, or special targets fail closed, while
missing planned targets remain eligible for the bounded write. These checks do
not claim concurrent linearizability, durable power-loss recovery, or live
harness reload.

The follow-up context-review step remains agent-contract behavior, not an
automatically orchestrated MCP step. Participant submission,
`resume_findings`, `promote_task`, and `search_past_tasks` are implemented
MCP/engine operations (see the finding-review, task-promotion, and
past-task search flows below);
System One analysis stays advisory metadata and cannot correct,
reprioritize severity, or decide promotion — `promote_task` only
mechanically archives caller-declared finalization.

## Implemented reviewer-model resolution flow

The working tree exposes CLI `models show`, `set`, and `clear` through typed
requests and `engine/use_cases/model_configuration.py`. The corrective
implementation no longer references the removed `HarnessSettings.name`:
global output uses detected/compatible/registered harness lists, global
preferences persist through set/clear, and project/local behavior remains
available. Show resolves the local project snapshot through the shared
reviewer-model assignment and materialization assessment; mutations use the
global config save owner or bounded project writer. The presenter redacts
URL-shaped values,
including model identifiers; the global models reader uses a no-follow,
nonblocking final-file open, unlike the shared global loader and installer
finalization's initial reads. Global replacement validates a temporary file and
checks expected bytes, but is not a serialized compare-and-swap. Local rollback
reporting exposes only the recognized metadata target, not all writer recovery
paths. See `current_state.md` and `decisions.md` for accepted limitations.

```text
MCP resolve_reviewer_models(directory)
  -> typed ResolveReviewerModelsRequest
  -> engine dispatcher / resolve_reviewer_models use case
  -> resolve_local_instance(directory) (exact instance)
  -> persisted project harness selects the native format and filters project declarations
  -> shared agents.reviewer_models.resolve_reviewer_model_assignment
     (project single-source > installation sliced [:2] > explicit none;
      positional 1->reviewer / 2->reviewer-2; one model shared)
  -> per-slot source/semantics + materialized status assessment
     (matched/drifted/model_absent/absent/unparseable against native files for
     that harness; parseable model-less evidence is decoupled, not drift)
  -> structured MCP result (identity + drift flag); writes nothing, launches nobody
```

Materialized native `model:` fields are generated evidence only; the live
result is the launch-time source of truth and drift is reported, never
silently trusted. Overall materialized drift is true only for a
present-but-different model; `model_absent` is decoupled evidence. Generic
`create_worktree` flow and semantics are unchanged. The same shared resolver
backs `agents.materialization` reviewer rendering, so the two paths cannot
diverge by construction. The
canonical architect contract resolves through this MCP function before
launching the pair in a new session (session reuse allowed, default call on
none, requested-vs-attested recording, session-failure
disclosure/relaunch), and makes no cross-family claim from launch parameters
alone.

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

## Implemented skill planning and materialization flow

```text
agent registry -> typed role bindings -> explicit approved catalog plan /
typed task or invocation selection / typed verification selection
     -> ResolvedSkillPlan
     -> optional native materialization through the bounded project writer
```

The schema-version-2 `libraries/skills/registry.yml` allowlist (exact
integer `2`) contains 86 portable skill packages. Each package is one
`SKILL.md` body (frontmatter remains name/description only) plus an
optional contained `references/` directory; no production package ships
`references/` files today. Every registry entry carries an explicit,
mandatory technology-only `applies_to` (28 concrete `entity` selectors,
2 `category: storage` selectors with a `data_category` tag for
the data-modeling skills, and `[]` — not stack-derived — for the other
56); the catalog carries no skill references. The loader validates
resource metadata, safe registered paths, classifications, activations,
dependencies, conflicts, selector structure, and references from
repository or installed roots, derives each package root from its
registered source, and enumerates contained reference files
deterministically (regular files only; symlink escapes rejected;
single-file packages load unchanged). The internal body-free projection
`SkillLoader.list_all_metadata()` -> `SkillSummary` (id, name,
description, classification, activations, compatible_roles,
applicability, dependencies, conflicts) is exposed through the
project-independent `list_skills` MCP operation without bodies.
`bind_skills(directory, agent_id, skill_ids)` resolves the exact local
instance, validates explicit non-identity skill IDs and the target agent,
loads the exact project's persisted harness, resolves a bound selection, persists
`skill_bindings` and derived `agent_inventory` in the project config, and
materializes the target agent and selected packages through the bounded
writer. Its receipt directs a harness restart and selection of
`architect`. `applies_to` and `compatible_roles` remain discovery metadata;
dependency and conflict checks belong to typed composition. The implemented
phase boundary is sequential: `implement_stack` creates the baseline,
`bind_skills` retains the target's approved-stack inventory while adding the
confirmed bound group, and a completed binding marker rejects a later
`implement_stack`.

Binding ownership now uses the renderer that owns the target:
planner/adopter baselines are rendered through the dedicated planner and
adopter materializers (the same planners `harpia init` uses), other agents
through the stack-agent renderer, and an existing target must byte-match
that baseline or binding fails closed before writes. Native reads walk
descriptor-relative no-follow parents and open the final component with
`O_NOFOLLOW|O_NONBLOCK`, `fstat`-checking regular-file identity before
reading; the planned replacement carries the verified baseline as
`expected_bytes` to the bounded writer. Binding resolves the exact instance
first with `no_follow_metadata=True` and anchors the config replacement to
the same semantic snapshot bytes in one combined bounded transaction. The
receipt lists only newly created paths as created and unchanged paths as
preserved (the rewritten `project.yml` is no longer misclassified); the
engine reports the one-time-binding rule for a different target after
completion, and composition evidence asserts observable phase-group
ordering. These are deterministic-path guarantees, not concurrent
linearizability: the expected-byte check is a pre-replacement comparison,
not a serialized atomic compare-and-swap against uncoordinated writers.
Accepted residuals remain: the writer replace-open and project-config open
lack `O_NONBLOCK` for a special file swapped in after the type check
(`CORR002-SPECIAL-BLOCK-001`); the MCP adapter collapses ordinary dispatch
`ValueError` diagnostics to `Unable to bind skills`
(`CORR002-MCP-DIAGNOSTIC-001`); repository init
evidence calls the dedicated renderers directly rather than
`initialize_project` (`CORR002-EVIDENCE-INIT-001`); a native-target write
conflict is misreported as a project-config failure
(`CORR002-DIAGNOSTIC-PATH-001`); and rewritten paths appear in neither
receipt array (`CORR002-RECEIPT-CHANGED-001`).

The operator retained the sequential lifecycle and explicitly accepted
concurrency lock/journal work and power-loss/process-kill durable recovery as
out of scope for this correction. Ordinary bounded-writer rollback is the
available recovery for caught write failures; no durable recovery protocol is
claimed. If rollback is incomplete, the engine raises
`BindingRollbackIncompleteError` with instance-relative recovery paths; MCP
returns a fixed incomplete-rollback error with JSON-escaped paths, not raw
exception text or absolute paths. Clean rollback retains generic failure
handling.
`fastmcp-development` is task activated and has no compatible-role restriction
in the registry, but remains available only through explicit contextual
selection.

Approved stack planning resolves explicit canonical technology IDs through
skill-side `applies_to`. Framework and runtime selections require a
graph-related selected language. Skills resolve in selection order, with
storage category selectors before entity selectors for each store and
deduplication; multiple stores are supported. Selectors are structurally
validated and cross-validated against the catalog. Rendering and renderer
skills remain explicit usage-mode selections. The MCP boundary returns
sanitized graph-declared alternatives for valid dependency diagnostics;
mixed canonical and noncanonical graph alternatives can cause the collective
check to suppress all alternatives, an unresolved Low finding. No complete
stack is inferred from descriptions, aliases, candidates, or model output.

Direct materialization supports OpenCode, Codex, and Claude Code native
skill destinations. It copies whole packages (the `SKILL.md` body plus
any contained `references/` files), preserves each existing target file
and unrelated files, and writes new files through `scaffolding.writer`.
Immediately before reading, it rechecks the caller-provided source root,
canonical registered paths, containment, regular-file status, and
symlink state for every package file. This is not independent provenance
authentication and is not an atomic no-follow/descriptor-relative read;
the accepted residual findings `HARPIA-SEC-CORRECTIVE-MEDIUM-001` and
`HARPIA-SEC-CORRECTIVE-MEDIUM-002` remain unresolved, as do the
card-004A accepted residuals `DEV-MED-001` (symlink package-root
substitution), `DEV-LOW-001` (deep-`references/` recursion crash),
`DEV-LOW-002` (flat wheel `references/*` glob gap for nested/hidden
files, guarded by the packaging test), `DEV-LOW-003` (forged-`Skill`
package-file path set), `DEV-LOW-004` (hardlink path-only checks),
`DEV-LOW-005`/`006`/`007` (test-evidence gaps), `DEV-INF-001`
(snapshot/check-to-read TOCTOU), and `DEV-INF-002` (unbounded free-text
provenance, currently 0/86 entries) — see `current_state.md` for the
plain residual descriptions. Initialization does not automatically
materialize a resolved stack skill plan.

## Implemented read-only decision flow

```text
MCP decide_stack(description)
  -> typed DecideStackRequest(description)
  -> validated catalog and configured System One provider settings
  -> sequential factual questions and independent candidate scoring
  -> typed DecideStackResult (no instance/origin)
  -> structured MCP presentation
```

The decision use case is project-independent: it accepts only a description,
with no directory, local-instance resolution, installation registry, or
`invocation_address` check, and its typed result and MCP payload carry no
project origin or instance.
Over the schema-v2 graph it keeps backend language/framework, frontend
technology, and storage proposals separate:
languages by category, frameworks via the incoming `implemented_under`
edges of each scored language, frontend technologies by category, and storage
technologies scored directly.
The result carries `backend_languages`, `backend_frameworks`,
`frontend_technologies`, `storage_technologies`, `evidence`, `missing_information`, and
`next_questions` — no `data_models`, `assumptions`, or `selection_kind`.
Unresolved axes surface in `missing_information`/`next_questions`; there
are no sentinel selections. It performs no filesystem or configuration writes and does not
approve compatibility or generate a complete stack.

The shared decider factory in `decider.factory` constructs the configured
Ollaya or Jev service, or raises the typed `DecisionUnavailableError` for
`provider: none` before creating an HTTP client. Jev uses the fixed TypeSafe
endpoint. For configured runtime use, the factory resolves the non-secret
reference through `SecretStore`; missing storage or credentials fail closed
without a plaintext fallback. For `provider: none`, `decide_stack` raises the
unavailable condition, `select_gates` returns `pending` with no selected gates, and
`review_findings` returns `human_review_required` with the provider-neutral
`decider_unavailable` diagnostic. The MCP `decide_stack` adapter maps its
explicit unavailable exception to the approved sanitized no-provider message.
Gate selection and finding review expose their structured pending and
human-review results, respectively.
Configured-provider transport failures remain distinct: stack decisions use a
generic temporary-unavailability response, gate selection returns pending, and
finding review reports its `ollaya_transport_failure` diagnostic.

Expected decision failures use the provider-neutral `DecisionFailure` contract
in `decider.contracts`, with categories for transport, malformed response,
model mismatch, truncated state, authentication, unknown model, invalid
request, and rate limiting. The Ollaya and Jev adapters translate provider
transport/parsing/status failures into these categories; application use cases
do not branch on provider exception classes or HTTP transport exceptions. The
finding-review diagnostic mapping is deliberately unchanged, retaining the
existing `ollaya_*` strings; unclassified failures use
`review_decision_unavailable`, and exception details are not returned.

Retry behavior is owned by the provider clients rather than a generic installer
or application retry layer. Each client permits at most three total attempts,
retries explicit `httpx.ConnectError`/`httpx.ConnectTimeout` connection
failures and HTTP 408, 429, or 5xx responses, and treats read, write, generic
timeout, broad `OSError`, and unclassified write failures as terminal. Valid
`Retry-After` values are capped at five seconds per wait, with 0.5-second and
1-second fallback waits. A valid existing configuration's explicit request and
connection timeout values remain authoritative during finalization; newly
generated configurations use 120/5 seconds for Ollaya request/connection
timeouts and 30/5 seconds for Jev. The accepted low `T008-RETRY-002`
invalid-`Retry-After` parsing residual remains outside this boundary.

## Implemented contextual-skill MCP flow

```text
MCP search_skills(keywords) / load_skill(skill_id)
  -> typed SearchSkillsRequest / LoadSkillRequest
  -> engine dispatcher
  -> contextual-skill use case and canonical skill loader
  -> typed result
  -> metadata-only search or full-load payload under a closed output schema
```

Search considers contextual skills only, matches case-insensitively when any
keyword occurs in the description, and returns `id`, `name`, and `description`
without bodies or registry-only classification/activation metadata. With no
keywords it returns all contextual skills. Explicit loading returns `id`,
`name`, `description`, `classification`, `activations`, and the full body; the
loader rejects unknown and non-contextual IDs. The MCP routing test stubs both
use-case bindings, so it verifies typed dispatch wiring but not the use-case
bodies in that same path; loader and adapter behavior have separate tests.

## Logging and diagnostic boundary

`harpia.logging.configure_logging` owns shared application logging. MCP stdio
diagnostics are logged separately from protocol stdout; tool middleware records
generic operation lifecycle events without arguments or descriptions. Installer
staging uses the staging root, reconfigures the parent process handler for the
canonical root after promotion, and continuation logs to its managed root.
Uninstall uses stderr-only logging. File-handler setup fails over to stderr if
the managed destination cannot be initialized. The verified logging contract
and accepted security/coverage limitations are maintained in
`observability.md`.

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

## Implemented project-independent catalog and support lookup flow

```text
MCP list_stack_catalog()
  -> typed ListStackCatalogRequest
  -> validated catalog projection
  -> closed categories/id/label MCP result

MCP check_stack_compatibility(category, name)
  -> typed CheckStackCompatibilityRequest
  -> validated catalog category/alias resolution
  -> typed CheckStackCompatibilityResult
  -> closed compatibility MCP result
```

The catalog is schema-version-2 flat YAML: shallow `entities` plus typed
`relations` (11 `implemented_under`, 1 `runs_on` in the current
29-entity, 12-relation catalog), loaded by `catalog.loader` into
validation over duplicate IDs,
alias hygiene, relation endpoints/category pairs/triples, framework/runtime
relation presence, and closed question options sources, with loader-private
adjacency and no public graph type. Both catalog roots require
exact-integer `schema_version` `2`; the outgoing/incoming helpers rebuild
that adjacency per call and fail closed with `CatalogValidationError` on
an unknown relation endpoint instead of yielding partial neighbors on an
unvalidated catalog. `list_stack_catalog` is argument-free
and projects the four compatibility categories (`language`, `framework`,
`storage`, `frontend_technology`) with canonical string `id`/`label`
entries in entity file order. Both tools publish explicit
closed output schemas: every output object rejects undeclared properties, and the
compatibility result declares its nullable fields and string-array
`available_ids`. The lookup accepts exactly one non-blank name in `language`,
`framework`, `storage`, or `frontend_technology`; it does not require or accept
project identity, policy, version, or stack-combination context. Catalog IDs and
curated aliases are case-insensitive and normalized by removing punctuation and
spacing. Unknown and ambiguous names are returned as unsupported without
selecting an entry. The language lookup also matches runtimes reachable via
`runs_on`, mapping the Node.js runtime aliases to the canonical JavaScript
language; substrate names, sentinel names, and rendering-mode names in
`frontend_technology` are unsupported; the storage catalog includes Redis.
The MCP validation middleware applies its category-enumerating message for
`check_stack_compatibility` only when the failure concerns `category`;
missing/wrongly-typed `name` and unexpected arguments get the generic
sanitized message (no category attribution, no echoed values).
These are individual catalog/support discovery tools, not complete compatibility
approval.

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

## Implemented initialization flow

```text
harpia init
  -> invocation-directory and starter-content validation
  -> TerminalInitInteraction
  -> InitializeProjectRequest
  -> explicit engine dispatcher
  -> initialize_project use case
      -> registered-harness selection and deferred System One handling
      -> project-local model selection with global suggestions/fallback
      -> repository-local ProjectPolicy construction and confirmation
      -> mode-specific planner/adopter, context-reviewer, and reviewer plans
      -> coordination-index lookup (identity decision) and reusable
         bounded scaffolding writer
      -> best-effort coordination registration (no rollback)
```

Initialization stops before interaction or writes if any `.harpia` path or a
root `CLAUDE.md` exists. It asks for the repository name first. Starter entries
are `.git`, README/license files, `.gitignore`, `AGENTS.md`, and supported
harness directories; any other root content selects adoption mode without stack
inference. Both modes write local schema-version-2 `.harpia/project.yml` with the
lookup-decided identity (new family root, or a derived instance whose
`derived_from_instance_id` is `newest_instance_id(family)` when the operator
confirms a known same-name family; a root is a `None` parent, never a stored
role), the five core context documents
(including `objectives.md`, scaffolded from template and later
bootstrapped/maintained by the context-reviewer) and task files,
context-reviewer and reviewer-pair artifacts, and only the mode-selected
onboarding agent for the selected project harness. Only registered harnesses
are selectable; multiple registered harnesses are offered only to the
interactive choice, while no registered harness fails before writes and
reports detected/compatible non-operational state. When System One is
undecided, initialization delegates the yes/no choice to shared
`set_system_one`; an explicit no uses provider `none` and presents the
approved `harpia systemone set` hint. Starter-only projects materialize
planner as the primary onboarding agent; adoption-mode projects materialize
adopter as primary. `harpia init` does not materialize `architect`,
`feasibility-tester`, `solution-explorer`, `screen-explorer`, `vibe-coder`, or the 13
registered optional gates. Those canonical agents remain materialized by
`implement_stack`; `harpia dev setup` uses its separate approved pack. OpenCode emits
primary/subagent modes from registry exposure; Codex and Claude Code do not
receive unsupported native mode fields. The selected
onboarding agent uses the `project-discovery` role skill; the context-reviewer receives its registered
context/governance skills. The
template context index carries a bootstrap marker so the context-reviewer knows
that template text is not verified project knowledge. The adopter has a
semantic project-discovery role with Harpia MCP access; the resolved plan starts
permissive rather than read-only. The context-reviewer can
write project files under the same semantic baseline, with project policy and
hard invocation scopes narrowing it when supplied. The selected onboarding agent
and context-reviewer retain systemic secret/credential, installed-core, and
system-resource guards. OpenCode
materialization renders typed per-agent read/edit rules and systemic denials;
Codex and Claude Code keep
the semantic plan but do not receive unsupported native per-agent path fields;
materialized instructions and initialization warnings identify their boundaries
as best-effort. The typed plan continues to describe intended access and reports
`harness_enforced_path_scopes=false` for those harnesses. OpenCode's emitted
path patterns have an accepted root-level mismatch, and its subagent action is
not constrained, so delegation may bypass the caller's native path rules. The
operator also accepted ambiguous context-reviewer wording concerning harness
evidence; actual OpenCode runtime denials were not exercised. These limits are
not claims of corrected enforcement. Existing exact
Harpia agent/skill targets require explicit replacement confirmation, while
unrelated native files are preserved. Reviewer models use project declarations
before installation preferences, distribute one model to both reviewers,
preserve two-model order, and omit the field when both sources are empty;
OpenCode and Claude Code preserve model identifiers as YAML strings, and Codex
uses `developer_instructions`. Project policy remains local metadata. When
  System One is `undecided`, initialization may update the global decider state
  through the shared `set_system_one` use case; it does not change global
  reviewer model preferences.
Interactive initialization always asks for project-local models, even when
global preferences are empty. The
CLI presents all current policy fields with concise descriptions and
requires explicit confirmation before project files are written.
Configurable prompts list full values and matching letter shortcuts, accept
case-insensitive values/shortcuts, retain defaults on empty input, and retry
invalid answers; fixed-value prompts list only their permitted value. Focused
tests do not yet protect all description text and spacing (`R2-001`, accepted
unresolved residual).
The policy is semantic rather than a native harness permission document: the
refined Git groups are `inspection`, `local_mutations`, `remote_writes`,
`destructive`, and `worktree`; Docker has `inspection`, `builds_and_runs`,
`privileged`, `host_mounts`, and `destructive`; filesystem, shell, network, and
secrets remain separate groups. `allow` means executable, `approve` means
confirmation is required, and `deny` means not executable.

The legacy project registry module (schema-version-1 YAML at
`<managed-root>/runtime/projects.yml`) remains in tree dormant, but
`harpia init`, `harpia dev setup`, and `harpia reconcile` no longer read or
write it; its deletion remains owed (the module remains present and
dormant). Instead, the creation flows
decide identity pre-write from the strict schema-version-2 central
coordination index in `config` (exact display-name lookup; multiple
same-name families and a known empty family fail explicitly; an unavailable
index proceeds locally per Q2; manual derivation parents to
`newest_instance_id(family)`, maximum `(created_at, instance_id)`) and
register best-effort after the local transaction commits, reporting
`coordination`/`coordination_diagnostic` with no rollback on registration
outcomes. The index stores derivation edges and `created_at` snapshots:
locator, `family_name`/`created_at` snapshot, and edge divergence heal from
local identity (edge healing carries an `edge_updated` diagnostic with
previous/new parents), duplicate presented copies are reported without a
write, and a family mismatch freezes as a zero-write conflict. Prepared
worktree creation (shared CLI/MCP engine use case), `implement_stack`, and
`sign_task` also register best-effort identity-only after their local
transactions commit (index schema unchanged, no task data; failure never
rolls back local work and local resolution remains independent of the
index); `decide_stack` consults no instance or index, while `select_gates`
and `harpia_review_findings` bind through `resolve_local_instance` without
consuming the index. Generic healing for presented instances is the
explicit CLI-only `harpia reconcile` flow below (rerunning `dev setup`
retries its own checkout; `init` cannot re-register an initialized folder).

After a successful `implement_stack` operation, the selected onboarding agent
explicitly calls context-reviewer with a bootstrap/refresh prompt. The
context-reviewer creates or updates factual core context; the onboarding agent
and materialized architect then independently review it read-only from their
respective perspectives. `implement_stack` always materializes the canonical
project-agent set. The reviewer/gate contracts require one complete
participant batch submission per reviewer/gate (never direct report writes),
the architect contract requires `resume_findings` consumption and write-free
advisory `harpia_review_findings` after consolidation and before operator
disposition — all engine/MCP-implemented operations, while the follow-up
context review remains an agent contract rather than an automatically
orchestrated runtime step. Reviewer/gate permission narrowing is not part of
these instructions; it remains card 008.

## Implemented contributor setup flow

```text
harpia dev setup
  -> Harpia checkout and managed-core validation
  -> typed DevSetupRequest / engine dispatcher
  -> registered-harness selection, deferred System One handling, and
     project-local model collection
  -> checkout metadata classification and profile planning
  -> optional read-only preview or bounded backup/metadata/native writes
  -> best-effort coordination registration (no rollback)
```

`dev setup` is separate from `harpia init`. It validates repository and
canonical-library markers before writes, decides identity pre-write from the
existing local metadata plus a coordination-index lookup for family `harpia`
(a valid existing identity is preserved exactly; the first checkout is a new
root; a later checkout in another folder joins the family with
`derived_from_instance_id` set to `newest_instance_id(family)`; an
unavailable index proceeds locally; multiple same-name families or a known
empty family fail before writes), and creates or normalizes
schema-version-2 `.harpia/project.yml`. Explicit repair permits independently
valid identity from otherwise invalid metadata with an older or equal integer
schema version, backing up the original bytes before replacement; unsafe,
newer or unorderable metadata and identity/graph conflicts fail closed.
See `current_state.md` for preview, recovery and accepted limitations. Before
metadata planning, it selects only a registered harness using the shared
selection boundary and reports unregistered detected/compatible harnesses as
informational. An undecided System One provider is offered through the shared
System One use case on interactive setup; `--check --json` remains write-free
and prompt-free. The validated interactive setup path collects project-local
models, with global preferences used only as suggestions/fallback. `dev setup` is
checkout-only and never a generic healing trigger. It materializes the
14-agent contributor profile—including user-facing `architect`, `vibe-coder`,
`feasibility-tester`, and `solution-explorer`, the approved implementation/
reviewer roles and selected governance gates, and excluding `adopter` and
`planner`—and its registered skills for the selected
project harness. Only `reviewer`/`reviewer-2` receive a model, from the
project snapshot with installation preferences sliced `[:2]` as fallback
(one shared when only one exists, omitted when none). It then registers
best-effort in the
central coordination index. The profile uses one explicit fixed Harpia
development `ProjectPolicy`, including `git.worktree: approve`, through the
shared effective resolver; it does not ask for policy choices. Existing exact
generated targets are preserved unless explicitly confirmed for replacement or
preauthorized as changed targets by `--refresh`;
no coordination registration outcome rolls back generated project files (the
bounded writer still rolls back its own transaction on write/materialization
failure). It does not create context/task scaffolding or expose an MCP
adapter.

The developer profile gives `backend-developer` a repository-bounded edit scope
and preserves the architect's typed Git inspection/coordination authority. Under
the permissive effective plan, the architect's Git mutations, remote writes,
destructive operations, and worktrees follow the project policy's typed
`allow`/`approve`/`deny` states rather than unconditional role denials. The
backend developer's task/component scopes and the systemic startup,
direct-installation, and protected-path guards remain hard boundaries. OpenCode
artifacts render effective edit/shell and command-specific Git rules. These are
native artifact boundaries, not a claim of real OpenCode runtime enforcement;
accepted Git command-table gaps and incomplete native enforcement are recorded
in `decisions.md`.

## Implemented instance reconciliation flow

```text
CLI harpia reconcile [DIRECTORY] [--check]
  -> typed ReconcileInstancesRequest(directory, apply)
  -> engine dispatcher / reconcile_instances use case
      -> resolve_local_instance(directory)
      -> load_coordination_index (family-scoped evidence)
      -> pure reconcile_instances report in config
         (presented locals + verified indexed locators)
      -> if apply and index ok: heal only moved locators and divergent
         edges for presented matching-family instances via
         register_or_reconcile_local_instance
      -> recomputed post-heal report, applied/failed healings
  -> CLI presenter; exit 1 if non-matched/divergent remains
```

The pure report in `config/instance_reconciliation.py` is read-only and
consults no Git state. It classifies each node as `matched`, `moved`,
`stale`, `duplicate`, or `pending` (precedence `duplicate > moved >
stale`), reports edge divergence separately (`matched`/`divergent`/
`not_indexed`) with indexed versus per-locator local parents, derives
family roots and children adjacency from the edges, and surfaces orphan and
cycle anomalies informationally without failing on presented data. A
`missing` index yields `pending` presented locals, and an `unavailable`
index surfaces its diagnostic with zero writes. The engine use case scopes
the report to the presented instance's family (preserving a cross-family
indexed entry for a presented `instance_id` so a mismatch exposes both
family IDs), heals only `moved` locators and divergent edges of locally
presented matching-family instances, surfaces failed heal attempts with
their typed outcome/diagnostic, and reports the recomputed post-heal state.
`pending` instances are never auto-registered, `stale` entries are never
deleted, and `duplicate` or family-mismatch entries are never rewritten.
`--check` writes nothing; apply and check both exit 1 while any
non-`matched` or edge-divergent entry remains. Snapshot-only divergence
(`created_at`/`family_name`) is not surfaced by this report, so `matched`
does not claim snapshot equality. There is no MCP `reconcile` tool; the
command is CLI-only over the shared typed request.

## Repository policy and permission boundary

The permission resolver builds an effective plan from a permissive capability
baseline, systemic denials, repository policy, task scope, component scope,
invocation scope, and harness capability disclosures. Project `allow` does not
narrow the baseline; project `deny` applies except where it conflicts with a
protected minimum mission, and `approve` becomes `requires_confirmation`.
Omitted operations remain allowed. Later task/component/invocation boundaries
cannot broaden authority. Secret and credential read patterns are systemic and
matched after path resolution, including resolved symlink destinations; installed
Harpia and default/configured system resources are denied, ordinary project and
external reads remain permissive, and external writes normally require
confirmation. The architect profile clamps every project outside-write value,
including `allow` and `deny`, to the semantic `requires_confirmation` floor and
discloses `external_directory: ask` for supported harnesses; systemic path
guards remain effective.
`harness_mcp_startup` and `direct_agent_installation_access` remain systemic
operation denials. Protected minimum paths are restored before hard execution
scope narrowing, including architect task paths and context-review paths.

These plans expose semantic states only. Harpia has no global or personal policy;
its approved-plan `implement_stack` use case/tool is implemented, but there is no
complete native permission enforcement across the supported harnesses. Generic
`mcp` remains available under the permissive semantic baseline unless policy or a
hard scope narrows it. OpenCode renders native per-agent rules, systemic absolute
path denials, secret/path denials, and restrictive effective Git overlap rules;
its native secret-pattern coverage retains an accepted root-level residual and
subagent delegation remains unconstrained. Codex/Claude path rules are
instruction-level best-effort only, with degradation disclosures. OpenCode
runtime denial behavior was not executed, and the context-reviewer
harness-evidence wording remains an accepted ambiguity. The init outside
filesystem read/write choices feed this same semantic plan; native artifacts
cannot perfectly express separate outside restrictions across every harness,
and unsupported native capabilities remain disclosed as best-effort. The
focused persistence equality gap for distinct outside values is also accepted.
These are residual limitations, not corrected findings. Harness-specific planner
degradation checks are a separate initialization boundary and do not constitute
full runtime permission enforcement. Feasibility-tester invocations may carry
separately typed, bounded experiment-artifact, future-task, and temporary-workspace
scopes; delegated plans intersect those scopes with the parent and cannot broaden
write authority. Relative repository scopes do not match absolute paths, so
absolute temporary paths require an explicitly approved temporary-workspace scope.
The resolver performs these checks independently of any one harness; supported
harness capability declarations remain the adapter boundary.

## Credential storage boundary

`src/harpia/secret_store.py` owns the `SecretStore` protocol and the protected
user-owned local-file adapter. It validates references, path ancestry, ownership,
permissions, managed-root separation, and exposes lookup/presence/store
operations plus non-echoing terminal input. Runtime credential lookup uses this
boundary only; there is no environment credential reader or keyring dependency.
Installer enrollment is a separate caller of this boundary, owned by
`install.onboarding`. New or replacement installer credentials are represented
by an in-memory `SecretCommit` and published only at the lifecycle commit point;
published changes have compensating restoration on lifecycle failure. The
file-store replacement and path checks do not claim a complete concurrent
writer or path-based TOCTOU guarantee.

## Reusable project-file write boundary

`scaffolding.writer` owns bounded application of an approved project-file plan.
It validates that resolved targets remain under the project root, creates
parent directories safely, records each created
path immediately, creates new files without replacing an existing target, and
performs only explicitly confirmed planned replacements.
Before resolving planned targets, it checks the original lexical parent
components and rejects symlinks, preventing a confirmed Harpia target from
redirecting through an in-project symlink.
On failure it removes only paths created by the transaction; rollback failures
are returned as deterministic recovery paths. The writer is reusable by future
scaffolding or MCP use cases but does not implement a general transaction
framework or any MCP business tool. Replacement and rollback remain vulnerable
to concurrent edits (`HARPIA-INIT-MED-002`, unresolved); the accepted
`HARPIA-INIT-CORR-LOW-001` test gap means new-file-only symlink-parent rejection
is not isolated by the focused regression tests.

## CLI update flow

```text
harpia update -> latest stable metadata, tag-bound assets, checksum, restricted extraction
harpia update --dev -> exact current Git root and local-instance validation
  -> mode-specific source and shared managed-path validation
  -> active interpreter preflight
  -> candidate venv, clean-copy wheel build, and package installation
  -> neutral-directory dependency/import verification
  -> backup, promotion, final verification, and bounded recovery
```

`install.updater` is a CLI-only operation over injected command and
virtual-environment collaborators. It does not add an MCP update tool or alter
normal install/uninstall behavior. Stable sources need no Git metadata; dev
sources require it. Both use project metadata and package/resource markers;
source/managed overlap and symlinked managed
path components are rejected before writes. Candidate and final checks remove
Python import-path overrides, use isolated interpreter flags, and assert that
imports resolve beneath the intended interpreter and canonical distribution.
Recovery validates the backup before moving a promoted environment aside and
reports restoration failure separately from cleanup warnings. Concurrent update or
launcher activity, power-loss atomicity, and descriptor-relative transactions
remain outside the local Linux MVP guarantee. The release extractor's accepted
corruption and metadata-resource residuals and verification limits are recorded
in `current_state.md`.

## Current installation lifecycle

```text
install.sh
  -> dependency-light host bootstrap
  -> harness detection + explicit configuration-write authorization
  -> disposable/staging managed root (previous valid config copied in)
  -> managed .venv creation
  -> clean wheel/package-origin/import validation
  -> managed-interpreter continuation/finalization (provider undecided;
     valid existing decider/model preferences preserved)
  -> promotion
  -> reserved harness MCP registration for every compatible harness
     (recovery if none completes owned)

uninstall.sh or harpia uninstall
  -> canonical-root validation
  -> reserved harness registration inspection/removal
  -> bounded external-launcher handling
  -> explicit disposable managed-root removal
```

The no-checkout installation path is a shell adapter around that same local
installer:

```text
fixed-tag remote-install.sh
  -> GitHub releases/latest metadata
  -> stable-tag and exact-asset validation
  -> bounded temporary download directory
  -> SHA256SUMS verification
  -> safe source-archive extraction
  -> existing install.sh --apply from temporary checkout
  -> exit-trap cleanup
```

The tag-triggered release workflow builds
`harpia-framework-vX.Y.Z.tar.gz` from the operator-created stable tag and a
single-entry `SHA256SUMS` manifest, after comparing the tag with the runtime
version source. The remote bootstrap binds the artifact and checksum URLs from
one latest-release response and does not independently authenticate the
`curl` origin. No-terminal operation is best-effort: prompt-dependent installer
paths remain interactive and are not represented as fully non-interactive.
Signal traps attempt to forward signals to the active child and wait before
exit cleanup. Prompt-dependent paths remain interactive and live-release
behavior is not claimed without a real release or clean-machine test.

The installer builds a replacement in a staging root. It copies the repository
to a disposable source tree excluding generated build artifacts, builds exactly
one wheel with the managed interpreter, installs that wheel, and runs the
managed MCP import smoke test before continuation or promotion. It promotes
after staged configuration validation, then performs launcher finalization and
registration for every compatible detected harness; failure to complete any
owned registration triggers recovery, and partial failure is reported as a
warning with detected/compatible/registered persisted separately (a failed
registration is never recorded as harness absence). A clean reinstall is
verified. Recognized old Harpia launchers and reserved MCP references are
migrated; unrelated or conflicting external targets are preserved and reported.
Installer apply performs no provider onboarding, secrets access, provider
calls, model selection/download, GPU probes, or model-preference questions —
including through injected collaborators; fresh installs write System One
`undecided`, and reinstall preserves a validated existing decider and model
preferences (invalid/unsafe prior config fails without silent replacement).
System One and model preferences are configured afterwards via
`harpia systemone set` / `harpia models`; the models command is verified
against valid schema-v1 configuration after the `HarnessSettings.name`
correction.

`install.onboarding` owns explicit provider selection and the provider-specific
onboarding routines **for the shared `harpia systemone set` flow**; the
simplified installer no longer calls them. Retained installer-side onboarding
collaborators, the `managed_session` module CLI, and legacy `InstallerFlow`
remain executable outside install apply (REV2-02 /
SEC-INSTALL-SIMPLIFIED-004-001, unresolved) — `install.flow` now documents
itself as a legacy System One diagnostic, not an installation preview, and
may contact its injected gateway. For Ollaya (shared/systemone context),
`installer.py` supplies the typed collaborators for prompts, gateway,
installer runner, model selection, and readiness checks. Ollaya endpoint validation in
`install.contracts` accepts bare IPv4 and normalizes it to HTTP with port
`11435` unless a port is explicit; full absolute HTTP(S) URLs retain their
existing normalization. IPv6 is unsupported, including unbracketed IPv6 URL
authorities. Bare IPv4 ports require ASCII decimal digits. Unsupported URL
schemes receive the absolute HTTP(S)-URL diagnostic. Three accepted
informational endpoint residuals remain unresolved: malformed bracketed URLs
may raise raw `ValueError`, the non-string endpoint diagnostic omits IPv4, and
an onboarding rejection test uses a broad `ValueError` assertion; see
`current_state.md` and `decisions.md`. An explicitly entered alternate endpoint
is probed first as the selected endpoint. If unavailable, the operator is shown
a retry choice reflecting whether local Ollaya is currently known available;
local setup is performed only after selection and its separate authorization.
The shell
`install.sh --dry-run` is a dependency-light, network-free input
validation/presentation path; injected-gateway `InstallerFlow.plan()` in
`install.flow` performs discovery and the same typed liveness check but applies no
filesystem changes. The check first requires the deliberately nonexistent
negative-control model to produce `MODEL_NOT_FOUND`, then requires the selected
model to return a typed `/api/decide` response. It does not interpret `choice`,
confidence, probabilities, or answer quality; transport and malformed-response
errors fail closed. In the real installer, a selected-model `MODEL_NOT_FOUND` is
reported specifically as a missing selected model.

For Jev, the retained managed-session path prepares and validates the
disposable runtime before starting onboarding when invoked through its own
entrypoint or a shared consumer; it is not started by simplified
`Installer.install`. It executes
`install.onboarding.enroll_jev_deferred` through the managed interpreter, using
`SecretStore` for lookup and deferred storage at the fixed reference `jev`,
non-echoing input for a new or explicitly replaced credential, and `JevClient`
for authenticated discovery and typed liveness. The protected file-store path
requires no keyring or D-Bus service; `httpx` is a runtime package dependency.
Neither Ollaya nor `none` enters the Jev path. The installer passes a deferred
`SecretCommit` into the disposable lifecycle, publishes it after final
continuation, and compensates publication on failure. The session does not
serialize the credential in process arguments, environment, continuation state,
or logs; durable storage remains the protected local file store. Only
non-secret provider/model/endpoint/compute data crosses the continuation
boundary. Uninstall preserves the durable credential store. The Jev secret
prompt is not routed through the preserved prompt stream: without a
controlling terminal, `getpass` writes its prompt to the redirected
discarding sink, so first-time/replacement enrollment can be blind in that
mode (`HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-HIGH-001`, accepted for
the currently supported interactive scope; see `current_state.md`). An
injected-collaborator compatibility path retains the earlier host onboarding
order and is outside this corrective scope.

The simplified installer no longer offers explicit provider choices. Its
fresh-install continuation is always `provider: undecided`, with null
endpoint/model and `compute_target: unknown`; it skips provider calls, model
operations, secrets access, and GPU detection. Valid existing decider and
model-preference values are preserved on reinstall. The retained
`InstallerFlow.plan()` and managed-session paths support legacy/shared
provider-specific diagnostics outside `Installer.install`; the shell
`install.sh --dry-run` is the separate network-free simplified preview.

The operator accepted three unresolved onboarding residuals on 2026-12-02:
local availability may change after the initial probe without a recheck on a
later selection; after bootstrap failure a retry may offer local setup even
though that fallback does not execute setup again; and tests do not observe the
official installer's `run_shell()` call, leaving that authorization boundary
without deterministic coverage. These limitations are not described as fixed.

For Ollaya, compute placement is derived from the selected endpoint:
loopback `localhost`/`127.0.0.1` invokes inspection-only NVIDIA, AMD, and Intel
probes; a confirmed local GPU persists `gpu`, a clean no-GPU result persists
`cpu`, and a local detector failure persists `unknown`. A non-loopback endpoint
skips local hardware probing and persists `remote`. Jev uses its fixed remote
endpoint and `remote` placement without probing. These values cross the
managed continuation boundary and are validated by the global configuration
schema.

Selected-harness health is an adapter boundary. OpenCode uses
`opencode api mcp.list --param location[directory]=...`, Codex uses `codex mcp
list`, and Claude Code uses `claude mcp get harpia`, with a bounded 30-second
command timeout. OpenCode probes `v2.mcp.list` only after a recognized operation-not-found/
unknown-operation response; this compatibility probe is outside its five readiness
attempts, which retain two-second delays between empty/pending results. Each
adapter validates readable configuration, exactly one named `harpia` record,
positive non-ambiguous status, and exposed command/type/protocol fields. The
structured OpenCode API envelope is closed and fail-closed for malformed,
failed, disabled, missing, or contradictory state. Health parses stdout and
stderr together and uses the shared bounded diagnostic sanitizer. Installer
selection separately requires OpenCode `>=2.1.0` from `opencode --version`;
the version check has no explicit timeout.

## Lifecycle invariant and failure boundary

**Never remove the managed runtime while a `harpia` registration may still
point to it.**

The implementation orders registration removal before external-launcher and
managed-root removal, validates the canonical path, and uses staging/backup
restoration for normal install failure paths. A known preserved reserved
registration blocks disposable-root removal. Unreadable or ambiguous uninstall
classification remains an accepted limitation outside this correction scope; it
must not be presented as resolved. A failed continuation must return
non-success and must not claim completion.

This is the governing invariant and is covered in the tested normal paths, but
not an absolute transaction guarantee. Post-promotion recovery independently
attempts harness-layer restoration, external-launcher restoration, old-root
recovery, and staging cleanup, then verifies final state and aggregates errors.
Concurrent edits and symlink-state ambiguity remain outside the MVP guarantee.

## Stage 1 — Host bootstrap and managed runtime preparation

The host Python performs dependency-light bootstrap and prepares the managed
runtime:

- Linux and Python prerequisite checks;
- creation of a uniquely named staging virtual environment;
- clean-source wheel build and installation using the managed interpreter,
  followed by `import harpia.adapters.mcp.server` through that interpreter
  before promotion. Package commands and the managed continuation remove
  `PYTHONPATH` and `PYTHONHOME` and set `PYTHONNOUSERSITE=1`. Package-origin
  checks fail closed unless `harpia` resolves from the managed interpreter's
  `purelib`, and the import smoke test runs from a neutral temporary wheel
  directory rather than the checkout.

After preparation succeeds, the simplified installer does **not** start
provider onboarding: it asks only the single explicit configuration-write
authorization, copies any previous global config into staging (safe descriptor
read with mode preservation; unsafe/non-regular sources fail), and stages an
`undecided`
continuation. (The retained `install.managed_session` machinery below still
describes the former production path and its own module entrypoint: explicit
provider selection, Ollaya discovery/liveness and model authorization, or Jev
credential/model enrollment through the prepared runtime, with Jev credentials
in the managed process and deferred `SecretCommit`.)
`install.managed_session` owns this channel: the child inherits terminal
stdin/stderr for prompts (no `/dev/tty` prompt access; answers read
byte-wise from an unbuffered duplicate of stdin), stdout is a pipe carrying
only protocol JSON, Python-level provider output is redirected to a
discarding sink with the pre-redirection prompt stderr preserved, and
commit/abort travel over a dedicated `os.pipe()` control channel passed via
`pass_fds` with a non-secret `--control-fd` argument. The parent validates
and canonicalizes any supplied endpoint before spawning, rejects
credential-bearing endpoints before they enter child argv, and maps fixed
failure categories to fixed diagnostics, including `terminal`, `selection`,
`protocol` restricted to protocol-boundary decoding, `control`, and a
parent-surfaced `commit` diagnostic on commit failure. Provider selection is
the child's first onboarding operation for that retained managed-session path,
before provider-specific imports. It is not part of simplified
`Installer.install`, which stages `undecided` state with null endpoint/model
and unknown compute placement.
The managed host phase must not import dependency-heavy configuration modules
merely to continue installation.
Managed package installation also installs the declared runtime dependencies
for subsequent Harpia operation.
`config.paths` is a dependency-light owner for canonical managed-root
and virtual-environment paths; it imports `platformdirs` lazily and retains the
XDG/`~/.config/harpia` fallback. Shared installer/Ollaya data types and pure
validation live in `install.contracts`; `install.flow` owns planning-specific
behavior and re-exports relocated names for import compatibility. Config and engine
modules do not depend on `install.flow`.

## Stage 2 — Managed-interpreter continuation and finalization

After the simplified installer stages its typed `undecided` continuation
state (retained managed-onboarding code returns validated non-secret facts
when invoked via its own entrypoints), the installer executes:

```text
<managed-root>/.venv/bin/python -m harpia.install.continuation
```

The continuation owns dependency-dependent work. Its managed subprocess is
launched with the same sanitized environment used for package commands
(`PYTHONPATH`/`PYTHONHOME` removed and `PYTHONNOUSERSITE=1`).

- `finalization.py` validates and writes global configuration and finalizes
  canonical managed launchers;
- `registration.py` handles bounded user-local launchers, reserved `harpia` MCP
  registration through supported adapters, and registration snapshot/restore
  coordination;
- final completion reporting.

`continuation.py` remains the managed-interpreter entrypoint and protocol
coordinator: it delegates local finalization and external registration, checks
required artifacts, and emits completion only after those steps succeed.
Registration rollback snapshots every adapter target exposed by the adapter,
including both OpenCode JSON layers, and both external launchers. It attempts
all harness and launcher restorations before verifying them and aggregates
failures. This is bounded compensation, not a general transaction or atomic
concurrency guarantee.

The continuation state is typed, restricted to non-secret values, and must
return an explicit machine-readable completion status. Missing, malformed, or
non-completed continuation output is an installation failure.
Staging validates returned registration records against supported harnesses,
user scope, the reserved `harpia` name, expected definitions, allowed statuses,
and per-harness uniqueness. It sanitizes registration and warning text before
presentation. Target paths are checked as absolute with expected basenames, not
bound to harness-specific configuration paths. The staging-only continuation
has no selected-harness requirement; post-promotion continuation requires
exactly one completed, owned result for the selected harness. Nonzero
continuation and pip failures may still display bounded sanitized child
excerpts.

The managed-onboarding corrective cycle's latest architect gate recorded
217 focused and 839 full-suite passing tests with no warnings, plus passing
Ruff, mypy for 89 source files, and `git diff --check`; the operator's manual
`./install.sh --apply` run registered Jev in an interactive terminal. The
operator accepted the CORR-002 residuals (`...-CORR002-HIGH-001` and
`...-LOW-001` through `...-LOW-003`, detailed in `current_state.md`) for the
currently supported interactive scope; they are not described as fixed.
Tests added or changed by this cycle used mocked/synthetic boundaries only;
no live provider, real credential, network, or native harness
interoperability was exercised by automated verification.

## Disposable managed root

The canonical managed Harpia directory is disposable and rebuildable. It may
contain:

```text
.venv/
bin/harpia
bin/harpia-mcp
config.yml
runtime/
```

Reinstallation may reset and rebuild this directory. Uninstall may remove the
entire canonical directory after explicit confirmation. The active lifecycle
does not require internal manifest/digest ownership or legacy manifest
migration.

Destructive operations must still verify the canonical managed path, reject
symlinked path components, and never recursively remove an arbitrary
caller-provided directory.

## Launchers and external boundaries

Managed and user-local launchers are direct POSIX wrappers that execute the
managed interpreter and pass only the caller's `"$@"` arguments. The two exact
external paths are:

```text
$HOME/.local/bin/harpia
$HOME/.local/bin/harpia-mcp
```

The following harness paths are outside the disposable managed root:

```text
~/.config/opencode/opencode.json
~/.config/opencode/opencode.jsonc
~/.codex/config.toml
~/.claude.json
```

External launcher conflicts are preserved and reported. Harness adapters may
modify only the reserved MCP server entry named `harpia`; all other servers and
unrelated settings are preserved. If a reserved harness configuration is
unreadable, unsafe, or ambiguous, the installer/uninstaller must not assume
that the entry is absent while deleting the runtime.

## OpenCode registration boundary

OpenCode registration is user-scope and uses the reserved server name `harpia`.
The adapter reads both supported configuration layers and narrowly strips
comments/trailing commas before decoding JSONC. Recognized stale entries can be
updated in file-backed layers without the CLI. Fresh registration omits the
protocol flag and invokes the official command through structured argv, with the
local `harpia-mcp` command after `--`; successful registration is then pinned to
`protocol: 2026-07-28` and reread/verified in every affected layer. Only a
recognized negotiation failure triggers a retry: the adapter guardedly writes
the dated protocol to every affected layer, including entryless existing layers,
then retries without an unsupported CLI flag and verifies every affected
command/protocol before reporting success, while preserving unrelated settings.
Structured registration writes pass the previously read bytes as expected
content to the writer, which detects an edit at its pre-replacement check. This
is not an atomic compare-and-swap against uncoordinated writers. JSONC comments
are replaced with whitespace so removing them cannot fuse adjacent tokens;
trailing commas are removed outside quoted strings, with focused tests covering
string values containing `,}` and `,]`.

The current OpenCode limitations are:

- `HARPIA-CORR2-MED-001`: in stale migration, a pre-write concurrent-change
  abort can return `preserved` even for a previously owned registration, so
  installation may continue while the old managed command remains. The later
  expected-content write guard does not cover this abort path; the operator
  accepted this residual.
- stale matching is broader than an exact captured old reference;
- production supplies an absolute managed command while only the bare-command
  form was verified against a real CLI;
- the managed-environment correction's package-origin checkpoint does not itself
  gate a future top-level checkout package layout, the OpenCode version probe is
  untimed and its protocol constant is unused by that probe, and venv bootstrap
  inherits the parent environment before managed commands are sanitized; and
- the already-matching-registration postcondition/concurrency observation was
  accepted as inapplicable to the supported installation scenario. The retired
  installer health remnants are tracked in the open P3 backlog card
  `BACKLOG-INSTALL-RETIRED-HEALTH-CODE`.

No post-sanitization real installation, MCP launch, network query, or live
`opencode api mcp.list` invocation was performed in the fresh verification;
pre-cycle live diagnostics established the checkout-import leakage and
uninstall behavior. Post-correction OpenCode compatibility and launcher
interoperability therefore remain unverified; health evidence here is
fixture-based.

Codex and Claude Code use their own file-backed adapters. Their real CLIs were
not invoked in this environment.

## Target responsibilities

- `adapters/cli` handles terminal syntax, translates `init` and `worktree` into
  typed requests, and presents terminal output.
- `adapters/mcp` handles MCP tool schemas and presents MCP results; it exposes
  status, the thin project-independent `decide_stack` adapter, the
  project-independent `check_stack_compatibility` adapter, the
  controlled-creation `sign_task` adapter, optional `select_gates`,
  contextual-skill search/loading adapters, dual-mode
  `harpia_review_findings` (write-free advisory / participant submission),
  read-only `resume_findings`, instance-bound `promote_task`, and
  read-only instance-bound `search_past_tasks`.
- Each adapter translates inputs into shared typed requests.
- `engine` owns application use cases and explicit request dispatch, not shell
  parsing or MCP wire handling. Initial project initialization, read-only
  project-independent `decide_stack`, the individual support lookup, pure
  task-signature signing/finalization plus the writing engine `sign_task`
  controlled-creation use case, optional `select_gates`, contextual-skill
  search/loading, exact-instance-bound dual-mode `review_findings`
  (write-free advisory or participant report persistence), read-only
  `resume_findings`, task-promotion archiving, instance-bound past-task
  search, and approved-plan
  instance-bound `implement_stack` and
  generic Git worktree
  creation with optional
  Harpia preparation are implemented; complete
  compatibility approval/evaluation and application source generation are not.
- `tasks` owns pure typed task-signature normalization, lineage validation,
  completion metadata, bounded header serialization, local current-task header
  parsing and validation for gate selection, the fixed-path task-context
  reader used by finding review, and deterministic participant-report
  rendering, canonical hashing, safe path derivation, and fail-closed
  front-matter parsing (`review_report.py`), the narrow `promotion.py`
  archive/move owner, and the read-only strict-v2 `past_search.py` scan
  owner for past-task search. Except for that promotion move owner, the `tasks`
  module itself does not write task files; the engine `sign_task` use case
  reuses its pure signing/serialization core and owns controlled creation
  through the bounded writer, the engine participant-submission use case
  owns report persistence through that same writer, the engine
  `promote_task` use case delegates archiving to `tasks/promotion.py`, and
  the engine `search_past_tasks` use case delegates the archive scan to
  `tasks/past_search.py`.
- `decider` owns the configured typed Ollaya and Jev clients and service
  boundary for sequential catalog-question execution and batched keyed-choice
  decisions (`decide_many`/`answer_many`). The Jev adapter owns TypeSafe
  request/response and HTTP-status translation; it uses injected transport in
  deterministic tests. The decider preserves typed evidence and does not write
  files, choose a complete stack, or apply confidence thresholds. The planner
  materialization boundary validates canonical resources, projects policy
  against per-harness enforcement capabilities, reports degradations, and
  requires explicit confirmation before writing when restrictions cannot be
  enforced.
- `catalog` loads and validates schema-version-2 YAML question and technology
  resources: flat shallow entities plus typed relations for technologies and
  file-ordered closed `options_source`/`choices` questions. It validates
  duplicate IDs, alias hygiene, relation endpoints/category pairs/triples,
  framework/runtime relation presence, and question sources; both roots
  require exact-integer `schema_version` `2`; builds
  loader-private adjacency during validation (helpers
  `entities_by_category`, `outgoing_entities`, `incoming_entities` rebuild
  it per call and fail closed on unknown relation endpoints); and carries
  no skill references (the canonical technology-to-skill link is the
  skill-side `applies_to` in the skills registry). There are no
  sentinel, substrate-runtime, data-model, or rendering-mode entities.
  Its category-scoped support resolver normalizes
  aliases and detects ambiguity; it does not define complete stack combinations.
 - `skills` owns the strict schema-version-2 canonical skill registry
  (mandatory skill-side `applies_to`, versioned packages of one body plus
  optional contained `references/` files, the internal body-free
  `list_all_metadata`/`SkillSummary` projection frozen for card 004B),
  typed activation-specific selection, approved-plan resolution through
  `applies_to` fail-closed against the catalog, deterministic
  hierarchical composition (dependencies/conflicts enforced there and in
  contextual selection; production registry relations are all empty), and
   direct native whole-package materialization. It also owns the typed
   project-bound selection and bound composition group used by the
   `list_skills`/`bind_skills` engine paths. It does not infer skills from
   free-form text, grant permissions, or make initialization a complete stack
   workflow. The current binding path's phase-two and overwrite limitations
   are recorded above rather than treated as guarantees.
- `scaffolding` validates and applies bounded approved project-file writes
  through `writer.py`. Planner rendering and materialization are implemented for
  the three supported harnesses; general stack planning and general scaffolding
  previews are not implemented.
- `config` separates user-global settings from project-local metadata, owns the
  installation-local project registry and canonical managed/virtual-environment
  paths, and keeps path lookup dependency-light through lazy `platformdirs`
  loading. `project_config` owns the strict schema-version-2 project format
  (required opaque identity, exact-integer `schema_version`); `project_origin`
  owns `resolve_local_instance`, the single nearest-ancestor local resolution
  whose lexical marker-presence rule fails closed on a non-regular nearest
  marker instead of climbing. `coordination_index` owns the best-effort
  schema-version-2 central coordination index primitives at the durable
  user-data path from `coordination_index_path()` (outside the managed
  root): strict load (exact-integer `2`, typed unavailable for
  missing/corrupt/unsupported content, canonicalized locators),
  register/reconcile by `instance_id` with conflict freeze,
  duplicate-copy versus moved-heal via `resolve_local_instance`, and
  derived pending state. It is a reconstructible projection of validated
  local identity, never an authorization gate; it does not read or
  migrate the legacy registry. `harpia init` and `harpia dev setup` consume it
  for identity decisions and best-effort registration, and prepared
  worktree creation, `implement_stack`, and `sign_task` register best-effort
  identity-only through the shared engine use cases (schema unchanged, no
  task data); broader opportunistic reconciliation remains future migration
  work. Global schema v1 accepts `decider.provider: ollaya`, `jev`, or
  `none`; Jev requires its fixed TypeSafe endpoint, model, and non-secret
  credential reference, while `none` requires a null endpoint and model and
  allows an omitted or null reference. The shared decider factory turns explicit
  absence into a typed unavailable condition without constructing an HTTP
  client, and performs Jev credential lookup only through `SecretStore`; use
  cases and MCP expose their defined unavailable outcomes. Project policy is
  repository-local, not global.
- `secret_store.py` owns the `SecretStore` protocol, protected local-file
  credential storage, deferred installer publication, and non-echoing terminal
  credential input. Runtime credential lookup uses this boundary only; it does
  not implement provider selection or enrollment.
- `install.finalization` owns managed local configuration validation/writing and
  canonical launcher finalization; `install.registration` owns user-local
  launcher handling, supported harness MCP registration, and registration
  snapshot/restore coordination. `install.continuation` remains the managed
  entrypoint and protocol coordinator.
- `install.contracts` owns shared installer/Ollaya types, the config filename,
  runner/venv protocols, and pure validation; `install.staging` owns disposable-
  root staging, promotion, and recovery. `install.managed_session` owns the
  managed-interpreter onboarding session: the inherited stdin/stderr prompt
  channel, protocol-only stdout, the dedicated control pipe, parent endpoint
  pre-validation, and fixed failure diagnostics. `install.onboarding` owns
  explicit provider selection, Jev credential/model enrollment, and Ollaya
  endpoint/model coordination, with `installer.py` sequencing the branches.
  `install.flow` owns injected-gateway Ollaya planning and no-decider planning,
  which apply no filesystem changes, and retains compatibility
  re-exports. The shell `install.sh --dry-run` remains a separate network-free
  input-validation/presentation path. Config and engine do not import
  `install.flow`.
- `permissions` owns the permissive capability baseline, systemic operation and
  secret/path guards, bounded project/task/component/invocation scopes, and
  semantic effective-plan resolution. It reports harness limitations without
  changing semantic `allow`/`requires_confirmation` states. It does not write
  native harness permission configuration or claim complete runtime enforcement.
- `agents` loads explicitly registered canonical, harness-neutral agent resources
  and resolves a selected agent through its typed permission profile and skill
  plan; agent content remains a separate distributable concern. It owns planner
  policy projection and materialization, canonical project-agent materialization,
  and materializing the independent reviewer pair and resolved skills into native
  OpenCode, Codex, and Claude Code files through bounded no-overwrite plans. The
  registry includes the 13 specific read-only gates (`http-api-reviewer`,
  `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`,
  `system-design-reviewer`, `qa-regression-reviewer`, `auth-and-secrets-reviewer`,
  `cli-reviewer`, `performance-reviewer`, `concurrency-reviewer`,
  `observability-reviewer`, `filesystem-reviewer`, retained broad
  `security-reviewer`), while `database-specialist` remains delegated
  implementation authority and `catalog-curator` is absent. User-facing
  `feasibility-tester`/`solution-explorer`/`screen-explorer` and the
  production-only `design-specialist` share the same registry-driven exposure
  model. Feasibility-tester
  delegation and its typed artifact, future-task, and temporary-workspace
  scopes are resolved by the shared permission layer.
- `.harpia/` and `libraries/` remain tracked, harness-neutral sources.

## Architecture reorganization residuals

Canonical planner materialization is implemented in `agents.materialization`,
and the obsolete planner package is absent from the source tree. The final
architecture change nevertheless retains two operator-accepted Low residuals:
`architecture.md` contains stale neighboring planner ownership wording, and
`agents.materialization` contains duplicate `__all__` declarations. (The
former README resource-ownership heading hierarchy residual was superseded
by the later lean-README restructure, which moved repository structure to
its own top-level section.) These are documentation/consolidation
deviations, not corrected findings; they do not change the runtime boundary
or behavior.

## Decisions and side effects

Decisions are explainable and typed. The decider must not generate arbitrary
code or silently choose when required project facts are missing.

The scaffolder writer is the component that writes generated project files. It
rejects paths escaping the project root, preserves existing files unless a
caller explicitly marks a replacement, and reports rollback recovery paths.
The `bind_skills` caller reads an existing native agent target through
descriptor-relative no-follow semantics, byte-compares it to the
renderer-owned baseline, and carries that baseline as `expected_bytes` so
the writer rechecks it at the replacement boundary; deterministic symlink,
special-file, and user-edit targets fail closed. This remains a
pre-replacement comparison, not a serialized atomic compare-and-swap, and
does not close the accepted swap-in special-file blocking race in the
writer/config opens or the misreported native-conflict diagnostic (see the
skill-planning flow above). General planner safeguards and merge behavior
are not implemented.

The installer is separately authorized to write its disposable managed root,
the two exact external launchers when safe, global configuration, and the
reserved `harpia` MCP entry through harness adapters. It must not edit shell
startup files or generate project agents. Registration rollback is narrow and
not a general transaction system.

## Policy residual boundaries

The permissive-agent correction preserves the permissive semantic baseline,
restores systemic secret/credential and resolved-symlink read guards, keeps
installed-core/system-resource denials and hard execution scopes, reports
best-effort harness limitations without manufacturing semantic denies, and fixes
OpenCode overlapping Git precedence. The operator accepted the native OpenCode
secret-pattern root-level coverage residual (`CORR-PERM-REV2-HIGH-001`), along
with the task's other reviewer/gate residuals; native runtime enforcement was
not exercised. The unbound project-policy object limitation (`POLICY-LOW-002`),
inherited agent-foundation path/symlink and execution-boundary observations,
mixed working-tree scope history, and registry/concurrency residuals remain
outside this correction and are not resolved by the semantic resolver.

## Decision and MCP residual boundaries

The support lookup no longer retains the former sentinel/runtime-alias
behaviors: sentinel and substrate names are unsupported, and only runtime
entities reachable via `runs_on` (Node.js today) resolve through their
parent language. These choices do
not constitute complete stack compatibility. The lookup remains read-only and
does not evaluate combinations or versions.

Card 005 supersedes the earlier rendering-mode and five-category facade
contracts. The accepted card-003 Low test-evidence residual on the
`QA-002` segment-slicing assertion remains recorded in `decisions.md`.

The final review accepted two unimplemented Medium residuals: post-return FastMCP
serialization is tracked by `BACKLOG-MCP-POST-RETURN-SERIALIZATION`, and missing
description/state/call budgets are tracked by the blocked
`BACKLOG-MCP-DECISION-RESOURCE-BUDGET`. No numeric resource thresholds are
currently approved. The reviewer-materialization coverage residual
`HARPIA-CORRECTION-MEDIUM-001` is also accepted: current artifacts and behavior
were independently probed, but focused tests do not assert every Codex metadata
field or preservation path for every harness. The related Low TOML escaping and
Informational raw-text zero-model test observations remain deferred. The
remaining low coverage and Ollaya numeric-overflow risks are accepted residuals;
live Ollaya and real registered-project MCP interoperability remain unverified.

The operator approved promotion of
`HARPIA-SKILLS-DATABASE-REFINE-001-CORR-003` with two accepted unresolved
residuals: `CORR-003-HIGH-001` (unrelated agent-contract tests removed) and
`CORR-003-MEDIUM-001` (canonical context-index structural coverage removed).
They remain risks, not corrected findings; see the active task for the exact
review findings and operator disposition.

## Persistence

There is no database. Canonical planner sources remain in `libraries/agents/`,
and the 86 portable skill packages (one `SKILL.md` body plus optional
contained `references/` files) and their schema-version-2 registry
remain in `libraries/skills/`, declared as wheel package data; native
copies are project-local and are not
ownership-tracked. Resolved skill materialization is separate from
`harpia init`. Project/global configuration, the installation-local
legacy project registry (module retained, unused by creation flows), and the
schema-version-2 central coordination index (durable user-data YAML outside
the managed root; consumed by `harpia init`/`dev setup`, prepared worktree
registration, and identity-only best-effort registration from
`implement_stack`/`sign_task` (shared CLI/MCP engine use cases), not by
`decide_stack`/`select_gates`/`harpia_review_findings`)
remain file-based YAML. Human-readable context and task
records are Markdown. Harness configuration remains owned by each harness and
is edited only at the reserved `harpia` entry boundary. The active
installer/uninstaller lifecycle does not depend on an ownership manifest or
digest record.

## Growth policy

Keep initial CLI commands declared directly in Typer and route explicit request
types to use cases. Do not introduce a generic command manifest, plugin loader,
event bus, or extra service process without a demonstrated requirement.

Harness-specific planner import/render commands remain future work until the
broader project workflow is approved.

## Accepted project-registry limitation

Registry persistence currently uses a predictable `.projects.yml.tmp` path
without exclusive creation or ownership tracking. A pre-existing temporary file
or symlink can therefore be overwritten, redirected, or removed on a registry
failure. This extreme edge-case risk was explicitly accepted by the operator
and remains unresolved; it is not a general guarantee of registry transaction
safety.

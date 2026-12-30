# Skills, agents, catalog, and stack architecture

Flow detail for stack implementation, selective agent discovery and
materialization, reviewer-model resolution, skill planning and
materialization, contextual-skill MCP, read-only decision flow, and
project-independent catalog/support lookup. Cross-cutting boundaries stay
in `architecture.md`; forward-impact decisions for this domain live in
`decisions_skills_agents.md`; accepted residual risks are consolidated in
`decisions.md`.

Load this document only for work on the distributable libraries, catalog,
stack planning, or materialization.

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
target and caller-supplied overrides do not select it. Generated agent
definitions omit reviewer model fields. Live reviewer assignment uses project
snapshot declarations for the selected harness, falling back to installation
preferences sliced `[:2]` or none. The shared resolver backs the live MCP
`resolve_reviewer_models` operation (see below). Developer setup uses it with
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

Existing native `model:` fields are materialization evidence only; the live
result is the launch-time source of truth and drift is reported, never
silently trusted. Overall materialized drift is true only for a
present-but-different model; `model_absent` is decoupled evidence. Generic
`create_worktree` flow and semantics are unchanged. Generated reviewer
rendering is model-free; assignment is resolved separately at launch. The
canonical architect contract resolves through this MCP function before
launching the pair in a new session (session reuse allowed, default call on
none, requested-vs-attested recording, session-failure
disclosure/relaunch), and makes no cross-family claim from launch parameters
alone.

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
`implement_stack`. Sequential bindings to distinct agents are supported,
including shared skills; existing bindings and other agents' inventories are
retained. An identical same-agent retry returns without rematerializing or
verifying artifacts, while divergent reconfiguration is rejected.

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
preserved (the rewritten `project.yml` is no longer misclassified);
composition evidence asserts observable phase-group ordering. Skill artifact
verification precedes the transaction and is not a concurrency guarantee.
These are deterministic-path guarantees, not concurrent
linearizability: the expected-byte check is a pre-replacement comparison,
not a serialized atomic compare-and-swap against uncoordinated writers.
Accepted residuals remain: the writer replace-open and project-config open
lack `O_NONBLOCK` for a special file swapped in after the type check
(`CORR002-SPECIAL-BLOCK-001`); unclassified dispatch `ValueError` diagnostics,
including agent-artifact conflicts, remain generic; repository init
evidence calls the dedicated renderers directly rather than
`initialize_project` (`CORR002-EVIDENCE-INIT-001`); a native-target write
conflict is misreported as a project-config failure
(`CORR002-DIAGNOSTIC-PATH-001`); and rewritten paths appear in neither
receipt array (`CORR002-RECEIPT-CHANGED-001`).

MCP maps typed invalid skill selections, divergent bindings, skill artifact
conflicts, and composition failures to distinct sanitized messages; composition
dependencies, conflicts, and resource failures share one message. Empty
selections are rejected at argument translation with the generic
`Invalid bind_skills arguments` message (accepted
`MCP-BIND-EMPTY-SELECTION-001`). Unexpected failures remain generic. The
operator also accepted `QA-MULTIBIND-001`, a medium test-evidence gap, without
correcting it.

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


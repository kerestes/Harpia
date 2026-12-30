# Architecture

Harpia is one Python application with separate CLI and MCP adapters over
shared application use cases. The current installer lifecycle is a Linux-only
bootstrap boundary; it is not a collection of internal services.


## Domain documents

Flow detail that loads only for work in its domain lives in focused
documents; this core document keeps boundaries, ownership, invariants, and
cross-cutting flows:

| Domain | Document |
|---|---|
| Installation, lifecycle, harness registration, credentials, updates | `installation.md` |
| Task signing, gate selection, finding review, promotion, past-task search, worktrees | `task_engine.md` |
| Stack implementation, agent/skill materialization, reviewer models, decision and catalog flows | `skills_agents.md` |

Forward-impact decisions by domain live in `decisions_installation.md`,
`decisions_skills_agents.md`, and `decisions_task_engine.md`;
cross-cutting decisions and the consolidated accepted residual-risk
register live in `decisions.md`.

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

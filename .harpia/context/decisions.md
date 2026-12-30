# Current decisions

This register keeps only forward-impact decisions: each states what was
decided, why, and — where applicable — until when it holds. Forward-impact
test: could a future contributor violate this by following the obvious path,
or re-litigate the trade-off without the record? Task-scoped promotion
records, dispositions, and verification histories live in
`.harpia/tasks/past/` and are not repeated here, except that the
consolidated Accepted residual risks register below retains verbatim
accepted-risk bullets from those records. Live constraints they carried
are preserved under Accepted residual risks or Open. A decision is
retired when its validity ends or a later approved decision supersedes it.

## Document map

Cross-cutting decisions are below. Domain-confirmed decisions live in
focused documents, loaded only for work in that domain:

| Domain | Document |
|---|---|
| Installation, lifecycle, harness registration, onboarding, credentials, releases | `decisions_installation.md` |
| Skills, agents, libraries, catalog, stack planning, materialization/binding | `decisions_skills_agents.md` |
| Task signing, gate selection, finding review, promotion, past-task search, worktrees | `decisions_task_engine.md` |

The accepted residual-risk register lives in `## Accepted residual risks`
below; `current_state.md` summarizes state-fact limitations and points here.
Open questions are in `## Open`.

## Confirmed

### Governance and authority

- The operator has final authority over project rules, design, scope, and
  process. Record explicit overrides and skipped validations.
- Write all maintained repository content and generated starter content in
  English.
- Keep the initial architecture small; add abstractions only to meet a real
  requirement.
- Do not maintain a separate workflow directory initially; the default
  process belongs in `AGENTS.md` and skills until selectable workflow data
  is needed.
- Use independent reviewers from different model families when available;
  disclose when diversity cannot be achieved or is unknown. Do not claim
  cross-family review from launch parameters alone.
- Call the context reviewer after implementation, tests, and code review,
  before final task promotion.
- Context distribution policy (operator-approved 2026-12-29/30): document
  sizes are governed by advisory alert lines in `index.md`, not hard rules;
  crossing a line triggers a documented semantic review (retain-because-
  coherent or reorganize-by-domain-seam), never an automatic split.
  Reorganization is always by domain seam with the recorded three-element
  justification (domain seam, access pattern, absorption check), because a
  reader working one domain does not need another domain's context in the
  same turn. This register keeps only forward-impact decisions; state
  documents grow by necessity — each addition replaces stale text or records
  a genuinely new fact, never per-task accumulation.
- External contributions require a signed and promoted Harpia task
  (`CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`): the contributor
  installs Harpia, runs `harpia dev setup`, completes the canonical cycle as
  operator with the materialized architect, and opens a `task/<task-id>` pull
  request referencing the archived promoted task and its findings bundle.
  Local instance state (`.harpia/project.yml`, `.harpia/tasks/current.md`,
  `.harpia/tasks/future/*`, harness materialization directories) is
  gitignored and never enters a pull request. Submitted task records are
  imported evidence from a foreign instance: the maintainer re-runs the
  complete repository test suite on the merge candidate and records the
  disposition. Confirmed decisions change only via explicit
  maintainer-recorded decisions; a contributor declares any proposed change
  in the pull request and never changes a confirmed decision silently.

### Architecture and boundaries

- Implement the framework in Python.
- Do not add a database in the initial design. Validity: until an explicit
  requirement and operator approval.
- Keep agent and skill content as two separate distributable libraries.
- Keep CLI and MCP adapters separate while sharing typed requests and engine
  use cases.
- Keep decision/planning separate from filesystem application.
- Keep harness-neutral agents and skills in the tracked Harpia sources.
  Harness-specific agent/skill files are generated/imported into local native
  directories. The root `.opencode/` directory is ignored; its importer
  command is future work.
- Keep `src/harpia/scaffolding/writer.py` as the reusable bounded
  project-file write boundary: root-contained paths, symlinked lexical
  parents rejected before resolving planned targets, pre-existing files
  preserved unless replacement is explicitly confirmed, created paths tracked
  immediately, own paths rolled back with deterministic recovery paths.
  Reusable by future scaffolding/MCP use cases; not a general transaction
  framework.
- Keep the sequential lifecycle: general concurrency lock/journal work and
  power-loss/process-kill durable recovery are out of scope; the bounded
  writer's ordinary exception rollback remains the only recovery guarantee;
  no concurrent linearizability or durable interruption recovery is decided.
  Rationale: Harpia runs locally as a single-user CLI/MCP tool; concurrency
  hardening is deferred until a real requirement demonstrates it.
- Package distributable libraries, catalog markers, and templates as
  `share/harpia` data-files; allow `HARPIA_DATA_DIR` to select a non-standard
  resource location.

### Permissions and policy

- Keep project policy local to project metadata (not the legacy
  installation-local registry, which creation flows no longer write);
  `harpia init` must not modify installation-wide configuration. Represent
  the approved `free-with-git-restrictions` policy by semantic filesystem,
  shell, refined Git, Docker, network, and secrets groups with strict schema
  validation. The effective resolver uses a permissive baseline: `secrets`
  and `subagent_spawning` default to `allow`, while systemic
  secret/credential path guards remain in force; omitted/unrepresented
  operations remain allowed, project `allow` does not narrow the baseline,
  `approve` requires confirmation, and `deny` narrows it except where a
  protected minimum mission applies; systemic operation/path guards and hard
  execution scopes remain outside that override. Present the complete policy
  with concise field descriptions and require explicit confirmation before
  project writes. Permission prompts list allowed full values and matching
  letter shortcuts, accept case-insensitive values/shortcuts, preserve
  defaults on empty input, and retry invalid answers; fixed-value prompts
  show only their permitted value.
- Keep the effective agent permission model as a permissive capability
  baseline plus systemic denials, project policy, task/component/invocation
  scopes, and harness-capability disclosures. `allow` is executable,
  `approve` maps to semantic `requires_confirmation`, `deny` is not
  executable, and omitted operations remain allowed. Project `deny` cannot
  disable a protected minimum mission, but hard execution scopes still
  narrow writes. Keep `harness_mcp_startup` and
  `direct_agent_installation_access` as systemic denials; protect
  secret/credential reads after symlink resolution and deny installed
  Harpia/system resources. Preserve the architect's `coordinate` capability
  as role authority, not a repository-policy group. Harness gaps must be
  reported as best-effort degradation without manufacturing semantic denies;
  the resolver and materializers do not claim complete native enforcement.
- Keep permission-scope corrections in the shared, harness-neutral resolver:
  typed artifact, future-task, and temporary-workspace scopes narrow
  delegated plans, and relative repository wildcards never match absolute
  paths.
- Keep direct Typer CLI coverage for the complete repository-policy summary
  and rejection before project writes; this confirms presentation and
  ordering without adding policy flags or changing policy semantics.
- Continue to omit global/personal policy; the approved-plan `implement_stack`
  use case and MCP adapter remain available, while repository policy stays
  local and no native harness receives a complete permission manifest from
  this MVP.
- The developer-setup permission preset uses one explicit fixed Harpia
  development `ProjectPolicy` for every curated dev agent, with
  `git.worktree: approve`; `architect` is materialized with typed Git
  inspection/coordination and policy-governed mutation, while `adopter` and
  `planner` are excluded from the contributor profile. Under the promoted
  permissive effective plan, architect Git local mutations, remote writes,
  destructive operations, and worktrees follow project policy states rather
  than unconditional role denials. Systemic startup/direct-installation
  denials, protected-path guards, and backend task/component scopes remain
  hard boundaries. OpenCode artifacts render effective edit/shell and literal
  command-resource rules; Codex/Claude path behavior remains best-effort
  where their harnesses lack native per-agent path enforcement.

### Configuration and identity

- Validate project and user-global YAML config as versioned schemas,
  rejecting unknown fields. Global settings use a platform-specific
  `platformdirs` path; config loading must not create the file.
- Keep global configuration schema version 1, with `decider.compute_target`
  and validated harness availability and `harness.model_preferences` in the
  same document. `decider.provider` accepts `ollaya`, `jev`, explicit `none`,
  or `undecided`; undecided requires null endpoint and model, an absent or
  null authentication reference, and `compute_target: unknown`. `none`
  requires endpoint and model fields to be present and null and permits an
  omitted or null authentication reference. The central factory raises a
  typed unavailable condition before creating an HTTP client. Use cases map
  that state to explicit unavailable, pending, or human-review results, and
  MCP exposes only the approved sanitized message where an unavailable
  exception reaches the adapter. Do not add migration logic for this
  pre-release configuration.
- Make project configuration a clean break at schema version 2 with no
  backward compatibility: only schema v2 loads, `identity` is required
  (opaque family and instance IDs, display name, strict `created_at`
  (`YYYY-MM-DDTHH:MM:SSZ` UTC, real calendar date/time), and nullable
  `derived_from_instance_id` with self-derivation forbidden; a root is
  derived from `derived_from_instance_id` being `None`, never stored as a
  role, and multiple roots in one family are legal), and no branch field.
  There is no role field and no stored root/master field; `invocation_address`
  plus the legacy path-bound origin resolver are removed. Generic projects get
  no upgrade path, and pre-graph project/index files are unsupported.
- The dev-setup refusal of all invalid metadata is superseded by explicit
  checkout-only `--repair`: preserve independently validated identity, refuse
  newer or unorderable versions and unsafe metadata, and back up exact
  original bytes before replacement. This regenerates developer configuration,
  not generic project migration or runtime loader compatibility. A symlinked
  existing file still fails closed.
- Use one strict-int `schema_version` policy for project config, the
  coordination index, and both catalog roots (`questions.yml` and
  `technologies.yml`): loaders accept only integer `2` (`2.0`, `true`, and
  `"2"` are rejected). Checkout-only repair separately inspects the source
  version without relaxing these loaders.
- Resolve local instances by lexical marker presence: the nearest ancestor's
  `.harpia/project.yml` governs, and a lexically present non-regular,
  dangling, dir-pointing, or unreadable marker — or a non-directory `.harpia`
  — fails invalid at that ancestor without climbing to a valid ancestor.
  Symlinks are followed for type checks in resolution (a symlink to a regular
  file counts as regular), while `dev setup` separately rejects a symlinked
  `project.yml` before any write-through.
- Replace the stored-role identity model with a rootless local derivation
  graph: identity carries `created_at` and a nullable
  `derived_from_instance_id` edge (self-derivation forbidden; multiple roots
  per family are legal and informational, never a conflict). Prepared-worktree
  derivation uses the explicitly resolved source instance; manual derivation
  parents to the newest known instance. The coordination index is a projection
  of local identity storing edges and `created_at` snapshots (schema version
  stays literal `2`). Healable-from-local fields are `locator`,
  `family_name` snapshot, `derived_from_instance_id` edge, and `created_at`
  snapshot; the immutable/conflict case is the same `instance_id` indexed
  under a different `family_id` (zero-write conflict). Edge divergence heals
  from local but is never silent: typed `edge_updated` diagnostic with
  previous/new values. A duplicate presented copy takes precedence over
  locator/edge healing and is reported, not rewritten. The stored index
  rejects duplicate instance IDs and derivation cycles on strict load
  (`unavailable`).
- Add CLI-only `harpia reconcile [DIRECTORY]` (apply by default, `--check`
  read-only) over the pure `config` reconciliation report and the shared
  engine use case; do not add an MCP `reconcile` tool. Reconciliation is
  family-scoped to the presented instance (preserving cross-family mismatch
  evidence, with both family IDs exposed and never healed). Apply heals only
  `moved` locators and divergent edges for locally presented matching-family
  instances, surfaces failed healings with typed outcome/diagnostic, and
  recomputes the post-heal report; it never auto-registers `pending`, deletes
  `stale`, or rewrites `duplicate` entries. Exit 1 while any non-`matched` or
  edge-divergent entry remains, otherwise 0. Snapshot-only divergence is
  invisible to reconcile and `matched` does not claim snapshot equality.
  `dev setup` is Harpia-checkout-only and never a generic healing trigger;
  `harpia reconcile` is the generic trigger. Distributed/multi-machine sync
  remains a non-goal, and the graph model must not preclude revisiting it
  later. No Git authority is consulted.
- Keep the schema-version-1 installation-local registry module at
  `<managed-root>/runtime/projects.yml` in tree dormant (distinct from
  schema-version-2 project config and the central coordination index) but do
  not use it in `harpia init`, `harpia dev setup`, or `harpia reconcile`;
  the creation flows decide identity from the coordination index and register
  best-effort with no rollback. Deletion of the legacy registry remains owed
  (see Open).


### System One and decider

- Keep the configured System One decider sequential and typed. Ollaya uses
  its configured endpoint, model, and timeout settings, while Jev uses its
  fixed TypeSafe endpoint and configured model; both preserve choice, score,
  and noul evidence, send only the original description plus structured prior
  answers, and do not invent confidence thresholds or silently select a
  complete stack.
- Keep retry policy at the Ollaya and Jev provider-client boundary: allow at
  most three total attempts for explicit pre-transmission connection failures
  and HTTP 408, 429, or 5xx responses; do not retry read timeouts, write
  timeouts, generic timeouts, broad `OSError` failures, or unclassified write
  failures. Cap valid `Retry-After` waits at five seconds and use 0.5-second
  then 1-second fallback waits. Preserve explicit request and connection
  timeout values from valid existing configuration during finalization. New
  configuration uses 120/5 seconds for Ollaya request/connection timeouts and
  30/5 seconds for Jev.
- Keep provider construction centralized in `decider.factory`. With
  `provider: none`, construct no HTTP client and perform no request;
  `decide_stack` raises the typed unavailable condition, `select_gates`
  returns pending with no selected gates, and `review_findings` returns
  `human_review_required` with `decider_unavailable`. The approved MCP message
  for explicit absence is `Function unavailable: no System One provider is
  configured.` Configured-provider transport failures remain distinct: stack
  decisions use a generic temporary-unavailability response, gate selection
  returns pending, and finding review uses `ollaya_transport_failure`.
- Support Jev/TypeSafe as a runtime provider behind the provider-neutral
  decision boundary. `provider: jev` uses the fixed
  `https://api.typesafe.ai` endpoint, the configured model, and a non-secret
  `auth_reference`; the central factory resolves the configured reference
  through `SecretStore`. Jev supports typed discovery and single/batched
  decisions, translates authentication, unknown-model, invalid-request,
  rate-limit, malformed-response, model-mismatch, state-truncation, and
  transport failures to neutral categories, and does not add
  provider-specific use-case branches. Deterministic Jev tests use injected
  or mocked transports, synthetic credentials, and fake stores; no live
  provider call is part of the runtime verification.
- Implement `decide_stack` as a read-only, project-independent engine use
  case accepting only `description` (no directory, local instance, origin,
  registered-project, or registry requirement) and returning separate
  catalog-backed proposals (`backend_languages`, `backend_frameworks`,
  `frontend_technologies`, `storage_technologies`), evidence, missing
  information, and next questions — with no `data_models`, `assumptions`, or
  `selection_kind` fields. It must not write files, mutate registry/
  configuration, approve complete compatibility, or generate a stack.
- Use Harpia's `SecretStore` protocol and protected local-file adapter for
  runtime credential lookup and installer enrollment; do not read credentials
  from the process environment, require D-Bus/keyring, or fall back to
  unprotected storage. Keep deterministic credential tests on synthetic
  values and isolated filesystem roots.
- Keep expected decider failures provider-neutral at the application
  boundary: use typed categories for transport, malformed response, model
  mismatch, and truncated state, translating provider-specific failures in
  the provider adapter. Preserve the existing finding-review diagnostic
  strings and map unclassified failures to `review_decision_unavailable`
  without exposing exception details.

### CLI presentation and diagnostics

- The CLI presentation standard (operator-approved) uses basic rich style
  names only: green ok/success, blue info/informational, yellow warning, red
  error; bold section titles; dim labels; diagnostics-key section naming;
  reviewer table columns Agent | Model | Source | Materialized status; and a
  `--json` byte-identity invariant. The standard is documented in
  `design.md`.
- The FORCE_COLOR clamp is the contract for terminal capability: the console
  factory derives terminal capability from the real stream TTY status when
  `force_terminal` is omitted, so non-TTY streams never receive styling
  independently of `FORCE_COLOR`; explicit `force_terminal` remains the
  test/developer hatch; `NO_COLOR` is honored natively.
- Operator guidance: avoid square brackets in values rendered to the
  terminal/CLI tables, because they can cause information loss or a crash
  (rich markup sink; see the accepted residual below).
- The status/doctor human rendering through the shared presenter uses: a
  local diagnostic-state palette mapping in `diagnostics.py`; reconciliation
  summary rows of state plus per-category entry counts plus anomaly count;
  the doctor-only Developer setup section when present; the doctor-only dim
  debug-logging hint after Findings; reviewer semantics and materialized-drift
  label rows above the slot table when present; and the approved micro-
  details (empty lists `none`; booleans as `present`/`missing`; full IDs with
  console-width wrapping; empty Findings `None` row).

### Testing and quality

- Require tests to be simulations over synthetic data, test-owned temporary
  roots or copies, and isolated `HOME`/XDG paths. Tests must not read, write,
  mutate, or depend on real developer/user/local-project state as fixtures,
  targets, or expected state/test data; the source checkout may only be read
  as code or resources under test. The five relevant testing skills state
  this mandatory boundary; their use of "expected mutable state" leaves the
  accepted C2 wording ambiguity about read-only expected state/test data,
  and that residual is not described as corrected.
- Preserve the application logging contract: DEBUG rotating logs under the
  managed root, INFO stderr default with configurable stderr level, no
  diagnostics on MCP stdout, and no raw sensitive MCP payloads. Installer
  staging must not create canonical-root artifacts before root presence is
  determined; promoted processes retarget logging to the canonical root, and
  uninstall diagnostics must not create files under the root being removed.
  The current logging boundary lives in `observability.md`.

## Accepted residual risks

Single consolidated register of live, operator-accepted risks and evidence
gaps. Corrected items are removed here, with dispositions in task records;
the migrated live constraints from task-scoped records retired in the
2026-12-30 context reorganization are at the end of this section.

- For Jev installation onboarding, the operator accepted two unresolved Low
  risks: `REV-007-01` (some malformed discovery identifiers surface as a model
  input-validation error) and `REV-007-02` (the full-credential substring
  check can falsely reject a name and does not cover partial credential
  fragments). Neither finding was corrected.
- The operator promoted `HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-002`
  with accepted residuals for the currently supported interactive scope,
  none described as fixed and no CORR-003 opened:
  `HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-HIGH-001` (Jev `getpass`
  prompt is discarded by the onboarding redirection when no controlling
  terminal is present; reopen when harness-launched installs without a
  controlling terminal become supported), `...-LOW-001` (grandchildren from
  non-streaming runner calls can inherit terminal stdin; deferred
  hardening), `...-LOW-002` (first protocol `readline()` failure bypasses
  bounded child cleanup; opportunistic next managed-session touch), and
  `...-LOW-003` (duplicate/adjacent fixed diagnostics from child and parent
  on inherited stderr; cosmetic, opportunistic). Informational items remain
  deferred.
- The protected file store uses path validation and temporary-file replacement,
  but concurrent writers and path-based TOCTOU races are not fully prevented.
  This residual remains outside the promoted path-collision correction.
- `HARPIA-SYSTEM-ONE-CONFIG-001-MED-001` remains unresolved and operator-accepted
  for promotion: global Ollaya endpoint validation can accept a missing
  hostname and empty query, fragment, or user-info delimiters. These malformed
  forms are not treated as corrected; provider-unavailable behavior is separate
  and does not change endpoint validation.
- `HARPIA-INIT-ONBOARDING-SCOPE-001` was approved with three non-blocking test-coverage limitations accepted as residuals: adoption inventory exclusion lacks a direct assertion, pre-existing excluded canonical artifacts lack a focused preservation regression, and Codex/Claude init absence is not asserted across every native destination. These are coverage gaps, not claims of incorrect current behavior; no corrective cycle was authorized.
- The operator approved promotion of `HARPIA-STACK-HARNESS-MATERIALIZATION-001`
  with three unresolved test-evidence gaps accepted as residuals, not corrected
  findings or observed runtime defects: preservation of pre-existing unselected
  harness files is not asserted; the rollback test retains a vacuous assertion
  about an unselected destination; and central-configuration failure is tested
  with a stub rather than the real loader failure. The implementation and tests
  were freshly verified in the task record; see `.harpia/tasks/past/2026-12-04-HARPIA-STACK-HARNESS-MATERIALIZATION-001.md`
  for exact findings, disposition, and verification results.
- An informational coverage limitation remains accepted for project-agent
  routing: focused tests do not directly exercise a zero-component
  `implement_stack` plan to assert architect selection, native output, required
  skills, and merged inventory. This is not a confirmed behavior failure.
- The init outside-filesystem policy is integrated into the shared effective
  agent plan. Repository-relative filesystem access remains fixed allow; absolute
  external read/write choices are narrowed by role, task/component/invocation
  scopes and systemic guards, while harness capability limitations are disclosed.
  Native materialization uses positive defaults by omitting redundant allow rules and emitting restrictive
  approve/deny rules where representable.
- The operator approved promotion of
  `HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-002` with residuals accepted,
  not corrected: native artifacts cannot perfectly express separate outside
  read/write restrictions across all harnesses; unsupported native harness
  capabilities are disclosed as best-effort rather than used as semantic denies;
  and persistence tests do not compare distinct outside read/write values in
  both project metadata and registry snapshots. Native runtime enforcement was
  not exercised.
- The operator approved promotion of
  `HARPIA-PERMISSIVE-AGENT-POLICY-001-CORR-001` after the three-axis correction:
  systemic secret/credential and resolved-symlink read guards, best-effort
  harness semantics that preserve selected semantic states, and restrictive
  OpenCode Git overlap precedence. The operator accepted
  `CORR-PERM-REV2-HIGH-001` (native OpenCode secret-pattern root-level
  coverage), the remaining reviewer/gate Low and Informational observations,
  and the cumulative whitelist attribution as residuals, not corrected findings.
  Native runtime enforcement was not exercised. Fresh verification recorded 126
  focused tests, 573 full-suite tests, Ruff, mypy for 76 source files, diff
  check, and `opencode debug agents` passing; exact evidence is in the active
  corrective task.
- The operator approved `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-002`
  with accepted unresolved residuals: OpenCode path patterns can miss
  root-level protected paths; subagent delegation is not constrained by the
  caller's OpenCode rules; context-reviewer wording about harness evidence is
  ambiguous; and OpenCode runtime permission denials were not executed. The
  operator explicitly accepted best-effort Codex/Claude path instructions
  because their custom agent definitions do not provide per-agent path
  enforcement. These findings are not described as fixed. Generic `mcp`
  capability was intentionally preserved; no tool-specific MCP restriction or
  `implement_stack` behavior was added.
- The corrective task's `HARPIA-INIT-CORR-LOW-001` new-file symlink-parent test
  gap is accepted as non-blocking and remains unresolved; it is not described as
  corrected.
- Superseded for the schema-v2 graph working tree: sentinel names and
  substrate names are unsupported in the support lookup, and only runtimes
  reachable via `runs_on` resolve through their parent language. The former
  accepted behaviors (the `no-auxiliary-store` sentinel resolving as
  supported; runtime aliases beyond Node.js resolving through their parent
  language) no longer apply and are not complete stack compatibility.
- `HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001-QA-001` (Low) is an
  operator-accepted residual for the corrective cycle: a test-evidence
  residual on the `QA-002` segment-slicing assertion in the decide test;
  current production behavior is correct and is not described as a
  production defect. `SYS-002`/`MCP-003` (duplicate five-category
  facade literals in MCP server schemas/messages and the loader map, no
  current mismatch) remain deferred unchanged from the origin card;
  revisit when the facade changes or card 005 touches those schemas.
  Neither residual is described as corrected.
- Card 004A (`HARPIA-SKILL-PACKAGE-SCHEMA-004A`) was approved by the
  operator with accepted residual findings, none described as corrected:
  `DEV-MED-001` (symlink package-root substitution via the resolved
  registered source), `DEV-LOW-001` (loader `RecursionError` beyond
  roughly 1000 nested `references/` levels), `DEV-LOW-002` (flat wheel
  `references/*` globs cannot ship nested/hidden reference files; latent
  with zero production `references/` files and guarded by the dynamic
  packaging test), `DEV-LOW-003` (forged-`Skill` package-file path set
  accepts any in-package relative path), `DEV-LOW-004` (hardlink checks
  are path-only), `DEV-LOW-005`/`006`/`007` (test-evidence gaps),
  `DEV-INF-001` (snapshot enumeration / check-to-read TOCTOU), and
  `DEV-INF-002` (provenance is unbounded unauthenticated free text with
  no verifying consumer). Plain descriptions are in `current_state.md`.
  `DEV-INF-003` was a no-deviation record, not a residual.
- `HARPIA-SKILL-BINDING-MCP-004B-CORR-002` was operator-approved for
  promotion on 2026-12-14 with five residuals accepted:
  `CORR002-SPECIAL-BLOCK-001` (Low — the bounded-writer
  replace-open and the project-config no-follow open lack `O_NONBLOCK`; a
  special file swapped between the regular-file check and the open can
  block indefinitely; deterministic specials fail closed and the
  native-agent reader is hardened, but the swap interleaving is not
  solved); `CORR002-MCP-DIAGNOSTIC-001` (Low — the MCP `bind_skills`
  adapter maps every dispatch-phase `ValueError` to `Unable to bind
  skills`, so engine one-time/divergent/conflict and correctable-input
  distinctions are lost on the wire even though engine diagnostics are
  specific; a later bounded correction distinguishes incomplete rollback,
  without restoring these ordinary `ValueError` distinctions);
  `CORR002-EVIDENCE-INIT-001` (Low — planner/adopter regression
  evidence writes files via `plan_planner_materialization`/
  `plan_adopter_materialization` directly, not via
  `initialize_project`/`harpia init`); `CORR002-DIAGNOSTIC-PATH-001`
  (Informational — a native-target write-boundary conflict is misreported
  as `Project config conflict` for `project.yml`, naming the wrong
  file/category while staying fail-closed); `CORR002-RECEIPT-CHANGED-001`
  (Informational — no changed/updated receipt field; the replaced native
  target and rewritten `project.yml` appear in neither `created_files` nor
  `preserved_files`). The sequential lifecycle, no-lock/journal, and
  no-durable-recovery limits above remain in force.
- FastMCP post-return serialization can still expose framework diagnostics for
  unsupported internal objects; this is tracked as open
  `BACKLOG-MCP-POST-RETURN-SERIALIZATION`.
- No operator-approved resource contract limits MCP description size, accumulated
  decision state, or Ollaya call count; this remains blocked in
  `BACKLOG-MCP-DECISION-RESOURCE-BUDGET`. Do not invent thresholds.
- The remaining decider malformed score/noul coverage gap is accepted as
  non-blocking, and the pre-existing Ollaya numeric-overflow residual remains
  accepted. Informational auxiliary-cardinality and parent-language metadata
  observations remain pending decisions.
- The operator approved promotion of the Task 008 corrective cycle while
  accepting `T008-RETRY-002`: invalid Unicode numeric `Retry-After` input (for
  example `"²"`) can still escape the fallback-delay path. This low parsing
  residual was explicitly outside the correction and is not described as fixed.


- `HARPIA-SECOND-MEDIUM-001` remains unresolved and accepted by explicit operator approval: project registry persistence uses the predictable `.projects.yml.tmp` path without exclusive creation or ownership tracking. A pre-existing temporary file can be overwritten and removed on failure, and a pre-existing symlink can redirect the write. This is an extreme edge-case risk, not a verified fix.
- The current installer lifecycle snapshots and restores both OpenCode layers,
  external launchers, and the previous managed root after post-promotion
  failure. This does not provide atomic concurrent-write or symlink-state
  guarantees.
- The operator approved promotion of the CLI-update correction while accepting
  `L-1` (active-environment guard branches are not isolated by focused tests),
  `I-1` (degenerate managed-path resolution may escape the bounded CLI error
  handler), `I-2` (symlinked configuration ancestors intentionally disable the
  update), and `I-3` (previously dispositioned test-double, diagnostic, naming,
  precedence/readability, cosmetic, and inherited `PIP_*` observations). These
  remain residual boundaries, not corrected findings; no broader update
  concurrency or diagnostic-hardening scope was authorized.
- `R2-BASE-001` is accepted as a low-priority residual: a nonzero venv
  creation result from the first probed compatible associated base interpreter
  fails immediately rather than trying later associated candidates. It was not
  corrected; retry and cleanup behavior are not established.
- `HARPIA-CYCLE7-MEDIUM-002` remains unresolved: stale matching is broader than
  an exact captured old launcher or registration definition and can affect
  unrelated Harpia-shaped development residue.
- `HARPIA-CYCLE7-MEDIUM-004` remains unresolved: production uses an absolute
  managed `harpia-mcp` path after `--`, while the real CLI experiment verified
  the bare command form.
- `HARPIA-CORR2-MED-001` remains unresolved and operator-accepted: a concurrent
  change detected on a pre-write stale-migration abort can return `preserved`
  for a previously owned registration, allowing installation to continue with
  the old managed command. The later expected-content guard does not cover that
  abort path and provides no atomic compare-and-swap guarantee. The later
  managed-environment correction accepted its already-matching registration
  concurrency observation as inapplicable to the supported installation
  scenario. Its package-origin checkpoint remains non-gating, its OpenCode
  version probe is untimed with an unused protocol constant. Venv bootstrap
  inherits the parent environment except for the sanitized Python overrides
  described in `installation.md`. Retired installer health remnants
  are deferred under the open P3 card
  `BACKLOG-INSTALL-RETIRED-HEALTH-CODE`; adapter-level health remains retained.
- The Low launcher-subcommand and missing-CLI coverage gaps and the Low
  hard-linked external-launcher risk remain accepted. Real Codex and Claude
  Code CLI interoperability remains unverified and is an environment
  limitation.
- Corrective planner integration coverage is incomplete by explicit operator
  acceptance; the remaining gap includes full native parsing, installed-resource,
  all-harness initialization, confirmation, preservation-report, and rollback
  coverage. The preserved-skill CLI label is imprecise but non-blocking.
- `HARPIA-SEC-CORRECTIVE-MEDIUM-001` remains unresolved and accepted by the
  operator's 2026-12-01 promotion disposition: materialization does not
  independently authenticate caller-supplied source provenance against an
  immutable loader identity. A forged `Skill` can therefore pass consistency
  checks and copy external Markdown into a native destination.
- `HARPIA-SEC-CORRECTIVE-MEDIUM-002` remains unresolved and accepted by the
  operator's 2026-12-01 promotion disposition: path-based validation followed
  by `read_bytes()` is not descriptor-relative or atomic against concurrent
  symlink replacement. These findings are accepted residual risks, not
  corrected findings.
- `HARPIA-CORRECTION-MEDIUM-001` is an accepted non-blocking reviewer
  materialization coverage residual: focused tests do not assert every Codex
  metadata field or parameterize preservation across every harness, although
  independent probes verified current artifacts and behavior.
  `HARPIA-CORRECTION-LOW-001` (TOML control-character escaping) and
  `HARPIA-CORRECTION-INFO-001` (raw-text zero-model assertion) remain deferred
  and unresolved.

- The corrective repository-policy cycle did not resolve the unbound
  project-policy provenance limitation (`POLICY-LOW-002`), the incomplete
  archived agent-foundation content, inherited agent-foundation path/symlink or
  execution-boundary observations, the mixed working-tree scope mistake, or
  existing registry/concurrency risks. These remain accepted or deferred
  historical limitations outside the correction.
- The operator accepted three unresolved onboarding residuals on 2026-12-02:
  the initial successful local probe is not repeated on a later retry selection;
  after a bootstrap failure, the retry may offer local setup without executing
  setup again; and tests do not observe `run_shell()` to verify that official
  installer execution occurs only after authorization. These are accepted
  residual risks/coverage gaps, not resolved findings.
- The corrective task `HARPIA-OLLAYA-IPV4-PORT-001-CORR-001` corrected only the
  three accepted origin findings it was authorized to address:
  `MED-001` rejects unbracketed IPv6 URL authorities, `LOW-001` requires ASCII
  decimal digits in bare IPv4 ports, and `LOW-002` gives unsupported URL
  schemes the absolute HTTP(S)-URL diagnostic. Three accepted informational
  origin findings remain unresolved: malformed bracketed URLs may raise raw
  `ValueError` from `urlsplit`; the non-string endpoint diagnostic omits IPv4;
  and one onboarding rejection test still asserts broad `ValueError` rather
  than `InstallError`. These residuals are not described as corrected.
- The installer MCP integration retains these bounded limitations: registration
  target paths remain informational absolute/basename metadata and are not
  bound to harness-specific configuration paths; post-promotion continuation
  requires the selected harness to be completed and owned, while staging-only
  preparation has no selected-harness requirement; and nonzero
  continuation/pip failures may display bounded sanitized child excerpts.
- Incomplete registration reporting, unreadable-registration classification,
  recursive YAML definitions, special-file manifest/config reads, and path-based
  TOCTOU behavior remain accepted outside the correction scope. REAL-010 and
  REAL-011 are accepted concurrency risks; REAL-012 and REAL-014 are accepted
  Low risks. Leading-hyphen model identifiers remain outside scope.
- The selected-model liveness check does not establish semantic model
  capability or answer quality. The operator approved promotion of
  `HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001` while accepting
  `HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001-LOW-001`: tests do not cover a
  successful or non-`MODEL_NOT_FOUND` negative-control response preventing the
  selected-model probe. The behavior remains fail-closed by code inspection; a
  focused regression test is deferred, not corrected. Extremely oversized
  numeric Ollaya payload values can still leak `OverflowError` during typed
  parsing and remain accepted for the prototype. REAL-013, the prior real-path
  CLI test-isolation issue, is resolved and verified. SCOPE-002 and earlier
  ownership/verification observations remain informational or non-blocking
  accepted history.
- The operator approved promotion of
  `HARPIA-SKILLS-DATABASE-REFINE-001-CORR-003` with accepted unresolved
  residuals `CORR-003-HIGH-001` (unrelated agent-contract tests were removed)
  and `CORR-003-MEDIUM-001` (canonical context-index structural coverage was
  removed). These remain risks, not corrected findings; see
  `.harpia/tasks/current.md` for the evidence and disposition.

- The operator authorized promotion of
  `HARPIA-DEV-SETUP-001-CORR-002` after rejecting
  `HARPIA-DEV-SETUP-001-CORR-003-HIGH-001` (native Git command-pattern bypass)
  and `HARPIA-DEV-SETUP-001-CORR-003-HIGH-002` (side effects through broad
  read-only Git patterns) as promotion-blocking findings under the approved
  contract. Native command enforcement belongs to the harness; this override is
  not evidence that real OpenCode runtime enforcement was verified. The static
  bypass limitations remain unresolved. The operator accepted
  `HARPIA-DEV-SETUP-001-CORR-003-LOW-001` (incomplete inspection allowlist),
  `HARPIA-DEV-SETUP-001-CORR-003-LOW-002` (rule-precedence coverage), and
  `HARPIA-DEV-SETUP-001-CORR-003-INFO-001` (unruled native actions) and
  `HARPIA-DEV-SETUP-001-CORR-003-INFO-002` (backend self-edit boundary) as
  residual limitations, not corrected findings. The separate
  `HARPIA-DEV-SETUP-001-CORR-003-INFO-003` baseline/live-runtime evidence limit
  remains informational. Exact evidence is in `.harpia/tasks/current.md`.
  The operator also accepted the informational idempotency coverage gap:
  focused dev-setup tests do not repeat the operation to assert stable metadata,
  registry cardinality, and generated artifacts.

- The operator approved promotion of `HARPIA-ARCHITECTURE-REORGANIZATION-001`
  with three Low residual deviations accepted, not corrected:
  `HARPIA-ARCHITECTURE-REORGANIZATION-001-LOW-001` records stale planner
  ownership wording in `architecture.md`,
  `HARPIA-ARCHITECTURE-REORGANIZATION-001-LOW-002` records the README
  resource-ownership heading's incorrect Quick Start hierarchy position
  (superseded by the later lean-README restructure, which moved repository
  structure to its own top-level section), and
  `HARPIA-ARCHITECTURE-REORGANIZATION-001-LOW-003` records duplicate `__all__`
  declarations in the consolidated agent materializer. Other agents may address
  them separately, but that work is outside this task and is not evidence of
  correction.

- `K-01` (Low, operator-accepted 2026-12-09): the closed `HarnessName`
  literal in `AgentModelDeclaration.agent` narrows acceptance versus the
  pre-change schema — non-canonical hand-edited `agent` spellings
  (lowercase/padded) hard-fail closed, and a registry entry carrying one
  blocks registration until hand-fixed; machine-generated values are
  unaffected (always canonical). The originating `C-01` finding is fixed by
  `HARPIA-GATE-SELECTION-CONTEXT-012-CORR-002` and is no longer a residual.

- The original explicit worktree preparation was approved for promotion with
  accepted residuals,
  none described as corrected: `F-002` — planner/policy degradations have
  no confirmation channel in this use case, and the operator deferred
  designing a future mechanism to remove planner/adopter after a
  repository is initialized; `F-003`–`F-012` — copy newline normalization,
  two reporting/fail-closed classification gaps, MCP receipt
  schema/translation/docstring gaps, reviewer-skill, inventory-rewrite,
  and exotic post-Git error-wording observations remain accepted as
  recorded in `current_state.md`. `F-001` (adopter rendered as primary in
  `recreate`) was corrected before promotion. No live MCP-client or
  native-harness interoperability run was performed for prepared creation. The
  later default automatic-inheritance behavior is governed by active task
  `HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001` and its corrective disposition
  below.
- Card 006 plus corrective `HARPIA-LOCAL-MCP-CONTRACTS-006-CORR-001` were
  promoted with accepted residuals, none described as corrected:
  `006-LOW-002` (unbounded predecessor read before classification, local
  availability only), `006-LOW-003`/`CORR-INF-002` (brittle doc-test style,
  including a pre-existing dead assert), `CORR-INF-001` (exotic
  predecessor archive-identity fallbacks affecting provisional naming/receipt
  only, deferred to card 009), and `CORR-INF-003` (archive-token boundary
  parametrization incomplete in repo tests), plus origin
  `006-INF-001`–`006-INF-009` accepted at summary level as recorded in
  `current_state.md` (`006-INF-008` is closed by this context handoff;
  `006-INF-009` rematerialization/registration prerequisite is recorded
  there). Architect full-suite evidence for the corrected tree is recorded
  in the corrective task (1200 passed, exit 0); verification was
  deterministic/fake-boundary only, with no live provider or native-harness
  runtime exercise.
- Card 007 plus corrective `HARPIA-REVIEW-FINDINGS-SUBMISSION-007-CORR-001`
  were approved for completion with accepted residuals, none described as
  corrected. The eight corrections (`C007-MED-001` signed-header symmetry,
  `C007-MED-002` architect disposition/triage vocabulary, `C007-MED-003`
  multiline-safe body rendering, `C007-LOW-001` mode-specific output schema
  plus compositional MCP test, `C007-LOW-002` engine id/position guards,
  `C007-LOW-004` stored-report parser strictness, `C007-LOW-005` binary
  front-matter-only reading, `C007-LOW-006` level headings and grouped
  System One evidence) are implemented, not residuals. Accepted origin
  residuals: `C007-LOW-003` (concurrent identical-submission loser reanalyzes
  once, then gets a sanitized write error with no receipt; sequential retry
  recovers), `C007-LOW-007` (resume output is participant-major, so
  severity-first operator presentation relies on architect regrouping),
  `C007-INF-001` (MCP tool annotations absent and `findings` items
  unconstrained at schema level; enforcement is runtime-only),
  `C007-INF-002` (unbounded rendered line lengths), `C007-INF-003`
  (operationalizations: empty participant batch rejected so a no-findings
  participant is absent from resume, single-string `references` and the
  `finding_id` alias normalized, any canonical registry id accepted as the
  declared participant, resume fails closed on any malformed/unsafe present
  report, and Stage 2 claims no permission narrowing), `C007-INF-005`
  (translator and engine strict-validation layers duplicate each other and
  may drift), and `C007-INF-006` (sanitized errors echo only the caller's
  extra field name, never values). `C007-INF-004`'s stale pre-handoff context
  aspect is closed by the card-007 context handoff. Accepted corrective
  residuals: `CORR-LOW-001` (blank continuation lines in rendered fields are
  emitted unindented and detach from their bullet), `CORR-LOW-002`
  (participant HTML/thematic-break text, e.g. `<h1>`/`<script>`/`___`, can
  forge visual body headings in HTML-rendering viewers; front matter and
  resume unaffected), `CORR-LOW-003` (provider-controlled dimension/probability
  labels containing newlines render at column 0 and can forge headings;
  requires a malicious/compromised configured provider or steered labels),
  `CORR-LOW-004` (multiline-rendering test would pass a no-escape defective
  variant), `CORR-LOW-005` (id/position/strict-header guard tests observe
  decider calls, not service-construction timing, although probes verified
  zero constructions), `CORR-LOW-006` (parser mutation table lacks permanent
  isolated cases for several enforced invariants), `CORR-LOW-007`
  (signed-`task_id` extraction duplicated between the submit and resume
  engine modules with divergent error types), `CORR-INF-001` (architect
  disposition/triage vocabulary is correct but unpinned by contract tests),
  and `CORR-INF-002` (stored-report parser accepts duplicate YAML keys
  last-wins and any distinct subset of the closed alert vocabulary,
  including non-generatable combinations; requires local write access under
  the declared-identity trust model). Architect full-suite evidence for the
  corrected tree is recorded in the corrective task (1239 passed, exit 0);
  verification was deterministic/fake-boundary only, with no live provider
  or external MCP interoperability exercise claimed here.
- `R2-RESOLVER-001` (Medium, reviewer-2, task
  `HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012`) is operator-REJECTED as
  overengineering and accepted as a residual, not fixed: a malformed YAML
  closing delimiter such as `---junk` in a native reviewer file can be
  falsely classified `matched` by drift parsing
  (`agents/reviewer_models.py` splits front matter on `---`). Live
  resolution is unaffected because live models come from project/global
  config, not materialized files; only the drift evidence for that malformed
  file can be wrong.
- Card 010 `search_past_tasks` was approved as-is by the operator with
  accepted residual findings, none described as corrected or resolved:
  Medium `HARPIA-SEARCH-PAST-TASKS-010-TOCTOU-001` (scan `lstat()` then
  `read_bytes()` by pathname, `resolve()` after reading; a concurrent
  symlink replacement can read/send metadata for an out-of-instance file and
  return an external `archive_path` — no descriptor-relative no-follow open
  or stable-tree precondition enforced), Low
  `HARPIA-SEARCH-PAST-TASKS-010-PROMPT-INJECTION-002` (crafted archived
  header free-form metadata JSON-serialized into the decider prompt with
  only an "untrusted data" disclaimer can steer relevance/ranking), Low
  `QA-010-001` (relevance probabilities validated finite/numeric but not
  range-checked to 0..1, so a non-conforming decider's out-of-range values
  drive ordering instead of `decider_unavailable` fallback; shipped
  Ollaya/Jev clients enforce 0..1 upstream), and Informational `QA-010-002`
  (shipped tests do not distinguish whole-window multi-lot fallback or
  window-external `keyword_match_counts`; supplemental probes verified
  current behavior — regression-blindness only). The initial `reviewer`
  report for the card-010 cycle was skipped/incomplete by explicit operator
  direction (registry model unavailable; substitutes were not authorized)
  and is an accepted evidence limitation, not a pass. The inherent
  limitations in the card-010 decision above (200-candidate reachability,
  ASCII-only presence phase, stateless re-evaluation) are disclosed scope
  limits, not corrected findings.
- `R2-002-01-reviewer-table-markup-sink` (High, reviewer-2, task
  `HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION`) is an
  operator-accepted latent residual, not fixed:
  `presentation.render_reviewer_slots` adds table cells as plain `str`,
  which rich parses as console markup; model identifiers are opaque
  unvalidated strings and the engine's own `[redacted]` marker contains
  brackets, so schema-accepted bracketed model values can silently lose
  information (balanced markup consumed; the `[redacted]` marker dropped
  from the Model column) or crash with an uncaught `MarkupError` (e.g.
  `evil[/]model`). `--json`, exit codes, and secrets are unaffected. The
  defect is latent in the operator's environment: the current configuration
  carries no bracketed model values and installed 0.1.2 lacks the reviewer
  table. Operator guidance recorded: avoid square brackets in values
  rendered to the terminal/CLI tables, because they can cause information
  loss or a crash. A clean fix (Text-literal cells in
  `render_reviewer_slots`) would touch `presentation.py` and needs review
  agreement if pursued. The same batch's findings 2-7 were not selected for
  correction and are delivered as-is: `QA-002-DISPATCH-STDERR-001`
  (dispatch-failure stderr routing untested), `R2-002-02` (redaction
  assertions not discriminating for table cells),
  `rev-hint-placement-style-untested` (debug-hint placement/dim style and
  the reviewers no-table rule untested),
  `cli-002-undecided-hint-width-coupling` (safe at the default 80-column
  width), and the duplicate Reconciliation `Diagnostic`-row observations
  (findings 3/7), which the approval ratifies as delivered.

- For corrective task
  `HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001`, the operator approved
  promotion after the final review. The implemented scope establishes the
  architect semantic `external_directory: ask` floor even when project policy
  says deny, root-granular inheritance for OpenCode/Codex/Claude Code, an
  automatic source-instance directory gate at the Git root, no-follow nonblocking
  destination-marker snapshots, explicit rejection of valid multiple or
  unsupported source harnesses, and focused cross-harness regression coverage.
  Final evidence is 172 focused tests passed, focused Ruff passed,
  `git diff --check` passed, and the architect-owned complete suite recorded
  `2041 passed` with two existing FastMCP deprecation warnings. Implementation
  triage was unavailable and is not evidence of successful triage. The
  operator rejected `SOURCE-MARKER-SYMLINK-002` and
  `READER-DOTDOT-ESCAPE-002` as excessive defensive development for currently
  reachable flows; their underlying observations remain residuals, not fixes.
  Remaining Low/Informational observations include the invalid zero-harness
  plus policy generic fallback, the architect permission comment wording, and
  `preparation: copy` disclosure when no harness bytes were copied. The source
  harness check-then-use race remains outside scope. Persisted review reports
  came from `reviewer`, `reviewer-2`, `security-reviewer`, and
  `filesystem-reviewer`; `qa-regression-reviewer` was cancelled and submitted
  no report. No promotion operation is claimed in this context handoff.
- Migrated live constraints (from task-scoped records retired out of
  `## Confirmed` in the 2026-12-30 context reorganization; exact
  dispositions live in the referenced task records):
  - `harpia project agents update`: an interruption can leave an unreported
    newly created directory (`CORR-DEV-01`); the prompt and EOF cancellation
    message use stdout (`CORR-DEV-02`); a failed restore and cleanup can
    leave an unreported `.restore` file (`CORR-DEV-03`); a caught
    interruption can report uncertainty even before a write (`CORR-DEV-04`);
    invalid inventory fails closed but may receive a generic diagnostic
    (`DEV-06`).
  - Stable-update archive handling accepts some checksum-consistent corrupt
    archives (`R2C-001`); archive metadata/member resources are unbounded
    beyond the approved size limits (`SEC-006B-CORR-001`/`R2C-002`);
    success-cleanup, repeat-update, and malformed-JSON test gaps remain
    (`QA-006B-CORR-001`/`R2C-003`); a leading-zero tag grammar mismatch
    remains (`R2C-004`).
  - Retained Ollaya/Jev onboarding and managed-session code are unreachable
    from `Installer.install`; removal is unresolved
    (`REV2-02`/`SEC-INSTALL-SIMPLIFIED-004-001`).
  - The installer registration snapshot records an already existing directory
    or FIFO as absent, so a failed installation can falsely report rollback
    failure for that untouched entry (`REV-CORR-001`).
  - Generic worktree creation: incomplete coverage of Git config-injection
    environment variables (a concrete redirect was not reproduced in isolated
    probes); the destination parent/symlink race has no atomic-creation
    guarantee; the preparation source-harness check-then-use race is outside
    scope.
  - `promote_task` accepted Low residuals deferred to the next
    archive-touching change: receipt echo derivation, lookup finalization
    comparison, destination-bundle classification hygiene, error-state text,
    TOCTOU snapshot recheck, and test-evidence strengthening.
  - Developer-setup resilience: the changed-snapshot backup-loss risk is
    accepted (concurrency protection was rejected as disproportionate); the
    duplicate-key loader/classifier mismatch is unresolved (`REV-002`).
  - Diagnostics: the rejected `OBS-001` identifier-sanitization observation
    does not establish the credential-exposure question as fixed.
  - Finding-review inherited boundaries: null aliases can conflict with a
    real ID; blank IDs are rejected instead of normalized as missing; direct
    nullable-ID/position schema assertions are limited; malformed or
    degenerate responses can have empty diagnostics; helper constructors
    default an omitted position to zero; the selected-choice/argmax
    distinction is an inherited informational boundary.
  - Finding-review gate diagnosis (task 020): `REVIEW-020-001` parser/
    generator coherence mismatch (Low, unfixed); `REVIEW-020-002` focused
    regression coverage; `REVIEW-020-003` uncapped scope-aggregate
    entries/count; `REVIEW-020-004` conservative non-strong-alert
    interpretation.
  - Stack-agent selection: for plans selecting a data model without a
    concrete database/store, database agents remain unselected.
  - Card-005 rejections: the missing-target expected-bytes race (`FS-001`)
    and the `minItems` stack-input schema (`MCP-STACK-INPUT-SCHEMA-002`)
    were rejected as disproportionate and are not fixed; reviewer-dependency
    alternatives suppress all-or-nothing.
  - Implementation-report triage: an unexpected dispatch `ValueError` is
    still classified as a task-resolution failure (type-based, not
    origin-based separation).
  - System One set: an interruption during credential publication can leave
    changed config with an inaccurate cancellation notice (`QA-CORR-001`);
    the noninteractive CLI Jev limitation and the compensation-test
    assertion weakness remain unresolved.

## Open

- Deletion of the legacy installation-local registry module
  (`src/harpia/config/project_registry.py`, schema-version-1 YAML at
  `<managed-root>/runtime/projects.yml`) remains owed: the module is still
  present in tree and dormant, unused by `harpia init`, `harpia dev setup`,
  and `harpia reconcile`; it was not deleted at migration closure.
- Real coordination-index adoption remains unresolved: a read-only
  `harpia reconcile --check` against the real index showed 2 stale + 2
  matched entries at closure. No adoption write was authorized or performed;
  how the stale entries are adopted or healed (reconcile never deletes
  `stale`) remains an operator decision.
- Card 012 part B — the update lifecycle versus a long-running MCP server /
  dirty tree — remains open: it was excluded from card 012, and no contract
  for it has been decided or implemented.
- Card 008 (reviewer/gate permission narrowing and agent-contract
  materialization) remains deferred by operator decision (2026-12-11); the
  Stage 2 reviewer/gate/architect instructions from card 007 stand, and no
  permission narrowing is claimed.
- Same-display-name `init` when several families match: current behavior
  fails explicitly before writes, but the selection UX among multiple
  same-name families remains an open decision.
- How the current task reaches reviewers running in a derived instance
  remains an open decision.
- Jev onboarding currently aborts on invalid authentication without same-run
  re-entry or automatic replacement. No broader recovery flow has been
  approved.
- The origin `HARPIA-INIT-MED-002` concurrent replacement/rollback
  observation remains unresolved, unaccepted, and outside the symlink-parent
  correction; operator disposition is pending.
- Validate the broader Ollaya discovery/authentication and model-availability
  contract against its implementation before expanding readiness semantics.
- Implement per-harness configuration adapters as their supported contracts
  are verified.
- Define how a future import/upgrade command handles edits made to ignored
  harness-specific copies before implementing that command.
- If stronger concurrent filesystem guarantees become required, replace the
  accepted path-based TOCTOU behavior with descriptor-relative no-follow
  operations before broadening the install/remove threat model.
- The portable temporary workspace policy remains unresolved (carried from
  the windows-portability trail task 002A).
- The CLI non-interactive contract from the cli-experience trail (card-003)
  was recorded as pending at trail merge; revalidate before parity work.

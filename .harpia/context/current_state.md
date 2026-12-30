# Current state

Harpia is one Python application with separate CLI and MCP adapters over
shared engine use cases: a project-aware engineering framework
(harness-neutral agents, versioned skill packages, typed permission plans,
catalog-backed stack resources), a Linux installer/launcher lifecycle, task
governance tooling (signing, gate selection, finding review, promotion,
past-task search), and a configurable System One decision boundary. This
document is the compact verified state map: what is implemented now, what
is scaffolded, and which limitations are accepted. It is not a changelog —
per-task history lives in `.harpia/tasks/past/`; forward-impact decisions
and the consolidated accepted-residual-risk register live in
`decisions.md` (with `decisions_installation.md`,
`decisions_skills_agents.md`, and `decisions_task_engine.md` for domain
decisions); structure and flow detail live in `architecture.md` and its
domain documents; ownership and entrypoints live in `modules.md`.

## Implemented

### Adapters, CLI, and presentation

- CLI and MCP are thin adapters over shared typed engine requests and use
  cases; composition roots are `harpia.adapters.cli.app:main` and
  `harpia.adapters.mcp.server:main`. Both adapter trees have a
  450-physical-line module budget enforced by layout tests, with no recorded
  exceptions.
- Shared CLI presentation foundation
  (`adapters/cli/shared/presentation.py`, `rich==15.0.0` pinned): console
  factory with lazy `get_console`, the approved state palette,
  section/finding/reviewer-slot renderers, and `emit_json` keeping the
  `--json` path byte-identical. Terminal capability derives from the real
  stream TTY status when `force_terminal` is omitted (non-TTY streams never
  receive styling independently of `FORCE_COLOR`); `NO_COLOR` is honored
  natively. The standard is documented in `design.md`.
- CLI-only `status` and `doctor` (`--directory`, `--json`): aggregate
  installation, global configuration, local instance, coordination index,
  reconciliation, and reviewer evidence; doctor also requests family-scoped
  reconciliation with `apply=False`. Unavailable dependencies can leave
  checks `not_checked`. Reviewer assignments are installation-only without a
  valid local instance and project-effective with one; missing or invalid
  global configuration leaves reviewers not checked. Status exits 0 for
  reported findings; doctor exits 1 for error-severity findings; command
  failures exit 1. Human output renders through the shared presenter in the
  approved section order; the `--json` path stays byte-identical through
  `emit_json`; exit codes are unchanged. Accepted limitations (see
  `decisions.md`): diagnostic global-config reading follows final symlinks
  and does not bound regular-file size; non-HTTP URL-shaped model
  identifiers can expose credentials in text and JSON output.
- CLI-only `harpia harness reconcile` detects OpenCode, Codex, and Claude
  Code, observes their user-scope registrations, requests individual
  default-no consent for missing entries, and attempts one final save of
  detected, compatible, and confirmed registered lists. Exact entries are
  reported unchanged; conflicts and unverifiable entries are preserved.
  Confirmation is configuration observation, not live health verification.
  Live harness interoperability and concurrency guarantees are not
  established.
- CLI-only `harpia project agents update` (`--check` or `--apply`) compares
  inventoried native agents with the current installed rendering for the
  persisted harness and recorded `generation_profile`. Check is read-only.
  Apply asks separately (default No) before replacing a differing agent or
  restoring a missing one, verifies required skills and target bytes before
  each bounded write, and is not an all-agent transaction or durable crash
  recovery. Accepted limitations are in `decisions.md` (migrated live
  constraints).
- CLI `models show`/`set`/`clear` work against valid schema-v1 configuration
  without the removed `HarnessSettings.name`: detected/compatible/registered
  harness lists, global model preferences through set/clear, project/local
  behavior retained, dry-run support, one or two ordered positional
  identifiers or repeated `--model` (not both). Neither form automatically
  rematerializes reviewers. Shape-based redaction can make distinct
  URL-shaped identifiers appear identical; local incomplete rollback may
  omit a surviving temporary recovery file from the report.
- CLI `systemone set` changes global provider, model, and Jev credential
  through a typed engine request, reusing the installer Ollaya coordinator
  and deferred Jev publication with compensation. Successful changes warn
  that an MCP session may need restarting. Config and credential publication
  are not atomic.
- Interactive `harpia init` and `harpia dev setup` ask for two optional
  reviewer models, display global preferences as informational suggestions,
  and report the shared resolver's ordered assignment. Empty inputs declare
  no local models (global/harness fallback); one model is shared, two are
  assigned in order. Generated reviewer definitions are model-free; legacy
  files are not automatically migrated. Init uses shared section rendering
  for headings while policy detail lines still use `typer.echo`; real-TTY
  styling remains unverified.
- Python package metadata, pinned runtime/development dependencies, and
  `harpia`/`harpia-mcp` entrypoints. `harpia version` alongside
  `harpia --version`; MCP `harpia_status` over stdio.

### Installation and lifecycle

- Simplified installer (`Installer.install`): no provider onboarding,
  provider/model questions, secrets access, provider calls, model
  selection/download, GPU probes, or harness model-preference collection,
  including through injected collaborators. It detects compatible harnesses,
  requires explicit configuration-write authorization, and stages an
  `undecided` continuation. Fresh finalization writes that undecided
  decider; on reinstall, staging copies the previous global config with a
  safe descriptor read (preserving its mode) and finalization preserves a
  validated existing decider and model preferences. Invalid or unsafe
  existing configuration is not silently replaced. Registration is attempted
  for every compatible detected harness after promotion (at least one
  completed owned registration required; partial failure warns, never
  recorded as harness absence), with separate detected/compatible/registered
  state. Retained managed-session/onboarding code (`installer.py` collaborator
  adapter, `managed_session.py`, legacy `InstallerFlow`) is not invoked by
  `Installer.install`/`install.sh --apply` — removal unresolved
  (`REV2-02`/`SEC-INSTALL-SIMPLIFIED-004-001`); `install.flow` is a legacy
  System One diagnostic, not an installation preview.
- `install.sh` (Linux-only): prerequisite checks for Python 3.11–3.15 with
  `venv`; `--dry-run` is dependency-safe and non-destructive; `--apply`
  invokes the real installer from the repository root.
- `remote-install.sh`: resolves `releases/latest`, requires one stable
  `vMAJOR.MINOR.PATCH` release with `harpia-framework-vX.Y.Z.tar.gz` and
  `SHA256SUMS`, verifies the artifact digest, rejects unsafe members and
  unexpected layout, invokes `install.sh --apply` from the extracted
  temporary checkout, and removes the temporary directory through an exit
  trap. Signal handling is bounded (forwarding/waiting, terminal stdin
  pass-through with controlling-terminal fallback); tests under a real
  controlling terminal remain unverified. No live GitHub release or
  clean-machine test has been run for the current tree.
- Encoding-safe terminal output: shared `write_safe_text`/`safe_print` in
  `install/terminal_progress.py` (original write; ASCII replacement on
  `UnicodeEncodeError`; safe omission only on a second failure; other stream
  errors propagate) backs the covered installer/updater, continuation,
  staging, onboarding, managed-session, and `TerminalProgress` writes.
  A `UnicodeEncodeError` on the Unicode banner falls back to
  `------ HARPIA ------`. Dry-run and uninstaller writes remain direct
  `print` and are explicitly excluded. Accepted residuals (see
  `decisions.md`): `ConsolePrompt` stdin decoding is unguarded, and the
  installer default `_print_progress` still emits on non-TTY streams.
- Host/staging lifecycle: first mutating action after preflight prepares a
  uniquely named disposable managed runtime; the managed interpreter builds
  exactly one wheel from a clean source copy (excluding `build/`, `dist/`,
  `*.egg-info`, `.venv`), installs it, and runs an MCP import smoke test from
  a neutral directory before continuation or promotion. Managed commands run
  with `PYTHONPATH`/`PYTHONHOME` removed and `PYTHONNOUSERSITE=1`;
  package-origin checks fail closed unless `harpia` resolves from the managed
  interpreter's `purelib`. Interruption during venv creation can leave the
  staging directory (`staging.py` catches `Exception`, not
  `KeyboardInterrupt`); the previous managed root is preserved.
- Continuation and registration: typed, non-secret continuation state;
  structured registration outcomes validated by staging (supported
  harness/user scope/reserved name, expected definition, allowed status,
  uniqueness) with sanitized presentation. The staging continuation may omit
  a selected harness; the post-promotion continuation must return exactly one
  completed, owned record, and selected-harness health verification fails
  closed on missing/unreadable/negative/ambiguous/mismatched state.
  Registration removal precedes bounded launcher/runtime removal; unsafe,
  modified, conflicting, or unverifiable targets are retained and reported.
  Rollback is bounded compensation, not a transaction; concurrent edits and
  symlink-state ambiguity remain outside the guarantee. The registration
  snapshot records an already existing directory or FIFO as absent, so a
  failed installation can falsely report rollback failure for that untouched
  entry (`REV-CORR-001`).
- Harness detection excludes OpenCode when `opencode --version` is
  incompatible with `>=2.1.0`. OpenCode registration reads both
  `opencode.json` and `opencode.jsonc` (narrow JSONC: comments to whitespace,
  trailing commas removed outside strings), preserves unrelated settings,
  migrates recognized stale entries without the CLI, registers via structured
  argv (`opencode mcp add harpia --global -- <command>`, no protocol flag),
  then guardedly pins `protocol: 2026-07-28` and rereads/verifies it. Only a
  recognized negotiation failure retries. Structured writes use expected
  content at the pre-replacement check, not atomic compare-and-swap. The
  bare-command experiment is verified; the production absolute managed
  command is not treated as equally verified (`HARPIA-CYCLE7-MEDIUM-004`).
  Adapter health uses bounded native commands (`opencode api mcp.list`
  with alternate-operation retry on recognized not-found, `codex mcp list`,
  `claude mcp get harpia`) with fail-closed state handling.
- Launchers are direct POSIX wrappers executing the managed interpreter with
  only the caller's `"$@"`; no shell startup edits. The canonical managed
  directory is disposable and rebuildable; reinstall swaps a finalized
  staging root into place (a clean reinstall works) and migrates recognized
  previous launcher/reserved-entry references while preserving unrelated or
  conflicting external launchers. Uninstall (explicit confirmation required)
  removes the canonical root only after safe registration/launcher ordering;
  CLI accepts exactly one of `--dry-run`/`--apply`.
- `harpia update` is CLI-only and limited to the managed `.venv`: bare update
  routes to latest stable release acquisition; `--dev` uses the exact current
  Git root with local-instance validation and never runs setup. Stable
  validation no longer requires `.git`. Release acquisition validates
  tag-bound assets and redirects, checks the same-origin SHA256SUMS, and
  streams within the approved 3,567,815-byte compressed / 13,546,703-byte
  extracted limits. The shared lifecycle validates canonical source metadata,
  containment/symlink boundaries, and the active interpreter before building
  a candidate; candidate/final checks run from a neutral directory and assert
  installed-package provenance. Promotion retains a validated backup;
  interruption and final-check failures attempt restoration. Accepted
  residuals (see `decisions.md`): some checksum-consistent corrupt archives
  are accepted; archive metadata/member counts are unbounded beyond the size
  limits; success-cleanup/repeat and malformed-JSON regressions are unasserted;
  leading-zero tags are accepted by the consumer but rejected by the workflow.
- Managed venv creation probes installation-associated base Python candidates
  for the running major/minor and invokes `venv --copies` with pip through
  argv-only subprocesses; it does not search PATH for unrelated interpreters.
  Import-path overrides are removed from those children. A nonzero creation
  result stops without trying later candidates (accepted residual
  `R2-BASE-001`). Isolated fixture reinstallation after invalidating the
  managed venv's base home is covered; it does not establish a native Windows,
  clean-machine, shell-entrypoint, or real-harness recovery.
- Ollaya endpoint parsing accepts bare IPv4 (normalized to HTTP, port
  `11435` by default, explicit port retained) and absolute HTTP(S) URLs;
  IPv6 is unsupported. The alternate-endpoint probe, liveness check
  (nonexistent-model `MODEL_NOT_FOUND` negative control, then typed selected
  response), separate explicit authorizations, and fixed recommendation
  mapping belong to the retained onboarding/`systemone set` path. Answer
  quality is not evaluated; transport and malformed responses fail closed.
  Global Ollaya endpoint validation still accepts malformed forms
  (`HARPIA-SYSTEM-ONE-CONFIG-001-MED-001`).
- Jev (retained path): explicit selection, fixed non-secret reference `jev`,
  authenticated `/v1/models` discovery with explicit selection (no default),
  typed `/v1/systemone` liveness (a valid different effective model is
  accepted; the requested model is persisted), credentials confined to the
  protected local file store (directory `0700`, file `0600`, unsafe/owned/
  overlapping paths rejected), non-echoing entry, deferred publication
  through `SecretCommit` with compensation, and no D-Bus/keyring/unprotected
  fallback. Ollaya and `none` never access the Jev store; uninstall preserves
  it. Managed-session prompts use inherited terminal stdin/stderr (no
  `/dev/tty`), stdout carries only protocol JSON, and commit/abort travel over
  a dedicated `os.pipe()` control channel; failures cross only as fixed
  non-secret categories. Accepted residuals for the interactive scope are in
  `decisions.md`.
- Global configuration is strict schema-version-1 YAML (`decider.provider`
  `ollaya`/`jev`/`none`/`undecided` with their null-field rules,
  `compute_target`, detected/compatible/registered harness lists, model
  preferences). The factory raises before client construction for
  `none`/`undecided`, so those states make no request. Config loading never
  creates the file. Invalid or different existing configuration is preserved
  as a conflict.

### Configuration, identity, and project lifecycle

- Project-local `.harpia/project.yml` is strict schema version 2: exact
  integer `schema_version` `2`, required `identity` (opaque `family_id`/
  `instance_id`, `family_name`, strict `created_at`, nullable
  `derived_from_instance_id`, self-derivation forbidden, multiple roots
  legal), no role/branch fields, no `invocation_address`. Pre-graph files are
  unsupported. `resolve_local_instance` is the single discovery path: nearest
  ancestor marker governs lexically; a present invalid marker fails invalid
  at that ancestor without climbing; symlinks are followed for type checks.
  `dev setup` separately rejects a symlinked `project.yml` before writes.
- Coordination index: strict schema-version-2 best-effort projection of
  local identity (family/instance/edges/`created_at` snapshots/locators; no
  branch, policy, agent, task, or finding data). Strict load returns typed
  `ok`/`missing`/`unavailable` and preserves corrupt files untouched;
  duplicate IDs or derivation cycles fail load as unavailable. Matching is
  by `instance_id` only; healable fields heal from local identity with typed
  `edge_updated` diagnostics (never silent); a live duplicate copy takes
  precedence as `duplicate_copy`; a family mismatch freezes as a zero-write
  conflict. Writes use an exclusive no-follow temp file plus atomic replace.
  The model is best-effort (last-writer-wins; manual recovery from a corrupt
  or conflicted index). `init`/`dev setup`/prepared worktrees register
  best-effort after local commit (no rollback); `implement_stack` and
  `sign_task` do the same identity-only attempt; `decide_stack`,
  `select_gates`, and `harpia_review_findings` do not consume the index.
  `coordination_state_for` has no production caller.
- `harpia reconcile` is CLI-only (apply by default, `--check` read-only),
  family-scoped, and heals only `moved` locators and divergent edges for
  locally presented matching-family instances; it never auto-registers
  `pending`, deletes `stale`, or rewrites `duplicate`/cross-family entries.
  Exit 1 while any non-`matched` or edge-divergent entry remains, else 0.
  Snapshot-only divergence is invisible to reconcile (accepted scope
  limitation; exact accepted-risk wording in `decisions.md`). There is no MCP
  `reconcile` tool.
- `harpia init` targets the invocation directory and stops before interaction
  or writes on an existing `.harpia` or root `CLAUDE.md`. It asks the
  repository name first, decides identity from the coordination index
  (new family, or derived from `newest_instance_id` after an explicit Yes;
  multiple same-name families and known empty families fail before writes),
  and selects starter vs adoption mode from root content without inferring a
  stack. Both modes write schema-version-2 metadata, the five-core
  context/task skeleton (including scaffolded `objectives.md`), the
  context-reviewer, and the independent reviewer pair (structured lifecycle:
  planner primary for starter, adopter primary for adoption), with the
  selected onboarding agent's role skills. It does not materialize the
  canonical user-facing agents or the 13 optional gates. Existing `AGENTS.md`
  and exact Harpia targets require explicit confirmation before replacement;
  unrelated native files are preserved. Init does not create
  `.harpia/agents/` or `.harpia/skills/`.
- `harpia dev setup` is Harpia-checkout-only: validates repository/canonical
  markers, requires registered-harness selection, decides identity pre-write
  (valid existing identity preserved exactly; first checkout becomes a new
  root; later checkouts join family `harpia` as derived instances; an
  unavailable index proceeds locally with `coordination: unavailable`), and
  materializes the curated 14-agent contributor profile plus registry-backed
  skills for the selected harness. It does not create context/task scaffolding
  or an MCP adapter, and is never a generic healing trigger. `--check`
  previews without writes; `--repair` regenerates invalid metadata only when
  identity validates independently and the exact integer version is no newer
  than current (byte-exact backup first); otherwise it refuses. Accepted
  limitations (see `decisions.md`): expected-byte checks are not atomic
  compare-and-swap; the setup classifier rejects duplicate YAML keys even
  where the runtime loader accepts them; unquoted YAML timestamps can fail
  identity validation; model identifiers can be echoed unredacted in the
  setup summary and one-configured-model decline warning.
- Typed permission resolver: permissive capability baseline, then systemic
  denials, project policy, task/component/invocation scopes, and harness
  capability disclosures. `allow` is executable, `approve` maps to semantic
  `requires_confirmation`, `deny` is not executable, omitted operations remain
  allowed. Project `allow` never narrows the baseline; `deny` narrows except
  against a protected minimum mission; hard execution scopes still narrow
  writes. `harness_mcp_startup` and `direct_agent_installation_access` are
  systemic denials; secret/credential reads are guarded after symlink
  resolution; installed Harpia/system resources are denied. Init presents the
  complete policy and requires explicit confirmation before project writes.
  Native artifacts render effective rules where the harness can represent
  them; Codex/Claude path behavior is best-effort, and native runtime
  enforcement is not claimed. The architect profile clamps every outside-write
  value to the semantic `external_directory: ask` floor.
- The bounded writer (`src/harpia/scaffolding/writer.py`) validates
  root containment, rejects symlinked lexical parents before resolving
  targets, preserves pre-existing files unless replacement is explicitly
  confirmed, tracks created paths immediately, and rolls back its own paths
  with deterministic recovery paths. It is reusable, not a general
  transaction framework.
- Resource lookup supports repository, installed, or `HARPIA_DATA_DIR`
  content; package data-files declare libraries, catalog markers, and
  templates. The legacy installation-local registry module remains dormant in
  tree and unused by creation flows; its deletion is owed (see Open in
  `decisions.md`).

### Skills, agents, catalog, and stack

- Skill library: strict schema-version-2 registry (exact integer `2`) of 86
  portable packages (56 definition, 15 identity, 15 contextual); each is one
  `SKILL.md` (name/description frontmatter only) plus optional contained
  `references/` files (none ship today). Every entry carries an explicit
  mandatory `applies_to` (28 `entity` selectors, 2 `category: storage` with
  `data_category`, 56 `[]` including rendering-mode, renderer, and contextual
  skills). Provenance is present on 0 of 86 entries. The loader validates
  metadata, activations, relationships, applicability structure, and source
  paths, and loads only explicitly selected resources from repository or
  installed roots. Selective addition is typed: instance-bound `list_agents`
  discovery and additive `materialize_agent` writes resolve the persisted
  project harness (`selected_project_harness`; `ValueError` unless exactly
  one harness is selected), preserve existing targets, verify existing skill
  artifacts against canonical bytes, and require a harness restart. The
  corrected binding safety (planner/adopter dedicated renderers,
  descriptor-relative no-follow native reads, `expected_bytes` at the write
  boundary, single combined transaction, receipt no longer reporting a
  rewritten `project.yml` as preserved) is implemented; accepted residuals
  are in `decisions.md`, including the two sibling opens still lacking
  `O_NONBLOCK` and the `ValueError`-collapsing MCP diagnostic.
- Agent registry and materialization: canonical harness-neutral agents in
  `libraries/agents/` (planner/adopter, user-facing
  architect/feasibility-tester/solution-explorer/screen-explorer/vibe-coder,
  delegated implementation roles, reviewer pair, 13 specific read-only gates,
  context-reviewer). `implement_stack` uses a nine-agent common base plus
  explicit component agents (storage adds `dba-reviewer`; frontend adds
  `screen-explorer`/`screen-design-reviewer`); `dev setup` uses its approved
  14-agent pack. Exposure derives from the registry (user-facing primaries
  vs subagents). Planner/adopter definitions use dedicated primary renderers;
  `project-discovery` is the single owning source of the shared
  context-reviewer handoff protocol. Reviewer definitions are generated
  model-free; live resolution is the single source of truth at launch
  (project declarations filtered to the persisted harness win outright;
  installation preferences sliced to two otherwise; one shared model or
  explicit none; per-slot source/semantics/drift reported; a malformed
  `---junk` delimiter can be falsely matched in drift parsing —
  accepted residual `R2-RESOLVER-001`). MCP `resolve_reviewer_models` is
  read-only and launches no reviewer.
- Catalog (`catalog/stacks/`): schema-version-2 flat YAML with 29 shallow
  entities (9 languages, 9 frameworks, `nodejs` runtime, 5 frontend
  technologies, 5 storage) and 12 relations (11 `implemented_under`, 1
  `runs_on` `javascript -> nodejs`; no `typescript -> nodejs` edge). No
  sentinel/substrate/rendering-mode entities, no `skill_references` — the
  canonical technology-to-skill link is skill-side `applies_to`. The loader
  fails closed on duplicate IDs, alias-hygiene violations, unknown or
  wrong-category endpoints, duplicate triples, frameworks without
  `implemented_under`, runtimes without incoming `runs_on`, and unknown/empty
  options sources. `questions.yml` (schema v2, file order governs) has no
  `primary_database_model` or rendering-mode question and closed
  category-based options sources.
- Stack planning: approved plans are a nonempty ordered tuple of canonical
  `technology_ids` (multiple storage allowed); frameworks/runtimes require a
  graph-related language; no language is auto-selected. Skill selectors are
  cross-validated fail-closed at plan resolution; automatically selected
  skills must declare recipients intersecting the selected agents or planning
  fails before writes. `implement_stack` resolves the exact instance first,
  anchors writes at the resolved root, materializes the canonical agents and
  skills only for the persisted project harness, merges inventory through
  the bounded writer, and reports best-effort identity-only coordination.
  Rendering/renderer skills remain usage-mode bindings, not stack-selected.
  A synthetic catalog mixing canonical and noncanonical alternatives can
  suppress all alternatives (unresolved Low).
- `list_stack_catalog` is an argument-free MCP projection of the four facade
  categories with closed output schemas. `check_stack_compatibility` is a
  read-only, project-independent single-name lookup (`language`, `framework`,
  `storage`, `frontend_technology`) with normalized matching; Node aliases
  resolve to `javascript`; substrate/sentinel/rendering-mode names are
  unsupported. It does not evaluate versions or complete combinations, and
  complete compatibility approval is not implemented.
- `decide_stack` is read-only and project-independent (`description` only):
  separate catalog-backed proposals, evidence, missing information, and next
  questions; no writes, no registry/instance, no complete-stack selection.
  It must not write files, mutate registry/configuration, approve complete
  compatibility, or generate a stack.

### System One and decider

- Provider-neutral typed contracts (`choice`/`score`/`noul`) over a sequential
  executor sending the description plus structured prior answers; no invented
  thresholds. Construction is centralized in `decider.factory`; explicit
  `none` constructs no client (`decide_stack` unavailable, `select_gates`
  pending, finding review `human_review_required`/`decider_unavailable` with
  the approved sanitized message).
- Ollaya and Jev clients own bounded retry (at most three total attempts;
  only pre-transmission connection failures and HTTP 408/429/5xx; valid
  `Retry-After` capped at five seconds, fallbacks 0.5s then 1s; existing valid
  timeouts preserved at finalization; new defaults 120/5s Ollaya, 30/5s Jev).
  Accepted residual: invalid Unicode numeric `Retry-After` (e.g. `"²"`) can
  still escape the fallback path (`T008-RETRY-002`).
- Jev/TypeSafe sits behind the same provider boundary (fixed endpoint,
  configured model, non-secret `auth_reference` resolved through
  `SecretStore`); typed discovery and single/batched decisions translate
  provider failures to neutral categories with no provider-specific
  use-case branches. Deterministic tests use injected/mocked transports and
  fake stores; no live provider call is runtime evidence.

### Task engine and MCP operations

- Task signing: version-2 metadata is pure/deterministic in `tasks.signing`
  (caller-supplied kind/lineage validated; keywords capped at 15 values/64
  chars with deterministic dedupe fallback; serialized front matter rejected
  above 4096 UTF-8 bytes; no `corrective_loop_subject`). The engine/MCP
  `sign_task` use case reuses that core and creates `.harpia/tasks/current.md`
  containing only the serialized signed header through the bounded writer
  (absent ⇒ create; ≤5 lines ⇒ replace as empty; byte-identical ⇒ identical
  receipt; >5 written lines ⇒ refuse unless consented `overwrite=true`, which
  archives the predecessor verbatim in the same transaction; unsafe targets
  refused always). The architect appends body text at EOF and never edits
  the header. Lifecycle events are task-body records, not validated or
  indexed by the tool.
- Gate selection: `select_gates` resolves solely through local instance
  resolution, reads/validates the signed header, validates caller-supplied
  IDs against the canonical registry, discloses resolved identity, and asks
  the configured provider enriched per-gate questions plus at most 4096
  characters from the fixed `objectives.md`. `yes` selects, `no` omits,
  `unclear` is included as yes; pending requires manual handling and never
  means all or none. The two-gate launch rule is in `decisions_task_engine.md`.
  Accepted residuals include mixed valid/invalid IDs reaching the provider
  and the scaffolded template's manual-selection wording.
- Finding review: `harpia_review_findings` has two modes over one engine use
  case. Advisory mode is write-free (flexible records, per-position sanitized
  results, exact-instance binding, five-dimension analysis, no correction or
  promotion). Participant mode persists exactly one deterministic report per
  participant through the bounded writer (declared `participant_id`, complete
  batches, all-or-nothing sanitized rejection, strict signed-header
  derivation, first-submission-wins idempotency, provider-unavailable still
  persists as `human_review_required`). There is no session or
  expected-participant registry: report files present are the evidence.
  Compact `system_one_review` keeps raw status plus derived disposition/triage
  separate from declared severity; the operator disposition remains the
  obligation. `resume_findings` is read-only, front-matter-only, fail-closed,
  and never claims missing participants. `implementation_triage` compares
  current task objectives with an unverified implementer report (advisory
  only; missing objectives are `not_evaluable`). Accepted residuals are
  consolidated in `decisions.md` (rendering escapes, parser last-wins YAML
  keys, duplicated validation layers, without persisted no-finding batches
  counting as passes).
- Promotion: `promote_task` archives the signed current task (finalized
  header plus verbatim body) and any findings bundle to their two `past/`
  destinations, removing sources only after verified copies exist. It
  validates no participants, reads/writes no central index, and archives the
  bundle exactly as present. Identical destinations return `identical`;
  divergent collisions are rejected; partial failures resume idempotently; a
  validated `task_id` lookup recovers the receipt with zero writes. Only a
  promoted receipt counts as promoted. Accepted Low residuals deferred to the
  next archive-touching change are listed in `decisions.md`.
- Past-task search: read-only, exact-instance, pure-Python non-recursive
  full-text search over direct strict version-2 `past/*.md` children.
  Keywords are required; the decider sees only compact header metadata in
  bounded lots (20 over a 200-candidate window) and never bodies; provider
  failure degrades deterministically to keyword order labelled
  `decider_unavailable`. Results paginate (`limit` 1..50, default 10).
  Matches beyond the window are unreachable in v1 and disclosed via counts.
  Accepted residuals (TOCTOU path-based scan, prompt-injection via crafted
  headers, unrange-checked probabilities) are in `decisions.md`.
- Contextual skills: `search_skills`/`load_skill` are thin MCP adapters over
  typed engine requests with closed schemas; search matches contextual
  descriptions case-insensitively and returns ID/name/description only;
  loading returns metadata plus full body. The dispatcher-routing test stubs
  the use cases (accepted coverage limitation).
- Generic Git worktree creation: one typed engine use case shared by CLI
  (`worktree`, optionally `--prepare none|recreate|copy`) and MCP
  (`create_worktree` with exactly one optional `preparation` parameter and a
  compact receipt). Preparation resolves the source instance server-side,
  requires exactly one source harness, mints graph-model derived identity,
  and rolls back only preparation artifacts after Git creation; coordination
  registration is best-effort and never rolls back local artifacts. Git
  subprocesses use structured argv with hook suppression, `DEVNULL` stdin,
  and named environment overrides removed. Automatic inheritance applies only
  when the resolved instance directory equals the Git source root; valid
  multiple or unsupported source harnesses fail before Git side effects.
  Accepted residuals (config-injection coverage, destination race, inherited
  limitations) are in `decisions.md`.

### Testing, logging, and packaging

- Tests are simulations over synthetic data, test-owned temporary roots or
  copies, and isolated `HOME`/XDG paths; they must not depend on real
  developer/user/project state. Suite coverage spans CLI, MCP, engine,
  installer lifecycle, adapters, catalog/decider, skill/agent contracts,
  packaging, task lifecycle, and reconciliation. Verification evidence is
  recorded per task (`uv run pytest -q`); reviewers rely on the architect's
  recorded suite instead of rerunning it. Skips are not passes.
- Shared application logging (`src/harpia/logging.py`): DEBUG rotating logs
  under the managed root, INFO stderr default with configurable level, no
  diagnostics on MCP stdout, no raw sensitive payloads, descriptor-relative
  no-follow handling for the managed-root handler. Installer staging must
  not create canonical-root artifacts before root presence is determined;
  the uninstaller is stderr-only. Accepted hard-link, FIFO, single-writer,
  descriptor, and coverage limitations are in `observability.md` and
  `decisions.md`.
- Packaging: distributable libraries, catalog markers, and templates ship as
  `share/harpia` data-files (wheel-verified for the current tree, which
  ships no `references/` files). Public documentation is documentation-only:
  lean English README linking seven `docs/` deep dives, with pt-BR/fr
  translations by suffix; historical reports live in `docs/reports/`.
  Distribution version derives from `src/harpia/__init__.py` (`0.1.2` in the
  current tree); the three README quick starts use the fixed `v0.1.2`
  bootstrap reference.

## Scaffolded or not implemented

- General project planning, stack recommendation or confirmation, complete
  stack combinations, complete compatibility approval/evaluation, and
  application source generation are not implemented. The catalog provides
  typed discovery resources and the individual support lookup;
  `implement_stack` applies an explicit approved plan to native agent/skill
  resources.
- CLI exposes no project-management decision command beyond `init`. MCP
  exposes read-only `decide_stack`, the individual
  `check_stack_compatibility` lookup, body-free `list_skills`, and
  instance-bound `bind_skills` in addition to status; there is no complete
  compatibility tool. MCP `implement_stack` covers approved plans, with
  `bind_skills` as the explicit second phase, supporting sequential bindings
  to distinct agents. See `skills_agents.md` for diagnostics and limitations.
- Init-time stack-selected agent/skill rendering or import, project library
  installation/upgrades, and broader generated native harness configuration
  are not implemented. Stack-selected materialization is exposed through
  `implement_stack`, separately from `harpia init`; mode-selected
  planner/adopter onboarding is implemented during initialization.
- The real installer is Linux-only and repository-source-only. It does not
  modify shell startup files, install GPU drivers, or remove
  Ollaya/models/projects. The official Ollaya installer remains an explicitly
  authorized external shell boundary; model pull/load requires explicit
  authorization. A successful install reports that a new terminal or shell
  command-lookup refresh may be needed.

## Accepted residual risks and limitations

The authoritative consolidated register of live, operator-accepted risks
lives in `## Accepted residual risks` in `decisions.md` (including the
migrated live constraints from retired task-scoped records). The summary
below groups the state-fact limitations that remain when reading current
behavior:

- Installation: bounded recovery rather than atomic transactions; concurrent
  writers and path-based TOCTOU races are not fully prevented; the registration
  snapshot false-rollback defect (`REV-CORR-001`); retained onboarding code
  unreachable from `Installer.install`; protected-store concurrency limits.
- Update: checksum-consistent corrupt archives sometimes accepted; unbounded
  archive metadata/member counts; missing cleanup/repeat/malformed-JSON
  assertions; leading-zero tag mismatch; a failed first compatible base
  interpreter creation does not retry later associated candidates.
- Stack and skills: the alternatives-suppression Low; schema-004A
  accepted residuals (symlink package-root substitution, loader
  `RecursionError` beyond ~1000 nested `references/` levels, flat wheel
  globs, path-only hardlink checks, test-evidence gaps); the informational
  zero-component `implement_stack` coverage limitation.
- Permissions and materialization: native artifacts cannot perfectly express
  separate outside read/write restrictions; unsupported harness capabilities
  are best-effort disclosures; provenance authentication and atomic
  descriptor-relative reads are not provided; secret-pattern root-level
  coverage and subagent delegation remain unconstrained. None of these is
  described as fixed.
- Task engine and MCP: the migrated finding-review boundary list, the
  task-020 diagnosis residuals, the card-006/007/009/010 accepted residuals,
  the `SEC-001` same-`task_id` re-sign collision guidance (use a new
  `task_id` per signing), and backlog items
  `BACKLOG-MCP-POST-RETURN-SERIALIZATION`,
  `BACKLOG-MCP-DECISION-RESOURCE-BUDGET`, and
  `BACKLOG-INSTALL-RETIRED-HEALTH-CODE`.
- Evidence limits: no live Ollaya/Jev provider call, real credential,
  clean-machine installation, native Windows suite, or native-harness
  runtime enforcement is established by the deterministic test suite;
  fake/synthetic boundaries only. The full Windows suite was deferred;
  Windows path selection is a boundary with explicitly unimplemented
  launcher/credential operations.

This document is a factual snapshot, not a changelog.

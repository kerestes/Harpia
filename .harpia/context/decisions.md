# Current decisions

## Confirmed

- For `HARPIA-WINDOWS-PORTABILITY-002B`, the operator approved managed
  Windows paths under Local AppData `Programs/Harpia` and separate durable
  data under Local AppData `Harpia`, and deferred launcher paths and protected
  credential storage. No unprotected secret fallback or PATH changes were
  authorized. The operator deferred the full Windows suite and directed
  promotion with Low `QA-WIN-002B-001` and overlapping `R2-002` accepted as
  one uncorrected native independent-oracle gap, and Low `R2-001` accepted
  as an uncorrected provider-substitution compatibility risk. Informational
  `R2-003` remains an uncorrected diagnostic observation; reachability and
  a criterion violation were not established. Reviewer, security and
  filesystem reported no findings without persisted batches; these are not
  persisted passes. The separate advisory returned `human_review_required` /
  `finding_malformed`, not a substantive assessment. This direction is not a
  promotion receipt. See `current_state.md` for verification limitations.
- For `HARPIA-WINDOWS-PORTABILITY-002A`, the operator directed promotion
  with Low `QA-PATHS-001` accepted as an uncorrected lifecycle interpreter-path
  regression-evidence gap. The independent reviewer pair was skipped. The
  security and filesystem gates reported no findings conversationally but have
  no persisted participant batches; neither is claimed passed. QA submitted
  its finding. The separate advisory returned `human_review_required` and
  `finding_malformed`, not a substantive successful assessment. This direction
  is not a promotion receipt. Windows implementation was outside that task;
  portable temporary workspace policy remains unresolved.
- For `HARPIA-REVIEWER-MODEL-SETUP-001`, the operator approved model-free
  generated reviewer definitions and live launch-time resolution, without
  automatic migration or backwards compatibility for old projects. Repeated
  interactive developer setup requires a fresh selection; two empty answers
  deliberately select global/harness fallback. The operator directed promotion
  without corrections; other findings remain accepted unresolved observations.
  This direction is not a promotion receipt.
- For `HARPIA-REMOTE-INSTALL-PIPE-TTY-001`, the operator directed the
  architect to correct the no-terminal test isolation in the same task and
  bypass independent corrective reviews, the focused correction TDD loop, and
  separate focused reruns. Low `QA-TTY-SIGNAL-001` (controlling-PTY
  interruption coverage) is accepted and unresolved; informational
  `R2-PIPE-TTY-002` (RED identifier provenance) remains disclosed without
  explicit acceptance. The operator authorized subsequent promotion, not a
  release publication. The architect-recorded post-correction full suite
  passed; actual tests under a controlling terminal remain unverified. No
  promotion receipt is claimed here.
- For `HARPIA-MERGE-012-CLI-EXPERIENCE-001`, the operator approved promotion
  and merge while accepting `QA-MERGE-001` as an unresolved evidence gap for
  divergent preserved reviewers, without a corrective test cycle. This
  disposition does not establish a fix or a promotion receipt.
- For `HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003` (2026-12-23),
  the comprehensive encoding-safe output implementation is in the working
  tree: shared `write_safe_text`/`safe_print` in `install/terminal_progress.py`
  (ASCII replacement; safe omission only on a second `UnicodeEncodeError`;
  other stream errors propagate) backs installer/updater, continuation,
  staging, onboarding, managed-session, and `TerminalProgress` covered
  writes. The implementer recorded 308 focused-perimeter passes, Ruff
  exit 0, and mypy exit 0 (139 files); the architect-recorded complete
  suite passed (`uv run pytest -q`: 2101 passed, 2 FastMCP deprecation
  warnings). `select_gates` was waived by the operator; `cli-reviewer`
  and `qa-regression-reviewer` were reused, with requested models
  `mimo/mimo-v2.6-pro` for `reviewer`, `openai/gpt-5.6-luna` for
  `reviewer-2` and `qa-regression-reviewer` (requested, not attested;
  no cross-family claim). The operator approved promotion with accepted
  residual findings and no correction cycle: Medium
  `corr003-console-prompt-strict-stdin-unicode-decode` (input decoding,
  not prompt writes) and Medium `r2-corr003-nontty-installer-progress-001`
  (non-TTY installer progress still emitted) are accepted residual risks,
  not corrected; Low test-strength findings (`QA-CORR003-PUBLIC-NONCOMPATIBLE-COVERAGE-001`,
  `corr003-test-omission-contract-unasserted`,
  `corr003-test-onboarding-print-fixture-ascii-only`,
  `corr003-test-acceptance-scenarios-indirect-evidence`,
  `corr003-scope-startup-log-emission-moved`) and Informational
  `corr003-info-dry-run-uninstaller-unguarded-writes` (dry-run/uninstaller
  excluded from scope) are accepted residuals. This handoff records the
  disposition; promotion itself is performed by the architect after this
  context maintenance, not claimed here. See `current_state.md` and
  `design.md` for the implemented surface and residual boundaries.
- For `HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001` (first corrective
  cycle), the banner fallback is implemented: strict ASCII TTY streams use
  the ASCII fallback instead of aborting install apply or update, with
  entrypoint coverage at both widths. The architect-recorded complete suite
  for that corrected code passed (2090 passed, 2 FastMCP deprecation
  warnings); the context-reviewer did not run the suite. The operator then
  approved `...-CORR-002`, focused on the High
  `r2-corr-banner-installer-diagnostic-encoding-001` (unguarded installer
  detection diagnostics that may contain Unicode from harness output;
  predating the banner correction, not a new banner regression), Medium
  `corr-remote-eof-coverage-removed`, Low
  `corr-remote-activity-termination-unasserted`, and overlapping Low
  `corr-encoding-guard-partial`. CORR-002 fixed only the TTY
  diagnostic/activity path (`TerminalProgress._write_safe`, `diagnostic`,
  `_render`, and production `installer.main` routing on TTY) and restored
  separate remote EOF coverage plus the remote post-failure activity
  termination assertion. The architect-recorded complete suite for CORR-002
  passed (`uv run pytest -q`: 2093 passed, 2 FastMCP deprecation warnings);
  the context-reviewer did not run the suite. Consolidated review left
  residual encoding findings: High `r2-corr-encoding-no-compatible-001`
  (no-compatible-harness error written to strict-ASCII stderr without a
  safe writer), Medium `corr-encoding-guard-residual-unsafe-writes-001` and
  `corr002-installer-main-unguarded-postsuccess-and-failure-prints`, and Low
  `corr002-updater-main-unguarded-postsuccess-warning-print`. The QA
  relaunch reported no confirmed findings but made no MCP submission
  (empty batches are rejected); no receipt exists and the QA gate is not
  treated as passed. Requested reviewer/gate model identities were
  unattested; no cross-family diversity is claimed. No correction or
  promotion is claimed for the residual encoding class. On 2026-12-23 the
  operator approved a comprehensive next corrective cycle,
  `HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003`, for every reachable
  user-facing write in install apply and update: TTY/non-TTY progress and
  diagnostics, prompts, installer/updater failure and post-success
  reporting, continuation child-process diagnostics/protocol output, and
  shared installer progress/model-output helpers. `select_gates` is
  skipped; the previously selected `cli-reviewer` and
  `qa-regression-reviewer` gates are reused, with requested models
  `mimo/mimo-v2.6-pro` for `reviewer`, `openai/gpt-5.6-luna` for
  `reviewer-2` and `qa-regression-reviewer` (requested, not attested).
  CORR-002 is to be deprecated for CORR-003 after this final context
  handoff; the operator approved CORR-003 promotion with accepted
  residuals (see the CORR-003 bullet above). Prompt-boundary
  and startup-log observations remain unresolved outside this encoding scope
  except insofar as CORR-003 includes prompts as encoding-safe writes.
- For `HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001`, the operator directed
  promotion without another corrective cycle. Four findings remain unresolved,
  not fixed: `CORR-DEV-01` (an interruption can leave an unreported newly
  created directory), `CORR-DEV-02` (the prompt and EOF cancellation message
  use stdout), `CORR-DEV-03` (a failed restore and cleanup can leave an
  unreported `.restore` file), and `CORR-DEV-04` (a caught interruption can
  report uncertainty even before a write). The original `DEV-06` also remains
  accepted: invalid inventory fails closed but may receive a generic diagnostic.
- For `HARPIA-INIT-OPTIONAL-REVIEWER-MODELS`, the approved init flow asks
  for both optional reviewer values even with no global suggestions; empty
  answers do not implicitly select suggestions. A local list takes precedence
  over global preferences, one value is shared, two are ordered, and absence
  of both sources leaves the harness default. `models set` retains positional
  syntax and adds repeated `--model`, rejecting mixed forms. The operator
  authorized promotion with reported findings left unresolved as residuals;
  that authorization does not establish correction or a promotion receipt.
  The selected CLI gate has no persisted participant batch, and reviewer
  launch model identities are unattested.
- For `HARPIA-HARNESS-RECONCILE-002`, the operator directed a corrective
  cycle for `CLI-RECONCILE-001` (output streams),
  `QA-HARNESS-RECONCILE-001` (rollback classification), and `REV-001`
  (color test evidence); the corrective behavior and tests are implemented,
  subject to the distinct residuals in `current_state.md`. The operator
  rejected `R2-HARNESS-001` blanket symlink blocking as disproportionate for a
  user-controlled local installation; the interpreter-symlink limitation is
  not fixed. `REV-002` is informational, with no refactor requested.
  The operator directed promotion of the corrective task as-is, leaving
  `REV-CORR-001` (Medium, synthetic installer false rollback failure for a
  pre-existing non-regular target) and `R2-CORR-001` (Low, command-level TTY
  color evidence gap) unresolved, not corrected. Promotion is not claimed
  without a receipt. The corrective CLI and QA gates reported no findings and
  submitted no receipts; requested reviewer models were unattested, so no
  reviewer-family diversity is claimed.
- For implementation-report triage, the operator requested correction of
  `QA-TRIAGE-001`, `REV-001`, and `REV-002` in
  `HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001`; the three corrections
  are implemented (provider guardrail tests, MCP error separation, and
  middleware attribution; see `current_state.md`). The operator then approved
  promotion ("pode promover") after the consolidated review, leaving the
  Low/Informational residual disclosed: an unexpected dispatch `ValueError`
  is still classified as a task-resolution failure (type-based, not
  origin-based separation). No further corrective cycle was requested for
  that residual. The operator explicitly dispensed `reviewer-2` after
  repeated provider usage-limit failures; no substitute model was used and
  no reviewer-2 report is claimed. Gate selection returned
  `mcp-protocol-reviewer`, `qa-regression-reviewer`, and
  `observability-reviewer`; the operator chose exactly the QA regression and
  security gates, so the MCP protocol and observability gates were bypassed
  and are not treated as passed. The security gate reported no confirmed
  finding and submitted no receipt (empty batches are rejected), which is
  not a submitted security report. The operator rejected `QA-TRIAGE-002` as
  a finding; the reported full-suite duration discrepancy remains an
  evidence limitation. The architect recommended rejecting
  `REV2-TRIAGE-001`'s silent-inclusion claim after its example raised
  `ValueError`; the operator did not include it in the corrective scope, but
  no explicit rejection is recorded. A level-3 heading's intended
  termination behavior is a separate unresolved contract question.
  Synthetic and fake-provider experiments do not establish daily-use value
  or decision/model accuracy.
- For `HARPIA-INSTALL-STABLE-UPDATE-006B`, the operator requested a corrective
  cycle for all seven consolidated findings, with replacement task
  `HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001`; the original was archived
  deprecated. The operator approved limits of 3,567,815 bytes compressed and
  13,546,703 bytes total extracted regular-file content, now implemented.
  On 2026-12-20 the operator approved promotion with all current corrective
  findings accepted as unresolved residuals, not corrections; no further
  corrective cycle was requested. The prior gitless-source defect has been
  addressed in the working tree, distinct from these new residuals.
  `R2C-001` reports acceptance of some checksum-consistent corrupt archives;
  `SEC-006B-CORR-001` and duplicate `R2C-002` describe unbounded archive
  metadata/member resources (new numerical limits require approval).
  `QA-006B-CORR-001` and overlapping `R2C-003` record success-cleanup,
  repeat-update and malformed-JSON test gaps, not observed failures;
  `R2C-004` records a leading-zero tag grammar mismatch. Independent
  `reviewer` and `cli-reviewer` returned no-findings assessments but have no
  MCP participant receipts; three other participants persisted reports.
  Requested reviewer model identities were not attested; no model-family
  diversity is claimed. Advisory analysis returned `review_context_unavailable`
  and cannot establish correction. No promotion or promotion receipt is
  claimed here.
- `HARPIA-INSTALL-INIT-DEFERRED-005` established the registered-harness,
  deferred-System-One, project-local-model, and persisted-project-harness
  contracts for init and developer setup. Its corrective task
  `HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001` implements the shared selection
  boundary, pre-write undecided-System-One safety, factory-less delegation,
  terminal prompt retries, removal of production `harness.name` fallbacks, and
  downstream project-harness routing. Global model preferences remain
  suggestions/fallbacks and are not mutated by either flow.
- The corrective task's final architect gate recorded `uv run pytest` with
  1803 passed, 71 skipped, and two existing FastMCP deprecation warnings;
  Ruff, mypy, and `git diff --check` also passed. The corrective review retained
  accepted residuals: `QA-REG-CORR-001` /
  `REVIEWER-CORR-005-001` (missing public-flow and downstream precedence
  evidence), `CLI-CORR-001-SYSTEMONE-CANCEL` /
  `REVIEWER2-CORR001-001` (Click/Typer cancellation classification),
  `CLI-CORR-002-SYSTEMONE-FACTORY` /
  `QA-REG-CORR-002` /
  `REVIEWER2-CORR001-005` /
  `SEC-CORR-INIT-005-001` (factory/provider diagnostic sanitization),
  `REVIEWER2-CORR001-002` and `REVIEWER2-CORR001-003` (missing cancellation
  and model-input/preference oracles), `QA-REG-CORR-003` (shared custom
  harness-answer retry), `REVIEWER2-CORR001-004` (legacy-shaped test
  doubles), and `REVIEWER2-CORR001-006` (bind-skills/reviewer-resolution
  precedence evidence). Informational residuals
  `REVIEWER2-CORR001-007` and `REVIEWER2-CORR001-008` concern the no-op init
  interaction double and a remaining card-005 skip marker.
- On 2026-12-19 the operator accepted all current corrective findings as
  non-blocking residuals and approved promotion. No finding is claimed
  corrected by that disposition, and no promotion operation has been performed
  in this handoff.

- HARPIA-INSTALL-SIMPLIFIED-004 (operator-authorized): the installer is
  simplified to remove System One onboarding entirely from install apply —
  no provider/model/harness/preference questions, secrets access, provider
  calls, model download, or GPU probes, including via injected collaborators.
  Fresh installs write `provider: undecided` (null endpoint/model, unknown
  compute) and are configured later via `harpia systemone set`; global model
  preferences belong to `harpia models`, not the installer. Reinstall preserves a validated
  existing decider (including timeouts/auth reference) and existing model
  preferences through staging; invalid/unsafe prior config fails without
  silent replacement. `InstallRequest.model_preferences` and the dry-run
  `--endpoint`/`--model`/`--harness`/`--preference` options are removed.
  Registration is attempted for every compatible detected harness (at least
  one completed owned registration required; partial failure warns, never
  recorded as harness absence). `reviewer` was explicitly bypassed by the
  operator in the origin cycle; `reviewer-2` and the QA/CLI/filesystem/security
  gates submitted the origin findings. The corrective implementation repaired
  `harpia models` so
  schema-v1 global show/set/clear no longer use `HarnessSettings.name`.
  Corrective verification recorded 113 passed and 1 skipped in the focused
  perimeter; full `uv run pytest` exited 0 with 1762 passed and 104 skipped,
  Ruff and `git diff --check` exited 0, and mypy exited 1 with 18 downstream
  `HarnessSettings.name` errors in six files. The mypy failure is not waived.
  No promotion is claimed for the corrective task.
- HARPIA-INSTALL-SIMPLIFIED-004-CORR-001 records the no-provider installer
  flow, preservation of a copied configuration's file mode, invalid-config
  staging/finalization evidence, secret-store preservation evidence, and
  simplified help and FR/PT/README documentation alignment. The operator
  accepted closed-fd stdin automation as unsupported/non-blocking, accepted
  top-level `install.sh --help` because the wrapper is not a public standalone
  command in this scope, and accepted the test-oracle and scope-attribution
  observations. Retained managed onboarding remains the
  `REV2-02`/`SEC-INSTALL-SIMPLIFIED-004-001` residual.
- Participant review-context loading requires a literal `## Acceptance
  criteria` heading in task bodies (`tasks/review_sources.py`); synonyms are
  rejected despite a valid signed header. After reviews, and at operator
  direction, `libraries/skills/task-authoring/SKILL.md` was corrected to
  mandate the literal heading; no suite was rerun for that governance edit.
- Installation redesign replaces manual global harness selection with
  detection of OpenCode, Codex and Claude Code, registration of compatible
  harnesses, and separate detected, compatible and registered machine state.
  No temporary global selection or backwards compatibility is required.
  Intermediate breakage, including downstream workflows, and affected test
  skips are authorized only on the redesign trail; functionality and skipped
  coverage must be restored before merge to main. Card 005 owns init
  restoration, and a reconciliation card is required after corrective changes.
  Earlier selected-global-harness decisions below describe the prior contract
  where they conflict with this transition, not a working interim integration.
- The operator requested promotion of corrective task
  `HARPIA-INSTALL-HARNESS-003-CORR-001` with the Low launcher-symlink
  assertion gap and Informational completed-but-not-owned warning observation
  unresolved. Concurrent updates and concurrent symlink substitution remain
  accepted risks, not fixes. The operator bypassed specialized gate reruns and
  fresh persisted MCP reviewer batches for the same-task continuation; fresh
  reviewer assessments were returned in conversation, with model identities
  unattested and no family-diversity claim. The MCP returned a `created`
  receipt with status `promoted`. Dry-run alignment belongs to card 004. Card 005 and the future
  trail reconciliation plan must restore downstream functionality and
  verification before merge to main; the card 005 artifact in the original
  worktree remains inaccessible for update.
- For the System One set correction, the operator approved promotion as-is
  after final context handoff; the promotion receipt was pending at that
  decision. The operator rejected the finding requesting extra authorization:
  explicit `--model <id>` expresses model selection. Ollaya installation and
  download still require separate consent. The operator
  accepted unresolved `QA-CORR-001`: interruption during credential
  publication can leave changed config with an inaccurate cancellation notice.
  The duplicate `CLI-CORR-001` / `AUTH-CORR-001` noninteractive CLI Jev
  limitation and the Low compensation-test assertion weakness also remain
  unresolved. No additional corrective cycle was authorized.
- For developer-setup resilience the operator authorized promotion, rejected
  `REV-001` as disproportionate local concurrency protection (the
  changed-snapshot backup-loss risk remains), treated `QA-009-001` as
  nonblocking (the preview-matrix byte-snapshot evidence gap remains), and
  accepted `REV-002` unresolved (duplicate-key loader/classifier mismatch).
  Informational `REV-003` and `REV-004` remain observations, not corrections.
  The selected system-design, auth-and-secrets, filesystem, and security gates
  were bypassed; reviewer-2 and CLI reports have no participant receipts.
  Requested reviewer model identities were not attested by launch metadata.
- For CLI diagnostics, the operator approved the corrective task limited to
  the trailing period in the reconciliation command and omission of global
  reviewer assignments outside a valid local project. The operator accepted
  remaining unresolved findings as residual except for explicitly rejected
  OBS-001 and its duplicate identifier-sanitization finding; rejection does
  not mean the credential-exposure issue is fixed. All optional specialized
  gates were bypassed for this cycle, including the selected CLI gate. One
  independent reviewer reported no findings, but its empty MCP submission was
  rejected and no participant receipt exists; this is not a passed gate.
- Card 005's permissive stack foundation replaces fixed stack axes with
  explicit ordered technology IDs and a unified `storage` category, permits
  multiple storage selections, and requires explicit component-agent
  selections in addition to the canonical base. Graph-related language
  dependencies are validated, not auto-selected. Automatically selected
  skills route only to declared selected recipients and fail before writes
  when none is eligible; explicit binding remains independent. Native
  materialization uses a shared deterministic contract; pristine target
  replacement is guarded by expected bytes, not atomic compare-and-swap.
  Complete compatibility approval remains unimplemented.
- For the card-005 cycle, the operator rejected correction of FS-001
  (missing-target expected-bytes race) and MCP-STACK-INPUT-SCHEMA-002
  (`minItems`) as disproportionate; neither is fixed. The connected live MCP
  installation is stale and the operator intends a separate update.
  Reviewer-model-change baseline/history work is superseded for newly generated
  model-free reviewer definitions; legacy targets are not automatically
  migrated. The operator requested corrective
  promotion with Low
  `reviewer-dependency-alternatives-all-or-nothing-suppression` still
  unresolved, without a more specific acceptance or rejection.
- Implement the framework in Python.
- Do not add a database in the initial design.
- Keep agent and skill content as two separate distributable libraries.
- Keep CLI and MCP adapters separate while sharing typed requests and engine
  use cases.
- Keep decision/planning separate from filesystem application.
- Use versioned YAML stack manifests validated by Python models.
- Validate project and user-global YAML config as versioned schemas, rejecting
  unknown fields. Global settings use a platform-specific `platformdirs` path;
  config loading must not create the file.
- Keep global configuration schema version 1, with `decider.compute_target`
  and validated harness availability and `harness.model_preferences` in the same
  document. `decider.provider` accepts `ollaya`, `jev`, explicit `none`, or
  `undecided`; undecided requires null endpoint and model, an absent or null
  authentication reference, and `compute_target: unknown`.
  `none` requires endpoint and model fields to be present and null and
  permits an omitted or null authentication reference. The central factory
  raises a typed unavailable condition before creating an HTTP client.
  Use cases map that state to explicit unavailable, pending, or human-review
  results, and MCP exposes only the approved sanitized message where an
  unavailable exception reaches the adapter. Do not add migration logic for this
  pre-release configuration.
- The operator approved promotion of the undecided-provider task as-is, with
  no finding corrected and the test issue non-blocking. Direct undecided MCP
  coverage is absent; the MCP unavailable message is shared, the models-show
  informational-finding criterion is ambiguous, and null-field validator
  wording is shared. Advisory analysis returned `finding_malformed` and remains
  unresolved. Optional specialized gates were bypassed, and requested reviewer
  models were not attested.
- Package distributable libraries, catalog markers, and templates as
  `share/harpia` data-files; allow `HARPIA_DATA_DIR` to select a non-standard
  resource location.
- Implement `harpia init` through an explicit typed CLI-to-engine request. It
  targets the invocation directory and stops before interaction or writes if
  `.harpia` or root `CLAUDE.md` exists. Starter content is `.git`, README/license
  files, `.gitignore`, `AGENTS.md`, and supported harness directories; any other
  root content selects adoption mode without stack inference. Starter-only mode
  materializes planner as the onboarding primary; adoption mode materializes
  adopter as the onboarding primary. Both modes also materialize the
  context-reviewer and independent reviewer pair, with the selected onboarding
  agent's role skills and the reviewers' required skill packages. `harpia init`
  does not materialize the canonical user-facing
  `architect`/`feasibility-tester`/`solution-explorer`/
  `screen-explorer`/`vibe-coder`
  agents or the 13 optional gates;
  `implement_stack` retains that canonical project-agent set; `harpia dev setup`
  uses its separate approved pack and merges its resolved skills and inventory
  entries.
  The selected onboarding agent reads repository evidence through the permissive
  semantic baseline with generic Harpia MCP access; the context-reviewer can write under
  the same baseline. Project policy and hard invocation scopes narrow these
  plans, while systemic secret/credential, installed-core, and system-resource
  guards remain effective. OpenCode materialization emits typed read/edit rules
  and systemic denials without a blanket grep restriction. Codex and Claude Code
  retain semantic permission plans but their per-agent path instructions are
  best-effort, not native enforcement; initialization reports this limit.
  The context-reviewer bootstraps or refreshes
  facts after stack materialization; the selected onboarding agent and architect
  independently review that context read-only. Require explicit confirmation
  before replacing an
  existing `AGENTS.md` or exact Harpia agent/skill targets, while preserving
  unrelated native files. Decide derivation from the coordination index after
  the repository name: no known family (or an unavailable index, Q2) mints a
  new family root (`derived_from_instance_id` is `None`); exactly one known
  same-name family with instances asks whether this folder derives from the
  newest known instance, naming that parent's locator (default No; No or a
  missing interaction fails before writes); multiple same-name families fail
  explicitly (Q1) and a known empty family fails before writes. The parent
  is `newest_instance_id(family)` — maximum `created_at`, tie-break greatest
  `instance_id` — superseding the former smallest-instance fallback.
  Registration after local commit is best-effort with no rollback.
  Write local project metadata/context without
  creating `.harpia/agents/` or `.harpia/skills/`.
- Keep `harpia dev setup` separate from normal `harpia init`: validate the Harpia
  checkout before writes, decide identity pre-write from the central
  coordination index (Q1: multiple same-name families fail explicitly before
  writes; Q2: an unavailable index proceeds locally and reports
  `coordination: unavailable`; a known empty family fails before writes; a
  later Harpia checkout joins family `harpia` with parent =
  `newest_instance_id(family)` by `(created_at, instance_id)`, superseding
  the former smallest-instance fallback; no Git common-dir bootstrap hint,
  index lookup only), create normalized local `.harpia/project.yml`
  (preserving valid identity exactly; explicit checkout-only repair may
  regenerate otherwise invalid metadata when identity validates and its exact
  integer version is older than or equal to the current schema), materialize the curated
  14-agent contributor profile (including user-facing `architect`, `vibe-coder`,
  `feasibility-tester`, and `solution-explorer`, the approved implementation/
  reviewer roles and selected governance gates) and registry-backed skills for
  the configured harness, and
  register best-effort in the central coordination index. Use bounded writes,
  preserve unrelated native files, require explicit replacement confirmation
  unless `--refresh` preauthorizes disclosed changed generated targets;
  no coordination registration outcome rolls back local files. Do not create
  context/task scaffolding or an MCP adapter for this CLI workflow.
- Make project configuration a clean break at schema version 2 with no backward
  compatibility: only schema v2 loads, `identity` is required (opaque family and
  instance IDs, display name, strict `created_at`
  (`YYYY-MM-DDTHH:MM:SSZ` UTC, real calendar date/time), and nullable
  `derived_from_instance_id` with self-derivation forbidden; a root is
  derived from `derived_from_instance_id` being `None`, never stored as a
  role, and multiple roots in one family are legal), and no branch field.
  There is no role field (`instance_role`) and no stored root/master field;
  `invocation_address` plus the legacy path-bound origin resolver are
  removed. Generic projects get no upgrade path, and pre-graph
  project/index files are unsupported.
- The previous dev-setup refusal of all invalid metadata is superseded by
  explicit checkout-only `--repair`: preserve independently validated identity,
  refuse newer or unorderable versions and unsafe metadata, and back up exact
  original bytes before replacement. This regenerates developer configuration,
  not generic project migration or runtime loader compatibility. A symlinked
  existing file still fails closed.
- Use one strict-int `schema_version` policy for project config, the
  coordination index, and both catalog roots (`questions.yml` and
  `technologies.yml`): loaders accept only integer `2` (`2.0`, `true`,
  and `"2"` are rejected). Checkout-only repair separately inspects the
  source version without relaxing these loaders.
- Resolve local instances by lexical marker presence: the nearest ancestor's
  `.harpia/project.yml` governs, and a lexically present non-regular, dangling,
  dir-pointing, or unreadable marker — or a non-directory `.harpia` — fails
  invalid at that ancestor without climbing to a valid ancestor. Symlinks are
  followed for type checks in resolution (a symlink to a regular file counts as
  regular), while `dev setup` separately rejects a symlinked `project.yml`
  before any write-through.
- Resolve `select_gates` solely through local instance resolution without
  consulting the installation registry or central coordination;
  `decide_stack` is project-independent (`description` only, no directory,
  instance, origin, or registry).
- Keep project policy local to project metadata (not the legacy
  installation-local registry, which creation flows no longer write);
  `harpia init` must not modify installation-wide configuration.
  Represent the approved `free-with-git-restrictions` policy by semantic
  filesystem, shell, refined Git (`inspection`, `local_mutations`,
  `remote_writes`, `destructive`, and `worktree`), Docker (`inspection`,
  `builds_and_runs`, `privileged`, `host_mounts`, and `destructive`), network,
  and secrets groups, with strict schema validation. The effective resolver uses
  a permissive baseline: `secrets` and `subagent_spawning` default to `allow`,
  while systemic secret/credential path guards remain in force; omitted/unrepresented
  operations remain allowed, project `allow` does not narrow the baseline,
  `approve` requires confirmation, and
  `deny` narrows it except where a protected minimum mission applies; systemic
  operation/path guards and hard execution scopes remain outside that override.
  Present the complete policy with concise field descriptions and require
  explicit confirmation before project writes. Permission prompts
  list allowed full values and matching letter shortcuts, accept case-insensitive
  values/shortcuts, preserve defaults on empty input, and retry invalid answers;
  fixed-value prompts show only their permitted value. The accepted `R2-001`
  residual remains unresolved: focused tests do not assert all permission
  descriptions or prompt/summary spacing.
- Keep the schema-version-1 installation-local registry module at `<managed-root>/runtime/projects.yml` in tree dormant (distinct from schema-version-2 project config and the central coordination index) but do not use it in `harpia init`, `harpia dev setup`, or `harpia reconcile`; the creation flows decide identity from the coordination index and register best-effort with no rollback, reconcile reads local identities plus the index projection (with no legacy category in its report), `select_gates`/`implement_stack`/`sign_task`/`harpia_review_findings` bind through `resolve_local_instance` (`implement_stack` and `sign_task` also attempt best-effort identity-only coordination, recorded below), and `decide_stack` consults neither. Deletion of the legacy registry remains owed: the module is still present and dormant in tree (not deleted at migration closure).
- Replace the stored-role identity model with a rootless local derivation graph: identity carries `created_at` and a nullable `derived_from_instance_id` edge (self-derivation forbidden; `None` may occur for any node, and multiple roots per family are legal and informational, never a conflict — no second-root conflict class). Prepared-worktree derivation uses the explicitly resolved source instance (card 005); manual derivation parents to the newest known instance. The coordination index is a projection of local identity storing edges and `created_at` snapshots (schema version stays literal `2` for project config and index). Healable-from-local fields are `locator`, `family_name` snapshot, `derived_from_instance_id` edge, and `created_at` snapshot; the immutable/conflict case is the same `instance_id` indexed under a different `family_id` (zero-write conflict). Edge divergence heals from local but is never silent: typed `edge_updated` diagnostic with previous/new values, surfaced by the creation flows and the reconcile report. A duplicate presented copy takes precedence over locator/edge healing and is reported, not rewritten. The stored index rejects duplicate instance IDs and derivation cycles on strict load (`unavailable`).
- Add CLI-only `harpia reconcile [DIRECTORY]` (apply by default, `--check` read-only) over the pure `config` reconciliation report and the shared engine use case; do not add an MCP `reconcile` tool. Reconciliation is family-scoped to the presented instance (preserving cross-family mismatch evidence for a presented `instance_id`, with both family IDs exposed and never healed). Apply heals only `moved` locators and divergent edges for locally presented matching-family instances, surfaces failed healings with typed outcome/diagnostic, and recomputes the post-heal report; it never auto-registers `pending`, deletes `stale`, or rewrites `duplicate` entries. Exit 1 while any non-`matched` or edge-divergent entry remains, otherwise 0 (informational orphan/cycle anomalies alone do not fail). Snapshot-only divergence is invisible to reconcile and `matched` does not claim snapshot equality. `dev setup` is Harpia-checkout-only and never a generic healing trigger; `harpia reconcile` is the generic trigger. Distributed/multi-machine sync remains a non-goal, and the graph model must not preclude revisiting it later. No Git authority is consulted.
- Keep `src/harpia/scaffolding/writer.py` as the reusable bounded project-file
  write boundary. It validates root-contained paths, rejects symlinked lexical
  parents before resolving planned targets, preserves pre-existing files unless
  replacement is explicitly confirmed, tracks created paths immediately, and
  rolls back its own paths while reporting deterministic recovery paths. It is
  reusable by future scaffolding/MCP use cases and is not a general transaction
  framework.
- Keep harness-neutral agents and skills in the tracked Harpia sources.
  Harness-specific agent/skill files are generated/imported into local native
  directories. The root `.opencode/` directory is ignored; its importer command
  is future work.
- Keep `reviewer` and `reviewer-2` as the canonical independent, read-only
  reviewer pair. During `harpia init`, materialize their model-free native OpenCode,
  Codex, and Claude Code artifacts through the bounded writer; live resolution uses
  project model declarations before installation preferences, shares one model
  when only one is available, preserves declaration order for two models, and
  uses no model when both sources are empty. The Ollaya decider model is not a reviewer
  fallback, and Codex uses `developer_instructions`. Existing exact native
  Harpia targets may be replaced only after explicit confirmation; unrelated
  native files are preserved. Agent permissions remain semantic; native
  harness enforcement is not guaranteed. Expose `implement_stack` as a typed engine use case and thin MCP adapter for
  explicit approved stack plans. It selects and materializes registered agents
  and required skills only for the harness persisted by the exact project;
  caller-supplied overrides do not select the target. It merges project inventory through the
  bounded writer and does not approve complete stack compatibility or generate
  application source/scaffolds.
  Card 005 supersedes card 003's rendering-mode plan field and presence
  rule: the plan selects explicit technology IDs, with usage modes handled
  separately. The
  post-implementation context-review workflow remains specified in agent
  contracts and is not automatically orchestrated. The architect contract and
  canonical-cycle documentation require the advisory `harpia_review_findings`
  call after consolidated findings and before operator disposition; it records
  uncertain or unavailable evidence without correcting, reprioritizing, or
  promoting a task. MCP engine behavior remains outside this materialization
  decision.
- Keep governance roles explicit in the portable registry as the specific-13
  palette: `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`,
  `screen-design-reviewer`, `system-design-reviewer`, `qa-regression-reviewer`,
  `auth-and-secrets-reviewer`, `cli-reviewer`, `performance-reviewer`,
  `concurrency-reviewer`, `observability-reviewer`, `filesystem-reviewer`,
  and retained broad `security-reviewer` are read-only gates using
  `read_only_review`; there are no separate api-contracts or docs gates.
  `database-specialist` remains a delegated implementation role using
  `implementation`. The hierarchy is a coordination model and availability
  must be checked before delegation.
- Keep one skill-ready `database-specialist` contract across relational SQL,
  document-oriented, and auxiliary key-value/cache storage. It must identify
  the family and technology, consume approved future skills without inventing a
  loader, stop on missing or contradictory contracts, and use bounded TDD and
  persistence-safety practices. Keep `dba-reviewer` separate as a gate.
- Remove `catalog-curator` from the distributable registry and resources. Do not
  create data or Big Data reviewer roles; catalog implementation and validation
  remain unchanged.
- Write all maintained repository content and generated starter content in
  English.
- Do not maintain a separate workflow directory initially; the default process
  belongs in `AGENTS.md` and skills until selectable workflow data is needed.
- Keep the initial architecture small; add abstractions only to meet a real
  requirement.
- The operator has final authority over project rules, design, scope, and
  process. Record explicit overrides and skipped validations.
- Use independent reviewers from different model families when available.
- For the 2026-12-02 skill/task-authoring review, the operator explicitly
  overrode reviewer-family separation from the implementer: `reviewer` and
  `catalog-curator` used `openai/gpt-6-luna`, while `reviewer-2` used
  `mimo/mimo-v2.6-pro`. The reviewer pair was cross-family, but `reviewer`
  shared the implementer family; do not claim full reviewer-to-implementer
  family diversity for that review.
- Call the context reviewer after implementation, tests, and code review, before
  final task promotion.
- Keep the Linux installer's explicit non-destructive dry-run and add an
  explicit apply path. Apply uses the repository root as its source, creates or
  reuses the managed `.venv`, copies to a clean temporary source tree excluding
  generated build artifacts, builds and installs exactly one wheel, and runs a
  managed-interpreter MCP import smoke test before promotion. It writes direct
  managed and bounded user-local commands, and does not modify shell startup
  files, install GPU drivers, or generate agents.
- Keep shared installer/Ollaya data contracts, the config filename, runner/venv
  protocols, and pure validation in `src/harpia/install/contracts.py`; keep the
  disposable-root staging, promotion, and recovery lifecycle in
  `install.staging`. Keep planning-specific orchestration and flow-specific
  failures in `install.flow`, which re-exports relocated symbols for import
  compatibility. Keep canonical managed-installation and
  virtual-environment path ownership in `src/harpia/config/paths.py`, with lazy
  `platformdirs` loading and the dependency-light fallback. Config and engine must
  not depend on `install.flow`. The dry-run CLI performs syntax/shape validation
  only and does not make live gateway calls. The Ollaya apply branch uses typed
  `/api/tags` and `/api/decide` endpoints. Readiness is liveness-only: the
  deliberately nonexistent-model negative control must return `MODEL_NOT_FOUND`,
  and the selected model must return a typed response regardless of its `choice`
  value. Transport and malformed responses fail closed; answer quality is not
  evaluated.
- Keep `harpia update` CLI-only and limited to the managed `.venv`. The approved
  stable-default mode uses a tag-bound release; explicit `--dev` uses the exact
  current Git root and local project-base validation. Stable artifacts do not
  require `.git`. See `current_state.md` for the working-tree implementation
  and unresolved limits. Require canonical source metadata and markers, reject source
  and managed-root equality/containment plus symlinked managed path components,
  and preflight the executable active interpreter before candidate creation. Run
  candidate/final checks from a neutral directory with import-path overrides
  removed and verify installed Harpia distribution provenance. Validate the
  backup before destructive recovery moves; catch interruptions for cleanup and
  restoration, while distinguishing restoration failures from cleanup warnings.
  Do not add an update lock, general transaction framework, MCP tool, or changes
  to unrelated install/uninstall behavior.
- Keep installation onboarding explicit about provider choice: the approved
  no-decider option is `Install without System One (no decider)`, alongside
  Ollaya and Jev. Choosing no decider must avoid Ollaya detection, provider calls,
  discovery/verification, model download/load, and recommendation-only GPU
  probes, while retaining staging, launcher/harness registration, continuation
  artifact validation, and finalization. Persist `provider: none` with null
  endpoint/model and `compute_target: unknown`. The typed
  `InstallerFlow.plan()` represents this mode without Ollaya verification; the
  separate shell `install.sh --dry-run` remains unchanged. When Ollaya is
  selected, treat an explicitly entered alternate URL as the selected endpoint
  and probe it first; if unavailable, report the failure and repeat the
  appropriate choice between available local Ollaya or local setup and another
  URL. Require separate explicit authorization for the official installer,
  model/default selection, and local model download; use the fixed three-item
  recommendation mapping (`decima:small`, `winnow:e4b`, `winnow:12b`), and
  permit alternate endpoints only for already-available models. Persist only
  the real Ollaya identifier and require the approved liveness check before
  configuration is written.
- Require explicit Jev selection and use the fixed non-secret reference `jev`
  for installer lookup, storage, and configuration. Discover models through
  authenticated `/v1/models` and require explicit selection without a default.
  Send the selected model in typed `/v1/systemone` liveness, accept a valid
  different effective model, and persist the selected model. Keep credentials
  out of continuation state and configuration. Use Harpia's protected local
  file store at the platform data path with mode `0700` for its directory and
  `0600` for its credential file; reject unsafe, incorrectly owned, symlinked,
  or managed-root-overlapping paths. Require non-echoing entry, validate a new
  credential before publication, and require explicit confirmation for
  replacement. Ollaya and `none` must not access the Jev store. Installer
  enrollment defers new or replacement publication through `SecretCommit` and
  compensates a published change if the managed lifecycle later fails.
  Uninstall preserves the durable credential store. Do not use D-Bus, `keyring`,
  or an unprotected environment/file fallback.
- Reorder the installer so the first mutating installation action, after the
  host preflight, is preparation of a uniquely named disposable managed
  runtime. Validate the wheel, dependencies, and managed import before
  provider onboarding. Execute the onboarding session through that managed
  runtime, keep only non-secret data in continuation state and inter-process
  arguments, and promote the prepared staging root only after onboarding and
  finalization succeed. Preserve the existing staging cleanup, root backup,
  registration recovery, and deferred `SecretCommit` compensation semantics.
  This sequencing remains implemented by the retained managed-session path
  when invoked through its own entrypoint/shared consumers. Simplified
  `Installer.install` does not start managed-session onboarding: it stages
  `provider: undecided` after the single configuration-write authorization.
  The legacy injected-collaborator path remains outside this corrective scope.
- Keep the managed-session interaction channel on the inherited terminal:
  prompts read inherited stdin and write inherited stderr with no `/dev/tty`
  prompt access, stdout carries only protocol JSON, and commit/abort travel
  over a dedicated `os.pipe()` control channel passed with `pass_fds` and a
  non-secret `--control-fd` argument, never over terminal stdin. Validate
  and canonicalize any supplied endpoint in the parent before spawning so
  credential-bearing endpoints never enter child argv. Keep
  `InstallRequest.provider` defaulting to `None`: omission asks for provider
  selection (production constructs `provider=None`) and must not silently
  select Ollaya; the managed child runs provider selection before importing
  provider-specific collaborators, and legacy fixtures state Ollaya
  explicitly. Managed-session failures cross the protocol only as fixed
  non-secret categories (`startup`, `protocol`, `terminal`, `dependency`,
  `selection`, `authentication`, `authorization`, `provider`, `control`,
  `commit`, `unknown`) mapped to fixed diagnostics; reserve `protocol` for
  protocol-boundary decoding, classify unsupported-provider input as
  `selection`, keep `terminal` as the interactive-terminal safety net, and
  surface a child commit failure through the parent's fixed `commit`
  diagnostic. Raw exception text never crosses the boundary.
- Accept bare IPv4 as an Ollaya endpoint, normalize it to HTTP with default port
  `11435`, and retain an explicitly supplied port. Continue supporting absolute
  HTTP(S) URLs and reject IPv6 as unsupported.
- Classify compute placement from endpoint and local inspection only:
  loopback endpoints run the existing NVIDIA, AMD, and Intel probes; confirmed
  local GPU, clean local no-GPU, and failed local detection persist `gpu`,
  `cpu`, and `unknown`, respectively. Non-loopback endpoints skip local
  hardware probing and persist `remote`. No remote hardware control or API is
  introduced.
- Stream `ollaya pull MODEL` output through the injected subprocess boundary,
  retain the exit code and diagnostics, and never use a bare interactive
  `ollaya run MODEL` invocation.
- Generate managed and exact user-local `harpia`/`harpia-mcp` launchers as
  direct POSIX wrappers that execute the managed interpreter and pass only the
  caller's `"$@"` arguments. Do not edit shell startup files; the final message
  explains that a new terminal or shell command-lookup refresh may be needed.
- The canonical managed directory is disposable and rebuildable. Reinstall
  builds a staging root and swaps it into the canonical path only after staging
  finalization; uninstall removes the canonical root only after explicit
  confirmation and safe registration/launcher ordering. No active lifecycle
  requirement depends on an internal ownership manifest or digest record, and
  no legacy manifest migration is provided.
- The managed continuation runs with the managed interpreter, validates the
  generated configuration, finalizes canonical launchers, coordinates the
  reserved `harpia` registration, and returns machine-readable completion
  status. Continuation state is typed and non-secret. Registration outcomes
  are returned as structured records and validated by staging for supported
  harness/scope/name, expected definition, allowed status, and uniqueness;
  presentation uses bounded diagnostic sanitization. The staging continuation
  may omit a selected harness while preparing the promoted root, but the
  post-promotion continuation must return exactly one completed, owned record
  for the selected harness; selected-harness native health verification also
  fails closed on missing, unreadable, negative, ambiguous, or mismatched
  state.
- Global MCP registration is implemented only for OpenCode, Codex, and Claude
  Code at user scope. The canonical owned entry is the `harpia` server with a
  local stdio `harpia-mcp` definition.
- OpenCode uses a narrow JSONC reader for both `opencode.json` and
  `opencode.jsonc`, preserves unrelated settings, migrates recognized stale
  entries without requiring the CLI, and uses structured argv for the
  documented command shape `opencode mcp add harpia --global -- <command>` for
  fresh registration. The add command omits a protocol flag; successful or
  recognized-fallback registration is then guardedly pinned to
  `protocol: 2026-07-28` in every affected layer, including entryless existing
  layers, and reread/verified. Only a recognized negotiation failure triggers a
  retry, which uses no unsupported protocol flag. Structured writes use
  expected file content at the pre-replacement check, not atomic compare-and-
  swap. JSONC comment removal preserves token separation, and trailing commas
  are removed outside quoted strings; focused fixtures preserve values
  containing `,}` and `,]`. The real experiment verified the bare `harpia-mcp`
  command; production's absolute managed command is not treated as equally
  verified.
- Registration removal is attempted before bounded launcher/runtime removal.
  Unsafe, preserved, modified, conflicting, or unverifiable external targets
  are retained and reported. Registration rollback snapshots all adapter
  targets, including both OpenCode layers, and both external launchers; it
  attempts all restorations before verification and aggregates failures. This
  is bounded compensation, not a general transaction framework.
- Current lifecycle rollback also restores the previous managed root after
  post-promotion health failure. Concurrent edits and symlink-state ambiguity
  remain outside the MVP guarantee, and real native CLI interoperability is
  not claimed without the corresponding executable. Managed package commands
  and continuation remove `PYTHONPATH`/`PYTHONHOME` and set
  `PYTHONNOUSERSITE=1`; package-origin checkpoints are diagnostic and do not
  independently gate the import smoke test. Venv bootstrap still inherits the
  parent environment before those managed commands are sanitized.
- The former `HARPIA-CYCLE3-HIGH-001` preserved-registration/runtime backlog
  card was cancelled when the disposable lifecycle was approved. Its
  cancellation supersedes the old manifest-lifecycle description; it does not
  supersede the current Cycle 7 stale-reference and real-CLI residuals.
- For the remote pinned installation, the operator approved stable
  `vMAJOR.MINOR.PATCH` tags, with irregular historical tags excluded from the
  release baseline and `v0.1.2` as the first post-redesign release. The
  tag-triggered workflow responds to operator-created tags, validates the tag
  against the single runtime version source, and publishes a versioned source
  artifact plus `SHA256SUMS`. The remote bootstrap command is fixed to the
  exact release tag rather than a mutable branch reference. Every release
  version change must update that fixed-tag command in the maintained English,
  French, and Portuguese README quick starts. No-terminal installation is
  best-effort only: paths requiring no interaction may work, but prompt-
  dependent operations must fail clearly and the project must not claim full
  non-interactive installation support while those prompts remain.
  The release asset names are
  `harpia-framework-vX.Y.Z.tar.gz` and `SHA256SUMS`; the checksum manifest
  contains the single release artifact digest, and the bootstrap binds both
  assets to one stable `releases/latest` response.

- Materialize only the mode-selected planner/adopter onboarding role,
  `project-discovery` where applicable, the context-reviewer, and the independent
  reviewer pair during `harpia init` for the selected OpenCode, Codex, or Claude
  Code harness. The portable skill source uses required `name` and `description`
  metadata and is copied without dynamic frontmatter rewriting. The canonical
  `architect`, `feasibility-tester`, `solution-explorer`, `screen-explorer`,
  `vibe-coder`,
  and the 13 optional gates remain available to `implement_stack`; `harpia dev
  setup` uses its separate approved pack. Codex and Claude Code omit
  unsupported native mode fields.
- Historical card-003 decisions in this and the following card-004A bullet
  are superseded where they conflict with the card-005 foundation below.
  Keep the catalog boundary declarative and typed, as a clean schema-v2
  break (task `HARPIA-CATALOG-GRAPH-MIGRATION-003`, operator decisions
  D1–D6, 2026-12-13): flat YAML `entities` plus typed `relations` in
  `technologies.yml` and file-ordered questions in `questions.yml`, strict
  models, loader validation (duplicate IDs, alias hygiene, relation
  endpoints/category pairs/triples, framework/runtime relation presence,
  closed options sources), loader-private adjacency (no public graph type),
  and category constants sourced once in `catalog/models.py`. One shallow
  entity per technology (one canonical `spring-boot`); `data_category`
  (`relational` / `document`, D5) only on `primary_database`. Sentinel
  (`no-framework`, `no-primary-database`, `no-auxiliary-store`), data-model,
  substrate-runtime, and rendering-mode entities are removed: optional axes
  are expressed by absence in a plan, substrate names are neither entities
  nor aliases and are unsupported in `language` (D1, superseding the
  earlier substrate-alias expectation), and
  `primary_database_model` is removed from questions, the approved plan,
  and the MCP `implement_stack` input. In card 003 rendering-mode,
  renderer, and data-modeling skills were not selected (D2); entity
  `skill_references` was the transitional field for that card. Card 004A
  (next bullet) removed `skill_references` entirely, made skill-side
  `applies_to` the canonical link, and — as its one recorded parity
  delta — admitted the data-modeling skills to approved-plan selection
  via `data_category`; rendering-mode and renderer skills remain
  usage-mode skills that stack planning does not select. A
  `frontend_technology` still requires a rendering mode (D6). The corrective cycle
  `HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001` (operator-approved,
  implemented on the trail branch) keeps those choices and adds:
  `RenderingMode` typed at the MCP boundary with the translator
  membership-checking the single `RENDERING_MODES` runtime tuple beside
  the literal in `skills/models.py` (the `questions.yml`
  `frontend_rendering_mode` choice ids pinned equal to that tuple);
  the `check_stack_compatibility` validation middleware enumerating
  categories only for a `category` failure (generic sanitized message
  otherwise); loader adjacency helpers failing closed on unknown
  relation endpoints; exact-integer `schema_version` on both catalog
  roots; and deletion of the dead category/relation constant aliases
  (canonical `CompatibilityCategory`/`COMPATIBILITY_CATEGORIES` kept).
- Migrate the skills to versioned packages under registry schema v2
  with skill-side `applies_to` as the canonical technology-to-skill link
  (task `HARPIA-SKILL-PACKAGE-SCHEMA-004A`, operator decisions
  2026-12-13): (1) Split — 004A owns only the skill schema/package
  domain (registry v2, package containment/`references/` loading,
  whole-package materialization, wheel packaging, catalog
  `skill_references` removal after parity); card 004B owns MCP
  list/bind, the binding store, the bound composition group, and
  planner/adopter contracts; the internal body-free
  `SkillSummary`/`list_all_metadata` projection is frozen for 004B). (2)
  Stack-vs-usage-mode boundary — the stack system is responsible for
  technologies only, not mode of use: rendering-mode skills
  (`server-rendered`, `client-rendered`, `hybrid`) and renderer template
  skills (`jsp`, `razor`, `django-templates`, `twig`, `blade`) are NOT
  selected by approved-stack planning and stay in the registry with
  explicit empty `applies_to` and bodies preserved, to be captured later
  by planner/adopter through 004B; the sole delta from the card-003
  parity sets is that `relational-data-modeling` /
  `document-data-modeling` enter approved-plan selection through the
  `data_category` tag mechanism when a matching primary database is
  selected (recorded as an intentional delta in the parity tests).
  (3) Selector model — one strict model: exactly one of
  `entity`/`category`; `data_category` is optional with `category` (no
  tag matches any entity of the category) and allowed only with
  `category: primary_database`; no rendering-mode or other plan-context
  selector exists in the stack schema. Structural validation happens at
  registry load; cross-validation against the catalog is fail-closed at
  approved-plan resolution (unknown entity/category/tag, runtime
  references, and non-definition / not-approved-plan skills reject).
  (4) Empty applicability — `applies_to` is explicit and mandatory in
  registry v2 (exact integer `2`, clean break, no compatibility shim);
  `[]` means not stack-derived, distinct from agent bindability. The 26
  current catalog technology skills declare concrete `entity` selectors;
  the two data-modeling skills declare the category selectors; every
  other skill declares `[]`. (5) Provenance — audit repository evidence
  and record `source`+`license`+`adaptation_note` (all-or-nothing) only
  where external derivation is documented; otherwise the field stays
  absent and provenance is never invented (audit result: 0/84 production
  entries carry provenance; verbatim copying of external text/code
  remains prohibited). (6) Plural storage deferred — a plan holds a
  single `primary_database`, so two simultaneous relational primaries
  are not representable yet; Redis as the only datastore works via
  `auxiliary_store`, and generic/plural storage axes belong to the
  card-005 solver work. Catalog `skill_references` is fully removed
  (model field, resource entries, and every `src/`/`catalog/`/`tests/`
  consumer); `SKILL.md` frontmatter remains name/description only.
- Card 006 Kotlin/Angular stack content (task
  `HARPIA-KOTLIN-ANGULAR-STACK-CONTENT-006`): the catalog grows to 24
  entities / 10 relations with `kotlin` (language, alias `kotlin language`),
  `typescript` (language, alias `ts`), `ktor` (framework), and `angular`
  (`frontend_technology`) entities and `spring-boot -> kotlin`,
  `ktor -> kotlin`, and `express -> typescript` `implemented_under`
  relations. There is no `typescript -> nodejs` `runs_on` edge, preserving
  `node -> javascript`; `ts` resolves to `typescript`, while `angularjs`
  and `jvm` remain unsupported. TypeScript is included as a language
  linked to stacks: to Express by graph edge, and to Angular/React/Next.js
  only by explicit plan co-selection (no frontend-to-language graph edge
  and no automatic language selection). Angular SSR guidance is a separate
  contextual, task-activated `angular-ssr` skill (`applies_to: []`,
  compatible role `frontend-developer`) rather than content inside the
  `angular` definition skill. Kotlin-on-Spring guidance lives as a scoped
  "Kotlin applications" section inside the shared `spring-boot` skill
  (one `spring-boot` entity serving Java and Kotlin; no delta skill and
  no selector-schema change). New definition skills are `kotlin` and
  `ktor` (recipient `backend-developer`), `typescript` (recipients
  `backend-developer` and `frontend-developer`), and `angular` (recipient
  `frontend-developer`), each approved-plan-activated with an `entity`
  selector for its catalog entity.
- Card 007 Go/FastAPI/Vue stack content (task
  `HARPIA-GO-FASTAPI-VUE-CONTENT-007`, 2026-12-16): the catalog grows to
  27 entities / 11 relations with `go` (language, alias `golang`),
  `fastapi` (framework), and `vue` (`frontend_technology`) entities and
  the `fastapi -> python` `implemented_under` relation. New definition
  skills are `go` and `fastapi` (recipient `backend-developer`) and
  `vue` (recipient `frontend-developer`), each approved-plan-activated
  with an `entity` selector for its catalog entity; the `python` skill
  carries a FastAPI/Pydantic transport cross-reference and the
  `javascript` skill a Vue runtime-validator cross-reference.
  Recorded deviation from the original card, by explicit operator
  instruction: `vue-ssr` is a separate contextual, task-activated skill
  (`applies_to: []`, compatible role `frontend-developer`) mirroring
  `angular-ssr`, not part of approved-plan resolution. The registry
  therefore totals 84 skills (53 definition, 15 identity, 16
  contextual) with 26 concrete `entity` selectors. No engine, schema,
  relation-type, or MCP contract change.
- Card 008 Rust/Axum stack content (task
  `HARPIA-RUST-AXUM-CONTENT-008`, 2026-12-16): the catalog grows to
  29 entities / 12 relations with `rust` (language, no aliases, no
  runtime entity) and `axum` (framework) and the `axum -> rust`
  `implemented_under` relation. Axum is the canonical Rust web
  framework entity. Rust received its own card because its skill
  depth — ownership and borrowing, the borrow checker, and async
  ownership — needs separate review depth beyond adding a framework
  row. New definition skills `rust` and `axum` (recipient
  `backend-developer`, approved-plan-activated, `entity` selectors,
  no provenance). There is no `axum-ssr` skill: templating is
  conditional guidance inside `axum`, and no templating stack is
  elected canonical. C/C++ remain out of expansion scope. With Go
  stdlib-first under card 007 (no Go framework entity), this closes
  the stack-catalog-expansion sequence (006 Kotlin/Angular,
  007 Go/FastAPI/Vue, 008 Rust/Axum). The registry therefore totals
  86 skills (56 definition, 15 identity, 15 contextual) with
  28 concrete `entity` selectors. No engine, schema, relation-type,
  or MCP contract change.
- Keep the configured System One decider sequential and typed. Ollaya uses its
  configured endpoint, model, and timeout settings, while Jev uses its fixed
  TypeSafe endpoint and configured model; both preserve choice, score, and noul
  evidence, send only the original description plus structured prior answers,
  and do not invent confidence thresholds or silently select a complete stack.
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
  `decide_stack` raises the typed unavailable condition, `select_gates` returns
  pending with no selected gates, and `review_findings` returns
  `human_review_required` with `decider_unavailable`. The approved MCP message
  for explicit absence is `Function unavailable: no System One provider is
  configured.` Configured-provider transport failures remain distinct: stack
  decisions use a generic temporary-unavailability response, gate selection
  returns pending, and finding review uses `ollaya_transport_failure`.
- Support Jev/TypeSafe as a runtime provider behind the provider-neutral
  decision boundary. `provider: jev` uses the fixed
  `https://api.typesafe.ai` endpoint, the configured model, and a non-secret
  `auth_reference`; the central factory resolves the configured reference through
  `SecretStore`. Jev supports typed discovery and single/batched decisions,
  translates authentication, unknown-model, invalid-request, rate-limit,
  malformed-response, model-mismatch, state-truncation, and transport failures
  to neutral categories, and does not add provider-specific use-case branches.
  Deterministic Jev tests use injected or mocked transports,
  synthetic credentials, and fake stores; no live provider call is part of the
  runtime verification.
- Implement `decide_stack` as a read-only, project-independent engine use
  case accepting only `description` (no directory, local instance, origin,
  registered-project, or registry requirement) and returning separate
  catalog-backed proposals (`backend_languages`, `backend_frameworks`,
  `frontend_technologies`, `storage_technologies`), evidence, missing information, and next questions —
  with no `data_models`, `assumptions`, or `selection_kind` fields (D3 and
  the second-pass cuts). It must not write files, mutate registry/configuration,
  approve complete compatibility, or generate a stack.
- Keep version-2 task-signature metadata pure and deterministic in the
  `tasks.signing` core. Normalize and validate caller-supplied task kind and
  lineage, cap explicit keywords at 15 values and 64 characters per value,
  and cap fallback keywords at 15 after deterministic deduplication. Reject
  serialized YAML front matter over 4096 UTF-8 bytes. Do not include the
  unused `corrective_loop_subject` field in version-2 headers; preserve
  archived version-1 task records unchanged. Finalization preserves task
  identity and remains non-writing. The engine/MCP `sign_task` use case
  reuses this pure core and now writes: it supersedes the former
  pure/no-write `sign_task` contract (see the card-006 Q1–Q7 decision below).
  Corrective lineage remains in `kind`, `origin_task`, `replacement_task`,
  and `accepted_findings`; explicit operator bypasses and corrective-cycle
  lifecycle events are structured in the task body, outside the signed
  header. Neither the pure core nor the writing use case validates or
  structurally indexes those events; `search_past_tasks` (card 010, below)
  keyword-searches archived bodies locally as plain text but does not
  structurally index lifecycle events.
- Card 006 local MCP contracts (operator decisions Q1–Q7, 2026-12-10):
  Q1 — `sign_task` gains boolean `overwrite` (default false), option 2:
  refusal remains the default and `overwrite=true` is the consented path;
  the flag records declared operator consent relayed by the architect, not
  cryptographic authentication. Q2 — literally line-based pre-check: the
  architect classifies before calling and the tool re-classifies
  authoritatively; absent ⇒ create, regular file with ≤5 lines (including
  empty/placeholder) ⇒ replace as empty without the flag, byte-identical
  generated content ⇒ identical receipt with no rewrite, >5 lines and not
  identical ⇒ refuse with zero writes unless `overwrite=true`, in which case
  the predecessor is archived verbatim in the same bounded-writer transaction
  at `.harpia/tasks/past/<date>-<token>.md` (existing archive path aborts
  everything) and replaced; non-regular, symlinked, unreadable, or
  non-UTF-8 targets (including unsafe directory-chain components) are
  refused always. Q3 — the created file contains only the serialized signed
  header (no skeleton headings); the architect appends the first body text
  at EOF and never edits the header, which is immutable within card 006.
  Q4 — the architect/task-authoring contract evolution is in card 006, not
  deferred to card 008. Q5 — narrow manual bypass only when the tool call was
  actually attempted and failed/unavailable, only with explicit operator
  authorization, recorded as an `operator-bypass` lifecycle event and never
  claimed as tool-signed evidence. Q6 — `select_gates` keeps caller-supplied
  `available_gate_ids`, validated against the canonical registry; the mixed
  valid/invalid filtering residual remains documented, not silently changed.
  Q7 — option 1: the coordination index stays identity-only (schema
  unchanged, no task data, no task pointer/header hash stored);
  `sign_task`/`implement_stack` attempt best-effort identity registration
  after local success and report the derived coordination state on the
  receipt, and index failure never rolls back local work. `implement_stack`
  resolves first at the resolved root; `select_gates` discloses resolved
  identity on selected and pending results; `harpia_review_findings` was
  bound read-only to the exact instance at card 006 (its participant
  persistence mode supersedes `read-only` as the card-007/CORR-001 decision
  below; advisory mode remains write-free). Promotion residuals accepted for 006 plus corrective
  `HARPIA-LOCAL-MCP-CONTRACTS-006-CORR-001` are recorded under Accepted
  residual risks below and do not change these decisions.
- Use the configured System One provider to classify only the currently
  available, registered optional gates from the locally read current-task
  header, after sole `resolve_local_instance` resolution (before registry or
  decider use; central registration not required), with caller-supplied IDs
  validated against the canonical registry (Q6) and resolved
  `family_id`/`instance_id`/`resolved_root` disclosed on selected and
  pending results. `yes` selects a gate, `no` omits it, and `unclear` is treated as yes
  (included in the suggested set). Launch follows the two-gate rule: at most
  two suggested gates launch without another confirmation; more than two
  stop for the operator to choose launching all or a subset, without ranking
  or recommending any subset. Pending outcomes require manual handling and
  never mean all or no gates. Keep the mandatory independent reviewer pair
  and final context review outside optional gate selection. No probability
  threshold or automated
  live provider call is approved. The operator approved promotion of the
  corrective task with six residual findings accepted, not corrected: the
  conflicting task README
  authorization phrase, mixed valid/invalid IDs reaching Ollaya, the
  scaffolded-template manual-selection wording, absent structured lifecycle
  events, incomplete keyword-bound test coverage, and non-normalized archived
  origin metadata. The README scope expansion was declined; exact findings and
  disposition are in `.harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001-CORR-001.md`.
- Enrich `select_gates` with per-gate scope/guardrail questions derived from
  the canonical gate descriptions (data in the use case, because `AgentEntry`
  carries no description), and append at most 4096 characters from the fixed
  `.harpia/context/objectives.md` after the signed header, with a separator
  guard so the excerpt never fuses with the closing `---`. Missing, empty,
  unreadable, invalid, symlinked (including symlink loops), or non-regular
  objectives fall back to header-only state and never fail or pend selection;
  only that fixed file is read, so the task body and credentials are never
  included. Existing `yes`/`no`/`unclear`/`pending` semantics are unchanged.
- Use one shared reviewer-model assignment for `harpia init`, `harpia dev
  setup`, and `implement_stack`: project declarations win over installation
  preferences, one model is shared by both reviewers when only one source
  model exists, and no model is passed when neither source exists. More
  than two selected models keep the shared helper's `ValueError` semantics;
  init, `dev setup`, and `implement_stack` select the first two installation
  preferences, so valid three-preference installations remain usable. Generated
  reviewer definitions omit configured models; the assignment is for launch.
- For `HARPIA-CLI-EXPERIENCE-004-DEV-SETUP-REVIEWER-MODEL-SELECTION`, the
  operator authorized option C: developer setup explicitly presents the
  reviewer-pair choice, reports the shared resolver's ordered assignment and
  semantics after setup, and emits informational `reviewers_shared` findings
  for shared semantics in both `installation_only` and `checked` diagnostics
  states. The architect-recorded hard gate was `uv run pytest -q` exit 0 with
  2076 passed and two pre-existing FastMCP deprecation warnings; Ruff and mypy
  also exited 0. Advisory `harpia_review_findings` returned
  `human_review_required`/`finding_malformed` for all seven positions and is
  not review evidence. After the deviation report, the operator authorized
  promotion with participant findings accepted as unresolved residuals, not
  corrections: raw model identifiers can be echoed by the setup summary and
  one-configured-model decline warning, fresh setup and the existing
  two-preference declined-suggestion fallback lack the decision-point decline
  warning, and Typer `Abort` bypasses the engine's cited EOF mapping even
  though closed input still fails explicitly without writes. The card-003
  non-interactive contract remains pending.
- Card 006 approves CLI-only reviewer model inspection and configuration,
  one or two new model identifiers, local or global mutation, dry-run, and
  read-only System One display; it does not change MCP or automatically
  rematerialize native reviewers. The operator approved a corrective cycle
  for `CLI-006-001` (and duplicate `REV-002`), `CLI-006-002`,
  `FS-006-001`, `REV-001`, `REV-003`, and `REV-005`. The operator authorized
  promotion after the final context handoff with these unresolved residuals
  accepted: URL-shaped model identifiers can be redacted into indistinguishable
  displays; the shared global loader can follow a final symlink or block on a
  FIFO, and finalization can do so before save rejects the symlink; incomplete local rollback
  reporting can omit a contained temporary recovery path. The operator rejected
  `R2-006-GLOBAL-PARENT-RACE-001` as disproportionate for the local scenario;
  concurrent parent-directory swap remains a residual risk. Informational
  `REV-004` (0600 mode for a new file) was retained rather than corrected.
  For this corrective cycle, the operator bypassed the cancelled
  auth-and-secrets gate. The security reviewer reported no findings in its
  session but submitted no participant receipt because empty batches were
  rejected; neither missing submission is a passed gate. Advisory analysis
  required human review. Requested independent-reviewer models were not
  attested by harness metadata.
- In `implement_stack`, bind project snapshot models to the selected project
  harness: filter declarations by `declaration.agent == harness` before
  precedence resolution. A snapshot declared for another harness falls back to
  installation preferences sliced `[:2]`, or omits `model` when no source
  exists, so a model ID captured under one harness is never emitted into
  another harness's reviewer definitions. Model IDs remain opaque; no
  per-harness format/catalog validation or namespace translation is added.
- Make the live MCP `resolve_reviewer_models(directory)` operation the single
  launch-time source of truth for the reviewer pair's models (operator
  decisions for task `HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012`, 2026-12-11):
  resolve the exact local instance, select its persisted project harness, and
  apply positional single-source
  precedence — 1st model → `reviewer`, 2nd → `reviewer-2`; project
  declarations for that harness win outright with no per-slot mixing,
  installation `harness.model_preferences` sliced to at most two apply only
  when the project declares none, one model is shared by both reviewers, and
  no source yields explicit none semantics in both slots. Return per-slot
  source (`project`/`installation`/`none`), distinct/shared/none semantics,
  and per-slot materialized status (`matched`/`drifted`/`model_absent`/
  `absent`/`unparseable`); a parseable model-less native file while a live
  model exists reports `model_absent` as decoupled evidence, not drift, and
  overall drift stays true only for a present-but-different model (task
  `HARPIA-SPECIFIC-GATE-PALETTE-013`; generic `create_worktree` unchanged;
  this leaves room for a future config-only provider-setting change).
  Materialized native `model:` fields are generated evidence
  only and drift is reported, never silently trusted. One shared resolver
  (`agents.reviewer_models.resolve_reviewer_model_assignment`) backs both
  native materialization and this live operation. The architect contract
  resolves via MCP before launching the pair in a new session (reuse within
  the same session; a new session resolves again), passes each model
  explicitly, records requested vs. attested (unattested where the harness
  returns no metadata), launches with the harness default call on none, and
  discloses/relaunches or records as missing a reviewer session that cannot
  complete its MCP submission; no cross-family claim is made from launch
  parameters alone when the result is none/shared, distinct families are
  unavailable, or attestation is unknown. The operation is read-only and
  launches no reviewer; model identifiers keep the existing config
  validation rules (non-empty, no whitespace/control) with declared case
  preserved and no local catalog.
- Register the specific-13 gate palette (task
  `HARPIA-SPECIFIC-GATE-PALETTE-013`, operator-approved, superseding the
  labelling-only generic-five retention of task 012): canonical IDs/roles are
  `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`,
  `screen-design-reviewer`, `system-design-reviewer`, `qa-regression-reviewer`,
  `auth-and-secrets-reviewer`, `cli-reviewer`, `performance-reviewer`,
  `concurrency-reviewer`, `observability-reviewer`, `filesystem-reviewer`,
  and retained broad `security-reviewer` (enabled to catch
  injection/subprocess-class essentials at defensible false-positive cost);
  no api-contracts or docs gate exists. `select_gates` labels/scopes use the
  stage 5–7 tested wordings (neutral suffix; D-pruned
  observability/concurrency/filesystem scopes; broad current security scope)
  under an asymmetric criterion preferring false positives over a missed
  essential gate within a reasonable margin. Those stage 5–7 Jev experiments
  remain `/tmp/opencode/012-gate-exp/` non-repository evidence behind this
  palette decision; live-Jev routine tests are NOT repository evidence and
  must not be cited as such. New participant submissions validate only
  canonical IDs (retired IDs fail closed); legacy participant reports under
  retired IDs still resume. The user-facing roster is `architect`,
  `feasibility-tester` (renamed from `concept-tester`; single-hypothesis
  experiments only), `solution-explorer` (A/B/C comparison under pre-fixed
  criteria/equal budget), and
  `screen-explorer` (rendered A/B prototypes, exploratory recommendation);
  `design-specialist` is production design delivery only. Planner is
  registered/delegated with consistent shared frontmatter, and the
  planner/adopter context-reviewer handoff protocol is single-sourced in the
  `project-discovery` skill.
- Expose thin MCP adapters over shared typed requests: `decide_stack` accepts
  only `description` (project-independent), while the project-independent
  `list_stack_catalog` and `check_stack_compatibility` tools expose catalog
  discovery and individual support lookup. Keep catalog, local-instance
  resolution, and decider logic in the engine. Instance-bound tools
  (`implement_stack`, writing `sign_task`, `select_gates`,
  `harpia_review_findings`) resolve through `resolve_local_instance` in the
  engine and disclose scope/identity per the card-006 decision above. The catalog listing is
  argument-free and limited to the four facade categories `language`,
  `framework`, `storage`, and `frontend_technology`, with canonical
  string `id`/`label` entries. Both catalog tools publish explicit closed output
  schemas; compatibility declares nullable fields and `available_ids` rather
  than exposing inferred open objects. The support lookup accepts exactly
  `category` and `name`, checks one catalog technology in exactly `language`,
  `framework`, `storage`, or `frontend_technology`,
  normalizes case, punctuation,
  and spacing, rejects ambiguous aliases without selection, and does not
  evaluate versions or complete technology combinations. It maps Node.js runtime
  aliases (reachable via `runs_on`) to canonical language ID `javascript`,
  supports Redis as storage, and rejects rendering-mode names
  in `frontend_technology` plus sentinel and substrate names.
  Do not add complete compatibility approval or implementation tools under this
  decision.

- Model harness-enforceable planner capabilities explicitly; compute policy
  degradations and require explicit operator confirmation before writing planner
  files when a restriction is unsupported. Identify colliding planner and skill
  targets and require explicit replacement confirmation. Claude Code
  planner files must include `name: planner` and `description`.

- Keep the effective agent permission model as a permissive capability baseline
  plus systemic denials, project policy, task/component/invocation scopes, and
  harness-capability disclosures. `allow` is executable, `approve` maps to
  semantic `requires_confirmation`, `deny` is not executable, and omitted
  operations remain allowed. Project `deny` cannot disable a protected minimum
  mission, but hard execution scopes still narrow writes. Keep
  `harness_mcp_startup` and `direct_agent_installation_access` as systemic
  denials; protect secret/credential reads after symlink resolution and deny
  installed Harpia/system resources. Preserve the architect's `coordinate`
  capability as role authority, not a repository-policy group. Harness gaps must
  be reported as best-effort degradation without manufacturing semantic denies;
  the resolver and materializers do not claim complete native enforcement.
- Keep direct Typer CLI coverage for the complete repository-policy summary and
  rejection before project writes. This confirms presentation and
  ordering without adding policy flags or changing policy semantics.
- Continue to omit global/personal policy; the approved-plan `implement_stack`
  use case and MCP adapter remain available, while repository policy stays local
  and no native harness receives a complete permission manifest from this MVP.
- Keep canonical agent resources portable and harness-neutral, with registry
  metadata defining stable roles and exposure while typed permission plans remain
  the authority for effective access. The feasibility-tester role (and the
  solution/screen explorers sharing its bounded profile) may delegate only
  through parent/child intersections and may write only explicitly bounded
  experiment artifacts, future tasks, or temporary workspaces; they do not gain
  production implementation authority.
- Keep the context index as the authoritative catalog for optional context
  documents. Initialization creates the five core documents marked Core
  (`current_state.md`, `architecture.md`, `modules.md`, `decisions.md`,
  `objectives.md`); this supersedes the previous four-core wording.
  `objectives.md` is created by `harpia init` from template and
  bootstrapped/maintained by the `context-reviewer` like other core
  documents.
  The context-reviewer owns optional-document routing and may add a catalog
  entry and create a focused document in one maintenance pass when verified
  facts are stable, substantial, distinct, and useful to load selectively; no
  separate per-document operator confirmation is required.
- Keep permission-scope corrections in the shared, harness-neutral resolver:
  typed artifact, future-task, and temporary-workspace scopes narrow delegated
  plans, and relative repository wildcards never match absolute paths.
- Keep the skill library as a strict schema-version-2 registry with 86
  harness-neutral portable packages (56 definition, 15 identity, 15
  contextual; one `SKILL.md` body plus optional contained `references/`
  files; `SKILL.md` frontmatter remains name/description only). Validate
  metadata, activations, classifications, relationships, mandatory
  `applies_to` selectors, and registered source paths; load only
  explicitly selected resources from repository or installed roots. The
  canonical technology-to-skill link is the skill-side `applies_to`
  (28 `entity` selectors, 2 `category: storage` + `data_category`
  selectors, `[]` for the other 56); see the 004A and card-006/007/008
  decisions above.
- Keep runtime identifiers, labels, aliases, language association (the
  `runs_on` relation), and runtime validation in stack metadata. Only
  selectable runtime entities exist (`nodejs` today); substrate runtime
  names are neither entities nor aliases and are unsupported in
  `language` (D1). Runtime selection (validated via `runs_on`) does not
  select a separate skill resource.
- Keep skill selection typed and activation-specific: role bindings resolve
  identity/role definitions, explicit canonical approved catalog plans resolve
  definition skills, task and invocation selections resolve only their matching
  contextual activation, and verification selections form a distinct trailing
  group. Deduplicate while preserving group order, reject dependency/conflict
  violations, and never broaden effective permissions.
- Bind `test-driven-development` as a role-activated definition skill for
  implementation agents. It applies to behavior-changing code, not
  documentation-only or skill-resource edits.
- Concrete storage technologies may carry `data_category` (`relational` /
  `document`) as data, not as data-model entities; since card 004A the
  modeling skills select by that tag in approved-plan planning (they
  were not selected in card 003, D2 — the 004A delta is recorded in the
  parity tests). There are no `no-primary-database` / `no-auxiliary-store`
  sentinels: absence in an approved plan means none, and sentinel IDs fail
  as unknown entities. Entity `skill_references` was removed in card
  004A; the skill-side `applies_to` declaration is now the explicit
  canonical link — do not infer skill IDs from free-form descriptions,
  aliases, candidate lists, or model output.
- Keep direct resolved-skill materialization separate from `harpia init`.
  Materialization supports OpenCode, Codex, and Claude Code, copies
  whole packages (body plus contained `references/` files), preserves
  each existing target file independently, and applies new files through
  the bounded writer after source provenance/containment checks.

- Expose contextual skill discovery and explicit loading through MCP as thin
  adapters over typed engine requests and shared use cases. Search is restricted
  to contextual skill descriptions, uses case-insensitive any-keyword matching,
  and returns only ID, name, and description; loading returns the selected
  contextual skill's metadata and full body. Both output schemas are closed.
  The operator approved promotion while accepting the remaining Low test gap:
  the dispatcher integration test stubs the use cases, leaving their bodies
  outside that routing test (loader and adapter behavior are tested separately).
  This limitation is accepted, not corrected.
- The 004B binding boundary is project-owned and exact-instance-bound:
  `list_skills` exposes the body-free `SkillSummary` projection without a
  project, while `bind_skills` accepts explicit non-identity definition or
  contextual skills for one target agent. `applies_to` and
  `compatible_roles` are advisory discovery metadata, while declared
  dependencies and conflicts remain composition checks. The binding is stored
  in `.harpia/project.yml` and the selected native target is materialized
  through the existing bounded writer; `implement_stack` is the first phase,
  binding is the second, and the receipt requires a harness restart followed
  by selection of `architect`. `harpia init` and `dev setup` do not consume
  project bindings. The implemented sequential lifecycle preserves identical
  retries, rejects divergent reconfiguration, preserves the target's
  approved-stack inventory during binding, and blocks a later
  `implement_stack` through the persisted completion marker.
- Correction cycle `HARPIA-SKILL-BINDING-MCP-004B-CORR-002`
  (operator-approved for promotion on 2026-12-14) implements the three
  CORR-001 axes: planner/adopter ownership baselines use the dedicated
  planner/adopter renderers used by `harpia init` (other agents keep the
  stack baseline); native-target reads use descriptor-relative no-follow
  semantics with `fstat` regular-file checks, native replacements carry
  write-boundary `expected_bytes`, metadata is resolved first with
  `no_follow_metadata=True` and anchored to the same semantic snapshot in
  one combined bounded transaction; and receipts no longer report the
  rewritten `project.yml` as preserved, the engine reports the
  one-time-binding rule for a different target after completion, and
  composition evidence asserts observable phase-group ordering. Architect
  verification on the frozen tree: full `pytest` 1548 passed, `ruff` and
  `mypy` clean. Five residuals are accepted, not corrected (see Accepted
  residual risks): `CORR002-SPECIAL-BLOCK-001`,
  `CORR002-MCP-DIAGNOSTIC-001`, `CORR002-EVIDENCE-INIT-001`,
  `CORR002-DIAGNOSTIC-PATH-001`, and `CORR002-RECEIPT-CHANGED-001`.
- The operator explicitly retained the sequential lifecycle and accepted
  general concurrency lock/journal work and power-loss/process-kill durable
  recovery as out of scope for this corrective cycle. The bounded writer's
  ordinary exception rollback remains the only recovery guarantee; no
  concurrent linearizability or durable interruption recovery is decided.
  Governance records remain task-owned for corrective archival, including the
  reviewer-model normalization to `mimo/mimo-v2.6-pro` and the absence of
  harness attestation.
- Require tests to be simulations over synthetic data, test-owned temporary
  roots or copies, and isolated `HOME`/XDG paths. Tests must not read, write,
  mutate, or depend on real developer/user/local-project state as fixtures,
  targets, or expected state/test data; the source checkout may only be read as
  code or resources under test. The five relevant testing skills now state this
  mandatory boundary, but their use of “expected mutable state” leaves the
  accepted C2 wording ambiguity about read-only expected state/test data; that
  residual is not described as corrected.
- Preserve the application logging contract: DEBUG rotating logs under the
  managed root, INFO stderr default with configurable stderr level, no
  diagnostics on MCP stdout, and no raw sensitive MCP payloads. Installer
  staging must not create canonical-root artifacts before root presence is
  determined; promoted processes retarget logging to the canonical root, and
  uninstall diagnostics must not create files under the root being removed.
- The operator approved promotion of
  `HARPIA-APP-LOGGING-001-CORR-001` with accepted residuals. This approval does
  not resolve the hard-link write escape, FIFO startup hang, single-writer
  assumption, file-descriptor leak, or the recorded test-coverage gaps. See
  `observability.md` for the current logging boundary and
  `.harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001-CORR-001.md` for exact
  dispositions and review evidence.

- Card 007 plus corrective `HARPIA-REVIEW-FINDINGS-SUBMISSION-007-CORR-001`
  (operator decisions, superseding the former read-only-only contract):
  `harpia_review_findings` is one combined MCP operation over a shared typed
  engine use case with two modes. Advisory mode (no `participant_id`) keeps
  the former contract unchanged: flexible agent-authored records, recognized
  ID/content/reference aliases normalized, extra JSON-safe fields preserved,
  missing IDs `null` at the original input position, isolated
  human-review fallback per malformed record, empty/all-malformed inputs
  returning before resolution without any read or decider call (accepted
  `006-INF-002` description residual), exact-instance binding for valid
  inputs (subdirectory ⇒ owning instance; invalid/sibling targets never read
  another instance's task and never reach the decider), sequential
  five-dimension System One analysis, no writes, and no automatic
  correction/promotion. Participant mode (declared `participant_id` validated
  against the canonical agent registry, recorded as declared with no
  authentication claim) is the controlled write boundary: exactly one
  complete batch per participant, mandatory detailed fields per finding
  (unique normalized `id`, non-negative unique `position`, valid `level`,
  non-blank `summary`/`cause`/`impact`/`evidence`/`violated_criterion`/
  `detail`/`potential_solution`, ≥1 reference), all-or-nothing sanitized
  position/field rejection before decider construction/calls or writes, strict
  version-2 signed-header derivation of `task_id` (the same definition
  `resume_findings` uses; a loose header rejects participant submission),
  and persistence of exactly one deterministic Markdown report per
  participant at `.harpia/tasks/findings/<task_id>/<participant_id>.md`
  through the bounded writer (symlinked chain/target refused; no
  caller-supplied path or task id). There is no review-session record and no
  expected-participant registry or completeness/missing-participant claim:
  report files present are the evidence of submission, distinct participants
  write distinct files, and any card-009 completeness premise was later
  superseded by operator decision (see the card-009 decision below). Front
  matter is a deterministic field-by-field projection
  of the payload (level-ordered summarized entries plus server-derived
  identity and `submission_sha256` over the canonical normalized submission
  bound to `(family_id, instance_id, task_id, participant_id)`); Harpia never
  summarizes prose, and the body carries the complete detailed finding list
  with grouped per-finding System One evidence. Idempotency is
  desired-state-first and first-submission-wins: an identical canonical retry
  returns the existing receipt without rewriting or reanalyzing, a divergent
  resubmission is rejected without overwriting, and provider-unavailable or
  ambiguous analysis still persists as `human_review_required`. The compact
  `system_one_review` preserves the raw status (`no_suspicion_detected`/
  `alert_detected`/`human_review_required`), alerts, and diagnostics, and
  derives exactly one `disposition` (`consistent` for
  `no_suspicion_detected`, `flagged` for `alert_detected`,
  `human_review_required` otherwise) plus `triage` tags from alert types
  only (`possibly_excessive`: `OVERENGINEERING_CANDIDATE`,
  `DEFENSIVE_ONLY_CANDIDATE`, `SOLUTION_SCOPE_EXPANSION`;
  `needs_attention`: `EVIDENCE_INCONSISTENCY`, `SCOPE_CLAIM_INCONSISTENCY`,
  `REACHABILITY_CONFLICT`, `CRITERION_MISMATCH`). No accept/mandatory
  decision is recorded: severity remains the declared `level`, and obligation
  remains the operator's disposition. `resume_findings` is a separate
  read-only MCP/engine operation: exact-instance and strict-signed-task
  scoped (no sibling aggregation), binary front-matter-only parsing with
  fail-closed canonical validation, returning each participant actually
  present (level-ordered within participant) with report path,
  `submission_sha256`, and compact summaries, never claiming missing
  participants and never parsing bodies. The closed
  `harpia_review_findings` output schema discriminates the two modes
  (`anyOf`: advisory requires its full payload fields, participant its
  non-null receipt fields). Reviewer/gate/architect instructions require the
  one-batch structured submission, `resume_findings` consumption with
  severity-first presentation keeping disposition and triage separate and
  unmerged, and write-free advisory analysis after consolidation; they claim
  no reviewer/gate permission narrowing (card 008, later skipped/deferred
  by operator decision). The operator approved
  completion of 007-CORR-001 with the residual findings recorded under
  Accepted residual risks below accepted, none described as corrected.
- Card 009 `promote_task` (operator decisions, 2026-12-11, superseding the
  source card's completeness and central-index-marking premises):
  `promote_task` validates no participants of any kind — no
  expected-participant set, session completeness, minimum report count, or
  required reviewer/gate submission exists, and the findings bundle is
  archived exactly as present (absent/empty bundle valid; any receipt
  participant echo is present-only and informational). Writes are confined
  to the signed current task and its findings bundle and their two `past/`
  destinations; the tool does not read, write, or require the central
  coordination index in any way, and the identity-only index schema is
  unchanged. Finalization is declared by the caller (`status`
  `promoted`/`deprecated`, with `replacement_task` required for
  `deprecated`); the archived file is the finalized serialized header plus
  the verbatim body with signed identity preserved, and the archive date
  is the signed header date. After success, an optional validated
  `task_id` lookup key (never a path) returns the existing receipt with
  zero writes. The tool never decides: no automatic approval, correction,
  next-task creation, report deletion, or prior-archive rewrite. Card 008
  was skipped by operator decision on 2026-12-11 (deferred; the Stage 2
  instructions from card 007 stand). The accepted Low residuals from the
  card-009 review (receipt echo derivation, lookup finalization
  comparison, destination-bundle classification hygiene, error-state text,
  TOCTOU snapshot recheck, and test-evidence strengthening) are deferred
  to the next archive-touching change and are not
  described as corrected; see `current_state.md`.
- Card 010 `search_past_tasks` (operator decisions, 2026-12-11, superseding
  the future card's optional-keyword, metadata-only, cross-instance, and
  return-all premises): the read-only MCP/engine operation is instance-bound
  to the exact resolved instance only — no family/sibling expansion and no
  coordination-index read or write. Keywords are required and never
  optional; retrieval is pure-Python, non-recursive, full-text grep over
  only the direct `.md` children of that instance's `.harpia/tasks/past/`
  (no shell/grep command), with no retrocompatibility: only strict
  version-2 parseable archives are eligible, and legacy/BOM/malformed/
  symlinked/non-regular/unreadable files are skipped with a disclosed count.
  Ordering is by match tier first (`header_keywords`, then other header
  fields, then body only), then decider relevance precision. The decider
  receives only compact header metadata — never task bodies — in bounded
  lots of 20 over an evaluated window of 200 candidates per call; any
  provider/service/malformed failure degrades the whole window to
  deterministic keyword order labelled `decider_unavailable` with null
  relevance fields, and only `relevant` candidates are rankable in decider
  mode. Results are paginated with `limit`/`offset` (default page 10,
  maximum `limit` 50) instead of returning everything; matches beyond the
  200-candidate window are unreachable by pagination in v1 and are disclosed
  via counts/`truncated_evaluated`, and pagination is stateless
  (re-evaluated per call). The bytes presence phase folds case for ASCII
  only, so a rare all-caps accented term can be missed there while exact
  Unicode counting applies to matched files. No signed current task is
  required, no database/persisted index/cache/cursor exists, and the
  operation writes nothing. Architect guidance is one conditional
  "Past-task search" section outside the numbered canonical cycle:
  deliberate, non-routine use only when a concrete question about prior work
  exists (never automatic per cycle, never discouraged when such a need
  exists), preferring this tool over manually searching `past/`, with
  required keywords and a specific standalone question. The operator
  approved this cycle as-is with the residual findings recorded under
  Accepted residual risks below accepted, not resolved. Ported onto
  current main in `HARPIA-SEARCH-PAST-TASKS-014`, reconciled with the
  reviewer-model resolver and specific-13 gate palette, without changing
  these decisions or the accepted residuals.
- Use Harpia's `SecretStore` protocol and protected local-file adapter for
  runtime credential lookup and installer enrollment; do not read credentials
  from the process environment, require D-Bus/keyring, or fall back to
  unprotected storage. Keep deterministic credential tests on synthetic
  values and isolated filesystem roots.
- Keep expected decider failures provider-neutral at the application boundary:
  use typed categories for transport, malformed response, model mismatch, and
  truncated state, translating provider-specific failures in the provider
  adapter. Preserve the existing finding-review diagnostic strings and map
  unclassified failures to `review_decision_unavailable` without exposing
  exception details.
- For the finding-review gate diagnosis, retain five dimensions in one compact
  decision call. The state contains objective, scope summary, acceptance
  criteria, and bounded included/excluded scope aggregates when available; the
  complete task body is never retried or sent to the decider. Finding and
  context budget overflow is distinct from context unavailability, produces a
  safe human-review result, and makes no provider call. `alert_detected`
  requires two confident alert dimensions at dominant probability `>=0.65`
  and margin `>=0.15`, or one strong alert dimension at `>=0.85` and
  `>=0.30`. `no_suspicion_detected` requires at least four of five benign
  dimensions at `>=0.55` and `>=0.10`, with no confident adverse non-alert
  dimension; all other outcomes are `human_review_required`. Batch
  aggregation gives alert precedence, then human review, then no suspicion.
  Automatic correction/promotion remain false, and severity/operator
  disposition remain outside System One.
  Do not add a global findings-count limit or registry authentication to this
  tool; participant validation checks declared registry membership only and
  claims no authentication.

- Keep generic Git worktree creation in one typed engine use case shared by CLI
  and MCP. Require explicit `new` or `existing` local-branch mode, validate
  before side effects, show and confirm the exact resolved target in CLI, and
  require MCP callers to pass the exact target without claiming Harpia verifies
  prior confirmation. Use structured Git argv, scope hook suppression and
  `DEVNULL` stdin to this operation, and normalize Git inspection/path failures
  at the CLI boundary. The operator approved promotion on 2026-12-08 while
  accepting incomplete coverage of Git config-injection environment variables as
  a Low residual; a concrete redirect was not reproduced in isolated probes. The
  separate destination parent/symlink race remains an accepted Informational
  residual, with no atomic-creation guarantee. Exact evidence is in
  `.harpia/tasks/current.md`.
- Extend generic worktree creation with optional Harpia preparation
  (`none` by default, `recreate`, or `copy`): CLI `worktree --prepare
  none|recreate|copy`; MCP `create_worktree` gains exactly one optional
  `preparation` parameter and a compact receipt (`target_path` and
  `branch_name` always, plus preparation, derived identity, harness, and
  coordination fields when prepared); no caller-supplied identity,
  harness, inventory, or index parameters exist. Preparation resolves the
  source instance server-side from the Git source root before Git side
  effects, requires exactly one source harness (`harnesses[0]`; the
  global configuration is not consulted), and mints graph-model derived
  identity from that source instance (same `family_id`, new `instance_id`
  and `created_at`, `derived_from_instance_id` set to the source; no role
  field and never the newest-indexed parent used by manual flows), using
  the source policy and reviewer models. When `recreate` generates an
  inventoried agent, use its recorded generation profile, not a guessed
  recipe or a substituted agent set. Preserve the recorded profile when
  preserving the existing definition. `copy` copies only planner-recognized
  native artifacts, never the source
  `.harpia/project.yml` or unrecognized source files, skipping and
  reporting missing recognized paths and failing before writes on unsafe
  recognized source entries. A tracked destination `.harpia/project.yml`
  fails preparation before any preparation write; no replacement flow is
  provided. Failures after Git creation roll back preparation artifacts
  only and report the surviving worktree and branch. Central coordination
  registration is best-effort after the local preparation commit and never
  rolls it back. Generic branch/path semantics are unchanged.
- External contributions require a signed and promoted Harpia task
  (`CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`): the contributor
  installs Harpia and runs `harpia dev setup`, completes the canonical cycle
  as operator with the materialized architect, and opens a
  `task/<task-id>` pull request referencing the archived promoted task
  (`.harpia/tasks/past/<date>-<task_id>.md`) and its findings bundle. Local
  instance state (`.harpia/project.yml`, `.harpia/tasks/current.md`,
  `.harpia/tasks/future/*`, harness materialization directories) is
  gitignored and must never enter a pull request. Submitted task records are
  imported evidence from a foreign instance, so the maintainer re-runs the
  complete repository test suite on the merge candidate before merge and
  records the disposition. Confirmed decisions change only via explicit
  maintainer-recorded decisions; a contributor declares any proposed change
  in the pull request and never changes a confirmed decision silently.
- For `HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001`, the operator confirmed the
  selective stack-routing design: `vibe-coder` is registered as a user-facing
  `express_implementation` agent; `implement_stack` retains explicit component
  agent IDs, uses the nine-agent common base, adds `dba-reviewer` only for
  selected storage and `screen-explorer`/`screen-design-reviewer` only for
  selected frontend technology, and preserves unrelated inventory; `dev setup`
  uses the exact 14-agent Harpia development pack. Agent discovery and additive
  materialization are typed, instance-bound operations, and planner/adopter
  onboarding must obtain fresh explicit operator confirmation before each
  optional write and disclose restart/no-hot-reload limits.
- The initial review evidence for that task recorded `SYS-SELECTIVE-001`
  (High), `QA-LIST-PRIMARY-001` (Medium), and `REV2-AGENT-MAT-001` (Medium,
  corroborated by `SYS-SELECTIVE-002`). Those findings were corrected across
  the preceding and current corrective cycles. The current correction
  resolved `SYS-CORR-SELECTIVE-001` and
  `REV2-CORR-STACK-SKILL-001` by centralizing `vibe-coder` task/component
  scope projection across additive, developer-pack, stack, and discovery paths,
  and making `implement_stack`
  verify existing required skill artifacts against canonical bytes before
  committing inventory. The operator approved promotion of
  `HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-002` with the recorded
  limitations: the resolved `reviewer` model was unavailable; clean
  participants produced no persisted reports because empty batches are
  rejected; and live concurrency, power-loss, TOCTOU, and harness-reload
  behavior were not tested. These limitations are evidence boundaries, not
  claims that the corrected paths provide those guarantees.
- For `HARPIA-CLI-EXPERIENCE-001-PRESENTATION-FOUNDATION`
  (cli-experience-evolution trail, 2026-12-21), the operator approved the
  CLI presentation standard (basic rich style names only: green ok/success,
  blue info/informational, yellow warning, red error; bold section titles;
  dim labels; diagnostics-key section naming; reviewer table columns
  Agent | Model | Source | Materialized status; `--json` byte-identity
  invariant) and pinned the FORCE_COLOR clamp as the contract for card 002:
  the console factory derives terminal capability from the real stream TTY
  status when `force_terminal` is omitted, so non-TTY streams never receive
  styling independently of `FORCE_COLOR`; explicit `force_terminal` remains
  the test/developer hatch; `NO_COLOR` is honored natively. The standard is
  documented in `design.md`. The operator accepted Theme B (`emit_json`
  self-referential test-evidence chain) and Theme C (legacy `name`-bearing
  harness doubles remaining in `tests/test_agent_materialization.py` and
  `tests/test_flexible_stack_phase2.py`) as recorded residual findings, not
  corrections. Per the explicit operator scope, only focused tests and
  file-level static checks were run after the Theme A clamp correction; the
  complete suite was not rerun, and the pre-correction full-suite result
  (2040 passed) is not claimed for the final code.
- For `HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION`
  (cli-experience-evolution trail, operator-approved 2026-12-21/22), the
  operator approved the status/doctor human rendering through the card-001
  shared presenter with: a local diagnostic-state palette mapping in
  `diagnostics.py` (Q1); reconciliation summary rows of state plus
  per-category entry counts plus anomaly count (Q2); the doctor-only
  Developer setup section when present (Q3); the doctor-only dim
  debug-logging hint after Findings (Q4); the minimal
  `tests/test_diagnostics.py` presentation-assertion update preserving the
  JSON and redaction assertions (Q5); reviewer semantics and
  materialized-drift label rows above the slot table when present (Q6); and
  the approved micro-details (empty lists `none`; booleans as
  `present`/`missing`; full IDs with console-width wrapping; empty Findings
  `None` row). The operator disposition is APPROVE with accepted residual
  findings: findings 2-7 were not selected for correction and are delivered
  as-is; findings 3/7 (the Reconciliation `Diagnostic` row beyond the
  enumerated Q2 set) are ratified as delivered. The High finding
  `R2-002-01` (reviewer slot table markup sink) is accepted as a latent
  residual and remains uncorrected, and the operator directed recording it
  in project context as guidance: avoid square brackets in values rendered
  to the terminal/CLI tables, because they can cause information loss or a
  crash. A `Text`-literal cell fix would touch `presentation.py` and needs
  review agreement. Architect-recorded verification: baseline complete suite
  2043 passed at pristine HEAD; focused perimeter 81 passed; complete suite
  2062 passed (2 pre-existing FastMCP deprecation warnings); ruff and mypy
  exit 0. This record is not a promotion.

## Accepted residual risks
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
- `HARPIA-CYCLE7-MEDIUM-002` remains unresolved: stale matching is broader than
  an exact captured old launcher or registration definition and can affect
  unrelated Harpia-shaped development residue.
- `HARPIA-CYCLE7-MEDIUM-003` is corrected: OpenCode registration rereads and
  validates the stored command and protocol before reporting success. The
  covered postcondition behavior is not evidence that the production
  absolute-command form is verified against a real CLI; see
  `HARPIA-CYCLE7-MEDIUM-004`.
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
  version probe is untimed with an unused protocol constant, and venv bootstrap
  environment inheritance remains accepted. Retired installer health remnants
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

- The developer setup permission preset uses one explicit fixed Harpia
  development `ProjectPolicy` for every curated dev agent, with
  `git.worktree: approve`; `architect` is materialized with typed Git
  inspection/coordination and policy-governed mutation, while `adopter` and
  `planner` are excluded from the contributor profile. Under the promoted
  permissive effective plan, architect Git local mutations, remote writes,
  destructive operations, and worktrees follow project policy
  `allow`/`approve`/`deny` states rather than unconditional role denials.
  Systemic startup/direct-installation denials, protected-path guards, and
  backend task/component scopes remain hard boundaries. OpenCode artifacts
  render effective edit/shell and literal command-resource rules; Codex/Claude
  path behavior remains best-effort where their harnesses lack native per-agent
  path enforcement.
- The current dev-setup cycle used a manually authored task header and
  manually selected optional gates because the Harpia MCP signing and
  gate-selection tools were unavailable. This is an operator-authorized
  governance override, not evidence that either skipped MCP call passed.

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

- `C-01` (`HARPIA-GATE-SELECTION-CONTEXT-012`, Medium, pre-existing) is
  fixed by `HARPIA-GATE-SELECTION-CONTEXT-012-CORR-002`:
  `AgentModelDeclaration.agent` is now the single-sourced closed
  `HarnessName` literal (`"OpenCode"` / `"Claude Code"` / `"Codex"`) shared
  with `HarnessSettings.name`; the no-whitespace validator applies only to
  `model`. Claude Code declarations now construct, load from `project.yml`,
  round-trip the registry, are accepted by init, and the F-02 matching
  filter/precedence is reachable for Claude (covered by deterministic tests,
  all directed mismatch pairs except the recorded OpenCode->Codex residual).
  Accepted residual `K-01` (Low, operator-accepted 2026-12-09): the closed
  literal narrows acceptance versus the pre-change schema — non-canonical
  hand-edited `agent` spellings (lowercase/padded) now hard-fail closed, and
  a registry entry carrying one blocks registration until hand-fixed;
  machine-generated values are unaffected (always canonical).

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
- F-01 (Critical, `reviewer`, task `HARPIA-SPECIFIC-GATE-PALETTE-013`) is an
  operator-accepted residual, closed by operator mitigation plus policy
  acceptance and NOT by code change: pre-migration project inventories naming
  retired agent IDs in `.harpia/project.yml` `agent_inventory` fail closed
  under the migrated registry, by the project's declared
  no-backward-compatibility policy. No loader tolerance and no `dev_setup`
  salvage exists or was added. Recorded upgrade procedure (operator action):
  back up or remove the local `project.yml`, run `harpia update`, run
  `harpia dev setup` (which derives a new `instance_id` under the same
  family), reload the harness, and delete stale `.opencode/agents` copies of
  retired agents. This Harpia checkout was so migrated by the operator and
  verified resolving via venv and live MCP `select_gates` (derived instance
  `inst_fcdde3ecbb114856b2296cc61e4cd3e6` under the `harpia` family, per the
  task record).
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

## Open

- The corrective task
  `HARPIA-INSTALL-SIMPLIFIED-004-CORR-001` is recorded as verified but not
  promoted here. Its `harpia models` correction removes
  `HarnessSettings.name` usage and works against valid schema-v1 global
  configuration. The no-provider installer flow, staging config-mode
  preservation, invalid-config and secret-store evidence, and simplified
  help/documentation changes are recorded in `current_state.md`.
  The operator accepted closed-fd stdin automation as unsupported and
  non-blocking, accepted top-level `install.sh --help` because the wrapper is
  not a public standalone command in this scope, and accepted the test-oracle
  and scope-attribution observations. Retained managed onboarding remains
  `REV2-02`/`SEC-INSTALL-SIMPLIFIED-004-001`; the 18 downstream mypy
  `HarnessSettings.name` errors reported at that checkpoint were later
  migrated by the harness-selection transition and are not current typing
  failures.
- The architectural migration sequence's durable facts live in the permanent
  context documents (the Confirmed decisions above, `current_state.md`,
  `architecture.md`, and `modules.md`); the stack/skill schema-evolution
  trail closed at card 006 with its durable facts transferred to those
  owners. Cards 001–003, the 004-equivalent rootless derivation-graph
  reconciliation work, card 005, card 006, card 007 plus its
  corrective, card 009, and card 010 are implemented as recorded
  above; card 008 was skipped by operator decision (2026-12-11,
  deferred). Closure does not complete the still-open items below.
- Catalog-graph migration `HARPIA-CATALOG-GRAPH-MIGRATION-003` plus
  corrective cycle `HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001` are
  implemented in the `dev/stack-skill-schema-evolution` working tree
  (architect-recorded verification for the corrective tree: perimeter
  124 passed, architect rerun; full `pytest` 1501 passed; ruff and mypy
  clean). The corrective task is locally promoted; its original predecessor
  is deprecated. The single trail-branch merge to `main` remains future and
  has not been independently verified here. The operator approved
  the corrective cycle with the single Low residual
  `HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001-QA-001` accepted (a
  `QA-002` segment-slicing test-evidence residual; production behavior
  correct). Implemented corrections: `MCP-001`, `MCP-002`/`SYS-001`,
  `SYS-004`, `SEC-001`, `SYS-003`, and `QA-001`–`QA-004`, each production
  fix pinned by focused tests (see `current_state.md`/`architecture.md`
  for the durable behavior). `SYS-002`/`MCP-003` (duplicate five-category
  facade literals in MCP server schemas/messages and the loader map; no
  current mismatch) are accepted deferred residuals, unchanged, revisited
  when the facade changes or card 005 touches those schemas. Card 006
  trail closure has since transferred the durable facts to the permanent
  owners and closed the temporary trail record. Card 004A
  (`HARPIA-SKILL-PACKAGE-SCHEMA-004A`, architect gate on the frozen tree:
  full `pytest` 1525 passed, ruff/mypy/wheel green) is implemented on
  the same trail working tree on top of 003 and is locally promoted;
  it was operator-approved with the accepted residuals
  recorded above. Card 004B (MCP skill list/bind, binding store, bound
  composition group, planner/adopter contracts — the usage-mode capture
  path for rendering/renderer skills) plus CORR-001/CORR-002 are
  implemented on the same trail working tree; CORR-002 was
  locally promoted with five accepted residuals (see Accepted residual
  risks); its predecessor tasks are deprecated. Local task promotion is
  distinct from the future trail-branch merge to `main`. The card 005
  permissive foundation supports plural storage and explicit technology IDs;
  complete compatibility approval or a general solver is not implemented.
- Deletion of the legacy installation-local registry module
  (`src/harpia/config/project_registry.py`, schema-version-1 YAML at
  `<managed-root>/runtime/projects.yml`) remains owed: the module is
  still present in tree and dormant, unused by `harpia init`,
  `harpia dev setup`, and `harpia reconcile`; it was not deleted at
  migration closure.
- Real coordination-index adoption remains unresolved: a read-only
  `harpia reconcile --check` against the real index showed 2 stale +
  2 matched entries. No adoption write was authorized or performed
  at closure and the real index was not touched; how the stale
  entries are adopted or healed (reconcile never deletes `stale`)
  remains an operator decision.
- Card 012 part B — the update lifecycle versus a long-running MCP
  server / dirty tree — remains open and lands nowhere yet: it was
  excluded from card 012, and no contract for it has been decided or
  implemented.
- Card 008 (reviewer/gate permission narrowing and agent-contract
  materialization) remains deferred by operator decision
  (2026-12-11); the Stage 2 reviewer/gate/architect instructions
  from card 007 stand, and no permission narrowing is claimed.
- Same-display-name `init` when several families match: current
  behavior fails explicitly before writes (Q1), but the selection
  UX among multiple same-name families remains an open decision.
- How the current task reaches reviewers running in a derived
  instance remains an open decision.
- Jev onboarding currently aborts on invalid authentication without same-run
  re-entry or automatic replacement. No broader recovery flow has been approved.
- The origin `HARPIA-INIT-MED-002` concurrent replacement/rollback observation
  remains unresolved, unaccepted, and outside the symlink-parent correction;
  operator disposition is pending.
- Approve the first concrete stack definitions before adding catalog entries.
- Validate the broader Ollaya discovery/authentication and model-availability
  contract against its implementation before expanding readiness semantics.
- Implement per-harness configuration adapters as their supported contracts are
  verified.
- Define how a future import/upgrade command handles edits made to ignored
  harness-specific copies before implementing that command.
- If stronger concurrent filesystem guarantees become required, replace the
  accepted path-based TOCTOU behavior with descriptor-relative no-follow
  operations before broadening the install/remove threat model.

- The finding-review correction retains accepted residuals rather than
  treating them as fixed: null aliases can conflict with a real ID, blank IDs
  are rejected instead of normalized as missing, direct nullable-ID/position
  schema assertions are limited, malformed or degenerate responses can
  have empty diagnostics, and helper constructors default an omitted position
  to zero. The selected-choice/argmax distinction remains an inherited
  informational boundary. Exact evidence and dispositions are recorded in
  `.harpia/tasks/current.md`.

- For `HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020`, the operator approved
  promotion with accepted residual findings and no corrective cycle:
  `REVIEW-020-001` was reclassified from High to Low but remains an unfixed
  parser/generator coherence mismatch; `REVIEW-020-002` (focused regression
  coverage), `REVIEW-020-003` (uncapped scope-aggregate entries/count), and
  `REVIEW-020-004` (conservative non-strong-alert interpretation) remain
  accepted limitations. `REVIEW-020-005` records the explicit acceptance of no
  post-correction full-suite result; the pre-correction 1763-pass result is
  historical evidence only. These dispositions do not claim the findings are
  fixed.

- The operator approved promotion of `HARPIA-STACK-AGENT-SKILLS-001-CORR-002`
  with non-blocking residual observations accepted, not corrected. For plans
  selecting a data model without a concrete database/store, database agents remain
  unselected. The task record contains exact review evidence and residual
  dispositions; these observations are not claims of fixed behavior.

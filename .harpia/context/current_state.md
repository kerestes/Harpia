# Current state

The working-tree installer harness transition is integrated through the current
initialization and developer-setup implementation. Global `HarnessSettings`
records `detected`, `compatible`, and `registered` lists plus model
preferences; it has no `name` field. A shared harness-selection use case lets
`harpia init` and `harpia dev setup` select only registered harnesses, reports
detected/compatible but unregistered harnesses as informational, and fails
before project writes when no registered harness is available. The selected
harness is persisted in project metadata and is used by stack implementation,
skill binding, reviewer-model resolution, agent discovery (`list_agents`),
additive agent materialization (`materialize_agent`), and diagnostics. Global model
preferences remain suggestions/fallbacks; interactive initialization collects a
project-local model snapshot, which may be empty even when global preferences
exist.

Initialization and developer setup share the registered-harness selection and
deferred System One boundaries. They collect project-local models through
bounded terminal prompts, route downstream materialization and reviewer
resolution from the persisted project harness, and do not use the removed
global `harness.name` field. When System One is `undecided`, the interactive
flows ask whether to configure it; an explicit refusal selects `none` and
shows the `harpia systemone set` hint. Project policy remains local metadata,
while this undecided-provider choice may update the global decider state through
the shared System One use case. Global reviewer model preferences remain
suggestions or fallback and are not changed by init or developer setup.

For the reviewer-model setup task, the architect recorded `uv run pytest -q`
exit 0: 2271 passed and two FastMCP deprecation warnings. No post-suite
frozen-file hash snapshot was recorded, so that evidence alone cannot establish
post-suite byte identity.

Known limitations include incomplete public-flow and downstream precedence
oracles, Click/Typer cancellation wording gaps, some System One
factory/provider diagnostic paths, missing retry behavior for one custom
interaction harness path, and several legacy-shaped test doubles. These are
behavior or evidence limitations, not claims that the affected paths are
fully verified.

The test suite includes formerly skipped project-harness, diagnostics, binding,
CLI, and integration cases. Remote-install signal tests use bounded readiness
and cooperative child cleanup, with escalation when necessary; forced
escalation does not establish descendant reaping, and the `/proc`-based
reaping assertions do not establish that behavior on other platforms. A
detached descendant retaining a pipe can cause final cleanup to mask the
original failure. The dev-setup reference-refresh test uses a projected skill
registry; separate full-resource profile and agent-refresh tests remain. Its
projection can fail with an opaque `KeyError` for a dangling relationship.
The suite-wide static inventory does not provide individual evidence-based
dispositions for all duplication and assertion-quality candidates. These
review findings and limitations remain unresolved.

**Simplified installer state:**
`Installer.install` does not perform provider onboarding, provider/model
questions, secrets access, provider calls, model selection/download, GPU
probes, or harness model-preference collection, including through injected
collaborators. It detects compatible harnesses, requires explicit
configuration-write authorization, and stages an `undecided` continuation
(null endpoint/model, `compute_target: unknown`). Fresh finalization writes
that undecided decider; on reinstall, staging copies the previous global
config with a safe descriptor read and preserves its mode, while finalization
preserves a validated existing decider (including timeouts/auth reference) and
existing `model_preferences`. Invalid or unsafe existing configuration is not
silently replaced. Registration is attempted for every compatible detected
harness after promotion, with warning/recovery behavior for partial or absent
owned registration and separate detected/compatible/registered state.
`InstallRequest.model_preferences` and the dry-run
`--endpoint`/`--model`/`--harness`/`--preference` options are removed.
Retained managed-session/onboarding code and legacy `InstallerFlow` are not
invoked by `Installer.install`/`install.sh --apply`; `install.flow` is a
legacy System One diagnostic, not an installation preview, and may call its
injected gateway during planning.

The models correction removes `HarnessSettings.name` use from
`model_configuration.py`: global `harpia models show`, `set`, and `clear` work
with schema-v1 detected/compatible/registered harness settings, preserve global
model preferences, and retain project/local behavior. `models show` presents
the harness lists rather than a removed single name. Corrective evidence
includes the restored `tests/test_cli_models.py` cases, installer tests for
provider-collaborator non-use
(`test_install_never_invokes_provider_collaborators`), invalid-config staging
finalization and rollback
(`test_reinstall_invalid_config_fails_through_staging_finalization`),
config-mode preservation (`test_reinstall_staging_copy_preserves_config_mode`),
secret-store preservation (`test_reinstall_preserves_secret_store_without_exposure`),
and EOF authorization behavior. The dry-run help/presentation and English,
French, and Portuguese installation documentation and READMEs describe the
The simplified undecided flow is described in the three installation documents
and READMEs. The dry-run path is network-free and non-destructive, and empty
stdin is handled as an authorization failure. The top-level `install.sh`
wrapper is intentionally narrow; the public dry-run help describes the
simplified preview. Retained managed onboarding remains the
`REV2-02`/`SEC-INSTALL-SIMPLIFIED-004-001` residual. Downstream consumers now
use the selected project harness rather than the removed global harness name.

Harpia is an initial Python framework scaffold with working
metadata/configuration utilities, project initialization and registration,
minimal CLI/MCP entrypoints, and a Linux installation and removal lifecycle.
Mode-selected planner/adopter onboarding, discovery-skill, reviewer/reviewer-2,
and context-reviewer materialization during `harpia init` is implemented for
OpenCode, Codex, and Claude Code. Normal initialization does not materialize
the canonical user-facing `architect`/`feasibility-tester`/
`solution-explorer`/`screen-explorer`/`vibe-coder` agents or the 13 optional governance
gates. The canonical stack set is used by approved stack materialization; Harpia
developer setup uses its separate approved pack. OpenCode renders primary/subagent
modes from registry exposure, while Codex and Claude Code retain the role
contract without unsupported native mode fields. Typed catalog-backed decision discovery,
read-only `decide_stack` and `check_stack_compatibility` use cases, and their
MCP adapters are implemented. The `implement_stack` engine/MCP workflow
resolves the exact local instance before planning or writes, anchors all
writes at the resolved root, validates explicit approved stack plans, always
includes the canonical agents and skills, and materializes them only for the
harness persisted by that project; global model preferences remain an
installation-wide fallback; best-effort
identity-only coordination is reported on its receipt and central
registration is never required. Generated reviewer definitions omit model
fields; live reviewer assignment uses project declarations filtered to that
harness before installation preferences sliced to two. It merges the project
agent inventory through bounded writes.
  Complete stack compatibility
approval and application-source generation remain unimplemented. A strict
86-resource skill library, typed composition boundary, and direct native skill
materialization path are implemented separately from initialization.

## Implemented

- The working tree registers CLI-only `harpia project agents update` with
  exactly one of `--check` or `--apply`. Inspection resolves the nearest exact
  local instance and compares only inventoried native agents with the current
  installed rendering for the persisted harness and recorded
  `generation_profile` (`onboarding`, `developer`, or `standard`). The profile
  selects a recipe, not a historical version or proof of customization.
  Project config can still load inventory entries with no profile, but update
  requires a supported profile for every entry and does not migrate metadata.
  Unsupported harnesses and non-regular project metadata are refused before
  planning writes; the metadata read is no-follow and nonblocking. Check is
  project-read-only: this update command uses stderr-only startup logging,
  even when its options are rejected (see `observability.md`). The preview
  escapes backslashes and nonprinting characters distinctly.
  Apply asks separately, default No, before replacing a differing agent or
  restoring a missing one. It verifies required skills and rechecks metadata,
  the rendering, and expected target bytes before each bounded agent write;
  it does not write skills, bindings, or project metadata. The writes are not
  an all-agent transaction, a serialized compare-and-swap, or durable crash
  recovery. Malformed or cancelled confirmation stops later writes, as does a
  caught interruption during an approved update. Neither undoes completed
  items. After a caught update interruption, the command reports uncertainty,
  lists known recovery paths, and advises inspecting the target and its
  directory before rerunning `--check`. An empty list does not prove full
  restoration. The command advises a restart when it reports completed
  writes; it does not verify live harness loading. See `decisions.md` for
  unresolved limitations.
- The working tree registers CLI-only `harpia harness reconcile` to detect
  OpenCode, Codex, and Claude Code, observe their user-scope registrations,
  request individual default-no consent for missing entries, and attempt one
  final save of detected, compatible, and confirmed registered lists.
  Exact entries are reported unchanged; conflicts and unverifiable entries are
  preserved. Incomplete observation retains the previous global snapshot and
  reports it unverified. Catchable interruption attempts to save completed
  progress; global and external writes are not a cross-file transaction.
  Confirmation is configuration observation, not live health verification.
  Consent prompts, retries, and operational failures use stderr; ordinary
  results use stdout. Rollback verification reports failure when an originally
  absent target remains occupied by a non-regular entry, which is preserved.
  A shared installer residual remains: its snapshot records an already existing
  directory or FIFO as absent, so a failed installation can falsely report
  rollback failure for that untouched entry, obscuring the original error in
  the exception cause chain. This was reproduced with synthetic adapters, not
  a real host. Terminal palette and NO_COLOR tests exercise the interaction
  directly; the command-level test is non-TTY and cannot prove styled terminal
  output or command-level NO_COLOR behavior.
  The launcher check follows the managed interpreter symlink; the operator
  rejected blanket symlink blocking as disproportionate for this local
  installation, not as a fix. See `decisions.md` for dispositions.
  The architect recorded the harness-reconcile corrective-cycle `uv run pytest -q` exit 0 under a
  45-minute timeout: 2118 passed and two FastMCP deprecation warnings.
  Live harness interoperability and concurrency guarantees are not established.
- The working tree registers the read-only, instance-bound MCP
  `implementation_triage` operation. It reads the signed current task's
  explicit `## Plan objectives` and compares them with the caller's factual
  report using configured System One `answer_many`. Results preserve task and
  instance identity, original objectives, categorical choices and available
  provider metadata; missing objectives are `not_evaluable` and invalid or
  failed provider responses are unavailable rather than assessments. The report
  may be sent to the configured provider. The comparison is advisory about an
  unverified report, not evidence of implementation or completion.
  The working-tree architect contract calls for triage before the full suite,
  with a recorded manual comparison on unavailability. Task authoring and the
  local task template specify compact objective IDs; implementer handoffs ask
  for concrete work and known limitations.
  Corrective task
  `HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001` corrects the three
  accepted findings: deterministic fake-provider tests assert that the actual
  provider question states generic completion claims and IDs/status labels
  alone do not establish coverage, and that the report reaches the provider;
  the MCP adapter separates sanitized invalid-argument, expected
  task-resolution `ValueError`, and other unexpected-failure responses (with
  structured provider-unavailable results remaining advisory); and the
  middleware attributes `implementation_triage` lifecycle and framework
  schema-validation events to that tool name. A preserved residual remains:
  an unexpected dispatch `ValueError` is still classified with expected
  task-resolution failures, so separation is type-based rather than
  origin-based; it remains sanitized and non-successful, and strict
  separation would require shared typed exceptions outside that corrective
  whitelist. A separate alleged silent-inclusion example instead
  raised `ValueError` in the architect's recorded check; whether a level-3
  heading should terminate the section remains undecided. Fake-provider tests
  do not establish real-model accuracy, and no daily-use benefit or model
  accuracy is established. The architect-recorded full suite for the
  corrective cycle passed (1797 passed, 2 FastMCP deprecation warnings).
- The working tree registers CLI `systemone set` for global provider, model,
  and Jev credential changes through a typed engine request. Provider selection
  reuses the installer Ollaya coordinator; Jev changes use discovery and
  liveness checks with deferred credential publication and compensation.
  Successful changes warn that an MCP session may need restarting. An explicitly
  requested Ollaya model is retained or the operation fails; installation and
  download require separate consent. The engine can reuse a valid stored Jev
  credential with explicit provider and model without an interaction object,
  but the CLI supplies a terminal interaction and noninteractive Jev selection
  remains unsupported. Config and credential publication are not atomic:
  interruption during publication may leave changed config with an inaccurate
  cancellation notice. Compensation tests retain an assertion weakness; see
  `decisions.md` for the operator's disposition.
- The working tree registers CLI-only `status` and `doctor` with `--directory`
  and `--json`. They aggregate installation, global configuration, local
  instance, index, and reviewer evidence; doctor also requests family-scoped
  reconciliation with `apply=False`. Unavailable dependencies can leave
  checks `not_checked`. With valid global configuration but no valid local
  instance, reviewer assignments are installation-only, with native
  materialization not checked and drift unavailable; a valid local instance
  with valid global configuration enables project-effective assignment and
  native drift checks. Missing or invalid global configuration leaves reviewers
  not checked. Status exits 0 for reported findings, while doctor exits 1 for
  error-severity findings; command failures exit 1. CLI startup retains
  managed-root logging.
  The human output renders through the card-001 shared presenter in the
  approved section order and titles (Version, Installation, Global
  configuration, Project, Coordination index, Reviewers, Reconciliation,
  Findings), with human labels and a local diagnostic-state palette mapping
  in `diagnostics.py` (valid/checked/ok green; installation_only/
  not_checked/absent blue; repairable/missing/unavailable yellow;
  invalid/unsafe red; unknown states plain). The Reconciliation summary
  renders state, per-category entry counts, anomaly count, and diagnostic;
  the Reviewers section renders semantics and materialized-drift label rows
  and the four-column slot table only when slots exist; empty lists render
  as `none`, booleans as `present`/`missing`, and empty Findings as a
  `None` row. Doctor-only: a dim debug-logging hint ("Debug logging: set
  HARPIA_LOG_LEVEL=DEBUG to include debug records on stderr.") after
  Findings, and a Developer setup section when the payload includes it.
  The `--json` output stays byte-identical through `presentation.emit_json`
  and the exit codes are unchanged. The reviewer slot table renders cells
  as plain strings that rich parses as markup; see the accepted residual
  `R2-002-01` below.
  Diagnostic global-config reading follows final symlinks to regular files,
  checks the opened descriptor's type, and uses nonblocking open; it does not
  bound regular-file size or provide atomic path resolution. The reconciliation
  remedy includes the shell-quoted resolved project root without trailing
  sentence punctuation. Non-HTTP URL-shaped model identifiers can expose
  credentials in text and JSON output. These limitations and test coverage
  findings remain unresolved; operator dispositions are in `decisions.md`.
- The working tree adds `rich==15.0.0` as a direct pinned dependency and the
  shared CLI presentation foundation `src/harpia/adapters/cli/shared/presentation.py`:
  console factory (`build_console` and lazy `get_console`), the approved state
  palette, section/finding/reviewer-slot renderers, and the `emit_json` helper
  keeping the `--json` path byte-identical. The `status`/`doctor` commands
  render their human path through the presenter and their `--json` path
  through `emit_json`; harness reconciliation also imports the presenter.
  Terminal styling clamps to
  the real stream TTY status when `force_terminal` is omitted: non-TTY
  streams never receive styling independently of `FORCE_COLOR`; explicit
  `force_terminal` remains the test/developer hatch and `NO_COLOR` is
  honored natively (pinned 2026-12-21; see `design.md` and
  `decisions.md`). Focused coverage is
  `tests/test_cli_presentation.py` (23 tests) plus the CLI layout budget.
  The card-001 clamp correction itself was verified only by focused tests
  and file-level static checks (explicit operator scope); the card-002
  branch's architect-recorded complete-suite result was 2062 passed with
  2 pre-existing FastMCP deprecation warnings, plus passing ruff and mypy.
  That result does not verify the merged tree.
- The CLI `models show`, `set`, and `clear` commands are registered through
  typed requests and now work against valid schema-v1 configuration without
  referencing the removed `HarnessSettings.name`. Global output reports
  detected, compatible, and registered harness lists; global model
  preferences persist through set/clear, and project/local behavior is
  retained. Show offers JSON and raw scopes; mutations select global or local
  scope and support dry-run. `models set` accepts one or two ordered positional
  identifiers or repeated `--model` options, but not both forms.
  Global changes use validated temporary-file replacement; local changes use
  the bounded project writer. Neither automatically rematerializes reviewers.
  Non-URL identifiers containing `#` or `?` are preserved in display and
  preview. The presenter retains a safe System One origin and marks omitted
  URL components; its shape-based redaction also alters URL-shaped model
  identifiers, so distinct identifiers can appear identical. Local incomplete
  rollback has a separate sanitized notice, but only the metadata target is
  reported: a surviving temporary recovery file may be omitted.
  Global model reads and saves allow symlinked ancestor directories and reject
  a symlinked final file. The shared global loader can nevertheless follow a
  final symlink or block on a FIFO; installer finalization uses ordinary reads
  before save rejects a symlink and can also block on a FIFO. Expected-byte
  checks detect observed changes before
  replacement, not a serialized compare-and-swap; path-based operations also
  remain vulnerable to a concurrent parent-directory swap. These limitations
  are accepted residuals, not corrected findings; see `decisions.md`.
- Interactive `harpia init` and `harpia dev setup` ask for two optional reviewer
  models, display global preferences as informational suggestions, and summarize the local
  choice and effective assignment. Empty inputs declare no local models;
  either single input is shared between reviewers, while two are assigned in
  order. The shared resolver uses the local list in preference to global
  preferences and omits the model when both are empty. These overrides concern
  reviewers, not developer or architect models. Init uses shared section
  rendering for headings, but policy detail lines still use `typer.echo` and
  the policy heading includes an empty-value row. Real-TTY styling remains
  unverified.
  The new public init matrix does not assert populated native reviewer fields;
  repeatable-option tests do not distinguish exact ordered preview values or
  verify a two-model local write, and do not pin all rejection exit codes or
  `models show` help. Two broad summary assertions also match pre-prompt text,
  although separate summary tests scope checks to post-prompt output. These
  are unresolved evidence limitations, not observed model failures.
  On repeated interactive developer setup, empty selections intentionally
  choose global or harness fallback rather than retaining previous local
  selections. A single answer, including one entered only at the second prompt,
  is shared; the summary reports the result. Model-free generated definitions
  avoid model-change-only conflicts; legacy files are not automatically
  migrated. Accepted unresolved observations include missing fresh developer
  setup model-prompt cancellation regression coverage, plain rather than dim
  reviewer label rows, and model identifiers with control characters being
  echoed unescaped on affected paths. The isolated wheel regression requires
  `uv`, assumes a POSIX `venv/bin/python`, uses 60–180 second subprocess
  timeouts and a fresh cache, may require network access, and borrows test
  dependencies. It does not establish the original live installation's source.
  The lifecycle branch architect recorded a full-suite rerun with 2134 passed and two FastMCP
  deprecation warnings; the selected CLI gate has no persisted submission and
  is not claimed passed. Requested reviewer model identities were not attested.
- Python package metadata, pinned runtime/development dependencies, and
  `harpia`/`harpia-mcp` entrypoints.
- The working tree registers `harpia version` alongside `harpia --version`;
  both present the package version. An MCP `harpia_status` tool is served
  over stdio.
- Linux-only `install.sh` prerequisite checks for a compatible Python 3.11-3.15
  interpreter with `venv`. `--dry-run` remains dependency-safe and
  non-destructive; `--apply` invokes the real installer from the repository
  root.
- `src/harpia/config/platform_paths.py` defines a path protocol and selects
  Linux or Windows paths. Linux retains lazy `platformdirs` loading with
  dependency-light XDG and home fallbacks; legacy selection retains Linux-shaped
  paths for other platforms. `config/windows_paths.py` queries the Windows
  Local AppData known folder without optional dependencies or an environment
  fallback. It derives managed `Programs/Harpia`, durable `Harpia`, config
  and coordination-index paths, and `Scripts/python.exe` for a supplied
  environment. Resolution does not create paths. Windows launcher paths and
  credential storage explicitly fail as unimplemented; the shared protocol
  does not require file-based secrets. Linux retains its public secret path
  and `user_data_path()` seam. Registration writes and snapshots use the
  shared external launcher helpers.
  The architect recorded the Linux full suite as 2294 passed, one native-only
  skip and two FastMCP deprecation warnings. The implementer reported eight
  focused native Windows tests passed; the architect did not independently rerun
  them. The full Windows suite was deferred. These are path-boundary results,
  not Windows product support or evidence of filesystem safety, launcher or
  harness interoperability. The native known-folder test lacks an independent
  location oracle; provider-substitution compatibility and simulated ctypes
  failure diagnostics also have unresolved observations. Low `QA-PATHS-001`
  remains an accepted Linux lifecycle interpreter-routing evidence gap.
  `src/harpia/install/contracts.py` owns shared
  installer/Ollaya types, the config filename, runner/venv protocols, and pure
  validation; `install.staging` owns the disposable-root staging, promotion, and
  recovery lifecycle. `install.finalization` owns managed local configuration
  validation/writing and canonical launcher finalization; `install.registration`
  owns user-local launcher handling, supported harness MCP registration, and
  registration snapshot/restore coordination. `install.continuation` remains the
  managed entrypoint and protocol coordinator. `install.flow` retains a
  legacy gateway-backed System One diagnostic (explicitly not an installation
  preview; planning may contact the injected gateway) and compatibility
  re-exports; shell `install.sh --dry-run` is the separate network-free
  simplified preview and rejects the removed provider/model/harness/preference
  options. Config and engine source do not import `install.flow`.
- `install.updater` owns the CLI-only `harpia update` boundary. The working tree
  routes bare update to latest stable release acquisition and `--dev` to the
  exact current Git root with local-instance validation. Stable source validation
  no longer requires `.git`; a synthetic gitless archive reaches promotion at
  the CLI boundary with a fake runner and venv builder. Release acquisition
  validates tag-bound assets and redirects, checks the same-origin SHA256SUMS,
  and streams within a 3,567,815-byte compressed limit. Extraction validates
  archive members before writing and limits declared and copied regular-file
  content to 13,546,703 bytes. Stable CLI success reports the resolved tag;
  dev CLI success gives the manual setup hint. The shared lifecycle validates
  canonical source metadata, managed-root containment/symlink boundaries, and
  the active interpreter before building a candidate. Candidate and final
  dependency/import checks run from a neutral directory with import-path
  overrides removed and assert installed-package provenance. Promotion retains a
  validated backup; interruption and final-check failures attempt restoration,
  and recovery output distinguishes restoration failures from cleanup warnings.
  This is bounded local Linux compensation, not a concurrency transaction.
  Corrective architect verification recorded `uv run pytest` exit 0 (1865
  passed, 71 skipped, two warnings); the implementer reported 101 passed and
  one skipped in the focused perimeter, plus passing Ruff, mypy, and
  `git diff --check`. Skips are not passes. A Python 3.11.0rc1 probe compiled
  the production extraction function body with injected stdlib dependencies;
  it did not import the full module or test the update lifecycle. A live Harpia
  release, its actual asset redirects, clean-machine behavior, and a complete
  Python version matrix remain unverified. Checksums from the release origin
  detect inconsistency, not independent origin compromise.
  Current accepted unresolved findings include checksum-consistent corrupt
  archives sometimes being accepted, unbounded archive metadata/member counts,
  missing success-cleanup/repeat and malformed-JSON regression assertions, and
  the consumer accepting leading-zero tags rejected by the release workflow.
  Corrupt-archive promotion and actual resource exhaustion were not established
  end-to-end. See `decisions.md` and the corrective task for dispositions.
- `src/harpia/install/terminal_progress.py` renders the banner and stage
  activity for installer and updater TTY streams and owns the shared
  encoding-safe writer: `write_safe_text` tries the original write, retries
  with ASCII replacement on `UnicodeEncodeError`, and safely omits output
  only on a second `UnicodeEncodeError` (other stream errors propagate);
  `safe_print` is its `print`-like wrapper preserving stream, separator,
  end, and flush. A `UnicodeEncodeError` on the Unicode banner falls back
  to `------ HARPIA ------`; a second encoding failure is suppressed, so
  banner encoding does not abort install apply or update. CORR-003 routed
  the covered reachable writes through this helper: `TerminalProgress`
  (`diagnostic`/`_render`/`stage`, including the default `_print_progress`
  and `_render_pull_output`), `installer.main` failure/success/warning/
  conflict/registration reporting including the no-compatible-harness error,
  `updater.main` failure/warning/result reporting, `ConsolePrompt` and
  managed-session prompt writes, continuation diagnostics and JSON protocol
  writes, staging package-check helpers, and onboarding endpoint prints.
  `installer.main` still routes `_progress`/`_stage_progress` through
  `TerminalProgress` only when stdout is a TTY, and `updater.main` routes
  `_progress` through `progress.stage` on TTY. Subprocess output decoding
  remains separate and is not masked by the writer. Focused tests cover
  strict-ASCII TTY/non-TTY activity and diagnostics, safe-print replacement
  and second-failure omission, non-TTY progress/pull output, prompt writes,
  installer/updater entrypoint reporting, continuation protocol writes, and
  onboarding/managed-session/staging writes; the implementer recorded 308
  focused-perimeter passes plus passing Ruff and mypy (139 files), and the
  architect-recorded complete suite for CORR-003 passed (`uv run pytest -q`:
  2101 passed, 2 FastMCP deprecation warnings); the context-reviewer did
  not run the suite. Accepted residual findings are not fixed: Medium
  `corr003-console-prompt-strict-stdin-unicode-decode` — `ConsolePrompt`
  still reads stdin with `input()`, so strict-stdin decode failures are not
  handled (prompt writes are guarded; `choose`/`text` handle
  `UnicodeEncodeError` on prompt construction); Medium
  `r2-corr003-nontty-installer-progress-001` — the
  installer default `_print_progress` still emits progress lines on
  non-TTY streams, so non-TTY silence is not preserved for that path.
  Low test-strength residuals remain: public no-compatible-harness coverage,
  the omission contract, ASCII-only onboarding fixtures, and indirect
  acceptance evidence are weaker than the acceptance criteria imply, and
  the startup-log scope observation is unresolved. Informational
  `corr003-info-dry-run-uninstaller-unguarded-writes` is an accepted scope
  residual: `install/cli.py` dry-run and `install/uninstaller.py` still
  use direct `print` and were explicitly excluded; `remote-install.sh`,
  logging-handler architecture, and MCP were unchanged. Interruption
  during venv creation can still leave the staging directory because
  `staging.py` catches `Exception`, not `KeyboardInterrupt`, while the
  previous managed root is preserved. See `decisions.md` for the operator
  promotion disposition.
- `src/harpia/install/` contains typed Ollaya endpoint/model/harness/preference
  validation, runtime onboarding coordination, managed-interpreter
  continuation, staging/swap and rollback, disposable-root installation/removal,
  bounded launcher handling, and supported global MCP registration adapters.
  **Installer apply no longer offers `ollaya`/`jev`/`none` provider choices:**
  `Installer.install` always stages `provider: undecided` (null endpoint/model,
  `compute_target: unknown`) and never invokes provider onboarding, secrets
  access, provider calls, model download, or GPU probes — including via
  injected collaborators, which focused tests assert are inert. The provider
  choice now belongs to `harpia systemone set`, which reuses the shared
  `install.onboarding` coordinator. Retained code in `installer.py`
  (`_onboard`/collaborator adapter), `managed_session.py` (including a module
  CLI that can still enroll Jev credentials and run Ollaya onboarding), and
  `install.flow` is not reachable from `Installer.install`/`install.sh --apply`
  (findings REV2-02 / SEC-INSTALL-SIMPLIFIED-004-001, unresolved); the
  descriptions of Ollaya/Jev onboarding below describe that retained/shared
  code and the `systemone set` flow, not the simplified installer.
- Remote installation is implemented as a separate root `remote-install.sh`
  bootstrap. It resolves `releases/latest`, requires one stable `vMAJOR.MINOR.PATCH`
  release with exactly `harpia-framework-vX.Y.Z.tar.gz` and `SHA256SUMS` assets,
  downloads both over HTTPS, verifies the single artifact digest, rejects unsafe
  archive members and unexpected archive layout, invokes the existing
  `install.sh --apply` from the extracted temporary checkout, and removes the
  temporary directory through an exit trap. The release workflow
  `.github/workflows/release.yml` is tag-triggered, checks the tag against
  `harpia.__version__`, creates the source archive and checksum manifest, and
  publishes a GitHub release. Distribution metadata now derives its version from
  `src/harpia/__init__.py` (`0.1.2` in the current tree); the three maintained
  README quick starts use the fixed `v0.1.2` bootstrap reference.
  The working-tree bootstrap tracks active child processes for signal forwarding
  and waiting, passes terminal stdin through, otherwise attempts to open the
  controlling terminal, and supplies EOF if that open fails. It bounds metadata
  parser diagnostics. Isolated tests exercise piped input with a foreground
  controlling PTY and the real installer prompt, refusal, direct terminal input,
  and no-controlling-terminal EOF. Signal tests cover simulated downloads and
  installer execution, including SIGTERM, but not interruption under a
  controlling PTY or every phase and signal. Actual tests have not been run
  from a controlling terminal after the no-terminal test isolation correction.
  The architect recorded the post-correction full suite as 2254 passed with two
  FastMCP deprecation warnings; the context reviewer did not run it. The
  reported initial RED test identifier differs from the current parameterized
  identifiers. No live GitHub release or clean-machine test has been run; the
  fixed v0.1.2 README reference is not claimed to contain this correction, and
  the checksum does not independently authenticate the download origin.
- Ollaya endpoint parsing accepts bare IPv4 addresses, normalizes them to HTTP
  on port `11435` by default, and retains an explicitly supplied port. Existing
  absolute HTTP(S) URL normalization remains supported; IPv6 is unsupported.
  An explicitly entered alternate endpoint is probed as selected; if unavailable,
  onboarding reports it and repeats the local/setup-or-another-URL choice as
  applicable. Local setup, installer execution, model download, and default
  model selection retain separate explicit authorization. Configuration is
  persisted only after a typed `/api/decide` liveness check: a
  deliberately nonexistent-model probe must produce Ollaya's explicit
  `MODEL_NOT_FOUND`, then the selected-model probe must return a typed response.
  The selected response's `choice` value and answer quality are not evaluated;
  transport and malformed-response errors fail closed. The selected-model
  `MODEL_NOT_FOUND` diagnostic identifies the missing model rather than calling it
  a transport failure.
- Jev apply skips Ollaya and local GPU probing. It uses Harpia's protected local
  file store at `<platformdirs user data path>/harpia/secrets/jev`, or uses
  non-echoing entry when the credential is missing or replacement is explicitly
  confirmed. The directory is mode `0700`, the credential file is mode `0600`,
  and unsafe, symlinked, non-regular, incorrectly owned, or managed-root-
  overlapping paths fail closed. It requires a model selection from
  authenticated `/v1/models` discovery, without a default, and sends that model
  in a typed `/v1/systemone` liveness check. The response may identify a
  different effective model; finalization persists the requested model, the
  fixed TypeSafe endpoint, `compute_target: remote`, and non-secret
  `auth_reference: jev`. Continuation carries neither a credential nor an
  authentication reference. Installer enrollment defers new or replacement
  credential publication through `SecretCommit` until the managed lifecycle
  commits, and compensates a published change if promotion or finalization
  fails. (Retained managed-session code prepares and validates the disposable
  runtime before onboarding when invoked directly or by tests; it is no longer
  the production installer path.) Managed onboarding prompts use the inherited terminal stdin
  and stderr with no `/dev/tty` prompt access in `managed_session.py`; prompt
  answers are read byte-wise from an unbuffered duplicate of stdin so
  type-ahead for later parent prompts is not prefetched. Stdout is a pipe
  carrying only protocol JSON, provider progress is redirected at Python
  level to a discarding sink while the captured prompt stderr is preserved,
  and commit/abort travel over a dedicated `os.pipe()` control channel
  passed with `pass_fds` and a non-secret `--control-fd` argument, never over
  terminal stdin. The parent validates/canonicalizes any supplied endpoint
  before spawning, so a credential-bearing endpoint is rejected before it
  can enter child argv. Failures cross the protocol only as fixed
  non-secret categories and map to fixed diagnostics, including `terminal`,
  `selection`, `protocol` (protocol-boundary decoding only), `control`, and
  a parent-surfaced `commit` diagnostic. The former injected-collaborator and
  managed-session production branches were removed from `Installer.install`;
  the retained onboarding/managed-session machinery is reachable only via its
  own module entrypoints/tests and shared `systemone set` consumers.
- The host phase creates a staging virtual environment and installs the package
  from a disposable clean source copy that excludes `build/`, `dist/`,
  `*.egg-info`, and `.venv`. The managed interpreter builds exactly one wheel,
  installs that wheel, and runs `import harpia.adapters.mcp.server` before
  continuation or promotion. Wheel build, installation, and import failures
  therefore preserve the prior managed root. Managed package commands and the
  managed continuation receive a copied environment with `PYTHONPATH` and
  `PYTHONHOME` removed and `PYTHONNOUSERSITE=1`. Package-origin checks fail
  closed unless `harpia` resolves from the managed interpreter's `purelib`;
  the managed import smoke test runs from a neutral temporary wheel directory
  rather than the checkout.
  dependency-dependent finalization runs through
  `<managed-root>/.venv/bin/python -m harpia.install.continuation` with typed,
  non-secret state and machine-readable completion validation.
- The continuation returns structured registration outcomes. Staging validates
  supported harness, user scope, reserved name, expected definition, allowed
  status, and uniqueness; warning and registration messages are sanitized
  before presentation. Target paths are checked as absolute with expected
  basenames, not bound to a harness-specific config path. The staging
  continuation uses detected compatible harnesses rather than a selected
  global harness; nonzero continuation/pip failures may still display bounded
  sanitized child output.
- The installer detects available supported harnesses and excludes OpenCode
  when its `opencode --version` is incompatible with `>=2.1.0`. Registration
  attempts compatible harnesses and requires at least one completed owned
  result; partial failures are reported. Pre-existing symlinked harness targets
  and launcher paths are excluded from relevant rollback snapshots; expected
  operational registration failures are sanitized and remaining adapters are
  attempted after successful recovery. Unexpected exceptions remain explicit.
  This is bounded recovery, not protection against concurrent symlink swaps or
  uncoordinated writers. Tests for integrated preserved launcher symlinks do not
  directly assert that the symlink entry survives rollback (accepted Low evidence
  gap). A completed-but-not-owned warning can end in `completed` when its
  message is empty; production reachability is unestablished (accepted
  Informational observation).
  Adapter-specific health verification uses the
  adapter-specific bounded command (`opencode api mcp.list` with a directory
  parameter, `codex mcp list`, or `claude mcp get harpia`) with a 30-second
  timeout. OpenCode retries the alternate `v2.mcp.list` operation only after a recognized
  operation-not-found/unknown-operation response; that compatibility probe is outside
  the five readiness attempts. Empty or pending OpenCode records receive up to
  four two-second delays, and malformed, failed, disabled, missing, ambiguous,
  or mismatched state fails closed. Native stdout and stderr are parsed and
  sanitized through the shared bounded diagnostic helper.
- Managed and user-local `harpia` and `harpia-mcp` launchers are direct POSIX
  wrappers. They invoke the managed interpreter with the correct module and
  forward only the caller's `"$@"` arguments; no synthetic `harpia` or
  `harpia-mcp` argument is inserted. A temporary PATH smoke test executed the
  installed `harpia --version` launcher and returned `0.1.0`.
- The canonical managed directory is disposable and rebuildable. Installation
  builds a staging root, promotes it only after staging finalization, performs
  final continuation and registration, and restores the prior root/references
  on tested failure paths. The operator confirmed that a clean reinstall now
  works. Exact recognized previous Harpia launcher and reserved MCP references
  are migrated during reinstall; unrelated or conflicting external launchers
  are preserved and reported.
- OpenCode registration reads both `opencode.json` and `opencode.jsonc`, has
  narrow support for comments and trailing commas, preserves unrelated settings,
  and updates recognized stale `harpia` entries in file-backed layers without
  requiring the OpenCode executable. The add command omits a protocol flag and
  uses structured argv for `opencode mcp add harpia --global -- <managed
  harpia-mcp command>`; a successful or recognized negotiation-fallback
  registration is then guardedly pinned to `protocol: 2026-07-28` in every
  affected layer and reread/verified. Only a recognized protocol-negotiation
  failure triggers a CLI retry, after the dated protocol is persisted. Structured
  registration writes compare expected file content at the write boundary, but
  are not an atomic compare-and-swap against uncoordinated writers. JSONC
  comments are replaced with whitespace to prevent token fusion, and trailing
  commas are removed only outside quoted strings; focused tests preserve string
  values containing `,}` and `,]`. Codex and Claude Code retain file-backed
  user-scope adapters. Real CLI evidence remains limited as described below.
- Global configuration is a strict schema-version-1 YAML document containing
  `decider.provider` (`ollaya`, `jev`, `none`, or `undecided`), decider settings,
  `decider.compute_target`, and detected/compatible/registered harness lists
  with model preferences. `provider: none` loads
  only when the required `endpoint_url` and `model` fields are explicitly null
  and `auth_reference` is absent or null. The factory raises
  `DecisionUnavailableError` before constructing an HTTP client, so this
  configuration makes no request.
  `provider: undecided` likewise requires null endpoint and model, an absent
  or null authentication reference, and `compute_target: unknown`. The factory
  raises a distinct unavailable diagnostic before client construction or
  secret lookup. `models show` includes the pending state and points to
  `harpia systemone set`; `status` and
  `doctor` also emit an informational `decider_undecided` finding. The shared
  null-field validator still says "disabled decider" for both providers.
  Direct undecided-specific MCP tests are absent, and the MCP unavailable
  message is shared with explicit `none`; the models-show informational-finding
  criterion remains ambiguous. These are unresolved promotion residuals.
  `provider: jev` requires the fixed `https://api.typesafe.ai` endpoint, a
  configured model, and a non-secret `auth_reference`. The factory resolves
  that reference only through `SecretStore`, constructs the typed Jev adapter,
  and fails closed when storage or the credential is unavailable. The adapter
  supports authenticated `/v1/models` discovery and `/v1/systemone` single or
  batched decisions through an injected transport, translating provider status
  and response failures to neutral categories. Jev does not change application
  use-case branching or Ollaya behavior.
  `decide_stack` fails explicitly, `select_gates` returns `pending` without
  selected gates, and `review_findings` returns `human_review_required` with
  diagnostic `decider_unavailable`. The MCP `decide_stack` adapter maps explicit
  absence to `Function unavailable: no System One provider is configured.`;
  gate selection and finding review expose their structured pending and
  human-review results. Configured-provider transport failures remain distinct:
  stack decisions use the generic temporary unavailability message, gate
  selection returns pending, and finding review uses its
  `ollaya_transport_failure` diagnostic.
  Ollaya endpoint validation still accepts malformed
  absolute URL forms, including empty query/fragment/user-info delimiters and
  URLs with no hostname (`HARPIA-SYSTEM-ONE-CONFIG-001-MED-001`); the operator
  accepted this unresolved Medium residual for promotion, and it is not fixed.
  Invalid or different existing configuration is preserved as a conflict, and
  a pre-existing `harness.yml` remains unowned legacy content.
- Active installation and removal do not require or write an ownership
  manifest/digest record. Uninstall validates the canonical managed path,
  observes supported reserved `harpia` entries, removes registrations before
  bounded external launchers and the managed root, and preserves unsafe,
  modified, conflicting, or unverifiable external targets. Explicit
  confirmation is required. The global configuration file is inside the
  managed root and is removed when that root is removed. CLI uninstall help
  states that global reviewer and decider model settings are removed with it,
  while projects, credentials, external model artifacts, and unrelated harness
  settings are preserved.
  The working-tree CLI accepts exactly one of `uninstall --dry-run` and
  `--apply`; preview delegates to the existing planner without applying removal.
  CLI entrypoint logging may create the managed root and write a log even for
  preview. For a safe, present managed root, the presenter lists recognized
  removable external launcher paths alongside the root and removable reserved
  registrations; preserved launchers are labeled separately. Unsafe or absent
  roots return before presenting launchers as removable.
  Corrective Low findings `REVIEW-CLI-008-CORR-002` (registration wording)
  and `CLI-CORR-001` (conditional confirmation wording), and original
  observations `QA-001`, `CLI-008-003`, and `QA-002`, remain unresolved
  pending disposition; they are not silently accepted.
- `src/harpia/secret_store.py` defines the `SecretStore` protocol, implements
   protected user-owned local-file storage, defers installer publication through
   `SecretCommit`, and provides non-echoing terminal credential input. Runtime
   credential lookup uses only this boundary; secret-store tests use synthetic
   credentials and isolated filesystem roots. This is a storage/input boundary;
   `install.onboarding` owns the enrollment flow.
- Project-local `.harpia/project.yml` is strict schema version 2: `schema_version`
  must be the exact integer `2` (`2.0`, `true`, and `"2"` are rejected), and a
  required `identity` carries opaque `family_id` (`fam_` plus 32 lowercase hex),
  non-blank `family_name`, `instance_id` (`inst_` plus 32 lowercase hex),
  required `created_at` (strict ASCII `YYYY-MM-DDTHH:MM:SSZ`, real calendar
  date/time; `create_project_identity` mints UTC now when not injected), and
  nullable `derived_from_instance_id` (format-validated, never equal to its own
  `instance_id`; may be `None` for any node, so a root is derived from a `None`
  parent rather than a stored role and multiple roots per family are legal).
  There is no role field, no `invocation_address`, and no branch field;
  pre-graph project/index files are unsupported (fresh application, no backward
  compatibility); a pre-migration `agent_inventory` naming retired agent IDs
  fails closed under the migrated registry (accepted residual, upgrade procedure
  in `decisions.md`). The legacy path-bound origin resolver is gone.
  `resolve_local_instance` in `src/harpia/config/project_origin.py` is the
  single local discovery path: it climbs from the supplied path (a file
  contributes its parent) to the nearest ancestor `.harpia/project.yml` and
  returns the resolved `LocalInstance`. Marker presence is lexical, so a
  nearest non-regular, dangling, dir-pointing, or unreadable marker — or a
  non-directory `.harpia` — raises `LocalInstanceInvalidError` at that ancestor
  and never climbs to a valid ancestor; symlinks are followed for type checks,
  so a marker symlink to a regular file counts as a regular file. No registry,
  Git, path, or name fallback is used. The duplicated hand-maintained
  `templates/project/.harpia/project.yml` and its data-files entry are removed;
  the `ProjectConfig` model and the producers are the sole source of the v2
  format. `LocalInstance` exposes convenience graph-identity properties
  (`family_id`, `instance_id`, `created_at`, `derived_from_instance_id`; no
  role). Creation flows are derivation-aware (see below); the engine
  `sign_task` use case now creates the exact instance's `current.md`
  header-only file (see below). Participant findings persistence,
  `resume_findings`, `promote_task`, and past-task search are implemented
  (see below).
- `src/harpia/config/coordination_index.py` implements the strict
  schema-version-2 best-effort central coordination index primitives, with
  its durable path `coordination_index_path()` in `paths.py` returning
  `user_data_path() / "coordination-index.yml"` outside the disposable
  managed root. The index is a projection of local identity: it stores only
  per-family `family_id` and `family_name` snapshot, and per-instance
  `instance_id`, `created_at` snapshot, `derived_from_instance_id` edge
  (required-but-nullable in the index), and current `locator`; it stores no
  branch, policy, agent, task, or finding content and does not read,
  migrate, or import the legacy schema-version-1 registry.
  `load_coordination_index` returns typed `ok`/`missing`/`unavailable`
  results, preserves corrupt or unsupported files untouched with zero
  writes, and does not raise on exotic corrupt YAML (including
  oversized-integer and deeply nested inputs); `schema_version` must be
  exact integer `2`, stored locators are canonicalized on load (NUL
  rejected, resolved absolute form, in memory until a legitimate write),
  and duplicate family/instance IDs or derivation cycles in the stored
  file fail strict load as unavailable. `register_or_reconcile_local_instance`
  matches by `instance_id` only: healable-from-local fields (`locator`,
  `family_name` and `created_at` snapshots, and the `derived_from_instance_id`
  edge) heal from local identity — a moved locator when the old locator no
  longer presents the same identity via `resolve_local_instance`, and a
  divergent edge with outcome `edge_healed` (or `locator_healed` when both
  changed) and typed diagnostic `edge_updated` carrying previous/new parent
  values, never silent. A still-live old locator takes precedence as
  `duplicate_copy` (reported, zero write), and the same `instance_id`
  indexed under a different `family_id` freezes as a zero-write `conflict`
  (`identity_family_mismatch`); a heal that would form a cycle fails at the
  validated write boundary without persisting. `coordination_state_for`
  derives `registered`/`pending`/`unavailable` by `instance_id` presence
  only; it does not by itself prove family/edge/locator agreement. Writes
  use an exclusive no-follow temporary file (`0600`) plus atomic replace
  with temp cleanup. Shared helpers support the creation and reconcile
  flows: `families_by_display_name` (exact stripped-name match),
  `find_family_and_instance_by_instance_id`, `newest_instance_id` (maximum
  by `(created_at, instance_id)`), `presented_identity_at` (exact-locator
  presentation via `resolve_local_instance`), and `coordination_outcome`
  (registered/already/locator-healed/edge-healed → `registered`;
  unavailable with a corrupt/unsupported diagnostic → `unavailable`;
  write-failed/conflict/duplicate → `pending`, diagnostic preserved).
  `harpia init` and `harpia dev setup` consume the index: identity is
  decided pre-write by family lookup and, after the local bounded
  transaction commits, registration is best-effort with no rollback,
  reporting `coordination: registered|pending|unavailable` plus the
  diagnostic (see the `init`/`dev setup` entries below). Prepared
  worktree creation also registers best-effort after its local
  preparation transaction commits (shared CLI/MCP engine use case).
  `implement_stack` and `sign_task` likewise attempt best-effort
  identity-only registration after local success and report
  `coordination`/`coordination_diagnostic` on their receipts — the index
  schema is unchanged and stores no task data, and registration failure
  never rolls back local work. `decide_stack`, `select_gates`, and
  `harpia_review_findings` do not consume the index, and
  `coordination_state_for` has no production caller;
  generic healing for presented instances is the explicit CLI-only
  `harpia reconcile` command (below), rerunning `dev setup` retries its
  own checkout registration, and `init` in an initialized folder fails
  pre-write. The legacy installation-local registry module remains in tree
  dormant and unused by these flows; its deletion remains owed (the
  module is still present and dormant). The model remains best-effort:
  there is no locking
  (last-writer-wins can lose a concurrent update until the next
  reconciliation heals from local truth), and recovery from a corrupt,
  unsupported, or conflicted index is manual (delete and re-register from
  local identities). Verification of these flows used isolated temporary
  roots; the real coordination index has only had read-only
  `harpia reconcile --check` coverage (2 stale + 2 matched, no adoption
  write) — see the open adoption anomaly in `decisions.md`.
- `harpia init` targets the invocation directory and checks for hard conflicts
  before interaction: any existing `.harpia` path and a root `CLAUDE.md` stop
  initialization without project or index writes. It asks for the repository
  name first, then decides identity from the coordination index: no known
  family (or an unavailable index) mints a new family root
  (`derived_from_instance_id` is `None`); exactly one known same-name family
  with instances asks whether this folder derives from the newest known
  instance (default No; the prompt names that parent's locator, states Yes
  creates the derived instance from the newest known instance at that
  locator, and No cancels writing nothing) — Yes inherits `family_id` with
  `derived_from_instance_id` set to `newest_instance_id(family)` (maximum
  `created_at`, tie-break greatest `instance_id`), No or a missing
  interaction fails before writes. Multiple same-name families, a known
  empty family (no instances), and a missing interaction when the question
  is required all fail explicitly before writes. `.git`, README/license
  files, `.gitignore`, `AGENTS.md`, and supported harness directories are
  starter entries; any other root content selects adoption mode without
  inferring a stack. Both modes write validated schema-version-2
  `.harpia/project.yml` with the decided root or derived identity
  (`create_project_identity`, which mints `created_at`) and the five-core
  context/task skeleton
  (including scaffolded `objectives.md`, packaged as a template and
  bootstrapped/maintained by the context-reviewer), plus the
  context-reviewer and independent reviewer pair. Starter-only projects
  materialize planner as the primary onboarding agent; projects with existing
  code materialize adopter as primary. `harpia init` does not materialize
  `architect`, `feasibility-tester`, `solution-explorer`, `screen-explorer`,
  `vibe-coder`, or the 13 registered optional gates;
  `implement_stack` retains that canonical materialization; `harpia dev setup`
  uses its separate approved pack.
  OpenCode emits the corresponding native primary/subagent modes; Codex and
  Claude Code omit unsupported mode fields. The selected onboarding agent uses
  `project-discovery` and inventories repository evidence. The context-reviewer is materialized
  with its governance and context skills. The selected onboarding agent and
  context-reviewer resolve through the permissive semantic baseline; project
  policy and hard invocation scopes can narrow them, while systemic
  secret/core/resource
  guards remain effective.
  The starter context index carries a bootstrap marker until a factual context
  handoff replaces it. Existing `AGENTS.md` and exact Harpia agent/skill targets
  require explicit confirmation before replacement; unrelated native files
  are preserved. Init does not create `.harpia/agents/` or `.harpia/skills/`.
- `harpia dev setup` is a separate typed CLI workflow for the Harpia checkout.
  A fresh clone of this repository carries no local identity
  (`.harpia/project.yml` is Git-ignored and untracked here), so it becomes
  an instance only through `dev setup` (or `init`).
  It validates repository and canonical-library markers, requires the
registered-harness selection, and decides identity before any
  project-file writes from the existing local metadata plus a coordination-index
  lookup for family `harpia`: a valid existing identity is preserved
  exactly; the first checkout (no known family, or an unavailable index
  with no existing identity) becomes a new root, and a later checkout in
  another folder joins the known family as a derived instance (no prompt;
  `derived_from_instance_id` is `newest_instance_id(family)`), an
  unavailable index otherwise proceeds locally with the preserved
  identity, and multiple same-name families or a known empty family fail
  before writes. It writes normalized schema-version-2 local
  `.harpia/project.yml` and materializes the
  curated 14-agent contributor profile—including user-facing `architect`,
  `vibe-coder`, `feasibility-tester`, and `solution-explorer`, the approved
  implementation/reviewer roles and selected governance gates, and excluding
  `adopter`/`planner`—and its registry-backed
  skills for the selected harness. The validated interactive path
  collects project-local model declarations, using installation preferences only
  as suggestions or fallback. Fresh setup explicitly asks for the first
  reviewer-pair model and then whether to choose a second distinct model; a
  single configured preference keeps its suggestion and asks the same
  reviewer-pair question, while the two-preference suggestion flow remains.
  One selected model is shared by `reviewer`/`reviewer-2`; two distinct
  selected models make the pair distinct. The `DevSetupResult` and successful
  CLI output report the shared resolver's ordered assignment, source, and
  `shared`/`distinct`/`none` semantics. This is the configured assignment, not
  an assessment of preserved native reviewer files: those files may contain
  different models or no model. Materialization still uses the project
  snapshot (with installation preferences sliced `[:2]` as fallback), and no
  other agent receives a model. Status and doctor add the informational
  `reviewers_shared` finding whenever resolved semantics is `shared`, for both
  `installation_only` and `checked` reviewer states, but not for `distinct` or
  `none`. It then registers best-effort in the central  coordination index, reporting `coordination`/`coordination_diagnostic`; no
  registration outcome rolls back local files. Preserved-identity conflicts
  fail before writes for a family mismatch (the same `instance_id`
  indexed under a different family), a duplicate copy presenting the
  same `instance_id` from a different resolved root, or a derivation cycle.
  Repair also refuses an unverifiable potential indexed duplicate. `dev setup` is
  Harpia-checkout-only and is never a healing trigger for generic projects.
  It applies
  the explicit Harpia development policy through the shared `ProjectPolicy`
  and effective resolver; this policy sets `git.worktree` to `approve` while
  retaining the other fixed policy values. Exact generated targets are
  preserved or replaced after explicit confirmation, or preauthorized by
  `--refresh` for the disclosed changed generated targets; bounded writer
  rollback remains only for write/materialization failures inside the
  transaction. Rerunning `dev setup` in the same checkout preserves its
  identity and retries coordination registration. It does not create
  context/task scaffolding or change normal `harpia init`. Focused
  dev-setup tests repeat the operation with models to assert reviewer-file
  byte stability and no reconfirmation.
  The operator accepted `QA-MERGE-001` as an unresolved evidence gap for
  divergent preserved reviewers; it was not corrected by this context update.
  Checkout-only `--check` previews classification, identity decision,
  targets, and conditional coordination in text or JSON without checkout or
  index writes; CLI startup may still write a managed log. `--repair` permits
  invalid metadata only when its identity validates independently and its
  exact integer schema version is no newer than the current version. It
  preserves identity fields and creates a non-overwriting byte-exact
  `project.yml.bak` before replacement; invalid identity, unorderable or newer
  schema, unsafe paths, and graph conflicts refuse repair. It reports reliably
  identifiable regenerated fields and possible retired orphans without
  deleting the latter. Expected-byte checks are not atomic compare-and-swap,
  and rollback is not durable crash recovery. If metadata changes or disappears
  before replacement, clean rollback removes the new backup, potentially losing
  the original snapshot; the operator rejected further concurrency protection
  for this local scenario. The setup classifier rejects duplicate YAML keys
  even where the runtime loader accepts them; doctor can report different
  classifications. Unquoted YAML timestamps can fail identity validation.
  Preview reports a backup path even when an existing backup causes a refusal
  diagnostic. These limitations remain unresolved. The all-mode preview test
  does not compare bytes of existing checkout and index files across the matrix;
  this is an evidence gap, not an observed preview write.
  The setup summary and the one-configured-model decline warning echo opaque
  model identifiers without the redaction used by diagnostics; fresh setup's
  second-model decline, and the existing two-preference declined-suggestion
  fallback, do not emit the shared warning at that decision point. Terminal
  EOF still fails explicitly without writes, but Typer's
  `Abort` bypasses the engine's `EOFError`/`StopIteration` mapping; the broader
  card-003 non-interactive contract remains pending. These are accepted
  residual limitations, not corrected findings. Doctor reports checkout
  classification separately from strict project loading. Successful
  `harpia update --dev` prints a manual developer-setup
  hint; update does not run setup.
- `src/harpia/config/instance_reconciliation.py` provides a pure, read-only,
  Git-free reconciliation report: `reconcile_instances(load_result,
  presented_locals)` compares presented locals (resolved through
  `resolve_local_instance`, with a verified live indexed locator counting
  as local evidence and an invalid nearest marker at an indexed locator
  counting as not presenting) against the loaded index. Per-node categories
  are `matched`/`moved`/`stale`/`duplicate`/`pending` (precedence
  `duplicate > moved > stale`), with a separate `edge_status`
  (`matched`/`divergent`/`not_indexed`) carrying indexed versus per-locator
  local parents, family views with derived roots and children adjacency,
  and informational orphan/cycle anomalies, in deterministic order; it
  never raises on presented data. A `missing` index makes presented locals
  `pending` (unless multiple live copies make one `duplicate`); an
  `unavailable` index surfaces its state and diagnostic with zero writes
  and no stale/moved/matched claims. The engine use case
  (`ReconcileInstancesRequest(directory, apply)` in
  `engine/use_cases/reconcile_instances.py`, dispatched by the shared
  dispatcher) is family-scoped: the presented set is the resolved local
  plus successfully resolved indexed locators in its evidence set (its
  family in full, plus any cross-family indexed entry matching the
  presented `instance_id` so a mismatch exposes both family IDs intact).
  When applying against an `ok` index it heals only `moved` locators and
  divergent edges for locally presented instances of the matching family
  via `register_or_reconcile_local_instance`, records applied healings
  (locator/parent before → after) and failed healings (typed outcome and
  diagnostic), and recomputes the post-heal report; it never
  auto-registers `pending`, never deletes `stale`, and never rewrites
  `duplicate` or family-mismatch entries. CLI `harpia reconcile
  [DIRECTORY]` applies by default; `--check` is read-only and writes
  nothing. The presenter distinguishes check from applied output, gives
  unresolved categories outcome/next-step clauses, and labels anomalies
  plainly as informational; exit code is 1 when any entry remains
  non-`matched` or edge-divergent (after healing in apply mode, or in
  `--check` mode), and 0 when only `matched` entries remain (informational
  anomalies alone do not fail), with resolution failure also exiting 1.
  There is no MCP `reconcile` tool.
- Mode-selected planner/adopter, reviewer-pair, and context-reviewer
  materialization validates agent resources and resolves role skills through the
  strict registries. It renders native agent formats and portable skill sources
  for OpenCode, Codex, and Claude Code. `project-discovery` is a role definition
  skill bound to adopter and separately materialized with planner; it is also
  the single owning source of the shared planner/adopter context-reviewer
  handoff protocol (neither agent restates a private copy). Planner is a
  registered, delegated canonical agent whose frontmatter carries the shared
  `exposure`/`permission_profile` fields (effective profile stays `architect`),
  with no legacy planner inventory allowance in project-config validation.
  In the working tree, initialization includes the canonical
  `reviewer`/`reviewer-2` pair's required skill packages in the same bounded
  plan in both starter and adoption modes, deduplicating shared native targets.
  Initialization materializes the pair in each harness's native format,
  using project models before installation preferences, assigning
  one model to both reviewers when only one is available, and omitting model
  fields when neither source exists; OpenCode and Claude Code preserve model
  identifiers as YAML strings, and Codex uses `developer_instructions`. Existing
  exact native Harpia targets require explicit confirmation before replacement;
  unrelated native files are preserved. The CLI reports preserved paths (with
  an accepted imprecise planner label). Unsupported policy restrictions are explicit
  degradations and require confirmation before planner files are written. Claude
  Code planner output includes `name: planner` and `description`.
- `libraries/skills/registry.yml` is a strict schema-version-2 allowlist
  (exact integer `2`; `2.0`, `"2"`, and `true` are rejected at load) for 86
  portable skill packages (56 definition, 15 identity, 15 contextual). Every
  entry carries an explicit, mandatory `applies_to`: 28 skills declare a
  concrete `entity` selector for a catalog technology,
  `relational-data-modeling` and `document-data-modeling` declare
  `category: storage` with the matching `data_category` tag (`relational` /
  `document`), and the other 56 entries declare `[]` (not stack-derived,
  distinct from agent bindability), including the rendering-mode skills
  (`server-rendered`, `client-rendered`, `hybrid`), renderer template
  skills (`jsp`, `razor`, `django-templates`, `twig`, `blade`), and the
  contextual `angular-ssr` and `vue-ssr` skills (task-activated,
  `applies_to: []`, compatible role `frontend-developer`). The definition
  skills `kotlin` (`entity: kotlin`, recipient `backend-developer`), `ktor`
  (`entity: ktor`, recipient `backend-developer`), `typescript`
  (`entity: typescript`, recipients `backend-developer` and
  `frontend-developer`), `angular` (`entity: angular`, recipient
  `frontend-developer`), `go` (`entity: go`, recipient
  `backend-developer`), `fastapi` (`entity: fastapi`, recipient
  `backend-developer`), `vue` (`entity: vue`, recipient
  `frontend-developer`), `rust` (`entity: rust`, recipient
  `backend-developer`), and `axum` (`entity: axum`, recipient
  `backend-developer`) each have approved-plan activation only. There is
  no `axum-ssr` skill; templating guidance is conditional content inside
  the `axum` skill. The
  shared `spring-boot` definition skill serves both Java and Kotlin plans
  and carries a scoped "Kotlin applications" section for Kotlin plans
  (no separate delta skill and no selector-schema change). The `python`
  skill notes that with FastAPI selected, Pydantic models are the
  transport contract validated at the HTTP/ASGI boundary owned by the
  `fastapi` skill; the `javascript` skill notes that Vue single-file
  components in JavaScript use runtime validators for props/emits and
  that `vue` is selected independently of the language skill. A selector sets
  exactly one of `entity` / `category`; `data_category` is allowed only with
  `category: storage`, and an untagged category selector matches
  any entity of that category. `SKILL.md` frontmatter remains name/
  description only. Provenance (`source` + `license` + `adaptation_note`,
  all-or-nothing) is present on 0 of 86 production entries. Each skill is a
  package: one `SKILL.md` body plus an optional contained `references/`
  directory (no production package ships `references/` files today); the
  loader derives the package root from the registered source, enumerates
  reference files deterministically (regular files only; symlink escapes
  and non-regular entries rejected), and single-file packages load
  unchanged. `SkillLoader.list_all_metadata()` returns an internal
  body-free `SkillSummary` projection (id, name, description,
  classification, activations, compatible_roles, applicability,
  dependencies, conflicts). The project-independent `list_skills` MCP
  operation exposes that projection without bodies. The exact-instance-bound
  `bind_skills` operation accepts explicit non-identity definition or
  contextual skill IDs for one target agent, persists `skill_bindings` in
  `.harpia/project.yml`, updates the derived `agent_inventory`, and
  materializes the target agent and selected skill packages through the
  bounded writer. `applies_to` and `compatible_roles` are discovery metadata
  rather than binding rejection rules; dependency and conflict validation
  remains in the typed composition boundary. The receipt requires a harness
  restart and selection of `architect`. The project config has an explicit
  `skill_binding_completed` marker, validates that the marker agrees with the
  presence of bindings, preserves an identical retry, rejects divergent
  reconfiguration, and rejects a later `implement_stack` in the sequential
  `implement_stack` -> `bind_skills` lifecycle. Phase two retains the
  existing inventory's approved-stack skill IDs for the target agent. The
  composition layer orders role, approved-stack, bound, contextual, and
  verification groups without changing permission plans.
  Corrected binding safety (CORR-002): the planner/adopter ownership
  baseline (`_binding_baseline_file` in `agents/materialization.py`) is
  rendered with the dedicated planner/adopter materializers, matching the
  renderers `harpia init` uses, while other agents keep the stack-agent
  baseline; a pristine renderer-produced target binds successfully and a
  modified one fails closed before writes. Existing native targets are read
  through descriptor-relative no-follow traversal
  (`_read_native_regular_bytes`, final open with `O_NOFOLLOW|O_NONBLOCK`,
  `fstat`/`samestat` regular-file check before any read), and the planned
  replacement carries the verified baseline as `expected_bytes` to the
  bounded writer's write-boundary check. Binding resolves the exact instance
  first with `no_follow_metadata=True`; project metadata is read
  descriptor-relatively without following symlinks, and the same semantic
  snapshot bytes (`LocalInstance.metadata_bytes`) are the `expected_bytes`
  for the single combined native-plus-config bounded transaction. The
  receipt no longer reports the rewritten `project.yml` as preserved:
  `created_files` lists only creations and `preserved_files` only unchanged
  paths. The engine's different-target refusal after completion reports the
  one-time-binding rule, and the composition evidence asserts observable
  phase-group ordering rather than a function signature.
  The operator explicitly retained the sequential lifecycle and accepted
  lock/journal work and power-loss/process-kill durable recovery as out of
  scope for the current correction; ordinary bounded-writer rollback remains
  available for caught write failures, and the expected-byte check is a
  pre-replacement comparison, not a serialized atomic compare-and-swap
  against uncoordinated writers. Accepted CORR-002 residuals remain (see
  Accepted residual risks): two sibling opens still lack `O_NONBLOCK` for
  the swap-in special-file interleaving, the MCP adapter collapses ordinary
  engine `ValueError` diagnostics to one generic message, repository init evidence exercises the
  dedicated renderers rather than `initialize_project`, a native-target
  write conflict is misreported as a config failure, and rewritten paths
  appear in neither receipt array. Incomplete rollback is distinct: the engine
  raises a typed exception carrying instance-relative recovery paths, and MCP
  returns a fixed incomplete-rollback message with JSON-escaped paths; raw
  exception text and absolute paths are not returned. A clean rollback retains
  the generic failure behavior. This is not durable crash recovery.
  The loader supports repository and installed roots and validates metadata,
  classifications, activation boundaries, relationships, applicability
  structure, and registered source paths. Agent role bindings, explicit
  approved catalog plans, typed project-bound, task/invocation, and typed
  verification selections compose deterministically as role, approved-plan,
  bound, contextual, and trailing verification groups without changing
  permission plans. `fastmcp-development` is task-activated with no
  restricted compatible-role list and remains explicitly selected rather than
  automatically bound to an agent.
- Approved plans contain a nonempty ordered tuple of canonical `technology_ids`,
  including multiple storage technologies. Frameworks and runtimes require a
  selected graph-related language; no language is selected automatically.
  Skill selectors are cross-validated against the catalog and resolve in
  selection order, with storage category selectors before entity selectors
  and duplicate skills omitted. Rendering and renderer skills remain explicit
  usage-mode bindings; the `nodejs` runtime itself selects no skill.
  TypeScript joins Express through the `express -> typescript` graph edge
  and joins Angular/React/Next.js only when explicitly co-selected in the
  plan (no frontend-to-language graph edge); pure Kotlin validates by
  framework absence, while mismatched pairs such as Java+Ktor are rejected
  with graph-declared alternatives.
  `implement_stack` takes explicit component agent IDs alongside canonical
  base agents. Each automatically selected skill must declare registered
  recipients and intersect the selected agents, or the operation fails before
  project or coordination writes. Explicit `bind_skills` remains independent.
  MCP exposes sanitized graph-declared language alternatives for dependency
  failures when every identifier passes its canonical check; a loadable
  synthetic catalog mixing canonical and noncanonical alternatives can suppress
  all alternatives, an unresolved Low finding. Direct skill
  materialization supports OpenCode, Codex, and Claude Code destinations,
  copies whole packages (`SKILL.md` plus contained `references/` files)
  through the bounded writer, and preserves each existing target file
  independently. The materializer rechecks caller-provided source
  provenance, canonical root containment, regular-file status, and
  symlink state for every package file immediately before reading, but
  does not provide independent provenance authentication or an atomic
  descriptor-relative read guarantee (see accepted residual risks).
- Project initialization uses typed CLI-to-engine request dispatch. Its local
  `ProjectPolicy` is semantic and repository-specific: it groups filesystem and
  shell access, refined Git operations (`inspection`, `local_mutations`,
  `remote_writes`, `destructive`, and `worktree`), Docker operations
  (`inspection`, `builds_and_runs`, `privileged`, `host_mounts`, and
  `destructive`), network access, and secrets. Project-policy defaults and the
  developer-setup preset permit the semantic `secrets` operation and
  `subagent_spawning`; initialization's secrets interaction also returns
  `allow`. These semantic permissions do not remove systemic secret/credential
  path guards or imply native harness enforcement. `harpia init` presents the
  complete selected policy and requires explicit confirmation before any project
  write. Configurable permission prompts list full values and matching
  letter shortcuts, accept case-insensitive values/shortcuts, retain defaults on
  empty input, and retry invalid answers; fixed-value prompts list only their
  permitted value. The confirmation summary describes each policy field. Focused
  tests do not yet protect all description text and spacing (`R2-001`, accepted
  unresolved residual). The project schema retains its fail-closed
  `unknown_operations` field, while effective permission resolution keeps
  omitted/unrepresented operations permissive; policy choices are stored in
  project metadata, never in global configuration, and `init` no longer writes
a legacy installation-local registry snapshot. The selected project harness and
zero to two validated project-scoped agent/model declarations are copied into
local metadata.
- The typed permission resolver starts each effective plan from a permissive
  capability baseline, then applies systemic denials, project policy,
  task/component/invocation scopes, and harness capability disclosures.
  Semantic `allow` is executable, `approve` is `requires_confirmation`, and
  `deny` is not executable; omitted operations remain `allow`. Project `allow`
  does not narrow the baseline, project `deny` applies except where it conflicts
  with a protected minimum mission, and hard execution scopes still narrow
  writes. `harness_mcp_startup` and `direct_agent_installation_access` remain
  systemic denials. Init's outside filesystem read/write choices are consumed
  by this same effective plan for absolute external paths; repository-relative
  access remains fixed allow. Native materialization uses positive-default
  semantics: redundant allow rules are omitted, while approve/deny restrictions
  are emitted where the harness can represent them. Read protections are
  systemic secret/credential path guards matched after symlink resolution;
  installed Harpia and configured/default system resources remain denied, while
  ordinary project and external reads remain permissive. External writes
  normally require confirmation. The architect profile clamps every project
  outside-write value, including `allow` and `deny`, to the semantic
  `requires_confirmation` floor and discloses `external_directory: ask` for
  supported harnesses, without weakening systemic guards. This is a semantic
  plan boundary, not complete native permission enforcement in every harness.
  OpenCode materializations render typed operation states, systemic absolute
  path denials where supported, secret/path denials, and restrictive effective
  Git overlap rules. Native OpenCode secret patterns retain an accepted
  root-level coverage residual, and subagent delegation is not constrained.
  Codex and Claude Code retain semantic states and disclose best-effort path
  behavior because they lack equivalent native per-agent path controls. Native
  runtime permission denials were not exercised.
- Developer setup gives `backend-developer` a repository-bounded filesystem
  edit scope and gives `architect` typed Git inspection plus coordination.
  Under the permissive effective-plan baseline, the architect's Git local
  mutations, remote writes, destructive operations, and worktrees follow the
  project policy's `allow`/`approve`/`deny` states rather than unconditional
  role denials. Systemic `harness_mcp_startup` and
  `direct_agent_installation_access` denials, systemic path guards, and the
  backend developer's task/component scopes remain hard boundaries. OpenCode
  developer artifacts render effective edit/shell rules and command-specific
  Git rules; the artifact contract is deterministic, but no real OpenCode
  runtime enforcement was exercised.
- The legacy installation-local registry module
  (`src/harpia/config/project_registry.py`, schema-version-1 YAML at
  `<managed-root>/runtime/projects.yml`) remains in tree dormant but is no
  longer read or written by `harpia init`, `harpia dev setup`, or
  `harpia reconcile`, which use local identities plus the central
  coordination index instead; the reconcile report has no legacy category.
  Its deletion remains owed (the module is still present and dormant).
  A pre-seeded legacy `projects.yml` is left byte-untouched by
  the creation flows.
- `src/harpia/scaffolding/writer.py` provides a reusable bounded project-file
  writer. It validates resolved targets remain under the project root, preserves
  pre-existing user files, records each file and directory immediately after
  creation, and rolls back paths created by its transaction. Write and rollback failures expose
  deterministic recovery paths. Project initialization uses this writer.
- Resource lookup supports repository, installed, or `HARPIA_DATA_DIR` content;
  package data-files declare the libraries, catalog marker, and templates.
- The current canonical planner, `project-discovery` skill, expanded 86-resource
  skill library, project/global starter templates, architecture guidance, and
  task templates are present and package-declared. Generic skill composition is
  explicit and typed; it is not inferred from free-form text. The
  repository-root `.opencode/` directory is ignored local harness output, not a
  canonical source, and may contain local materializations.
- The canonical agent registry and portable resources include delegated
  `planner`/`adopter`, user-facing `architect`, `feasibility-tester` (renamed
  from `concept-tester`; bounded single-hypothesis disposable experiments
  only, never production implementation), `solution-explorer` (solution
  alternatives A/B/C under criteria fixed before testing, equal inputs/budget),
  and `screen-explorer` (rendered screen alternatives A/B on identical
  content/viewports, recommendation labeled exploratory), user-facing
  `vibe-coder` (small bounded express implementation with the
  `express_implementation` permission profile), and delegated
  implementation roles including `database-specialist` and the production-only
  `design-specialist` (tokens, assets, and annotated specs/states for
  `frontend-developer`; visual exploration lives with `screen-explorer` /
  `visual-exploration`), the independent reviewer pair, the 13 specific
  read-only governance gates (`http-api-reviewer`, `mcp-protocol-reviewer`,
  `dba-reviewer`, `screen-design-reviewer`, `system-design-reviewer`,
  `qa-regression-reviewer`, `auth-and-secrets-reviewer`, `cli-reviewer`,
  `performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`,
  `filesystem-reviewer`, and retained broad `security-reviewer`), and the
  context-writing `context-reviewer`.
  `catalog-curator` is removed; no data or Big Data reviewer is registered.
  The canonical materializer derives native exposure from the registry:
  `architect`, `feasibility-tester`, `solution-explorer`, `screen-explorer`, and
  `vibe-coder` are user-facing primaries, while delegated and governance roles
  remain subagents. `implement_stack` has an explicit common base of
  `architect`, `vibe-coder`, `reviewer`, `reviewer-2`, `context-reviewer`,
  `feasibility-tester`, `solution-explorer`, `system-design-reviewer`, and
  `security-reviewer`; explicit component agents are appended without
  language-based inference. A selected `storage` category adds
  `dba-reviewer`; a selected `frontend_technology` category adds
  `screen-explorer` and `screen-design-reviewer`. `harpia dev setup` uses its
  approved 14-agent pack rather than the full optional-gate palette:
  `architect`, `vibe-coder`, `backend-developer`, `reviewer`, `reviewer-2`,
  `context-reviewer`, `feasibility-tester`, `solution-explorer`,
  `system-design-reviewer`, `security-reviewer`, `mcp-protocol-reviewer`,
  `cli-reviewer`, `filesystem-reviewer`, and `qa-regression-reviewer`.
  Agent instructions remain harness-neutral;
  typed permission plans are the authority, while native
  harness enforcement and the broader agent workflow remain incomplete.
  `database-specialist` remains a delegated implementation role with the
  `implementation` profile (now also binding `schema-migrations` and
  `transactions-and-concurrency`); `dba-reviewer` is a separate read-only gate.
  Backend/frontend developers carry explicit required-inspection and
  contract/failure focus; frontend treats explorer/design artifacts as named
  inputs with accessibility/responsive/visual-evidence duties.
  The `reviewer` and `reviewer-2` identities each bind `project-governance` and
  `review-contract`; `context-reviewer` binds `project-governance`,
  `context-review`, and `context-maintenance`.
  With no model sources, initialization creates no project agent declarations.
  Interactive initialization still asks for project-local models when no global
  model suggestions exist; non-interactive callers may supply an explicit empty
  declaration list.
 - The working tree adds instance-bound MCP/engine `list_agents` discovery and
  additive `materialize_agent` writes. Discovery reports registry metadata and
  compares project inventory, all resolved required native skill package files,
  and renderer-owned native agent bytes for the project-selected harness. Both
  operations resolve that harness from project metadata through the shared
  `selected_project_harness` contract, which raises `ValueError` when the
  project does not select exactly one harness (`materialize_agent` fails
  before any write); global configuration remains the source only for
  `harness.model_preferences`. planner/adopter definitions use their dedicated
  primary renderers.
  `materialize_agent` preserves existing agent and skill targets, verifies
  existing skill artifacts before and after its bounded write, writes only
  missing registered artifacts and inventory, and returns a
  harness-restart/`architect` handoff. Planner, adopter, and
  `project-discovery` guidance performs discovery after stack materialization,
  proposes optional additions, and requires fresh explicit operator
  confirmation immediately before each optional write. The operation does not
  imply harness reload or launchability.
 - The corrective materialization state is complete for the two accepted
   findings `SYS-CORR-SELECTIVE-001` and `REV2-CORR-STACK-SKILL-001` from the
   preceding cycle. The shared
   `bounded_materialization_scopes` projection gives `vibe-coder` bounded task
   and component write paths in additive `materialize_agent`, developer-pack,
   and `implement_stack` materialization, and in directory-bound discovery;
   systemic denies remain effective. `implement_stack` verifies every existing
   required skill package artifact against canonical package bytes before its
   bounded transaction commits `agent_inventory`. Existing targets must be
   regular no-follow files with exact bytes; drifted, incomplete, missing-when-
   required, symlinked, special, or otherwise unsafe targets fail closed, while
   missing planned targets may be created. Existing operator-owned conflicting
   files remain preserved, and repeatable canonical materialization remains
   idempotent. The focused corrective command completed with 196 passed tests;
   the architect-owned complete suite completed with 1814 passed tests and two
   FastMCP deprecation warnings. Review evidence remains limited: the resolved
   `reviewer` model was unavailable, clean participants persisted no reports
   because empty batches are rejected, and live concurrency, power-loss,
   TOCTOU, and harness-reload behavior were not tested. These limitations do
   not reopen the two corrected findings or establish guarantees beyond the
   verified bounded paths.- The selected onboarding agent calls `context-reviewer` after a successful
  future `implement_stack` operation, then requests an independent read-only
  review from the materialized `architect`. Reviewer/gate instructions require
  one complete participant batch submission through `harpia_review_findings`
  (never direct report writes or peer-report reads before the initial
  submission); the architect consumes `resume_findings` front matter, reads
  bodies on demand, presents System One disposition/triage separately from
  severity, and calls write-free advisory `harpia_review_findings` after
  consolidation and before operator disposition. Those submission/resume
  operations are engine/MCP-implemented; reviewer/gate permission narrowing
  remains card 008 and is not claimed by the instructions. `implement_stack`
  always selects and materializes the canonical agents alongside their skills.
  The MCP `implement_stack` tool is implemented; the post-materialization
  context-review step remains an agent contract rather than automatically
  orchestrated MCP steps. Native harness artifacts do not guarantee runtime
  enforcement of the semantic adopter permission profile.

- Canonical planner materialization is implemented under
  `src/harpia/agents/materialization.py`; the obsolete planner package and
  confirmed-unreferenced placeholder modules are absent, while `scaffolding`
  remains the bounded file-application boundary. Accepted documentation and
  consolidation residuals for this boundary are recorded in `decisions.md` and
  the active task; they are not runtime behavior changes.
- The declarative catalog at `catalog/stacks/` is schema-version-2 flat YAML
  validated by strict typed models and cross-resource reference checks. In
  `technologies.yml` carries 29 shallow entities
  (`id`, `category`, `label`, `aliases`, plus
  `data_category` only on `storage`: 9 languages including `kotlin`,
  `typescript`, `go` (alias `golang`), and `rust` (no aliases),
  9 frameworks including `ktor`, `fastapi`, and `axum` (with one
  canonical shared `spring-boot` entity), the
  selectable `nodejs` runtime, 5 frontend technologies including
  `angular` and `vue`, and 5 storage technologies including
  `redis`) and 12 relations (11 `implemented_under` framework→language
  edges — `spring-boot -> java`, `spring-boot -> kotlin`,
  `ktor -> kotlin`, `express -> javascript`, `express -> typescript`,
  `fastapi -> python`, and `axum -> rust` among them — and one `runs_on`
  `javascript -> nodejs` edge; there is
  no `typescript -> nodejs` edge, which preserves `node -> javascript`).
  There are no sentinel, data-model, substrate-runtime, rendering-mode,
  `supported_roles`, or `server_rendering`
  entities/fields, and no `skill_references` (the canonical
  technology-to-skill link is the skill-side `applies_to` in the skills
  registry). `questions.yml` (schema version 2, file order governs) has
  no `primary_database_model` or rendering-mode question, and
  closed category-based `options_source` values. The loader fails closed on
  duplicate entity IDs, alias-hygiene violations, unknown or wrong-category
  relation endpoints, duplicate relation triples, frameworks with zero
  `implemented_under` relations, runtimes with zero incoming `runs_on`
  relations, unknown/empty question options sources, and questions setting
  both `options_source` and `choices`. Both catalog roots require the
  exact integer `schema_version` `2` (`2.0`, `"2"`, and `true` are
  rejected). It builds loader-private adjacency during validation (no
  public graph type) and exposes only `entities_by_category` and
  outgoing/incoming entity helpers; those helpers rebuild the adjacency
  per call and fail closed with `CatalogValidationError` on an unknown
  relation endpoint (as on a hand-built/unvalidated catalog) instead of
  yielding partial neighbors. Category constants live once in
  `catalog/models.py`; `engine/requests.py` imports/re-exports the
  four-value public facade. The dead `ENTITY_CATEGORIES`,
  `RELATION_TYPES`, `TechnologyCategory`, and
  `TechnologySupportCategory` aliases and the loader's
  `COMPATIBILITY_CATEGORIES` re-export are deleted; the canonical
  `CompatibilityCategory`/`COMPATIBILITY_CATEGORIES` remain.
- `list_stack_catalog` is a no-argument MCP catalog projection with exactly
  four facade categories `language`, `framework`, `storage`, and
  `frontend_technology`. Each entry exposes only string `id`
  and `label` fields, in entity file order. Its explicit output schema
  and the `check_stack_compatibility` output schema are closed at every object
  level, including the compatibility result's nullable fields and string-array
  `available_ids`.
- `check_stack_compatibility` is a read-only, project-independent lookup for one
  non-blank name in exactly `language`, `framework`, `storage`, or
  `frontend_technology`. Catalog IDs and curated aliases are matched case-insensitively
  after punctuation and spacing are removed; unknown or ambiguous names return a
  deterministic unsupported result. `kotlin`, `ktor`, `spring` (for
  `spring-boot`), `angular`, `go` (alias `golang`), `fastapi`, `vue`,
  `rust`, and `axum`
  resolve by ID/alias, and the `ts` alias resolves to `typescript`.
  Language resolution also matches the
  ID/aliases of runtimes reachable via `runs_on`, so Node aliases (`node`,
  `nodejs`, `NodeJs`, `node.js`) resolve to canonical ID `javascript`
  (preserved by the absence of a `typescript -> nodejs` edge); substrate
  names (`jvm`, `java virtual machine`, `dotnet`, `cpython`,
  `php-runtime`, `php interpreter`), `angularjs`, sentinel names, and
  rendering-mode names in `frontend_technology` are unsupported. `redis`
  is supported in the storage category. The MCP validation middleware applies
  its category-enumerating message for `check_stack_compatibility` only
  when the failure concerns `category`; a missing/wrongly-typed `name`
  or unexpected arguments receive the generic sanitized message with no
  category attribution and no echoed values. The lookup does not inspect project identity,
  policy, versions, or complete technology combinations.
- System One decision support uses the configured provider's endpoint/model/
  timeout values, typed `choice`/`score`/`noul` responses, and a sequential
  executor that sends the original description plus structured prior answers.
  It preserves typed evidence and does not invent confidence thresholds or
  choose a complete stack.
- Ollaya and Jev provider clients own bounded retries: at most three total
  attempts, retrying only explicit `httpx.ConnectError`/`httpx.ConnectTimeout`
  pre-transmission failures and HTTP 408, 429, or 5xx responses. Read timeouts,
  write timeouts, generic timeouts, broad `OSError` failures, and unclassified
  write failures are terminal. Valid `Retry-After` delays are capped at five
  seconds per wait; the fallback waits are 0.5 seconds and then 1 second.
  The accepted low `T008-RETRY-002` residual remains: malformed Unicode numeric
  `Retry-After` values such as `"²"` are not corrected to the fallback path.
  Existing valid configuration timeout values are preserved during
  re-finalization; newly generated configuration uses 120 seconds for Ollaya
  requests and 30 seconds for Jev requests, with a 5-second connection timeout.
- `decide_stack` is a read-only, project-independent engine use case and MCP
  tool accepting only `description` — no `directory`, local instance,
  registration, or registry check. Over the graph it scores languages by
  category, frameworks via the incoming `implemented_under` edges of each
  scored language, frontend technologies by category, and storage
  technologies by scoring. Its typed
  result fields are `backend_languages`, `backend_frameworks`,
  `frontend_technologies`, `storage_technologies`, `evidence`, `missing_information`, and
  `next_questions` — there are no `data_models`, `assumptions`, or
  `selection_kind` fields — and it preserves unresolved information,
  performs no writes, and carries no project origin/instance. MCP
  `implement_stack` likewise has no `primary_database_model` input.
- MCP exposes `search_skills` and `load_skill` for contextual skills through
  typed `SearchSkillsRequest`/`LoadSkillRequest` dispatch to shared engine use
  cases. Search is case-insensitive, matches any supplied keyword against the
  description, and returns only `id`, `name`, and `description`; absent keywords
  list all contextual skills. Loading requires a canonical contextual skill ID
  and returns `id`, `name`, `description`, `classification`, `activations`, and
  the full body. Both tools publish closed output schemas. The MCP routing test
  replaces the dispatched use cases with stubs, so the real use-case bodies are
  not covered end-to-end by that test; loader behavior is tested separately.
- MCP `harpia_review_findings` has two modes over one engine use case. Advisory
  mode (no `participant_id`) is the pre-existing write-free analyzer: flexible
  agent-authored records with recognized ID/content/reference aliases and
  preserved JSON-safe extras, one result per input position (missing IDs
  `null`; malformed records sanitized per-position), empty/all-malformed inputs
  returning before resolution, and — for at least one valid finding — exact
  local-instance resolution, that root's current-task context, and sequential
  five-dimension System One analysis. Participant mode (declared
  `participant_id`, validated against the canonical agent registry as declared
  identity, never authentication) requires one complete batch per finding:
  unique already-normalized `id`, non-negative unique `position`, valid
  `level`, non-blank `summary`/`cause`/`impact`/`evidence`/
  `violated_criterion`/`detail`/`potential_solution`, and at least one
  reference. Validation is all-or-nothing, sanitized to position/field, before
  decider construction/calls or writes; the exact resolved instance's strict
  version-2 signed header (the same definition `resume_findings` uses) derives
  `task_id`. Harpia analyzes through the same five dimensions, then persists
  exactly one Markdown report per participant through the bounded writer at
  `.harpia/tasks/findings/<task_id>/<participant_id>.md` under the resolved
  root (symlinked chain/target refused) and returns a compact receipt
  (`mode: participant`, outcome `created|identical`, identity, `report_path`,
  `submission_sha256`, finding count, aggregate status). There is no session
  or expected-participant registry: report files present are the evidence.
  `submission_sha256` is the canonical hash of the normalized submission bound
  to `(family_id, instance_id, task_id, participant_id)`; an identical retry
  returns the existing receipt without rewrite or reanalysis, and a divergent
  resubmission is rejected without overwriting (first-submission-wins).
  Provider-unavailable or ambiguous analysis still persists the report with
  `human_review_required` diagnostics. Neither mode enables automatic
  correction or promotion, substitutes a sibling instance, or accepts a
  caller-supplied path/task id. Compact context is used first in both modes:
  the decision state contains the objective, scope summary, acceptance criteria,
  and optional bullet-only included/excluded scope aggregates; the complete
  task body is never sent to the decider. Structured finding/context budgets
  are checked before serialization, with distinct `finding_budget_exceeded`
  and `context_budget_exceeded` diagnostics and no provider call on overflow.
  Confidence uses at least two valid probabilities per dimension. An
  `alert_detected` result requires two confident alert dimensions at dominant
  probability `>=0.65` and margin `>=0.15`, or one strong alert dimension at
  `>=0.85` and margin `>=0.30`. `no_suspicion_detected` requires at least four
  confident benign dimensions at `>=0.55` and margin `>=0.10`, without a
  confident adverse non-alert dimension; all other outcomes require human
  review. Batch aggregation gives `alert_detected` precedence over human
  review, which takes precedence over no suspicion. The closed MCP output
  schema discriminates `mode` (`anyOf` branches: advisory requires its full
  payload fields, participant its non-null receipt fields).
  The advisory result keeps nullable IDs, positions, references, alerts,
  dimensions, diagnostics, model metadata, and explicit false automatic-action
  flags. Expected decider failures are classified through provider-neutral
  categories (`transport`, `malformed_response`, `model_mismatch`,
  `state_truncated`, `authentication`, `unknown_model`, `invalid_request`,
  `rate_limited`); existing diagnostics remain `decider_unavailable`,
  `ollaya_state_truncated`, `ollaya_model_mismatch`,
  `ollaya_transport_failure`, `ollaya_malformed_response`, and
  `review_decision_unavailable`, with the safe latter fallback for unknown
  failures and no exception details exposed.
- Participant reports (`src/harpia/tasks/review_report.py`) carry deterministic
  YAML front matter — server-derived `participant_id`, `task_id`, `family_id`,
  `instance_id`, `submission_sha256`, and level-descending (tie-break position)
  summarized entries (`id`, `level`, `position`, `summary`, `cause`, `impact`,
  `potential_solution`, `references`, compact `system_one_review`) copied
  field-by-field from the payload, never prose-summarized by Harpia — followed
  by the complete detailed body (evidence, criterion, detail, references, and
  grouped per-finding System One evidence). The compact `system_one_review`
  preserves raw `status` (`no_suspicion_detected`/`alert_detected`/
  `human_review_required`), `alerts`, and `diagnostics`, and derives exactly
  one `disposition` (`consistent`/`flagged`/`human_review_required`) plus
  `triage` tags from alert types only (`possibly_excessive` for
  `OVERENGINEERING_CANDIDATE`/`DEFENSIVE_ONLY_CANDIDATE`/
  `SOLUTION_SCOPE_EXPANSION`; `needs_attention` for
  `EVIDENCE_INCONSISTENCY`/`SCOPE_CLAIM_INCONSISTENCY`/
  `REACHABILITY_CONFLICT`/`CRITERION_MISMATCH`). No accept/mandatory decision
  is recorded; severity stays the declared `level` and obligation stays the
  operator's disposition.
- MCP `resume_findings(directory)` is a new read-only engine operation scoped
  to the exact resolved instance and its strict signed current task (no
  sibling-instance aggregation). `src/harpia/tasks/review_report.py` reads
  only front-matter bytes until the closing delimiter (binary read, so an
  invalid-UTF-8 body cannot block resume) and fails closed on non-canonical
  front matter (closed alert vocabulary, status/alert/disposition/triage
  coherence, unique ids/positions, trimmed non-blank texts, stripped/deduped
  references, non-blank diagnostics). Alert reports may carry only the
  explicitly informational budget diagnostics; malformed-response diagnostics
  remain subject to the parser's coherence checks. It returns `task_id` and resolved
  identity plus each participant actually present (participant-major order)
  with `report_path`, `submission_sha256`, and level-ordered front-matter
  findings including compact `system_one_review`; it writes nothing, never
  parses bodies, and never claims expected or missing participants. The
  architect reads full bodies on demand through the returned paths.
- MCP `promote_task` is an implemented instance-bound engine operation over
  a typed `PromoteTaskRequest` (declared finalization `status`,
  `result_summary`, `verification_summary`, optional `replacement_task`,
  and an optional validated `task_id` lookup key; never a caller-supplied
  path). The engine use case
  (`src/harpia/engine/use_cases/promote_task.py`) delegates to the narrow
  move owner `src/harpia/tasks/promotion.py`, which reads only the exact
  resolved instance's signed `current.md` and findings bundle and writes
  only `.harpia/tasks/past/<header-date>-<task_id>.md` (finalized header
  plus verbatim body, signed identity preserved) and
  `.harpia/tasks/past/findings/<task_id>/`; sources are removed only after
  verified copies exist. Declared `status` is restricted to `promoted` or
  `deprecated` (`deprecated` requires `replacement_task`); the archive
  date is the signed header date. The tool validates no participants (no
  session/expected registry exists; any bundle present is archived as
  present, an absent/empty bundle is valid, and the receipt participant
  echo is present-only and informational) and interacts with the central
  coordination index in no way (identity-only schema unchanged).
  Identical destinations return `identical` without rewrite, divergent
  collisions are rejected without overwriting, and partial failures
  report surviving paths/resumable state in the typed result. After
  success, a repeat call with the optional validated `task_id` strictly
  verifies the archived header under `past/` and returns the existing
  receipt with zero writes. The MCP adapter publishes a closed output
  schema; `libraries/agents/architect.md` carries the promotion flow and
  failure playbook. This behavior is covered by
  `tests/test_task_archive.py` and `tests/test_mcp_promote_task.py`; the
  architect-recorded complete suite for the frozen tree was
  `.venv/bin/python -m pytest -q` exit 0, 1283 passed.
- MCP `search_past_tasks(directory, question, keywords, limit=10, offset=0)`
  is an implemented read-only, instance-bound engine operation. It resolves
  the exact local instance (no family/sibling expansion, no coordination-index
  read, and no signed current task required) and delegates the scan to the
  read owner `src/harpia/tasks/past_search.py`: pure-Python, non-recursive
  keyword search over only the direct `.md` children of that instance's
  `.harpia/tasks/past/` in name order (`past/findings/` and nested files are
  excluded by construction; no shell/grep is used). Only strict version-2
  parseable archives are eligible — legacy, BOM-prefixed, malformed,
  symlinked, non-regular, or unreadable files are skipped and counted in
  `skipped_count`, with no retrocompatibility; an absent `past/` yields an
  explicit empty result, while an existing unsafe `past` chain (symlinked or
  non-directory component) fails closed with a sanitized error. Keywords are
  required (non-empty, non-blank, normalized by strip+casefold with
  order-preserving dedupe) and `question` must be non-blank; `limit` is a true
  int in 1..50 and `offset` a true int >= 0, validated before any scan or
  decider call. Retrieval is full-text locally in two phases — a lowered-bytes
  presence phase, then exact casefolded occurrence counting on matched files
  only — with tiers `header_keywords` (keyword in a header `keywords` entry),
  `header` (keyword in raw header text), then `body` (body only), and
  deterministic evaluation order of tier asc, distinct matched keywords desc,
  total occurrences desc, header date desc, `task_id` asc, archive path asc.
  The engine use case (`src/harpia/engine/use_cases/search_past_tasks.py`,
  dispatched with an optional `DecisionService`) evaluates at most the first
  200 candidates in that order (`truncated_evaluated` disclosed when matches
  exceed the window) in decider lots of 20 through the existing
  `answer_many` boundary, one keyed `relevant`/`unclear`/`irrelevant`
  question per candidate against the stripped standalone question; only
  compact header metadata is sent, labelled untrusted data, never body text.
  Answers are strictly validated (exact key set, valid choices, finite
  probabilities containing `relevant`); any service-creation, decider,
  malformed, or incomplete failure degrades the whole window to deterministic
  keyword order labelled `decider_unavailable` with null relevance fields and
  no semantic claim. In decider mode only `relevant` candidates are returned,
  ordered tier asc, relevance probability desc, then the deterministic
  tie-breaks; pagination slices the ordered set at `[offset:offset+limit]`
  and re-evaluates statelessly on every call. The result carries resolved
  identity, `scope_applied: "instance"`, diagnostics, per-keyword
  `keyword_match_counts`, scanned/skipped/matched/evaluated/relevant/returned
  counts, `truncated_evaluated`, `has_more`/`next_offset`, and per-hit header
  fields with `match_tier`, `matched_keywords`, `total_occurrences`,
  `rank_mode` (`decider`|`keyword`), and relevance fields. The thin MCP
  adapter publishes a closed output schema and sanitizes errors as
  `ToolError`s; `libraries/agents/architect.md` carries conditional,
  deliberate, non-routine architect guidance for its use outside the
  canonical cycle, and its Command recognition table names
  `search_past_tasks` among the MCP operations that row triggers. Covered
  by `tests/test_search_past_tasks.py` and
  `tests/test_mcp_search_past_tasks.py`; the architect-recorded evidence for
  this tree's post-port freeze is a 163-test perimeter subset pass and the
  complete suite `.venv/bin/python -m pytest -q` exit 0, 1444 passed.
- MCP exposes `harpia_status`, a thin project-independent `decide_stack` tool
  accepting only `description`, a thin argument-free `list_stack_catalog`
  tool, and a thin `check_stack_compatibility` tool accepting only `category`
  and `name`. The catalog listing projects the five supported categories; the
  compatibility lookup is project-independent, translates to the shared engine
  request, sanitizes expected failures, and returns the catalog support result
  without complete compatibility approval or implementation behavior. The
  instance-bound `sign_task` tool accepts `directory`, compact task-signature
  metadata, and an `overwrite` boolean (default false; declared operator
  consent relayed by the caller, not authenticated identity) and creates the
  exact resolved instance's `.harpia/tasks/current.md` containing only the
  serialized signed header through the bounded writer; it never accepts a task
  body. Its state machine is: absent ⇒ create; regular file with ≤5 lines ⇒
  replace as empty without the flag; byte-identical generated content ⇒
  identical receipt with no rewrite; >5 lines and not identical ⇒ refuse with
  zero writes unless `overwrite=true`, in which case the predecessor is
  archived verbatim in the same bounded-writer transaction at
  `.harpia/tasks/past/<date>-<token>.md` (an existing archive path aborts the
  whole transaction) and then replaced; non-regular, symlinked, unreadable,
  or non-UTF-8 targets (including unsafe directory-chain components) are
  refused always. Predecessor archive identity parses YAML `date`/`datetime`
  dates (validated calendar dates) and strips a leading BOM for identity
  parsing only (archived content stays verbatim); unsafe or overlong parsed
  ids fall back to a bounded `unknown-<sha256-12>` token used for both the
  archive name and receipt `previous_task_id`, while safe parsed ids are
  unchanged and the filename date falls back to the generation date. The
  receipt (`SignTaskResult`) carries `task_id`, `header`, `path`,
  `family_id`/`instance_id`/`resolved_root`, `outcome`
  (`created`/`identical`/`replaced_empty`/`overwritten`), `header_sha256`,
  coordination state/diagnostic, and on overwrite `previous_task_id`,
  `previous_header_sha256`, and `archived_path`. The architect contract
  mirrors classification/consent/append under the tool's authoritative
  re-classification (never writes `current.md` itself; narrow recorded
  `operator-bypass` only when the tool was attempted and failed/unavailable
  under explicit operator authorization) — see `decisions.md`. MCP also
  exposes `select_gates`, which resolves solely through
  `resolve_local_instance` before the canonical registry or decider is
  consulted (invalid nearest marker fails there; central registration not
  required), reads and validates the current task's version-2 YAML header
  from the resolved instance root, keeps caller-supplied gate IDs validated
  against the canonical registry, discloses `family_id`/`instance_id`/
  `resolved_root` on both selected and pending results, then asks the
  configured System One provider to classify supplied registered optional
  gates using enriched
  per-gate scope/guardrail questions (data in the use case, derived from the
  canonical gate descriptions because `AgentEntry` carries no description).
  Canonical gate IDs and registry roles are the specific-13 palette
  (`http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`,
  `screen-design-reviewer`, `system-design-reviewer`, `qa-regression-reviewer`,
  `auth-and-secrets-reviewer`, `cli-reviewer`, `performance-reviewer`,
  `concurrency-reviewer`, `observability-reviewer`, `filesystem-reviewer`,
  retained broad `security-reviewer`); question labels/scopes use the
  stage 5–7 tested wordings (neutral suffix; D-pruned scopes for
  observability/concurrency/filesystem; broad current security scope). No
  api-contracts or docs gate exists. New participant submissions validate only
  these canonical IDs; `resume_findings` still resumes legacy participant
  reports stored under retired IDs.
  Decision state is the header plus, when available, at most 4096 characters
  from the fixed `.harpia/context/objectives.md` (separator-guarded so the
  excerpt never fuses with the closing `---`); missing, empty, unreadable,
  invalid, symlinked (including loops), or non-regular objectives fall back
  to header-only state and never fail or pend selection. Only that fixed file
  is read; the task body is never sent and there is no redaction of the
  objectives content itself. Definite `yes` gates are suggested, `no` gates
  are omitted, and `unclear` gates are included in the suggested set.
  Launch follows the architect contract's two-gate rule: at most two
  suggested gates (`yes`, plus `unclear` when present) launch without
  another confirmation; more than two stop for the operator to choose
  launching all or a subset, without ranking or recommending any subset.
  Provider and setup failures return a manual-pending result. An
  empty available-gate list is a valid empty selection. Mixed valid and
  invalid gate IDs are still filtered rather than rejected, so a valid ID can
  reach the configured provider alongside an invalid one.
- MCP `resolve_reviewer_models(directory)` is an implemented read-only,
  instance-bound engine operation (`ResolveReviewerModelsRequest` →
  `resolve_reviewer_models` use case) that resolves the exact local instance,
selects the harness persisted by the exact project, and returns the ordered
reviewer/reviewer-2 pair with per-slot
  source (`project`/`installation`/`none`), distinct/shared/none semantics,
  and per-slot materialized status (`matched`/`drifted`/`model_absent`/`absent`/
  `unparseable`; a parseable model-less native file while a live model exists
  reports `model_absent` as decoupled evidence, not drift, and
  `materialized_drift` is true only for a present-but-different model).
  Precedence is positional and single-source: project
  declarations for that harness win outright (1st → `reviewer`, 2nd →
  `reviewer-2`; more than two project models fail), installation
  `harness.model_preferences` sliced to at most two apply only when the
  project declares none, one model is shared by both reviewers, and no
  source yields explicit none in both slots. The same shared resolver
  (`agents.reviewer_models.resolve_reviewer_model_assignment`) backs native
  materialization, so materialization and live resolution cannot diverge;
  materialized `model:` fields are generated evidence only. A malformed YAML
  closing delimiter (`---junk`) can be falsely matched in drift parsing; the
  operator accepted this residual (`R2-RESOLVER-001`, not fixed; see
  `decisions.md`) — live resolution is unaffected because models come from
  config, not materialized files. The tool writes nothing and launches no
  reviewer. The canonical architect contract (`libraries/agents/architect.md`)
  requires resolving via this MCP function before launching the pair in a new
  session, passing each model explicitly, recording requested vs. attested
  (unattested where the harness returns no metadata; no cross-family claim
  from launch parameters alone), reusing the resolution within the same
  session, launching with the harness default call on none semantics, and
  disclosing/relaunching or recording as missing a reviewer session that
  cannot complete its MCP submission.
- Task-signature metadata is typed and deterministic in the pure
  `tasks.signing` core (`sign_task` normalization/serialization and
  `finalize_task` completion metadata preserve task identity); the engine
  `sign_task` use case reuses that core and owns the controlled file creation
  above, while `finalize_task` remains non-writing. Explicit keywords are
  limited to 15 normalized values of at most 64 characters each; fallback
  keywords are deduplicated and limited to 15; serialized YAML front matter is
  rejected above 4096 UTF-8 bytes. Version-2 headers omit the unused
  `corrective_loop_subject` field. Task templates provide a structured
  lifecycle-event block for corrective cycles and operator bypasses; neither
  the pure core nor the writing use case validates or structurally indexes
  these body events. `search_past_tasks` keyword-searches archived bodies
  locally as plain text but does not structurally index lifecycle events.
- The current finding-review correction has focused evidence from
  `uv run pytest tests/test_review_findings.py tests/test_mcp_review_findings.py -q`
  (60 passed), plus `git diff --check` before the authorized formatting
  correction. `uv run mypy` passed with no issues in 128 source files and
  `uv run ruff check .` passed after that correction. The architect's single
  `uv run pytest -q` run passed 1763 tests before the one-line test formatting
  correction; the operator explicitly accepted the missing post-correction
  full-suite rerun, so that historical result is not current evidence.
  Verification uses deterministic synthetic/fake boundaries only; no live
  provider call or external MCP interoperability run was performed.
- The gate-selection/objectives and reviewer-model corrections, including
  the CORR-002 `C-01` fix, and the instance derivation-graph/reconciliation
  waves on the merged tree are architect-verified by 1138 passed full-suite
  tests (merged tree, 2026-12-10), with Ruff, mypy, and `git diff --check`
  clean in the task record. CORR-002 reviews: `reviewer` Approve,
  `reviewer-2` Accept, `qa-engineer` (ID registered at that time) PASS; finding analysis was
  `human_review_required` / unavailable (`review_context_unavailable`),
  recorded in the task as unavailable advisory evidence, not a clearance.
  Verification was deterministic with synthetic/fake boundaries only; no live
  provider or native-harness runtime verification was performed. Focused
  coverage includes the 4096-char cap and fallback matrix (including symlink
  loops), the separator guard, harness-filtered snapshot precedence/fallback,
  dev-setup/stack reviewer-model matrices, and the Git-free
  `test_instance_reconciliation.py` / `test_cli_reconcile.py` matrices.

- Generic Git worktree creation is available through the typed shared engine use case, CLI `worktree` command, and MCP `create_worktree` tool. It supports explicit new-branch or existing-local-branch modes, validates the source and destination, and requires CLI confirmation of the resolved target; MCP requires the caller to supply the explicit confirmed target but cannot verify out-of-band confirmation. Explicit Harpia preparation (`recreate` or `copy`; CLI `--prepare`, MCP one optional `preparation` parameter with compact receipt) resolves the source instance server-side from the Git source root before Git side effects and requires exactly one source harness (`harnesses[0]`); callers supply no identity, harness, inventory, or index parameters. Preparation mints derived identity via `create_project_identity` (same `family_id`, new `instance_id` and `created_at`, `derived_from_instance_id` set to the source instance; graph model, no role field) and copies the other source `ProjectConfig` fields. `recreate` renders fresh native artifacts from canonical sources for the source `agent_inventory`; `copy` copies only planner-recognized native artifacts, never the source `.harpia/project.yml`, skipping and reporting missing recognized paths and failing before writes on unsafe recognized source entries. A tracked destination marker still fails explicit preparation before any preparation write.

  The default preparation mode remains generic for plain Git sources but
  automatically opts into derived identity and native-harness inheritance when
  local-instance resolution finds a valid Harpia project with exactly one
  supported persisted harness. The automatic path replaces a Git-materialized
  destination `.harpia/project.yml` with a newly derived identity; each
  configured native root is handled independently, present roots are preserved
  without inspection, and absent parent roots are copied through the bounded
  writer. Existing destination metadata is snapshotted through a no-follow,
  nonblocking regular-file reader before replacement. Nested Git sources do not
  inherit an ancestor project in the automatic path because the resolved
  instance directory must equal the Git source root. Valid multiple or
  unsupported source harness declarations fail before Git side effects.
  Remaining limitations are that symlinked source metadata can still redirect
  automatic inheritance to an external identity/harness, an invalid
  zero-harness marker combined with a project policy can fall back to generic
  creation, and `preparation: copy` can remain in the receipt when no harness
  bytes were copied. The shared reader accepts `..` components, but its current
  caller supplies a fixed marker path. The operator rejected the source-marker
  and `..` observations as excessive defensive development for currently
  reachable flows; they remain disclosed residual observations, not fixes.
  Failures after Git creation roll back only preparation artifacts and report
  the surviving worktree and branch. Coordination registration is best-effort
  after the local preparation commit (`registered|pending|unavailable` plus
  diagnostic) and never rolls back local artifacts. Git subprocesses use argv
  with an explicit repository directory, remove a named set of
  repository/discovery environment variables, disable hooks for the operation,
  and use `DEVNULL` stdin. Git configuration injection variables remain a
  documented Low residual, and destination path check/create is not atomic.
- The lifecycle-prerequisite corrective implementation added the architect
  permission floor, root-granular supported-harness inheritance, destination
  metadata snapshot boundary, and cross-harness regression coverage. Its final
  evidence is 172 focused tests passed, focused Ruff passed, `git diff --check`
  passed, and the architect-owned complete suite recorded `2041 passed` with
  two existing FastMCP deprecation warnings. Implementation triage was
  unavailable and was not treated as evidence. The operator rejected the
  source-marker symlink and reader-`..` observations as excessive defensive
  development for currently reachable flows, while the invalid-harness
  fallback, comment wording, and preparation disclosure observations remain
  disclosed residuals. Promotion was approved with these residuals; no
  promotion operation is claimed here.
- Tests cover CLI version/init/uninstall isolation, direct Typer policy-summary
  presentation and pre-write rejection, MCP status and `decide_stack`, project
  policy, project registry and reusable writer rollback, configuration and resource
  lookup, Ollaya, Jev, and no-decider onboarding, installer staging/continuation
  and isolated lifecycle behavior, launcher conflicts and migration, supported
  harness adapters, OpenCode JSONC fixtures, registration rollback, and
  disposable uninstall behavior, focused support-lookup regressions,
  reviewer/governance-resource contracts, skill loading, composition,
  `applies_to` approved-plan parity, whole-package materialization,
  packaging, task-signature/MCP-signing behavior,
  gate-selection/MCP gate-selection behavior (`test_gate_selection.py` and
  `test_mcp_gate_selection.py`), and Git-free instance reconciliation /
  reconcile CLI behavior (`test_instance_reconciliation.py` and
  `test_cli_reconcile.py`), and prepared-worktree creation
  (`test_worktree_preparation.py`). The canonical agent-governance materialization
  verification recorded 101 focused tests and 626 full-suite tests, with Ruff,
  mypy for 80 source files, and `git diff --check` passing. No live Ollaya/MCP
  interoperability, native harness CLI, runtime permission enforcement, or
  context-handoff run was performed. The operator separately authorized
  governance-documentation alignment; MCP engine behavior remains unchanged.
  Accepted task residuals include the tautological workflow-contract test,
  stale degradation wording, incomplete Codex/Claude mode-absence coverage,
  and archival/context wording observations; MCP workflow/template findings
  remain outside the narrowed materialization scope.
  The Jev runtime-provider cycle added deterministic adapter/configuration and
  factory coverage: 119 focused tests and 720 full-suite tests passed, with
  Ruff, mypy, and `git diff --check` passing. No live Jev/Ollaya request,
  real credential, or external provider program was used.
  Jev installer tests use synthetic credentials, mocked HTTP, and fake local
  file-store and staging boundaries. They exercise explicit selection,
  readiness before storage, config and continuation serialization, and
  credential retention on simulated staging failure. They do not execute Jev
  through real staging, promotion, registration, or uninstall.
  The promoted file-secret correction removed the `keyring` dependency,
  moved durable credentials outside the disposable managed root, added
  protected-path and ownership checks, deferred credential publication through
  the staging lifecycle, and recorded 773 passing full-suite tests with no
  warnings. Verification used synthetic files and credentials; no live Jev
  service, WSL interactive flow, real credential, or native harness
  interoperability was exercised.
  The managed-onboarding corrective cycle is verified by 217 focused and
  839 full-suite passing tests with no warnings, Ruff, mypy for 89 source
  files, and `git diff --check` passing; the operator's manual
  `./install.sh --apply` run registered Jev successfully in an interactive
  terminal. The operator accepted the residuals listed under Accepted
  residual risks below for the currently supported interactive scope; they
  are not described as fixed. Tests added or changed by this cycle used
  mocked/synthetic boundaries only; no live provider, real credential,
  network, or native harness interoperability was exercised by automated
  verification.
  The Task 008 corrective cycle added deterministic provider retry and
  timeout-preservation regressions. Its architect verification recorded 133
  corrective-perimeter tests, 751 full-suite tests, Ruff, mypy for 84 source
  files, and `git diff --check` passing. Verification used synthetic/fake
  boundaries only; no live provider, real keyring, external provider program,
  or external harness was used. The accepted low `T008-RETRY-002`
  invalid-`Retry-After` parsing residual remains unchanged.
  The init-onboarding-scope correction freshly verified 78 focused tests and
  650 full-suite tests, with Ruff, mypy, and `git diff --check` passing. The
  operator accepted three non-blocking coverage limitations: adoption inventory
  exclusion is not asserted directly, preservation of pre-existing excluded
  canonical artifacts lacks a focused regression, and Codex/Claude init absence
  is not asserted across every native destination. No live Ollaya call, native
  harness CLI run, or external interoperability check was performed.
  The 2026-12-05 permissive-agent correction
  records 126 focused tests, 573 full-suite tests, Ruff, mypy for 76 source
  files, `git diff --check`, and `opencode debug agents` passing. The subsequent
  init-policy integration records 151 focused tests and 577 full-suite tests,
  with Ruff, mypy, and diff checks passing. Its three axes
  restore systemic secret, credential, installed-core, and system-resource
  guards (including resolved symlink targets), preserve semantic permissions
  with best-effort harness disclosures, and correct overlapping OpenCode Git
  precedence. The operator accepted the native OpenCode secret-pattern
  root-level coverage residual; native runtime enforcement was not exercised.
- The 2026-12-02 installer-staging corrective
  task records fresh results: 29 focused tests, 287 full-suite tests, Ruff,
  mypy (74 source files), and `git diff --check` all passed; `reviewer-2` and
  `qa-engineer` (ID registered at that time) independently reran all five commands with matching results.
  The current resilience task separately records 63 focused resilience tests,
  78 related installer/harness tests, Ruff, mypy for 82 source files, and
  `git diff --check` passing; its full-suite run recorded 537 passed and 2
  excluded fixture failures.

- The managed-environment/OpenCode correction is verified by 30 harness-adapter
  tests, 80 installer-resilience tests, 34 real/lifecycle tests, 15 runtime-
  correction tests, 595 full-suite tests, Ruff, mypy for 77 source files, and
  `git diff --check`. It removes checkout `PYTHONPATH`/`PYTHONHOME` leakage from
  managed package and continuation commands, records package-origin checkpoints,
  retains the OpenCode version gate and dated protocol postcondition, and adds
  structured OpenCode V2 API health parsing. No post-sanitization real
  installation, MCP launch, network query, or live `opencode api mcp.list`
  invocation was performed in the fresh verification;
  pre-cycle live diagnostics established the checkout-import leakage and
  uninstall behavior. Live post-correction OpenCode and launcher
  interoperability therefore remain unverified here.

- Installer lifecycle, MCP runtime, uninstall, and packaging tests use
  fixture-owned `HOME`/XDG roots and temporary source copies where builds need a
  mutable tree; the remaining audited subprocess and path uses are dry-run,
  fake-collaborator, serialized-value, or read-only source-inspection paths. The
  current isolated verification passed 63 resilience tests and 78 related
  installer/harness tests, plus Ruff, mypy for 82 source files, and
  `git diff --check`; the full suite recorded 537 passed and 2 excluded
  fixture failures. The five relevant
  testing skills state a mandatory simulation boundary prohibiting real
  developer/user home, configuration, installation, or arbitrary repository
  state as fixtures, targets, or expected mutable state. The accepted wording
  ambiguity about expected state/test data remains unresolved; see
  `decisions.md`.

- Shared application logging is implemented in `src/harpia/logging.py`: DEBUG
  rotating managed-root logs, configurable stderr level, descriptor-relative
  no-follow path handling (tested symlink protection, not complete containment),
  fail-closed file-logging setup, generic payload-free MCP operation events, and
  installer lifecycle root retargeting. The uninstaller is stderr-only.
  Accepted hard-link, FIFO, writer-serialization, and coverage limitations
  remain; see `observability.md`.
- Public documentation is documentation-only and does not change runtime
  behavior: `README.md` is the lean English orientation document (with
  language flags) linking to seven deep dives in `docs/` (`installation.md`,
  `project-setup.md`, `architecture.md`, `development-cycle.md`,
  `mcp-interface.md`, `system-one.md`, `governance.md`), while historical
  operator test reports live in `docs/reports/`. `CONTRIBUTING.md` and
  `.github/PULL_REQUEST_TEMPLATE.md` define the external contribution
  protocol recorded in `decisions.md`. PT-BR and FR translations exist by
  suffix for the README, CONTRIBUTING, and all seven `docs/` pages
  (`*.pt-BR.md`, `*.fr.md`); `docs/reports/` is excluded as historical
  evidence, and the HARPIA acronym tagline stays in English in all versions.
  For this documentation task the complete suite and independent reviewer
  pair were skipped by explicit operator override; the archived task records
  operator personal review in EN/PT-BR/FR as the verification evidence.

## Scaffolded or not implemented

- General project planning, stack recommendation or confirmation, complete stack
  combinations, complete compatibility approval/evaluation, and application
  source generation are not implemented. The catalog provides typed discovery
  resources and the individual support lookup; `implement_stack` applies an
  explicit approved plan to native agent/skill resources.
- CLI still exposes no project-management decision command beyond the initial
  `init` command. MCP exposes read-only `decide_stack`, the individual
  `check_stack_compatibility` lookup, body-free `list_skills`, and
  instance-bound `bind_skills` in addition to status; there is no complete
  compatibility tool. MCP exposes `implement_stack` for approved plans and
  `bind_skills` for the explicit second-phase project binding, subject to the
  limitations recorded above.
- Init-time stack-selected agent/skill rendering or import, project library
  installation/upgrades, and broader generated native harness configuration are
  not implemented. Stack-selected agent/skill materialization is exposed through
  `implement_stack`, separately from `harpia init`; mode-selected
  planner/adopter onboarding and discovery materialization is implemented during
  initialization.
- The real installer is intentionally Linux-only and repository-source-only for
  this phase. It does not modify shell startup files, install GPU drivers, or
  remove Ollaya, models, projects, or harness-specific files. The official
  Ollaya installer remains an explicitly authorized external shell boundary;
  model pull/load is performed only after explicit authorization. A successful
  install reports that a new terminal or shell command-lookup refresh may be
  needed.

## Accepted residual risks and limitations

- Jev onboarding can misclassify a malformed discovered model identifier as
  input validation (`REV-007-01`). Its model-name guard rejects a full credential
  substring but does not detect fragments and can falsely reject a name
  (`REV-007-02`). Both limitations remain accepted, not corrected; see
  `decisions.md`.
- Managed-onboarding accepted residuals for the currently supported
  interactive scope (not fixed, no follow-up corrective task opened):
  `HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR002-HIGH-001` — in a session
  without a controlling terminal, the Jev secret prompt written by
  `getpass` goes to the redirected discarding sink instead of the preserved
  prompt stream, so first-time/replacement enrollment is blind (stored
  reuse, `none`, and Ollaya unaffected; reopen when harness-launched
  installs without a controlling terminal become supported);
  `...-LOW-001` — grandchildren from non-streaming runner calls can inherit
  terminal stdin and consume type-ahead between prompts (deferred
  hardening); `...-LOW-002` — a failure of the parent's first protocol
  `readline()` bypasses bounded terminate/reap/close cleanup, leaving the
  child to control-pipe EOF until parent exit; `...-LOW-003` — child and
  parent can both emit fixed diagnostics on inherited stderr, producing
  duplicate or adjacent-category terminal lines (fixed/non-secret text
  only). See `decisions.md`.
- The protected file store uses path validation plus temporary-file replacement;
  concurrent writers and path-based TOCTOU behavior remain outside the promoted
  collision correction and are not described as fully atomic.
- Snapshot-only divergence is invisible to `harpia reconcile`: when only the
  indexed `created_at` or `family_name` snapshot differs while locator,
  family, instance, and edge agree, the report can be `matched` and does not
  claim snapshot equality. The register primitive heals those snapshots from
  local identity when it writes for another healable divergence, but
  reconcile alone does not surface or trigger on snapshot-only divergence.
  Accepted scope limitation.
- Existing explicit worktree-preparation limitations (not corrected): planner and
  other-agent policy degradations computed by canonical planners have no
  confirmation or surfacing channel in this use case, so a recreated
  destination can render weaker than its copied policy claims for some
  harness/policy combinations; a future mechanism to remove
  planner/adopter after a repository is initialized is deferred and not
  yet designed. `copy` reads artifacts as text with universal newlines,
  so CRLF/CR-only artifacts are not byte-identical; a tracked destination
  file whose recognized source is missing is reported as skipped rather
  than preserved; and a symlinked source parent whose recognized file is
  missing is skipped rather than failing closed. The MCP compact receipt
  schema declares no enum value sets, copies nullable receipt fields
  unconditionally (unreachable in current engine paths), does not guard
  unhashable `preparation` values in the translator (unreachable at the
  MCP boundary), and its tool docstring does not describe preparation.
  Reviewer-only skills are not materialized or recognized in preparation
  (matching `init`); `recreate` rewrites the destination inventory from
  the render while `copy` preserves the source inventory verbatim; and
  exotic post-Git identity-mint/YAML/coordinator error paths can lose
  surviving-worktree wording or diagnostics. No live MCP-client or
  native-harness interoperability run was performed for prepared creation.
- The origin `HARPIA-INIT-MED-002` concurrent replacement/rollback observation
  remains unresolved and was outside the symlink-parent corrective scope:
  replacement and rollback are not guarded against concurrent edits. The
  corrective task's `HARPIA-INIT-CORR-LOW-001` new-file symlink-parent test gap
  is operator-accepted as a non-blocking residual; a future regression limited
  to new-file creation could evade the current multi-file tests. Neither finding
  is described as fixed.
- `HARPIA-SECOND-MEDIUM-001` remains unresolved and accepted by explicit
  operator approval: registry persistence uses the predictable
  `.projects.yml.tmp` path without exclusive creation or ownership tracking. A
  pre-existing temporary file can be overwritten and removed on failure, and a
  pre-existing symlink can redirect the write. This is an extreme edge-case
  risk, not a verified fix.
- The current installer lifecycle snapshots and restores both OpenCode
  configuration layers, external launchers, and the previous managed root on
  post-promotion failure. This remains a bounded recovery sequence rather than
  an atomic transaction; concurrent edits and symlink-state ambiguity remain
  outside the MVP guarantee.
- The promoted CLI-update boundary retains accepted residuals: focused tests
  do not isolate the executable, `.venv`-symlink, and interpreter-symlink guard
  branches (`L-1`); degenerate managed-path resolution can raise a raw
  `RuntimeError` before the bounded CLI handler (`I-1`); symlinked lexical
  configuration ancestors intentionally disable update (`I-2`); and the
  previously dispositioned test-double, retained-artifact diagnostic, recovery
  naming, precedence/readability, cosmetic, and inherited `PIP_*` observations
  remain deferred (`I-3`). These are accepted boundaries, not corrected
  failures.
- `HARPIA-CYCLE7-MEDIUM-002` remains unresolved and accepted: stale-reference
  matching is broader than an exact captured old definition.
- The earlier `HARPIA-CYCLE7-MEDIUM-003` postcondition gap is corrected:
  registration rereads and validates the stored command and protocol before
  reporting success. This is covered by deterministic tests; real-CLI
  interoperability remains limited as described for
  `HARPIA-CYCLE7-MEDIUM-004`.
- `HARPIA-CYCLE7-MEDIUM-004` remains unresolved and accepted: production
  supplies an absolute managed command while the real experiment verified the
  bare `harpia-mcp` command. The experiment is not evidence that the production
  absolute-path variant is fully interoperable.
- The installer registration continuation accepts typed result records and
  sanitizes their protocol messages. Target paths remain informational
  absolute/basename metadata rather than harness-specific path bindings; the
  post-promotion parser requires the selected harness to be completed and
  owned. Nonzero continuation/pip failures may still expose bounded sanitized
  child excerpts.
- `HARPIA-CORR2-MED-001` remains unresolved and accepted by the operator:
  during stale OpenCode migration, a concurrent change detected before the
  guarded write can return `preserved` even when the registration was previously
  owned. Installation may then continue with the old managed command. The
  expected-content write guard does not cover this earlier abort path and is not
  an atomic compare-and-swap.
- The operator approved promotion of the 2026-12-03 Ollaya gate-selection
  corrective task with six unresolved findings accepted as residuals: the
  task README's exact-phrase authorization conflicts with automatic launch;
  mixed valid/invalid available-gate IDs can still reach Ollaya; the scaffolded
  task template still describes manual gate selection; the corrective task
  lacks structured lifecycle events; signer-boundary tests omit the keyword
  count/length cases; and the archived origin's accepted findings are not in
  signer-normalized order. None is described as corrected. Exact dispositions
  are in `.harpia/tasks/past/2026-12-03-HARPIA-OLLAYA-GATE-SELECTION-001-CORR-001.md`.
- Card 006 plus its corrective cycle retain accepted residuals (not
  corrected): `006-LOW-002` — predecessor ingestion reads the whole
  `current.md` before classification with no size ceiling (local
  availability only); `006-LOW-003`/`CORR-INF-002` — architect-contract
  doc-tests remain whitespace-substring style, including a pre-existing
  dead assert; `CORR-INF-001` — exotic predecessor fallbacks (invalid
  unquoted YAML dates discard the front matter including a safe id; double
  BOM and quoted datetime strings fall back to `unknown-*`/generation
  date; archive naming/receipt only, archived content verbatim, deferred
  to card 009 naming); `CORR-INF-003` — archive-token boundary shapes
  (128/129 length, `..` substring, trailing dot, leading
  non-alphanumeric, invalid string-date fallback) are probe-verified but
  not repo-pinned. Origin informational residuals also remain accepted at
  summary level: `splitlines()` Unicode line semantics (conservative);
  `harpia_review_findings` description overstates resolution for
  empty/all-malformed inputs, which return before resolution without any
  read/decider/write; check-then-write races on replace branches within
  the same-user trust boundary; `overwrite` as declared unauthenticated
  consent with the manual bypass as a process boundary (Q1/Q5, always
  disclaimed, never authenticated); `implement_stack_payload` tolerating
  missing identity fields via `getattr` (nulls); the `sign_task` MCP
  description omitting the unsafe-target refusal clause (safe failure
  direction); and dense template consent wording with no literal question
  text (cosmetic). Exercising the new contracts in a harness installation
  still requires post-promotion rematerialization (`harpia dev setup`)
  and a registered MCP server serving the new signatures; canonical
  sources are updated, local `.opencode/` copies are not. Exact
  dispositions are in the archived 006 deviation report and the
  corrective task record.
- `C-01` (`HARPIA-GATE-SELECTION-CONTEXT-012`, Medium, pre-existing) is
  fixed by `HARPIA-GATE-SELECTION-CONTEXT-012-CORR-002`:
  `AgentModelDeclaration.agent` is the single-sourced closed `HarnessName`
  literal (`"OpenCode"` / `"Claude Code"` / `"Codex"`) shared with
  `HarnessSettings.name`, and the no-whitespace validator applies only to
  `model`. Claude Code declarations construct, load from `project.yml`,
  round-trip the registry, are accepted by init, and the F-02 matching
  filter/precedence is reachable for Claude (deterministic tests; all
  directed mismatch pairs except the recorded OpenCode->Codex residual).
  Accepted residual `K-01` (Low, operator-accepted 2026-12-09): the closed
  literal narrows acceptance versus the pre-change schema — non-canonical
  hand-edited `agent` spellings (lowercase/padded) now hard-fail closed, and
  a registry entry carrying one blocks registration until hand-fixed;
  machine-generated values are unaffected (always canonical). See
  `decisions.md`.
- The Low launcher subcommand and missing-CLI branch coverage gaps, and the Low
  hard-linked external-launcher risk, remain accepted. Real Codex and Claude
  Code CLI interoperability was not tested; adapter behavior there is supported
  by deterministic fixtures only.
- An operator installation with a legacy/conflicting external launcher may
  preserve that launcher and report a conflict rather than overwrite it. Such a
  preserved malformed or stale launcher can remain unusable; this does not
  contradict the verified clean-reinstall path.
- Corrective planner integration coverage remains incomplete by operator
  acceptance: not every native artifact, installed-resource path, harness
  initialization, degradation confirmation, CLI preservation report, or
  planner-write rollback path has deterministic test coverage.
- `HARPIA-SEC-CORRECTIVE-MEDIUM-001` remains unresolved and accepted by the
  operator: materialization validates caller-supplied source/root consistency
  but does not independently authenticate the source against an immutable
  loader identity. A forged `Skill` can therefore pass those consistency checks
  and copy external Markdown into a native destination.
- `HARPIA-SEC-CORRECTIVE-MEDIUM-002` remains unresolved and accepted by the
  operator: path-based source validation and `read_bytes()` are not an atomic,
  descriptor-relative no-follow read. A concurrent replacement can race the
  validation before the read. Neither accepted finding is described as
  corrected.
- Skill-package schema 004A accepted residuals (operator-approved with
  residuals; none described as fixed): `DEV-MED-001` — the package root is
  derived from the resolved registered source, so a symlinked `SKILL.md`
  or package directory inside the skills library can substitute the
  package root and adopt a foreign package's files. `DEV-LOW-001` — a
  `references/` tree nested beyond roughly 1000 levels crashes the loader
  with an uncaught `RecursionError` instead of a typed error.
  `DEV-LOW-002` — the wheel's flat per-package `references/*` globs cannot
  ship loader-valid nested or hidden reference files; the tree ships no
  `references/` files today and the dynamic expected-set packaging test
  guards the current tree. `DEV-LOW-003` — materializer revalidation of a
  forged/hand-built `Skill` accepts any in-package relative path in its
  package-file set, not only `SKILL.md` and `references/**`.
  `DEV-LOW-004` — hardlinked reference files pass because containment
  checks are path-based only; content identity is not verified.
  `DEV-LOW-005`/`006`/`007` — test-evidence gaps (the `applies_to`
  classification/activation cross-validation branches have no test, the
  non-regular-references test exercises only symlinks despite its name,
  and the frontend anchor's position has no combined-plan test).
  `DEV-INF-001` — package enumeration/revalidation is snapshot-based:
  post-load additions are silently omitted and check-to-read remains
  path-based (TOCTOU). `DEV-INF-002` — provenance fields are
  unauthenticated, length-unbounded free text with no verifying consumer;
  the production registry carries none (currently 0 of 86), so the field
  is currently inert.
- Reviewer materialization has an accepted residual coverage gap:
  `HARPIA-CORRECTION-MEDIUM-001` remains accepted because focused tests do not
  assert every Codex metadata field or parameterize preservation across all
  harnesses, although independent probes verified current artifacts and
  behavior. `HARPIA-CORRECTION-LOW-001` (incomplete TOML control-character
  escaping) and `HARPIA-CORRECTION-INFO-001` (raw-text zero-model assertion)
  remain deferred; neither is described as resolved.
- `implement_stack` has an accepted informational coverage limitation:
  focused tests do not directly exercise a zero-component plan to assert
  architect selection, native output, required skills, and merged inventory.
  The fixed selection and broader component cases are verified; this is a
  coverage limitation, not a confirmed behavior failure.
- The init-onboarding-scope correction has three accepted non-blocking coverage
  limitations: the adoption inventory lacks a direct exclusion assertion,
  pre-existing excluded canonical artifacts lack a focused preservation test,
  and Codex/Claude initialization lacks direct absence assertions for every
  harness-specific destination. Implementation inspection and an independent
  temporary-root probe support current behavior, while the passing focused and
  full suites do not close these gaps; they are not corrected findings.
- The init-policy integration preserves a permissive semantic baseline and
  effective role/scope/systemic intersections, but accepted residuals remain:
  native artifacts cannot perfectly express separate outside read/write
  restrictions across all harnesses, unsupported native harness capabilities
  are disclosed as best-effort rather than enforced semantically, and focused
  persistence tests do not compare distinct outside read/write values in both
  metadata and registry snapshots. These are not corrected findings; native
  runtime enforcement was not exercised.
- The permissive-agent correction does not bind an untrusted policy object to a
  project origin (`POLICY-LOW-002`), add global or personal policy, implement
  worktree lifecycle execution, or provide full native permission enforcement.
  The operator accepted the native OpenCode secret-pattern root-level coverage
  residual (`CORR-PERM-REV2-HIGH-001`), Git command-table gaps, stack MCP
  degradation metadata omission, cumulative whitelist attribution, and the
  informational review observations as residuals, not corrected findings.
  Inherited agent-foundation path/symlink and execution-boundary observations,
  the mixed working-tree scope mistake, and existing registry/concurrency risks
  remain accepted or deferred outside this correction.
- The skill library is package-declared (`pyproject.toml` data-files carry
  each `SKILL.md` plus a flat per-package `references/*` glob) and
  wheel-verified for the current tree, which ships no `references/` files;
  the nested/hidden-reference wheel gap is an accepted residual below
  (`DEV-LOW-002`).
- The operator accepted the contextual-skill corrective task's remaining Low
  coverage limitation: the MCP dispatcher-routing test stubs the `search_skills`
  and `load_skill` use cases, so their implementation bodies are not exercised
  by that integration test. Loader and adapter behavior are covered separately;
  the gap is not described as corrected. Exact evidence is in
  `.harpia/tasks/current.md`.
- `CORR-003-HIGH-001` remains an accepted unresolved risk: unrelated developer
  TDD/scope, database-specialist readiness, and architect role-availability
  tests were removed. `CORR-003-MEDIUM-001` remains an accepted unresolved
  coverage gap: structural checks of the canonical context-index catalog were
  removed and not restored. The operator approved these residuals for promotion;
  neither is described as corrected. See `.harpia/tasks/current.md` for review
  evidence and disposition.
- `HARPIA-DEV-SETUP-001-CORR-002` implements the approved developer-profile
  typed/native consistency changes: `backend-developer` has bounded repository
  edit authority,
  `architect` has typed Git inspection/coordination with Git mutation, remote,
  destructive, and worktree denials, and OpenCode artifacts render effective
  edit/shell and literal Git command rules. The operator rejected
  `HARPIA-DEV-SETUP-001-CORR-003-HIGH-001` (native Git command-pattern bypass)
  and `HARPIA-DEV-SETUP-001-CORR-003-HIGH-002` (side effects through broad
  read-only Git patterns) as promotion-blocking findings under the approved
  contract: native command enforcement belongs to the harness. These static
  limitations remain unresolved; no real OpenCode runtime enforcement was
  claimed. The operator accepted the incomplete inspection allowlist and
  unpinned rule-precedence tests, plus
  `HARPIA-DEV-SETUP-001-CORR-003-INFO-001` (unruled native actions) and
  `HARPIA-DEV-SETUP-001-CORR-003-INFO-002` (backend self-edit boundary), as
  residual limitations. `HARPIA-DEV-SETUP-001-CORR-003-INFO-003` remains an
  informational baseline/live-runtime evidence limitation. See
  `.harpia/tasks/current.md` for exact evidence and disposition.

- The first wheel verification ran before the operator-authorized removal of
  obsolete package-data entries and exited 2 because the deleted template files
  `templates/project/.harpia/agents/README.md` and
  `templates/project/.harpia/skills/README.md` were still referenced. The
  corrected tree builds successfully; this is historical packaging evidence,
  not a current build failure.

- The finding-review correction retains accepted residuals: null ID aliases
  alongside a real ID are treated as conflicting, blank IDs are not normalized
  as missing, focused schema tests do not directly assert nullable IDs and
  required positions, and malformed/degenerate responses can retain empty
  diagnostics. The selected-choice/argmax distinction and internal position
  defaults are inherited or helper-level observations. These limitations are
  not described as corrected; exact dispositions remain in the corrective task
  record.

- Card 007 plus corrective `HARPIA-REVIEW-FINDINGS-SUBMISSION-007-CORR-001`
  were approved for completion with accepted residuals, none described as
  fixed: origin `C007-LOW-003` (concurrent identical-submission loser spends
  one analysis then gets a sanitized write error, no receipt),
  `C007-LOW-007` (resume is participant-major; severity-first presentation
  relies on architect regrouping), `C007-INF-001` (MCP annotations absent;
  findings-item structure enforced only at runtime), `C007-INF-002`
  (unbounded rendered line lengths), `C007-INF-003` (checkpoint-A
  operationalizations: empty batch rejected, single-string references and
  `finding_id` alias normalized, any canonical id accepted as declared
  participant, resume fails closed on malformed/unsafe reports, permission
  narrowing not claimed (card 008 was later skipped/deferred by operator
  decision)), `C007-INF-005` (duplicated translator/engine
  strict-validation layers may drift), and `C007-INF-006` (sanitized errors
  echo only the caller's extra field name, never values); `C007-INF-004`'s
  stale-context aspect is closed by this handoff. Corrective residuals:
  `CORR-LOW-001` (blank body continuation lines detach from their field
  bullet), `CORR-LOW-002` (participant HTML/thematic-break text can forge body
  headings; front matter unaffected), `CORR-LOW-003` (provider-controlled
  dimension labels can inject column-0 headings), `CORR-LOW-004`/`005`/`006`
  (multiline and guard tests do not pin escape exactness, service-construction
  timing, or every parser invariant), `CORR-LOW-007` (signed-`task_id`
  extraction duplicated between submit and resume modules), `CORR-INF-001`
  (architect disposition/triage vocabulary correct but unpinned by tests),
  and `CORR-INF-002` (parser accepts duplicate YAML keys last-wins and any
  subset of the closed alert vocabulary, including non-generatable alert
  sets). The eight origin findings accepted for correction
  (`C007-MED-001`..`003`, `C007-LOW-001`/`002`/`004`/`005`/`006`) are
   corrected, not residuals.

- The current finding-review gate correction retains operator-accepted residuals:
  `REVIEW-020-001` is a parser/generator coherence mismatch on a reachable
  malformed-partial-response shape and was reclassified from High to Low, not
  fixed; `REVIEW-020-002` is an accepted focused-test coverage gap;
  `REVIEW-020-003` is an accepted risk that included/excluded scope aggregates
  have no per-entry or count cap; `REVIEW-020-004` records the accepted
  conservative policy interpretation that a non-strong alert blocks no
  suspicion; and `REVIEW-020-005` records the accepted absence of a
  post-correction full-suite result. These are limitations, not claims of
  corrected behavior.
- Card 009 `promote_task` accepted Low residuals (not corrected; deferred
  to the next archive-touching change): receipt echo
  derivation, lookup finalization comparison, destination-bundle
  classification hygiene, error-state text, TOCTOU snapshot recheck, and
  test-evidence strengthening.
- Card 010 `search_past_tasks` accepted residual findings (operator-approved
  as-is; none described as corrected or resolved): Medium
  `HARPIA-SEARCH-PAST-TASKS-010-TOCTOU-001` — the scan does `lstat()` then
  `read_bytes()` by pathname and `resolve()` after reading, so a concurrent
  symlink replacement can make search read an out-of-instance file, send its
  metadata to the decider, and return an external `archive_path`; no
  descriptor-relative no-follow open or stable-tree precondition is enforced.
  Low `HARPIA-SEARCH-PAST-TASKS-010-PROMPT-INJECTION-002` — archived header
  free-form metadata is JSON-serialized into the decider prompt with only an
  "untrusted data" disclaimer, so a crafted header can steer
  relevance/ranking. Low `QA-010-001` — relevance probabilities are validated
  numeric/non-bool/finite but not range-checked to 0..1, so a non-conforming
  decider returning e.g. 5.0/-0.5 drives ordering instead of degrading
  (shipped Ollaya/Jev clients enforce 0..1 upstream). Informational
  `QA-010-002` — shipped tests do not distinguish whole-window multi-lot
  fallback or window-external `keyword_match_counts` (supplemental probes
  verified current behavior; regression-blindness only). The initial
  `reviewer` report for the card-010 cycle was skipped/incomplete by
  explicit operator direction and is recorded as an accepted evidence
  limitation, not a pass. Inherent disclosed limitations (not findings):
  matches beyond the 200-candidate evaluated window are unreachable by
  pagination in v1; the
  bytes presence phase folds case for ASCII only, so a rare all-caps accented
  term can be missed in phase 1 while exact Unicode counting applies to
  matched files; pagination is stateless and re-evaluates the window on every
  call; decider repeatability was measured once on Jev with synthetic
  metadata (20/20 repeat agreement), and Ollaya is covered only through the
  same boundary with fakes.
- Integrative-review `SEC-001` is an operator-accepted residual (not
  corrected): re-signing the same `task_id` via `overwrite=true` when the
  predecessor's header date equals the new header date archives the
  predecessor verbatim at `.harpia/tasks/past/<date>-<task_id>.md`, the
  same destination `promote_task` uses for that `task_id`; a later
  promotion is then refused as a divergent destination. Distinct
  `task_id`s never collide this way. Guidance: use a new `task_id` for
  each signing instead of re-signing the same `task_id` by overwrite.

- `MCP-SERIALIZATION-MEDIUM-002R` is registered as open backlog card
  `BACKLOG-MCP-POST-RETURN-SERIALIZATION`: FastMCP can still expose framework
  diagnostics if an unsupported object reaches its post-return serializer.
- `SECURITY-INPUT-MEDIUM-008` is registered as blocked backlog card
  `BACKLOG-MCP-DECISION-RESOURCE-BUDGET`: no operator-approved limits exist
  for description size, accumulated decision state, or Ollaya call count.
  The remaining `DECIDER-COVERAGE-LOW-007R` test gap and
  `SECURITY-OLLAYA-LOW-009` numeric-overflow residual are accepted and not
  implemented. Informational auxiliary-cardinality and parent-language metadata
  observations remain pending decisions.

- Installer-side runtime-health remnants have an open P3 backlog card
  `BACKLOG-INSTALL-RETIRED-HEALTH-CODE`: `verify_managed_runtime`, the unused
  `runtime_check` parameter, and the no-op `_verify_selected_harness` placeholder
  have no production caller. This is deferred maintenance; adapter-level
  `verify_health` behavior remains part of the harness boundary.

- Catalog-graph card 003 plus corrective cycle
  `HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001` are implemented in the
  working tree. Card 005 superseded its rendering-mode and facade
  contracts; historical verification is not verification of the current
  tree. Retained corrections include `MCP-001` (the MCP validation
  middleware enumerates categories only for a `category` failure;
  missing/wrongly-typed `name` and unexpected arguments get the generic
  sanitized message), `SYS-004` (loader adjacency helpers fail
  closed on unknown relation endpoints), `SEC-001` (exact-integer
  `schema_version` `2` on both catalog roots), `SYS-003` (dead
  category/relation constant aliases and the loader re-export deleted),
  and `QA-001`–`QA-004` test strengthening (exact sorted all-noul
  `missing_information`, per-language framework score-candidate
  recording, real-catalog `list_stack_catalog` key order/ids, and the
  parametrized empty-options-source loader cases), each production fix
  pinned by focused tests. Accepted residual
  `HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001-QA-001` (Low) remains: a
  test-evidence residual on the `QA-002` segment-slicing assertion;
  this is a test-evidence limitation.
  The former accepted behaviors that the `no-auxiliary-store` sentinel
  may resolve as supported and runtime aliases beyond Node.js may
  resolve through their parent language no longer apply in this working
  tree: sentinels and substrate names are unsupported. Architect-recorded
  verification for the corrective tree: perimeter 124 passed (architect
  rerun); full `pytest` 1501 passed; ruff and mypy clean.

- Incomplete uninstall registration reporting, unreadable-registration
  classification, recursive YAML definitions, special-file manifest/config
  reads, and path-based filesystem TOCTOU behavior remain accepted outside this
  correction scope. REAL-010 and REAL-011 are the accepted concurrency risks;
  REAL-012 and REAL-014 are accepted Low risks. Leading-hyphen model
  identifiers and broader real-harness interoperability remain outside the
  authorized scope.
- Negative-control rejection behavior (successful response or a non-
  `MODEL_NOT_FOUND` error from the control model prevents the selected-model
  probe) remains an accepted Low coverage gap,
  `HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001-LOW-001`; current code is fail-
  closed by inspection, but no focused regression test covers these rejection
  paths. The selected-model liveness check does not evaluate answer quality or
  semantic model capability. Extremely oversized numeric Ollaya payload handling
  remains a deferred prototype risk. REAL-013 (the former real-path CLI test
  isolation issue) is resolved
  and verified. SCOPE-002, the template-whitelist observation, remains inherited
  informational Phase 1 history. Earlier ownership/verification observations
  remain accepted non-blocking Low residuals.
- The former preserved-registration/runtime backlog card
  `BACKLOG-MCP-UNINSTALL-PRESERVED-RUNTIME` was cancelled when the disposable
  lifecycle was approved. Current rollback remains bounded and does not provide
  general concurrent-write or symlink-state guarantees.
- Three onboarding residuals were accepted by the operator on 2026-12-02 and
  remain unresolved: when the initial local probe succeeds, local availability
  is not re-probed if selected after a later retry; after bootstrap failure the
  retry can offer local setup even though that branch does not execute setup
  again; and the onboarding test fake does not observe `run_shell()`, leaving
  premature/denied official-installer invocation without deterministic test
  coverage. These are accepted risks/gaps, not corrected behavior.
- The corrective task `HARPIA-OLLAYA-IPV4-PORT-001-CORR-001` corrected the three
  named origin findings: `MED-001` rejects unbracketed IPv6 URL authorities,
  `LOW-001` requires ASCII decimal digits for bare IPv4 ports, and `LOW-002`
  reports unsupported URL schemes with the absolute HTTP(S)-URL diagnostic.
  Focused tests cover these parser behaviors and verify a Unicode bare port is
  rejected before onboarding probes the gateway. Three accepted informational
  origin findings remain unresolved: malformed bracketed URLs may raise raw
  `ValueError` from `urlsplit`; the non-string endpoint diagnostic omits IPv4;
  and an onboarding rejection test asserts broad `ValueError` rather than
  `InstallError`.
- The application-logging corrective task's operator-approved promotion retains
  unresolved hard-link, FIFO, single-writer, file-descriptor, and test-coverage
  residuals; continuation parse failures before logging setup are stderr-only.
  See `observability.md` and
  `.harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001-CORR-001.md`; do not
  describe these findings as fixed.

- The current resilience verification retains two excluded
  `.harpia/project.yml` full-suite fixture failures. Real Codex and Claude Code
  CLI interoperability was unavailable, and live OpenCode probing was not
  claimed. Symlink rollback ambiguity remains deferred MVP hardening.

- For the managed-environment/OpenCode correction, the stale-migration review
  finding was rejected as inapplicable to the supported scenario; the
  operator stated that no old records or migration occurs. The already-matching-
  registration concurrency
  observation, the non-gating package-origin checkpoint, the untimed OpenCode
  version probe/unused protocol constant, and venv-bootstrap environment
  inheritance remain accepted non-blocking residuals. Stale test names and the
  guarded-write behavior were informational observations. The retired health
  cleanup is deferred to the backlog card above.

- Skill-binding CORR-002 (`HARPIA-SKILL-BINDING-MCP-004B-CORR-002`) was
  operator-approved for promotion on 2026-12-14 with five accepted
  residuals at that promotion:
  `CORR002-SPECIAL-BLOCK-001` (Low) — the bounded-writer replace open
  (`scaffolding/writer.py`) and the no-follow project-config open
  (`config/project_config.py`) lack `O_NONBLOCK`, so a special file swapped
  in between the regular-file check and the open can block indefinitely;
  deterministic special files fail closed and the native-agent reader is
  hardened, but this theoretical swap interleaving is not solved.
  `CORR002-MCP-DIAGNOSTIC-001` (Low) — engine binding diagnostics are
  specific, but the MCP `bind_skills` adapter maps every dispatch-phase
  `ValueError` to the single generic `Unable to bind skills` text
  (translator-phase failures use `Invalid bind_skills arguments`), so the
  one-time refusal and other safe domain distinctions are not observable at
  the MCP wire. A later correction distinguishes incomplete rollback and
  reports relative recovery paths; it does not restore those ordinary
  `ValueError` distinctions. `CORR002-EVIDENCE-INIT-001` (Low) — planner/adopter
  regression evidence binds against files written by directly calling
  `plan_planner_materialization`/`plan_adopter_materialization`, not by
  invoking `initialize_project`/`harpia init`; renderer-byte matching is
  proven, init-orchestration divergence is not directly covered by that
  test. `CORR002-DIAGNOSTIC-PATH-001` (Informational) — a write-boundary
  conflict on the native agent target is wrapped as `Project config
  conflict: write failed for .../project.yml`, naming the wrong
  file/category; behavior stays fail-closed and user bytes are preserved.
  `CORR002-RECEIPT-CHANGED-001` (Informational) — the receipt accurately
  lists only created and unchanged paths (the rewritten `project.yml` is no
  longer reported as preserved) but has no changed/updated field, so the
  replaced native agent target and rewritten `project.yml` appear in
  neither array (identical retry: both empty). Architect verification for
  the frozen tree: full `pytest` 1548 passed, `ruff check .` clean, `mypy`
  clean (102 source files); the dedicated FIFO deadline test was removed by
  operator decision while the native reader's `O_NONBLOCK` hardening
  remains. Concurrency overlap and abrupt process termination remain
  documented limitations, not guarantees.

- HARPIA-INSTALL-SIMPLIFIED-004-CORR-001 review disposition: the models
  breakage, no-provider installer flow, staging config-mode preservation,
  invalid-config staging evidence, secret-store preservation evidence, and
  simplified help/documentation changes are recorded above as implemented
  outcomes. The operator accepted the closed-fd automation limitation as
  unsupported/non-blocking, the top-level `install.sh --help` observation
  because the wrapper is not a public standalone command in this scope, the
  test-oracle gap, and the scope-attribution observation. Retained managed
  onboarding (`REV2-02` and `SEC-INSTALL-SIMPLIFIED-004-001`) remains a
  residual. At that task's recorded checkpoint, 18 downstream mypy
  `HarnessSettings.name` errors remained; the later harness-selection
  transition migrated those consumers, and the corrective gate above reports
  mypy clean.
  The advisory review result was unavailable/uncertain (`human_review_required`
  with `finding_malformed` records) and did not change the disposition.
- Participant-review context loading requires a literal `## Acceptance
  criteria` heading in task bodies (`tasks/review_sources.py`
  `_acceptance_criteria`); synonyms such as "Scope and acceptance" are rejected
  despite a valid signed header. This was diagnosed during 004 (first
  submissions rejected, then resubmitted after only the heading was renamed)
  and, at operator direction after reviews, `libraries/skills/task-authoring/SKILL.md`
  now mandates the literal heading. No suite was rerun for that
  documentation/governance edit.
- Card 002 (`HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION`) retains
  the operator-accepted latent residual `R2-002-01-reviewer-table-markup-sink`
  (High, reviewer-2), not corrected: `presentation.render_reviewer_slots`
  adds table cells as plain `str`, which rich parses as console markup.
  Model identifiers are opaque unvalidated strings and the engine's own
  `[redacted]` marker contains brackets, so schema-accepted bracketed model
  values can silently lose information (balanced markup consumed; the
  `[redacted]` marker dropped from the Model column) or crash with an
  uncaught `MarkupError` (e.g. `evil[/]model`). `--json`, exit codes, and
  secrets are unaffected. The defect is latent in practice: the operator's
  current configuration carries no bracketed model values, and installed
  0.1.2 lacks the reviewer table. Operator guidance recorded: avoid square
  brackets in values rendered to the terminal/CLI tables, because they can
  cause information loss or a crash. A `Text`-literal cell fix would touch
  `presentation.py` and needs review agreement. The batch's other findings
  were not selected for correction and are delivered as-is:
  `QA-002-DISPATCH-STDERR-001` (dispatch-failure stderr routing untested),
  `R2-002-02` (redaction assertions not discriminating for table cells),
  `rev-hint-placement-style-untested`, `cli-002-undecided-hint-width-coupling`
  (safe at the default 80-column width), and the duplicate Reconciliation
  `Diagnostic`-row observations (findings 3/7), which the approval ratifies
  as delivered. See `decisions.md`.

This document is a factual snapshot, not a changelog.

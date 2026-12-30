# Installation decisions

Forward-impact decisions for the installation, lifecycle, harness-
registration, onboarding, credential, and release domain. Register rules and
cross-cutting decisions live in `decisions.md`, which also owns the
consolidated accepted residual-risk register; structure and flow detail live
in `installation.md`.

## Confirmed
- Keep the Linux installer's explicit non-destructive dry-run and an
  explicit apply path. Apply uses the repository root as its source, creates
  or reuses the managed `.venv`, copies to a clean temporary source tree
  excluding generated build artifacts, builds and installs exactly one wheel,
  and runs a managed-interpreter MCP import smoke test before promotion. It
  writes direct managed and bounded user-local commands, and does not modify
  shell startup files, install GPU drivers, or generate agents.
- The installation redesign replaces manual global harness selection with
  detection of OpenCode, Codex and Claude Code, registration of compatible
  harnesses, and separate detected, compatible and registered machine state.
  No temporary global selection or backwards compatibility is required.
- The installer is simplified to remove System One onboarding entirely from
  install apply (operator-authorized): no provider/model/harness/preference
  questions, secrets access, provider calls, model download, or GPU probes,
  including via injected collaborators. Fresh installs write
  `provider: undecided` (null endpoint/model, unknown compute) and are
  configured later via `harpia systemone set`; global model preferences
  belong to `harpia models`, not the installer. Reinstall preserves a
  validated existing decider (including timeouts/auth reference) and existing
  model preferences through staging; invalid/unsafe prior config fails
  without silent replacement. `InstallRequest.model_preferences` and the
  dry-run `--endpoint`/`--model`/`--harness`/`--preference` options are
  removed. Registration is attempted for every compatible detected harness
  (at least one completed owned registration required; partial failure warns,
  never recorded as harness absence).
- Keep shared installer/Ollaya data contracts, the config filename,
  runner/venv protocols, and pure validation in `src/harpia/install/contracts.py`;
  keep the disposable-root staging, promotion, and recovery lifecycle in
  `install.staging`. Keep planning-specific orchestration and flow-specific
  failures in `install.flow`, which re-exports relocated symbols for import
  compatibility. Keep canonical managed-installation and virtual-environment
  path ownership in `src/harpia/config/paths.py`, with lazy `platformdirs`
  loading and the dependency-light fallback. Config and engine must not depend
  on `install.flow`. The dry-run CLI performs syntax/shape validation only and
  does not make live gateway calls. The Ollaya apply branch uses typed
  `/api/tags` and `/api/decide` endpoints. Readiness is liveness-only: the
  deliberately nonexistent-model negative control must return
  `MODEL_NOT_FOUND`, and the selected model must return a typed response
  regardless of its `choice` value. Transport and malformed responses fail
  closed; answer quality is not evaluated.
- Keep `harpia update` CLI-only and limited to the managed `.venv`. The
  approved stable-default mode uses a tag-bound release; explicit `--dev` uses
  the exact current Git root and local project-base validation. Stable
  artifacts do not require `.git`. Require canonical source metadata and
  markers, reject source and managed-root equality/containment plus symlinked
  managed path components, and preflight the executable active interpreter
  before candidate creation. Run candidate/final checks from a neutral
  directory with import-path overrides removed and verify installed Harpia
  distribution provenance. Validate the backup before destructive recovery
  moves; catch interruptions for cleanup and restoration, while distinguishing
  restoration failures from cleanup warnings. Do not add an update lock,
  general transaction framework, MCP tool, or changes to unrelated
  install/uninstall behavior. The operator-approved archive limits are
  3,567,815 bytes compressed and 13,546,703 bytes total extracted
  regular-file content; new numerical limits require operator approval.
- Managed venv creation must use an installation-associated base interpreter,
  validate its actual major/minor, avoid unrelated PATH discovery, and build
  copied environments with pip. Native Windows lifecycle support is not
  established by platform-shaped tests.
- Reorder the installer so the first mutating installation action, after the
  host preflight, is preparation of a uniquely named disposable managed
  runtime. Validate the wheel, dependencies, and managed import before
  provider onboarding. Execute the onboarding session through that managed
  runtime, keep only non-secret data in continuation state and inter-process
  arguments, and promote the prepared staging root only after onboarding and
  finalization succeed. Preserve the existing staging cleanup, root backup,
  registration recovery, and deferred `SecretCommit` compensation semantics.
  This sequencing remains implemented by the retained managed-session path
  when invoked through its own entrypoint/shared consumers; simplified
  `Installer.install` does not start managed-session onboarding.
- Keep the managed-session interaction channel on the inherited terminal:
  prompts read inherited stdin and write inherited stderr with no `/dev/tty`
  prompt access, stdout carries only protocol JSON, and commit/abort travel
  over a dedicated `os.pipe()` control channel passed with `pass_fds` and a
  non-secret `--control-fd` argument, never over terminal stdin. Validate and
  canonicalize any supplied endpoint in the parent before spawning so
  credential-bearing endpoints never enter child argv. Keep
  `InstallRequest.provider` defaulting to `None`: omission asks for provider
  selection and must not silently select Ollaya. Managed-session failures
  cross the protocol only as fixed non-secret categories (`startup`,
  `protocol`, `terminal`, `dependency`, `selection`, `authentication`,
  `authorization`, `provider`, `control`, `commit`, `unknown`) mapped to fixed
  diagnostics; raw exception text never crosses the boundary.
- Keep installation onboarding explicit about provider choice: the approved
  no-decider option is `Install without System One (no decider)`, alongside
  Ollaya and Jev. Choosing no decider must avoid Ollaya detection, provider
  calls, discovery/verification, model download/load, and recommendation-only
  GPU probes, while retaining staging, launcher/harness registration,
  continuation artifact validation, and finalization. Persist `provider: none`
  with null endpoint/model and `compute_target: unknown`. When Ollaya is
  selected, treat an explicitly entered alternate URL as the selected endpoint
  and probe it first; if unavailable, report the failure and repeat the
  appropriate choice. Require separate explicit authorization for the official
  installer, model/default selection, and local model download; use the fixed
  three-item recommendation mapping (`decima:small`, `winnow:e4b`,
  `winnow:12b`), and permit alternate endpoints only for already-available
  models. Persist only the real Ollaya identifier and require the approved
  liveness check before configuration is written. Validity: retained
  managed-session path (`harpia systemone set` and legacy consumers);
  unreachable from `Installer.install`.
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
  Uninstall preserves the durable credential store. Do not use D-Bus,
  `keyring`, or an unprotected environment/file fallback.
- Accept bare IPv4 as an Ollaya endpoint, normalize it to HTTP with default
  port `11435`, and retain an explicitly supplied port. Continue supporting
  absolute HTTP(S) URLs and reject IPv6 as unsupported.
- Classify compute placement from endpoint and local inspection only:
  loopback endpoints run the existing NVIDIA, AMD, and Intel probes;
  confirmed local GPU, clean local no-GPU, and failed local detection persist
  `gpu`, `cpu`, and `unknown`, respectively. Non-loopback endpoints skip local
  hardware probing and persist `remote`. No remote hardware control or API is
  introduced.
- Stream `ollaya pull MODEL` output through the injected subprocess boundary,
  retain the exit code and diagnostics, and never use a bare interactive
  `ollaya run MODEL` invocation.
- Generate managed and exact user-local `harpia`/`harpia-mcp` launchers as
  direct POSIX wrappers that execute the managed interpreter and pass only the
  caller's `"$@"` arguments. Do not edit shell startup files; the final
  message explains that a new terminal or shell command-lookup refresh may be
  needed.
- The canonical managed directory is disposable and rebuildable. Reinstall
  builds a staging root and swaps it into the canonical path only after
  staging finalization; uninstall removes the canonical root only after
  explicit confirmation and safe registration/launcher ordering. No active
  lifecycle requirement depends on an internal ownership manifest or digest
  record, and no legacy manifest migration is provided.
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
  `protocol: 2026-07-28` in every affected layer and reread/verified. Only a
  recognized negotiation failure triggers a retry, which uses no unsupported
  protocol flag. Structured writes use expected file content at the
  pre-replacement check, not atomic compare-and-swap. JSONC comment removal
  preserves token separation, and trailing commas are removed outside quoted
  strings. The real experiment verified the bare `harpia-mcp` command;
  production's absolute managed command is not treated as equally verified.
- Registration removal is attempted before bounded launcher/runtime removal.
  Unsafe, preserved, modified, conflicting, or unverifiable external targets
  are retained and reported. Registration rollback snapshots all adapter
  targets, including both OpenCode layers and both external launchers; it
  attempts all restorations before verification and aggregates failures. This
  is bounded compensation, not a general transaction framework.
- Current lifecycle rollback also restores the previous managed root after
  post-promotion health failure. Concurrent edits and symlink-state ambiguity
  remain outside the MVP guarantee, and real native CLI interoperability is
  not claimed without the corresponding executable. Managed package commands
  and continuation remove `PYTHONPATH`/`PYTHONHOME` and set
  `PYTHONNOUSERSITE=1`; package-origin checkpoints are diagnostic and do not
  independently gate the import smoke test. Venv bootstrap inherits other
  parent environment values, but removes Python import-path overrides and
  disables user site packages.
- Blanket symlink blocking was rejected as disproportionate for a
  user-controlled local installation (operator decision); the launcher check
  follows the managed interpreter symlink and the limitation is not fixed.
- For the remote pinned installation, the operator approved stable
  `vMAJOR.MINOR.PATCH` tags, with irregular historical tags excluded from the
  release baseline and `v0.1.2` as the first post-redesign release. The
  tag-triggered workflow responds to operator-created tags, validates the tag
  against the single runtime version source, and publishes a versioned source
  artifact plus `SHA256SUMS`. The remote bootstrap command is fixed to the
  exact release tag rather than a mutable branch reference. Every release
  version change must update that fixed-tag command in the maintained English,
  French, and Portuguese README quick starts. No-terminal installation is
  best-effort only: prompt-dependent operations must fail clearly and the
  project must not claim full non-interactive installation support while
  those prompts remain. The release asset names are
  `harpia-framework-vX.Y.Z.tar.gz` and `SHA256SUMS`; the checksum manifest
  contains the single release artifact digest, and the bootstrap binds both
  assets to one stable `releases/latest` response.
- Windows user paths (trail task 002B): managed Windows paths live under
  Local AppData `Programs/Harpia` with separate durable data under Local
  AppData `Harpia`; launcher paths and protected credential storage are
  deferred to later trail cards. No unprotected secret fallback or PATH
  changes are authorized.

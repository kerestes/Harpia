# Installation architecture

Installation, lifecycle, harness-registration, credential-boundary, and
update flow detail for Harpia's Linux installer. Cross-cutting boundaries
and invariants stay in `architecture.md`; forward-impact installation
decisions live in `decisions_installation.md`; ownership and entrypoints
live in `modules.md`; accepted residual risks are consolidated in
`decisions.md`.

Load this document only for work on the installer, updater, managed
runtime, launchers, or harness registration.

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

`LocalVenvBuilder` considers the runtime's base executable and either the
current executable outside a venv or the venv configuration's `executable`
entry. It requires absolute existing files, probes actual major/minor, and
uses isolated argv-only Python subprocesses to create a copied venv with pip.
It removes `PYTHONPATH` and `PYTHONHOME` and sets `PYTHONNOUSERSITE` for
those children; it does not search PATH for other interpreters. A nonzero
venv creation result stops rather than trying later candidates, an
operator-accepted residual (`R2-BASE-001`). Recovery guidance and the
limitations of the isolated reinstall fixture are in `docs/installation.md`.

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
  untimed and its protocol constant is unused by that probe; venv bootstrap
  inherits the parent environment except for the Python overrides described
  above; and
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


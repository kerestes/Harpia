---
signature_version: 2
task_id: HARPIA-OLLAYA-FIRST-ONBOARDING
kind: standard
status: deprecated
date: '2026-11-28'
module: legacy-archive
objective: Replace the current endpoint-first installer flow with an Ollaya-first
  onboarding sequence that detects the local default server, installs or starts Ollaya
  when authorized, helps the operator choose and bootstrap a decider model, confirms
  the selected model as Harpia's project default, and persists configuration only
  after a successful typed readiness check.
scope_summary: Implement Ollaya-first onboarding
keywords:
- a
- after
- an
- and
- as
- authorized
- bootstrap
- check
- choose
- configuration
- confirms
- current
- decider
- default
- detects
origin_task: null
replacement_task: .harpia/tasks/past/2026-11-28-HARPIA-COMMAND-EXPOSURE-DOWNLOAD-PROGRESS-CORRECTION.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: Implement Ollaya-first onboarding

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `Proceed with the canonical cycle` (2026-11-28)
- Origin task: none
- Replacement task: `.harpia/tasks/current.md` (launcher and download-progress correction)

## Objective

Replace the current endpoint-first installer flow with an Ollaya-first
onboarding sequence that detects the local default server, installs or starts
Ollaya when authorized, helps the operator choose and bootstrap a decider
model, confirms the selected model as Harpia's project default, and persists
configuration only after a successful typed readiness check.

## Context and approved decisions

- The repository and all maintained content must remain in English.
- The operator communicates with the architect in Portuguese; delegated agent
  instructions and repository changes must be in English.
- Harpia v0.1 supports Ollaya as its only decider provider. Other providers,
  including providers requiring API keys, are not supported in this task.
  The onboarding must state this limitation clearly to the user.
- The default local Ollaya endpoint is `http://127.0.0.1:11435`.
- Ollaya's liveness endpoint is `/`; local model discovery is `/api/tags`;
  model download is available through the Ollaya CLI/API; typed verification
  uses `/api/decide`.
- The current official Ollaya installer installs the binary and may configure
  a service, but it does not select or download Harpia's decider model.
  `ollaya run MODEL` starts the local server when needed and pulls/loads a
  model when required. A bare interactive `ollaya run MODEL` must not be used
  by the installer.
- The current Harpia flow asks for an endpoint before probing the default local
  endpoint or offering model bootstrap. This task replaces that order.
- If models are already available, the installer must ask which one to set as
  Harpia's default; it must not silently select the first or recommended model.
- If no model is available, the installer presents recommendations and a manual
  model-entry option, confirms the selected model, downloads it only after
  authorization, runs it, and tests it.
- Current approved recommendation labels are based on Ollaya's documented
  current model guidance: `decima:small` for CPU-friendly use,
  `winnow:e4b` as the recommended model for an 8 GB GPU,
  `pplx-decider:flash` for a 12 GB or larger GPU, `d1:3b` for a 6 GB GPU, and
  `snap:2b-q4_k_m` for a smaller GPU. Availability must still be validated
  against Ollaya; recommendation metadata is not proof that a model exists.
- CPU/GPU selection is used for recommendations and persisted as the existing
  compute target. This task does not modify a systemd unit or claim to force
  `OLLAYA_DEVICE` in an already-running external service.
- An alternate endpoint is requested only after the default local endpoint is
  unavailable and the operator confirms that an existing Ollaya decider is
  available elsewhere.
- Relevant context: `.harpia/context/index.md`,
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Add an explicit English v0.1 Ollaya-only provider message.
- Probe the default local Ollaya endpoint before asking for any URL.
- Distinguish local server unavailable, local server available with no models,
  and local server available with models.
- Detect the Ollaya CLI and, when authorized, invoke the unchanged official
  Ollaya installer through the existing controlled boundary.
- After installation, retry local liveness and use the local Ollaya CLI to
  bootstrap the selected model when necessary.
- Detect CPU/GPU capability and present CPU/GPU-aware recommendations.
- Present a numbered, Enter-based model menu with a manual model-entry option;
  full arrow-key terminal UI and new TUI dependencies are not required.
- When models exist, ask which model should become the Harpia default and
  require explicit confirmation before using it.
- When no model exists, ask for explicit download authorization, pull the
  selected model with visible progress, run/load it non-interactively, and
  validate it through the typed readiness probe.
- Support the alternate existing-Ollaya endpoint branch only for an existing
  Ollaya model; do not add remote model installation or API-key support.
- Add `decider.provider: ollaya` to the strict global configuration schema and
  persist the selected default model and compute target without adding migration
  logic for this pre-release schema.
- Preserve existing safe filesystem, authorization, manifest, and cleanup
  behavior.

### Excluded

- Any provider other than Ollaya.
- API-key storage, authentication headers, secrets, or remote-provider support.
- Automatic installation of system packages, GPU drivers, or distro-specific
  dependencies.
- Modifying systemd units, shell startup files, or external Ollaya service
  configuration to force CPU/GPU execution.
- Automatic selection of a model without user confirmation.
- Bare interactive `ollaya run` invocations that can block on a state prompt.
- Agent generation, harness file writes, uninstall changes, database changes,
  catalog/plugin systems, or unrelated CLI/MCP behavior.
- Reviewer, optional-gate, or context-reviewer execution at this checkpoint.

## Approved onboarding branches

1. Show the v0.1 Ollaya-only limitation and detect hardware.
2. Probe `http://127.0.0.1:11435/` and then `/api/tags`.
3. If the local endpoint responds:
   - with models: show them, ask which is the Harpia default, confirm it,
     run/load it, and perform typed readiness verification;
   - without models: show hardware-aware recommendations plus manual entry,
     confirm the selection and download authorization, pull/run/load it, and
     perform typed readiness verification.
4. If the local endpoint does not respond:
   - if the CLI is absent: ask authorization for the official installer;
     after success, retry the local endpoint;
   - if the CLI exists or installation succeeds: continue with model
     recommendation/bootstrap through the local CLI;
   - if local bootstrap is unavailable: ask whether the operator has an
     existing Ollaya decider at another URL; only then request the URL and an
     already-available model.
5. If the operator declines installation, download, external endpoint use, or
   default-model confirmation, stop without persisting the new configuration.
6. Persist configuration and ownership data only after endpoint, selected
   model, typed readiness, harness, and required confirmations succeed.

## Permitted files

- `src/harpia/install/**`
- `src/harpia/config/global_config.py`
- `templates/global/config.yml`
- `templates/global/README.md` only when required by the schema change
- `tests/test_install_*.py`
- `tests/test_project_config.py` only when required by the configuration change
- `.harpia/tasks/current.md`

Do not modify archived task history, context documents, catalogs, libraries,
agents, skills, `.opencode/**`, shell startup files, or user/system files.

## Acceptance criteria

- [x] The installer clearly states in English that v0.1 supports Ollaya only.
- [x] The default local endpoint is probed before any arbitrary URL prompt.
- [x] A responding local server with existing models presents the models and
      requires explicit confirmation of the Harpia default model.
- [x] A responding local server without models presents hardware-aware model
      recommendations and a manual-entry option.
- [x] A selected missing model is downloaded only after explicit authorization,
      with visible progress, then run/loaded and typed-tested.
- [x] The installer never uses a bare interactive `ollaya run MODEL` command.
- [x] If local Ollaya is unavailable, installation and alternate existing-Ollaya
      branches follow the approved order and decline safely without persistence.
- [x] A selected model must pass the existing typed `/api/decide` readiness
      check before configuration is written.
- [x] `decider.provider` is validated as exactly `ollaya` and persisted with the
      selected model and compute target.
- [x] CPU/GPU selection affects recommendations but does not claim to modify an
      external systemd service.
- [x] Existing authorization, path-safety, manifest, cleanup, and config
      preservation behavior remains green.
- [x] Tests do not contact live Ollaya, download live models, execute the
      official installer, install host packages, start services, or modify
      user/system configuration.

## Verification

- `bash -n install.sh`
- `uv run pytest tests/test_install_real.py tests/test_install_flow.py tests/test_install_script.py tests/test_project_config.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

The architect will run these commands after implementation and stop at the
implementation checkpoint under the operator's explicit review deferral.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2` — deferred by operator;
  not launched at the implementation checkpoint.
- Optional gates selected by the operator: none at the implementation
  checkpoint; QA and security review are deferred.
- Gate selections declined by the operator: none; the operator requested a
  temporary review deferral rather than a permanent gate decision.
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: deferred and required before any future promotion.
- Model-family diversity: no claim is made because reviewers are not being
  launched in this checkpoint.
- Operator override: after implementation, run the declared verification and
  stop without launching reviewers or gates so the operator can perform a
  manual installation test. This skips independent review and final context
  handoff for now; it is not evidence of review or promotion.

## Worktree plan

Not parallelized. Implementation takes place in the current worktree with
exclusive ownership of the permitted files.

## Risks and open decisions

- Ollaya model names, metadata, recommendation quality, and CLI behavior are
  external contracts and may change; unavailable recommendations must remain
  selectable only after validation or be reported as unavailable.
- Starting a model through the CLI can download large artifacts and take a long
  time; progress and cancellation behavior must remain observable.
- A local Ollaya service may be running under systemd with settings Harpia
  cannot change in this scope; CPU/GPU selection must not be represented as
  enforced service configuration.
- Alternate Ollaya endpoints may require authentication, which remains out of
  scope and must fail clearly rather than prompting for unsupported secrets.
- The schema provider field is a forward-compatible marker, not permission to
  implement other providers.

## Completion evidence

Implementation completed by `python-implementer`. During architect inspection,
the unsupported `ollaya run MODEL --non-interactive` flag was found and the
implementer corrected it to the documented typed `ollaya run MODEL --questions
... --format json STATE` invocation before verification.

The architect then ran the complete declared verification suite:

- `bash -n install.sh` — exit 0.
- `uv run pytest tests/test_install_real.py tests/test_install_flow.py tests/test_install_script.py tests/test_project_config.py` — exit 0; 68 passed.
- `uv run pytest` — exit 0; 111 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues found in 32 source files.
- `git diff --check` — exit 0.

No live Ollaya calls, model downloads, official installer execution, host
package installation, service start, or user/system configuration changes were
performed by verification. No reviewers, optional gates, or context reviewer
were launched, per the operator's explicit override. Manual operator testing
is pending; this task is not promoted.

## Deviation report and operator disposition

No findings have been produced. This is a new standard flow task, separate from
the promoted prerequisite-diagnostics correction. Any findings will be reviewed
after the operator's manual test and may require a separately authorized
corrective cycle.

Manual-test observations:

- **Low — ONBOARD-UX-001:** The numbered model menu rejects a model identifier
  typed directly at the numeric selection prompt. The manual-entry branch is
  available as option 2, but the prompt does not explicitly say to choose that
  option before entering a model name. Evidence: `pplx-decider-flash` produced
  `Invalid selection`. Potential solution: make the prompt wording explicit or
  accept a model identifier directly only when the manual-entry branch is
  enabled. Disposition: pending operator decision; no correction started.
- **Informational — ONBOARD-FLOW-002:** Selecting a recommendation and answering
  `n` to its download confirmation stops the installation with
  `Ollaya model download was not authorized`. This is the approved safe branch:
  no model and no validated decider means no configuration is persisted.

Additional manual verification on the installation host:

- `~/.config/harpia/config.yml` exists and validates successfully.
- It records provider `ollaya`, endpoint `http://127.0.0.1:11435`, model
  `pplx-decider:flash`, harness `OpenCode`, and compute target `cpu`.
- `ollaya list` and `/api/tags` report `pplx-decider:flash` with
  `parameter_size: 4B`.
- `ollaya ps` and `/api/ps` report the model loaded on `cpu`.
- The managed `bin/harpia --version` command returns `0.1.0`.
- The current `manifest.yml` records `.venv` only; the existing wrapper was
  preserved as an unowned file from an earlier incomplete attempt and is not
  included in current manifest ownership. This is recorded for later lifecycle
  cleanup analysis, not changed during this manual verification.

Corrective-cycle disposition:

- The operator requested a corrective-only cycle for the missing user-facing
  command launcher and hidden model-download progress.
- Accepted finding: **Medium — ONBOARD-PROGRESS-001**, `ollaya pull` runs through
  a captured subprocess, so a large download shows only the initial status and
  no live progress.
- Accepted finding: **Medium — ONBOARD-PATH-001**, the installed command works
  only through `~/.config/harpia/bin/harpia` and is not available as `harpia` in
  the user's existing `PATH`.
- Accepted scope also includes an end-of-installation message advising the user
  to open a new terminal or refresh shell command lookup if necessary.
- The operator authorized the corrective cycle and requested implementation,
  verification, and independent review without another manual-validation pause.

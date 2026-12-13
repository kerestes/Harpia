# Installation, update, and removal

Harpia's real installation is a staged, disposable-runtime workflow for
Linux. This page documents the full lifecycle: installation, updating the
managed runtime from a Harpia checkout, and removal. For the quick-start
commands, see the [README](../README.md).

## Installation pipeline

```text
install.sh
  -> prerequisite validation
  -> provider onboarding (Ollaya, Jev, or no decider)
  -> staging virtual environment
  -> clean source copy
  -> wheel build and installation
  -> managed import smoke test
  -> managed continuation
  -> configuration and launcher finalization
  -> harness MCP registration
  -> selected-harness health verification
  -> promotion or recovery
```

The dependency-light host phase validates the environment and prepares a
staging root. The managed interpreter then performs dependency-dependent
finalization. The runtime is promoted only after the wheel, installation,
import, configuration, and registration checks succeed.

`--dry-run` is a network-free, non-destructive validation and presentation
path. `--apply` performs the authorized installation. The current installer
is Linux-only and repository-source-only. Provider onboarding is explicit:
Ollaya, Jev, or a no-decider mode, each requiring separate authorization.
Credentials are stored only through Harpia's protected local secret store;
there is no environment-variable or keyring fallback.

## Update from a Harpia checkout

From the Harpia repository itself, update only the managed Python runtime:

```bash
cd /path/to/Harpia
harpia update
```

The command requires the current directory to be the canonical Harpia
checkout with its project metadata and repository markers. It validates the
active managed interpreter, builds and verifies a candidate virtual
environment, and performs dependency/import checks from a neutral directory
without inherited Python import path overrides. It promotes the candidate at
the stable managed `.venv` path and attempts cleanup and restoration if
promotion or final verification is interrupted or fails. Restoration failures
and cleanup warnings are reported separately. Configuration, launchers,
project data, harness files, and MCP schemas are not changed; concurrent
update/launcher activity is outside this local Linux MVP guarantee.

## Removal

Preview managed removal:

```bash
./uninstall.sh --dry-run
```

Apply managed removal:

```bash
./uninstall.sh --apply
```

The CLI also provides:

```bash
harpia uninstall --apply
```

Uninstallation requires explicit confirmation and preserves unrelated
harness settings, projects, models, and Ollaya resources.

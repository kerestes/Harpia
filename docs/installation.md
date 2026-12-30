# Installation, update, and removal

Harpia's real installation is a staged, disposable-runtime workflow for
Linux. This page documents the full lifecycle: installation, updating the
managed runtime from a Harpia checkout, and removal. For the quick-start
commands, see the [README](../README.md).

## Installation pipeline

```text
install.sh
  -> prerequisite validation
  -> harness detection and configuration-write authorization
  -> staging virtual environment
  -> clean source copy
  -> wheel build and installation
  -> managed import smoke test
  -> provider onboarding (Ollaya, Jev, or no decider)
  -> managed continuation
  -> staged configuration validation
  -> promotion
  -> launcher finalization and compatible harness MCP registration
  -> recovery on failure
```

The dependency-light host phase validates the environment and prepares a
staging root. The managed interpreter then performs dependency-dependent
finalization. The runtime is promoted after the wheel, installation, import,
and staged configuration checks succeed. Registration happens after promotion;
failure to complete any owned registration triggers recovery.

`--dry-run` is a network-free, non-destructive validation and presentation
path. `--apply` performs the authorized installation. The local `install.sh`
workflow is Linux-only and starts from a Harpia checkout. Without a checkout,
use the pinned remote bootstrap:

```bash
curl -fsSL https://raw.githubusercontent.com/kerestes/Harpia/v0.1.2/remote-install.sh | bash
```

The remote bootstrap binds the release metadata and both assets to one stable
release, verifies `SHA256SUMS`, extracts a safe temporary source tree, and
delegates to the existing installer. Its network origin is not independently
authenticated, and prompt-dependent operations are not fully non-interactive.

Fresh local or remote installation leaves System One undecided; use
`harpia systemone set` to configure it later and `harpia models` to manage model
preferences. Reinstallation preserves valid existing decider settings and model
preferences; invalid or unsafe configuration is not replaced. The installer
does not access credentials. It attempts registration with every compatible
detected harness and reports partial failures.

### Recovering a missing base Python

If update reports that no installation-associated base Python is usable,
restore the compatible Python installation or run `./install.sh --apply` from
a trusted checkout with a working supported host Python. Reinstallation is
interactive and can change the managed root, launchers, and supported harness
registrations; review its prompts and preserve any needed configuration first.
It requires the installer's normal prerequisites and a compatible harness.

Isolated evidence: `uv run --frozen --python /usr/bin/python3.11 pytest
tests/test_install_real.py::test_real_fixture_executes_installed_continuation -q`
exercises a fresh installation followed by reinstallation after invalidating
the managed venv's base home. It uses a temporary HOME, an offline fixture
package and simulated harnesses, with real venv creation and continuation
subprocesses. It does not exercise `install.sh`, a native harness, a clean
machine, or a real user installation; no native Windows recovery is established.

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
project data, and harness files are not changed by update; the updated runtime
can serve its own MCP tool schemas. Concurrent
update/launcher activity is outside this local Linux MVP guarantee.
After a successful update, run `harpia dev setup` manually in the checkout if
you need to refresh contributor resources; update does not run it. Preview with
`harpia dev setup --check` first; see [Project setup](project-setup.md) for
repair and refresh limitations.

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
harpia uninstall --dry-run
harpia uninstall --apply
```

Choose exactly one mode. CLI preview does not remove artifacts, but CLI startup
may create the managed root and write a log. Apply requires confirmation.
Removal deletes the managed global configuration, including global reviewer
and decider model settings; projects, credentials, external model artifacts,
Ollaya resources, and unrelated harness settings are preserved.

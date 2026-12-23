# Design

Product and interaction design principles and decisions for Harpia's
user-facing surfaces. This document holds design guidance that is
substantial, stable, and distinct from the core documents; the current
substantive content is the CLI presentation standard.

Owner: CLI adapter maintainers.

## CLI presentation standard

Operator-approved 2026-12-21 for the `cli-experience-evolution` trail
(task `HARPIA-CLI-EXPERIENCE-001-PRESENTATION-FOUNDATION`, card 001).
The shared implementation is
`src/harpia/adapters/cli/shared/presentation.py`, with `rich==15.0.0`
as a direct pinned dependency. Card 002
(task `HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION`,
operator-approved) wired the foundation: `status`/`doctor` are its first
command consumers, rendering their human output through the presenter
(`render_diagnostics`) and their `--json` output through `emit_json`. No
other command module imports the presenter.

### Palette

Basic rich style names only:

| State | Style |
|---|---|
| `ok`, `success` | green |
| `info`, `informational` | blue |
| `warning` | yellow |
| `error` | red |

Unknown states carry no style and render plain. Section titles are
bold; `label: value` lines are dim. The console factory disables rich
highlighting for deterministic output.

### Section titles

Approved section titles mirror the diagnostics result keys with human
labels: Version, Installation, Global configuration, Project,
Coordination index, Reviewers, Reconciliation, Findings, Developer setup.

### Findings

Findings render severity-ordered: `error > warning > info`, stable within
each severity. Severities outside that vocabulary sort last and render
plain. Each finding shows its severity (colored per the palette), code,
and remedy.

### Reviewer slots

The reviewer slot table has exactly the columns Agent, Model, Source,
Materialized status. A `None` model renders as an empty string.

Table cells are added as plain `str`, which rich parses as console
markup (accepted latent residual `R2-002-01`, not corrected): model
identifiers are opaque unvalidated strings and the engine's `[redacted]`
marker contains brackets, so schema-accepted bracketed model values can
silently lose information or raise an uncaught `MarkupError`. Guidance:
avoid square brackets in values rendered to the terminal/CLI tables,
because they can cause information loss or a crash. A `Text`-literal cell
fix would touch `presentation.py` and needs review agreement; see
`decisions.md`.

### JSON invariant

`--json` output stays byte-identical: `emit_json` is the only JSON helper
(`typer.echo(json.dumps(payload))` with default serialization), and no
renderer may touch the JSON path.

### FORCE_COLOR clamp (pinned 2026-12-21)

When the caller omits `force_terminal`, the console factory derives
terminal capability from the real stream TTY status: a non-TTY stream
never receives styling, independently of `FORCE_COLOR` (rich 15 otherwise
treats any non-empty `FORCE_COLOR`, including `FORCE_COLOR=0`, as a
terminal override). An explicit `force_terminal` remains the test/
developer hatch. `NO_COLOR` is honored natively by rich. This clamp is
the pinned contract for card 002 and later CLI presentation work.

## Installation and update presentation

The working tree uses the stdlib-only `install.terminal_progress` helper for
`install.sh --apply` and `harpia update`. On a stdout TTY it prints the
operator-approved HARPIA artwork, or the compact `────── HARPIA ──────`
rendering below 60 columns, and presents stage-labelled activity as complete
lines. `TerminalProgress` itself emits no banner or activity on non-TTY streams.
Remote bootstrap invokes the same install apply entrypoint.

The first corrective cycle (`HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001`)
protected the banner write: `TerminalProgress.__enter__` catches
`UnicodeEncodeError` and writes the ASCII fallback `------ HARPIA ------`,
suppressing a second encoding failure instead of aborting install or update.
The Unicode artwork is preserved on capable TTY streams; entrypoint tests
exercise both widths (30 and 80 columns) through the installer and updater
with strict ASCII TTY streams. Periodic activity tests now use a bounded
event wait rather than a narrow timing margin and assert no output after
shutdown. The remote integration test reaches a real installer activity stage
under a controlled PTY with fake network and synthetic venv failure; it does
not exercise a live installation. Installer and updater interruption after
activity begins is exercised through their entrypoints with isolated state.

CORR-002 fixed the TTY diagnostic/activity path only. CORR-003 then made
the shared writer comprehensive for the covered install/update surface:
`terminal_progress.write_safe_text`/`safe_print` (ASCII replacement, safe
omission only on a second `UnicodeEncodeError`) now back `TerminalProgress`
diagnostics/activity and the default `_print_progress`/`_render_pull_output`,
`installer.main` and `updater.main` failure, success, warning, conflict,
registration, and result reporting (including the no-compatible-harness
error), `ConsolePrompt` and managed-session prompt writes, continuation
diagnostics and JSON protocol writes, staging package-check helpers, and
onboarding endpoint prints. Focused tests cover strict-ASCII TTY/non-TTY
writes, prompt writes, entrypoint reporting, and continuation protocol
output; the architect-recorded complete suite for CORR-003 passed (2101
passed, 2 FastMCP deprecation warnings). Accepted residuals are not fixed:
`ConsolePrompt` stdin decoding via `input()` can still fail on strict
stdin; the installer default `_print_progress` still emits progress lines
on non-TTY streams; test-strength gaps remain (public no-compatible
coverage, omission contract, ASCII-only onboarding fixtures, indirect
acceptance evidence); and dry-run (`install/cli.py`) and uninstaller
(`install/uninstaller.py`) direct `print` writes were explicitly excluded
from CORR-003 scope. Prompt-boundary enforcement as a future risk and the
startup-log scope observation remain unresolved outside that encoding scope.

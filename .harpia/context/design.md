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
as a direct pinned dependency. The foundation is not yet wired to any
command: no command module imports the presenter and no existing command
output changes; card 002 wires `status`/`doctor` to it.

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
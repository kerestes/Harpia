# Harpia

Harpia is a project-aware agent workflow framework. It helps initialize a
project, collect and evaluate stack proposals, and compose reusable agent
guidance from project context, approved technologies, and task needs.

The MVP already includes project initialization, a declarative stack catalog,
read-only stack discovery and support lookup, and a portable library of agents
and skills. Full stack implementation through `implement_stack` is the next
major capability; the roadmap below distinguishes planned work from what works
today.

## Contents

- [What Harpia does](#what-harpia-does)
- [Current capabilities and limits](#current-capabilities-and-limits)
- [Get started](#get-started)
- [Use Harpia](#use-harpia)
- [Stack catalog](#stack-catalog)
- [Architecture](#architecture)
- [Roadmap](#roadmap)
- [Development](#development)
- [Documentation](#documentation)
- [License](#license)

## What Harpia does

Harpia keeps project setup and agent guidance explicit and portable. It uses
typed application requests behind its CLI and MCP adapters, a versioned
declarative catalog, project-local context, and registered agent/skill
resources.

Its guiding ideas are:

- **Keep context focused.** Index project facts and load only the documents
  relevant to the current task.
- **Keep decisions and actions separate.** Stack discovery proposes; approved
  plans and operator confirmation govern changes.
- **Use evidence-based review.** Independent reviewers and gates provide
  findings; the operator decides whether to accept, correct, or promote.

## Current capabilities and limits

### Available now

- `harpia init` initializes the invocation directory, writes project metadata
  and context, registers the project, and materializes the planner,
  `project-discovery`, and independent reviewer pair for supported harnesses.
- `decide_stack` returns catalog-backed, read-only technology proposals for a
  registered project. It does not approve or implement a complete stack.
- `check_stack_compatibility` checks one catalog technology at a time; it does
  not evaluate full stack combinations.
- The MCP server exposes status, stack discovery, single-technology support
  lookup, and task-signature operations over `stdio`.
- The 86-resource agent and skill library supports typed role, approved-plan,
  task, invocation, and verification composition. Skill resolution does not
  grant permissions.
- The Linux installer and uninstaller support explicit preview and apply paths.

### Not implemented yet

- `implement_stack`, including stack-driven developer identity generation and
  stack scaffolding.
- Full stack compatibility evaluation and approval.
- Automatic stack-selected skill/agent materialization during `harpia init`.
- The planned MCP gate-selection, finding-alert, and task-search capabilities
  listed in the [roadmap](#roadmap).

Catalog entries describe the current proposal space; they do not mean every
combination has complete implementation support.

## Get started

### Install Harpia

The managed installer is currently Linux-only. From a Harpia repository
checkout, preview its actions first:

```bash
./install.sh --dry-run
```

Apply is explicit and may perform the authorized Ollaya onboarding and managed
installation:

```bash
./install.sh --apply
```

The installer does not modify shell startup files, install GPU drivers, or
remove Ollaya, models, or project files. See [Use Harpia](#use-harpia) for
initializing a project after installation.

Preview and apply managed removal with:

```bash
./uninstall.sh --dry-run
./uninstall.sh --apply
```

The CLI also provides `harpia uninstall --apply`.

### Set up a development checkout

Harpia targets Python 3.11–3.15 and uses `uv` for development:

```bash
uv sync --group dev
uv run harpia --version
```

## Use Harpia

### Initialize a project

From the project directory you want to initialize, run:

```bash
harpia init
```

Initialization asks for project details and policy confirmation before writing
project or registry data. It creates the initial `.harpia/` metadata/context and
supported harness onboarding files. This is not full stack scaffolding.

### Use the MCP server

Launch the local server with:

```bash
harpia-mcp
```

It communicates over `stdio`. Protocol responses use stdout; diagnostics use
stderr. The current decision tools are read-only: `decide_stack` proposes
technologies, while `check_stack_compatibility` checks one catalog entry.

### Agents and skills

Canonical agent and skill sources live in `libraries/agents/` and
`libraries/skills/`. Harpia resolves skills explicitly from an agent role,
approved stack plan, task/invocation selection, or verification selection.
Harness-specific files are separate local materializations; the ignored
repository-root `.opencode/` directory is not a canonical source.

## Stack catalog

The catalog in [`catalog/stacks/`](catalog/stacks/README.md) defines the initial
technology choices and contextual questions used by stack discovery. It
includes backend languages and frameworks, frontend rendering choices,
relational and document data models, concrete databases, and auxiliary stores.

`decide_stack` may return multiple proposals or unresolved choices. A proposal
is not a selected or fully supported stack, and the catalog does not yet define
all compatibility or implementation behavior.

## Architecture

The CLI and MCP are adapters over shared typed requests and application
use-cases:

```text
CLI input -> CLI translator ---\
                                -> typed request -> engine/use case
MCP input -> MCP translator ---/                         |
                                             decider -> proposal/result
                                             approved plan -> scaffolder
```

The decider proposes and evaluates; it does not write project files. The
scaffolder owns bounded project-file planning and writes. Project and user
configuration remain file-based; Harpia has no database, generic plugin
runtime, dynamic CLI manifest, or event bus.

## Roadmap

The sequence below reflects the current MVP direction; no delivery dates are
promised.

1. **In progress — Stack implementation.** Finish the stack-specific skills
   needed by `implement_stack`, which will compose developer identities from
   the approved stack and relevant practices/context.
2. **Next — MCP gate selection.** Select relevant optional gates from structured
   task scope, using deterministic mapping as the authority and Ollaya as an
   advisory scope checker. Gate launch still requires explicit operator
   confirmation. See the
   [gate-selection report](docs/ollaya-gate-selection.md).
3. **Then — Review-finding alerts.** Identify possible evidence, scope, or
   criterion inconsistencies for human review. The System One reports do not
   support autonomous finding adjudication, correction, or promotion:
   [alert triage](docs/system-one-alert-triage.md) and
   [finding review](docs/system-one-finding-review.md).
4. **Later — Future-task search by compact headers.** Search future task
   records using compact metadata before expanding full task content. The
   existing benchmark tests historical-task queries; it is experimental
   evidence, not a production search feature or approved threshold:
   [history-query benchmark](docs/system-one-history-query-benchmark.md).

## Development

From a development checkout:

```bash
uv sync --group dev
uv run pytest
uv run ruff check .
uv run mypy
uv build --wheel
```

Run `uv run harpia --help` for the current CLI commands.

## Documentation

- [Stack catalog](catalog/stacks/README.md)
- [Agent and skill library](libraries/skills/README.md)
- [Harpia development context index](.harpia/context/index.md)
- [Module map](.harpia/context/modules.md)
- [Ollaya gate-selection report](docs/ollaya-gate-selection.md)
- [System One alert-triage report](docs/system-one-alert-triage.md)
- [System One finding-review report](docs/system-one-finding-review.md)
- [Task-history query benchmark](docs/system-one-history-query-benchmark.md)

All maintained project source, tests, agents, skills, tasks, and documentation
are written in English.

## License

Harpia is distributed under the [MIT License](LICENSE).

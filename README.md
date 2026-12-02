# Harpia

Harpia is an initial Python framework scaffold for project-aware agent
workflows. Its target design is for the CLI and MCP server to translate
different inputs into shared typed requests and application use cases. The
current entrypoints are minimal; this shared request/engine flow is not
implemented yet.

Harpia aims to make project setup and agent workflows portable across OpenCode,
Claude Code, Codex, and other compatible harnesses. Its reusable agent and skill
libraries are content files; its stack catalog and templates describe what
Harpia can safely generate.

## Design principles

Harpia is built around two experience-based operating principles:

1. **Keep context focused.** Models need enough context to understand a project,
   but large undifferentiated context can make relevant guidance harder to use
   consistently. Harpia favors an indexed context, small explicit tasks, and
   loading only the context relevant to the current work. TDD gives
   implementation an executable behavioral target early and helps expose
   omissions and drift.
2. **Use independent, diverse review.** Reviewers from different model families
   can have different strengths and blind spots. Harpia's review process favors
   independent initial reviews before findings are compared. Diversity can
   improve review coverage, but it does not guarantee correctness or replace
   evidence and operator judgment.

These principles describe Harpia's working approach; they are not guarantees
that every model behaves identically.

## Target architecture

CLI and MCP are separate adapters over one application engine:

```text
CLI input -> CLI translator ---\
                                -> typed request -> engine/use case
MCP input -> MCP translator ---/                         |
                                             decider -> plan/result
                                             confirmation -> scaffolder
```

Translators map interface inputs to typed requests. The engine coordinates use
cases. The decider evaluates project facts against the catalog and returns
questions, recommendations, or plans; it does not write files. The scaffolder
previews and applies approved file changes.

Harpia starts without a database, a generic plugin runtime, a dynamic CLI
manifest, or an event bus. Project metadata, catalogs, and context use readable
YAML, JSON, and Markdown files.

User-global settings are stored in the operating system's Harpia config
directory via `platformdirs`; project metadata remains in
`.harpia/project.yml`. Packaged agent/skill libraries, catalogs, and templates
are installed as Harpia resources. An installer must preserve an existing
global config.

## Repository map

- `src/harpia/` — Python package and its CLI, MCP, engine, decision, catalog,
  scaffolding, and configuration boundaries.
- `libraries/agents/` and `libraries/skills/` — reusable content distributed
  to initialized projects.
- `.harpia/` and `libraries/` are the tracked, harness-neutral sources.
  Harness-specific files are imported/generated into native folders; the
  repository-root `.opencode/` is local and Git-ignored.
- `catalog/stacks/` — stack manifests. The catalog intentionally starts empty;
  adding a stack requires an explicit, reviewed definition.
- `templates/project/` — project context skeleton and harness-neutral
  `AGENTS.md` entrypoint.
- `templates/stacks/` — stack-specific starter files, to be added with approved
  catalog entries.
- `.harpia/` — Harpia's own project context, agents, skills, and task process.
- `tests/` — automated tests.

See [`.harpia/context/index.md`](.harpia/context/index.md) for the context entry
point and [`.harpia/context/modules.md`](.harpia/context/modules.md) for the
module map.

## Development setup

Harpia targets Python 3.11 through 3.15. Python 3.14 is the recommended local
development version.

```bash
uv sync --group dev
uv run harpia --version
uv run pytest
uv run ruff check .
uv run mypy
```

### Linux installer

The installer retains an explicit non-destructive preview:

```bash
./install.sh --dry-run
```

Phase 1 installation is explicit and uses the repository root as its source:

```bash
./install.sh --apply
```

It creates the platformdirs-managed `.venv`, runs `python -m pip install .`
from the repository root, and installs a managed `harpia` command that invokes
the virtual-environment interpreter directly. It detects Ollaya (never Ollama),
discovers models through `/api/tags`, verifies the selected decider through typed
`/api/decide` data, records the selected harness and up to three model
preferences, and writes the validated schema-version-1 configuration (including
`decider.compute_target` and `harness.model_preferences`) and ownership manifest
without overwriting existing files. A pre-existing `harness.yml` is preserved as
unowned legacy content. If Ollaya is absent, the exact official installer
command is displayed and requires explicit authorization. GPU detection reports
capability only; Harpia does not install drivers. No shell startup files or
harness agents are modified.

The Linux-only uninstaller supports a non-destructive preview and an explicit
apply:

```bash
./uninstall.sh --dry-run
./uninstall.sh --apply
harpia uninstall --apply
```

It reads only the version-1 `manifest.yml` at Harpia's platformdirs-managed
installation path. Apply shows the ownership plan and requires confirmation,
then removes only unchanged manifest-owned files and directories in Harpia's
approved namespaces: the managed `.venv`, `bin/`, and `runtime/` only. The
Phase 1 layout is `<managed-installation-path>/.venv` and
`<managed-installation-path>/bin/harpia`. File entries require a matching
SHA-256 digest; conflicts, unreadable targets, and symlinked
path components are preserved and reported. Global configuration, projects,
harness files, Ollaya, models, drivers, and external runtimes are preserved.
Partial apply failures identify completed, failed, and remaining targets. Missing
manifests and refused confirmations are safe no-ops.

The MCP server can be launched with:

```bash
uv run harpia-mcp
```

It communicates over `stdio`; protocol responses use stdout, so diagnostics
belong on stderr.

## Current scope

The repository contains the initial architecture and content scaffold, plus
minimal CLI and MCP entrypoints. Project initialization, stack recommendation,
confirmation, library upgrades, and project scaffolding are not implemented
yet. Harness-specific agent/skill import commands are also not implemented.
No production stack is advertised by the empty catalog.

## Language

All maintained repository content, source code, tests, agent and skill
definitions, and generated starter documentation are written in English.

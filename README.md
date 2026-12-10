<p align="center">
  <img src="./logo_harpia.jpeg" alt="Harpia logo" width="720">
</p>

# Harpia

### Hybrid Agent Routing & Pruned Index Architecture

**A project-aware framework for disciplined AI-assisted software engineering.**

Harpia brings together three capabilities that are often developed separately:
harness-neutral agents, composable skills, and complex engineering pipelines
with explicit human checkpoints and verifiable evidence. Instead of offering
only a collection of prompts, only a skill library, or only a workflow runner,
Harpia dynamically resolves which agents and skills belong to a task and
composes them into a bounded plan based on project context, approved
technology choices, task scope, and verification requirements.

The result is a project-aware system for AI-assisted software engineering.
Agents can investigate, implement, test, review, and maintain context; skills
provide focused technical knowledge; pipelines coordinate those
responsibilities; and the human operator remains in the loop for authorization,
exceptions, architectural decisions, and promotion. MCP connects Harpia to
compatible harnesses and tools, while structured `.harpia` context and task
records preserve what is true, why decisions were made, and which evidence
supports a change.

Harpia adds a bounded **System One** decision-support layer to this
architecture. It can help classify context, evaluate catalog-backed
technology proposals, and recommend optional gates while more capable
System Two agents handle architecture, implementation, testing, and review.
System One informs engineering decisions; it does not silently authorize
changes or replace human judgment.

> **AI proposes. Engineering evidence informs. Humans authorize.**

## Contents

- [Core premises](#core-premises)
- [What Harpia does today](#what-harpia-does-today)
- [Quick start](#quick-start)
  - [Installation pipeline](#installation-pipeline)
  - [Project initialization pipeline](#project-initialization-pipeline)
  - [Developer setup pipeline](#developer-setup-pipeline)
- [Code architecture](#code-architecture)
- [Dynamic agent and skill composition](#dynamic-agent-and-skill-composition)
- [Agent pipeline](#agent-pipeline)
- [The canonical engineering cycle](#the-canonical-engineering-cycle)
- [Architect commands](#architect-commands)
- [MCP interface](#mcp-interface)
- [Project context and task governance](#project-context-and-task-governance)
- [System One: local decision support](#system-one-local-decision-support)
- [Repository structure](#repository-structure)
- [Current limitations](#current-limitations)
- [Development](#development)
- [Uninstall](#uninstall)
- [License](#license)

## Core premises

Harpia is built around a small set of engineering premises. They are
risk-reduction principles, not guarantees of correctness.

### Test-driven development preserves intent

Long AI-assisted sessions can gradually lose the original requirements.
Writing tests before implementation turns the approved behavior into an
executable specification that remains available after the model's initial
context has changed.

For behavior-changing work, Harpia treats TDD as part of the engineering
control system:

```text
Focused context
      |
      v
Understanding of requirements
      |
      v
Executable specification — RED
      |
      v
Implementation — GREEN
      |
      v
Refactoring and verification
```

### Model diversity reduces correlated errors

A model reviewing its own implementation can reproduce the assumptions that
caused the original defect. Independent reviewers from different model
families tend to expose more varied interpretations, omissions, and
hallucinations than a homogeneous review setup.

Harpia therefore prefers separate implementation and review models, ideally
from different families or providers. Diversity does not create statistical
independence and does not guarantee correct software; it increases the
opportunity to find correlated mistakes.

### Deterministic boundaries surround probabilistic reasoning

Typed requests, catalog validation, task contracts, permission boundaries,
bounded writes, tests, and review evidence constrain the places where models
can make decisions. Probabilistic agents operate inside those boundaries
instead of becoming the entire application architecture.

## What Harpia does today

Harpia is an early-stage MVP. The current implementation provides:

- project initialization and local project registration;
- a separate contributor setup flow for the Harpia checkout;
- structured project context and task-governance skeletons;
- canonical planner, adopter, context-reviewer, and independent reviewer
  materialization;
- a registry of 73 portable, harness-neutral skills;
- typed hierarchical skill composition;
- OpenCode, Codex, and Claude Code materialization;
- declarative catalog-backed technology discovery;
- Ollaya-backed read-only decision support;
- an MCP server with status, catalog, task, gate, stack, and skill tools;
- a Linux installation and removal lifecycle with staging and recovery.

The following are not complete production capabilities:

- complete stack compatibility approval;
- generation of application source code from a selected stack;
- fully automated end-to-end agent orchestration;
- production historical-task retrieval;
- hardware-aware execution scheduling;
- complete native permission enforcement across every harness.

Agent instructions and governance contracts describe the canonical engineering
cycle, but Harpia does not yet claim to be a fully automated orchestration
engine.

> The read-only `harpia_review_findings` MCP operation is part of the active
> review-finding extension. Its contract is documented below; availability
> depends on whether the installed build includes that extension.

## Quick start

### Install on Linux

From a Harpia repository checkout, preview the installation:

```bash
./install.sh --dry-run
```

Apply the installation explicitly:

```bash
./install.sh --apply
```

The installer supports Python 3.11–3.15 and may perform the Ollaya onboarding
that you authorize. It does not modify shell startup files, install GPU
drivers, or remove Ollaya, models, or project files.

### Update from a Harpia checkout

From the Harpia repository itself, update only the managed Python runtime:

```bash
cd /path/to/Harpia
harpia update
```

The command requires the current directory to be the canonical Harpia checkout
with its project metadata and repository markers. It validates the active managed
interpreter, builds and verifies a candidate virtual environment, and performs
dependency/import checks from a neutral directory without inherited Python import
path overrides. It promotes the candidate at the stable managed `.venv` path and
attempts cleanup and restoration if promotion or final verification is
interrupted or fails. Restoration failures and cleanup warnings are reported
separately. Configuration, launchers, project data, harness files, and MCP
schemas are not changed; concurrent update/launcher activity is outside this
local Linux MVP guarantee.

### Initialize a project

```bash
cd /path/to/your/project
harpia init
```

Initialization collects project information, model declarations, and
repository-policy preferences. The operator confirms the policy before Harpia
writes project or registry data.

### Prepare a Harpia contributor checkout

From the Harpia repository itself:

```bash
harpia dev setup
```

This is different from `harpia init`: it prepares the Harpia checkout as a
contributor project and installs the curated contributor profile for the
configured harness.

### Start the MCP server

```bash
harpia-mcp
```

The server communicates over `stdio`.

## Installation pipeline

The real installation is a staged, disposable-runtime workflow:

```text
install.sh
  -> prerequisite validation
  -> Ollaya onboarding and model liveness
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
path. `--apply` performs the authorized installation. The current installer is
Linux-only and repository-source-only.

## Project initialization pipeline

`harpia init` is a typed CLI-to-engine workflow:

```text
harpia init
  -> invocation-directory and conflict validation
  -> repository and model interaction
  -> repository-policy selection
  -> explicit operator confirmation
  -> typed engine request
  -> context and task skeleton
  -> planner/adopter/reviewer materialization
  -> bounded project-file writes
  -> installation-local project registration
```

Initialization:

- targets the current invocation directory;
- stops before interaction or writes when hard conflicts are found;
- creates `.harpia/project.yml` and the structured context/task skeleton;
- materializes canonical agents for the configured harness;
- preserves unrelated native harness files;
- requires confirmation before replacing exact Harpia targets;
- writes through a bounded writer with path validation and rollback;
- does not generate application source or infer a complete technology stack.

The supported native harnesses are OpenCode, Codex, and Claude Code.

## Developer setup pipeline

`harpia dev setup` prepares the Harpia repository for governed development:

```text
harpia dev setup
  -> Harpia checkout validation
  -> installed-core and global-harness validation
  -> local project metadata normalization
  -> curated contributor-agent planning
  -> registered-skill materialization
  -> installation-local project registration
  -> bounded rollback on registration failure
```

The developer profile gives implementation work a repository-bounded scope and
gives the architect typed Git inspection and coordination authority. Native
harness limitations are disclosed as best-effort boundaries rather than
claimed as complete runtime enforcement.

## Code architecture

Harpia keeps protocol adapters, application behavior, decision support, and
filesystem writes separate:

```text
CLI adapter --------\
                     -> typed request -> engine use case
MCP adapter --------/                         |
                                   catalog / decider
                                   agents / skills
                                             |
                              approved plan -> bounded writer
```

The main boundaries are:

| Boundary | Responsibility |
|---|---|
| `adapters/cli` | Terminal syntax, interaction, and CLI presentation |
| `adapters/mcp` | MCP schemas, translation, and result presentation |
| `engine` | Typed requests, dispatch, and application use cases |
| `decider` | Ollaya-backed structured decision support |
| `catalog` | Versioned YAML technology and question resources |
| `agents` | Agent registry, role planning, and native materialization |
| `skills` | Skill registry, composition, loading, and materialization |
| `permissions` | Effective capability and scope resolution |
| `scaffolding` | Bounded project-file application and rollback |
| `config` | Project/global configuration and local project registry |
| `install` | Linux onboarding, staging, continuation, registration, and removal |

The decider proposes decisions and plans; it does not write project files.
The scaffolding writer owns authorized, bounded project-file writes.
Configuration, project context, tasks, and catalogs are file-based. Harpia
does not add a database or a generic dynamic plugin runtime.

## Dynamic agent and skill composition

Harpia does not treat agents and skills as an undifferentiated prompt
collection. It resolves them through explicit, typed inputs:

```text
Registered agent roles
          +
Approved catalog plan
          +
Task or invocation context
          +
Verification requirements
          |
          v
Resolved skill plan
          |
          v
Resolved agent plan
          |
          v
Optional native materialization
```

Composition can include:

- role-bound skills;
- skills required by an approved technology plan;
- contextual skills selected for a task;
- verification skills selected for the final review stage.

The registry validates metadata, activation rules, relationships, conflicts,
dependencies, and source paths. Harpia does not infer arbitrary skills from
free-form text, aliases, candidate lists, or model output.

Selecting a skill does not grant execution permission. Effective permissions
are resolved separately and are narrowed by systemic protections, project
policy, task scope, component scope, invocation scope, and harness
capabilities.

## Agent pipeline

Harpia has two different agent flows: project bootstrap and normal
development. They must not be confused.

### Project bootstrap

`planner` and `adopter` are initialization agents. They are not inserted into
every development task.

For an empty starter repository:

```text
Empty repository
      |
      v
Planner
      |
      v
Initial project context and plan
```

For a repository that already contains source code:

```text
Existing repository
      |
      v
Adopter
      |
      v
Repository discovery and initial project context
```

The `planner` is used to understand and plan an empty project. The `adopter`
is used to inspect and establish Harpia context around an existing codebase.
Both are invoked during project initialization when appropriate; they are not
the normal implementation path.

### Normal development

The development pipeline starts with the architect and the approved task:

```text
Human operator
      |
      v
Architect and approved task
      |
      v
Implementation agent — tests first
      |
      v
Centralized verification
      |
      +------------------+------------------+
      v                  v                  v
 Reviewer 1        Reviewer 2       Selected specialist gates
      \                  |                  /
       +-----------------+-----------------+
                         v
               Consolidated deviation report
                          |
                          v
             Harpia MCP finding analysis
                          |
                          v
                  Operator disposition
                    /            \
                   v              v
             Correction      Context reviewer
                                     |
                                     v
                              Final promotion
```

The independent reviewers produce their initial assessments without reading
one another's reports. Optional specialist gates are selected according to
task scope and operator authorization. After the architect consolidates the
reports, it calls the read-only `harpia_review_findings` operation before
operator disposition. The operation is advisory: pending, uncertain, or
unavailable results remain visible and do not correct findings, change
severity, or promote a task. The mandatory reviewer pair and final context
review are separate from optional gate selection.

## The canonical engineering cycle

Harpia's canonical cycle is task-centered:

```mermaid
flowchart TD
    O[Human operator] --> A[Architect]
    A --> T[Approved active task]
    T --> D[Implementation agent: tests and implementation]
    D --> V[Architect: verification]
    V --> R1[Independent reviewer 1]
    V --> R2[Independent reviewer 2]
    V --> G[Authorized specialist gates]
    R1 --> F[Consolidated findings]
    R2 --> F
    G --> F
    F --> A2[Harpia MCP: finding analysis]
    A2 --> H{Operator disposition}
    H -->|Corrective work| D
    H -->|Proceed| C[Context reviewer]
    C --> P[Architect validation]
    P --> E[Authorized promotion]
```

The active task is the shared engineering contract. It records:

- objective, scope, and non-goals;
- permitted files and changes;
- acceptance criteria;
- verification commands and evidence;
- reviewer and gate responsibilities;
- corrective-task lineage;
- operator decisions and authorized bypasses;
- completion evidence and lifecycle status.

Verification evidence must correspond to the repository state under review.
Corrective changes require renewed verification before a new review.

## Architect commands

These are agent-level instructions, not standalone CLI commands.

### Start the approved cycle

```text
Proceed with the canonical cycle.
```

Use this only after the plan and scope have been approved. The architect then
creates or activates the task contract, delegates the named implementation
role, runs the declared verification, launches independent review, consolidates
findings, runs the advisory finding analysis, and waits for operator
disposition.

### Analyze unresolved questions

```text
Are there any open questions remaining?
```

This is the final open-question analysis before implementation. The architect
re-reads the approved plan, decisions, context, repository, and relevant tests,
then reports only unresolved decisions that could affect the implementation.

This instruction does not:

- authorize implementation;
- delegate agents;
- launch reviews;
- create or modify the active task;
- promote a task.

Generic instructions such as “continue” do not replace the explicit
authorization to start the canonical cycle.

## MCP interface

Harpia exposes a local `stdio` MCP server. The MCP adapter translates tool
arguments into the same typed requests used by the CLI and presents shared
engine results.

| Tool | Purpose | Writes |
|---|---|---|
| `harpia_status` | Return installed version and service status | No |
| `decide_stack` | Produce read-only catalog-backed technology proposals from a project description (project-independent; no directory or registration required) | No |
| `check_stack_compatibility` | Look up one technology in the declarative catalog | No |
| `implement_stack` | Materialize agents and skills for an explicit approved plan | Bounded project writes |
| `sign_task` | Create the exact instance's `current.md` containing only the serialized signed header | Bounded project writes |
| `select_gates` | Classify available optional gates using the current task header and configured decision support | No |
| `harpia_review_findings` | Analyze supplied review findings against the local current task | No |
| `search_skills` | Search contextual skill descriptions and return metadata | No |
| `load_skill` | Load metadata and the full body of one contextual skill | No |

Important boundaries:

- `decide_stack` proposes; it does not approve compatibility or generate
  application source;
- `check_stack_compatibility` checks one catalog technology and does not
  evaluate complete combinations;
- `implement_stack` applies an explicit plan and does not scaffold the
  application;
- `sign_task` creates only the signed header in the resolved instance
  (never accepts a task body) and does not authorize implementation;
- `select_gates` returns a pending/manual result when decision support is
  unavailable rather than silently selecting all or no gates;
- `harpia_review_findings` is a read-only review-of-reviews operation; it does
  not correct findings, promote tasks, or replace architect/operator
  disposition;
- skill search and loading are contextual resource operations, not permission
  grants.

### Findings and review-of-reviews

A **finding** is an observation produced during review that may represent a
confirmed bug, a deviation from an acceptance criterion, a scope violation, a
test or evidence gap, or a possible structural, security, or architectural
problem. A finding is not automatically a confirmed defect merely because a
reviewer reported it.

The `harpia_review_findings` tool receives supplied findings and compares them
with the local current task and project context. It can help analyze:

- whether the evidence supports the finding claim;
- whether the claim is inside or outside the task scope;
- whether the claimed behavior is reachable under the current contracts;
- whether the proposed solution is proportionate;
- whether the claim matches the acceptance criteria.

The tool returns structured signals such as `alert_detected`,
`human_review_required`, or `no_suspicion_detected`, while preserving the
original findings. It is a System One classifier for reviewing review output,
not an authority for truth, severity, correction, residual-risk acceptance, or
promotion. Uncertain or conflicting results remain visible for architect or
operator disposition.

## Project context and task governance

Harpia separates current project knowledge from task history:

```text
.harpia/
├── context/
│   ├── index.md
│   ├── current_state.md
│   ├── architecture.md
│   ├── modules.md
│   └── decisions.md
└── tasks/
    └── current.md
```

The context index routes agents to relevant, maintained facts. The task record
defines the current scope and evidence. Context describes what is true now;
task history records what happened, why decisions were made, and which
exceptions were authorized.

The `context-reviewer` maintains the context after implementation and review.
Context should be maintained rather than accumulated as an unbounded activity
log.

## System One: local decision support

Harpia separates agent responsibilities from model identities. A project may
use different models for implementation, architecture, and independent review.
The preferred review arrangement uses different model families when the
environment makes that possible.

```text
Approved task
      |
      v
Implementation model
      |
      v
Verified changes
      |
      +-------------------+
      v                   v
Independent model A   Independent model B
      \                   /
       +-----------------+
               v
     Consolidated engineering evidence
```

System One is the bounded decision-support side of Harpia's hybrid design. It
handles small, structured questions that do not require a large model to
perform the entire engineering task. Current and developing uses include:

- catalog-backed technology discovery;
- project and context classification;
- optional gate recommendation;
- review-of-reviews and finding analysis;
- identification of missing evidence or possible scope expansion.

System Two agents handle work that requires deeper contextual reasoning,
including architecture, implementation, test design, independent review, and
the consolidation of engineering evidence.

### Current execution model

System One can use the configured Ollaya-compatible service or the authenticated
Jev/TypeSafe service. It can also be explicitly disabled with
`decider.provider: none`; disabled mode does not construct an HTTP client or
look up credentials, while unrelated MCP tools remain usable. Jev credentials
are resolved only through Harpia's protected local secret file at
`<platformdirs user data path>/harpia/secrets/jev` (separate from the
disposable managed installation root). Harpia does not silently switch providers
or fall back from one provider to another. The directory is protected with mode
`0700` and
the credential file with mode `0600`; unsafe, symlinked, non-regular, or
incorrectly owned paths fail closed. The file is read once per MCP process for
the first Jev-backed decision request and is reread after a process restart.
There is no keyring migration, environment fallback, or secret-management CLI.

Provider clients make at most three total attempts. They retry connection or
pre-transmission failures and HTTP 408, 429, and 5xx responses, honor a valid
`Retry-After` value up to five seconds per wait, and use 0.5-second/1-second
fallback waits. Read timeouts and semantic, authentication, validation,
model, malformed-response, and state failures are terminal. Retries can
increase provider cost and latency, so diagnostics remain sanitized and do not
include credentials or response bodies. Ollaya retains the configured request
timeout (120 seconds in the template); newly generated Jev configuration uses
30 seconds for requests and 5 seconds for connection establishment.

Jev model discovery may return an alias while a response reports the effective
model. That behavior is preserved. The finding-review confidence policy stays
provider-neutral; current Jev and Ollaya calibration evidence is not assumed to
be equivalent.

System One may recommend or classify. It must not silently dismiss findings,
authorize implementation, approve architectural changes, or promote tasks.

## Repository structure

| Path | Purpose |
|---|---|
| `src/harpia/` | Python application and adapters |
| `catalog/stacks/` | Declarative technology-discovery resources |
| `libraries/agents/` | Canonical harness-neutral agent resources |
| `libraries/skills/` | Canonical portable skill resources and registry |
| `templates/` | Project, global-configuration, and stack templates |
| `.harpia/` | Harpia's own project context and task governance |
| `tests/` | Unit, integration, packaging, and isolated lifecycle tests |

Harpia's `.harpia/` context is its own development context. Distributable
agent and skill resources remain under `libraries/`.

## Current limitations

Harpia currently does not guarantee:

- fully offline operation;
- complete data privacy for every configured inference service;
- automatic hardware scheduling;
- complete native runtime enforcement in every harness;
- fully automated implementation and promotion;
- complete stack compatibility evaluation;
- application source generation from catalog selections.

Real Codex and Claude Code CLI interoperability depends on those executables
being available in the environment. Native permission behavior also depends on
the capabilities of each harness; Harpia reports unsupported boundaries as
best-effort rather than pretending that every harness enforces the same model.

## Development

Harpia targets Python 3.11–3.15 and uses `uv`:

```bash
uv sync --group dev
uv run harpia --version
```

Run the project checks:

```bash
uv run pytest
uv run ruff check .
uv run mypy
uv build --wheel
```

Inspect current CLI options:

```bash
uv run harpia --help
```

## Uninstall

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

Uninstallation requires explicit confirmation and preserves unrelated harness
settings, projects, models, and Ollaya resources.

## Further documentation

- [Technology catalog](catalog/stacks/README.md)
- [Agent and skill library](libraries/skills/README.md)
- [Project context index](.harpia/context/index.md)
- [Module map](.harpia/context/modules.md)
- [Contributor and agent instructions](AGENTS.md)
- [Ollaya gate-selection report](docs/ollaya-gate-selection.md)
- [System One alert-triage report](docs/system-one-alert-triage.md)
- [System One finding-review report](docs/system-one-finding-review.md)

## License

Harpia is distributed under the [MIT License](LICENSE).

---

**The intelligence may be probabilistic. The engineering process should remain
accountable.**

### Stack catalog tools

The stack MCP tools share canonical IDs from the validated catalog:

- `list_stack_catalog` is a no-argument, read-only discovery operation. It lists
  only `language`, `framework`, `database`, and `auxiliary_store` entries as
  canonical `id`/`label` pairs. It includes the `no-framework` and
  `no-auxiliary-store` sentinels, but not the `no-primary-database` data-model
  sentinel.
- `check_stack_compatibility` performs one project-independent lookup in one of
  those four categories. It accepts canonical IDs and existing aliases and
  reports unsupported names with deterministic `available_ids`; it does not
  evaluate versions or complete combinations.
- `decide_stack` uses the catalog to propose technologies and identify missing
  information for a supplied project description. It is project-independent:
  it takes no `directory` and requires no local instance or registration. It
  does not approve a stack or write files.
- `implement_stack` consumes explicit approved canonical IDs to materialize
  agents and skills through the bounded writer. It does not generate application
  source or approve compatibility.

These tools intentionally form separate discovery, decision, and application
boundaries. A catalog ID may be passed between them, but one tool does not
silently invoke or replace another.

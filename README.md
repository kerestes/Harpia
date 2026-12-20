<p align="center">
  <img src="./logo_harpia.jpeg" alt="Harpia logo" width="720">
</p>

<p align="center">
  🇬🇧 <a href="README.md"><strong>English</strong></a> ·
  🇧🇷 <a href="README.pt-BR.md">Português</a> ·
  🇫🇷 <a href="README.fr.md">Français</a>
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
- [Repository structure](#repository-structure)
- [Contributing](#contributing)
- [Further documentation](#further-documentation)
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

- project initialization with local instance identity and best-effort
  central coordination registration;
- a separate contributor setup flow for the Harpia checkout;
- structured project context and task-governance records;
- canonical planner, adopter, context-reviewer, and independent reviewer
  materialization;
- a registry of 86 portable, harness-neutral skills;
- typed hierarchical skill composition;
- OpenCode, Codex, and Claude Code materialization;
- declarative catalog-backed technology discovery;
- Ollaya- or Jev-backed decision support with an explicit no-decider mode;
- an MCP server with status, catalog, stack, task-lifecycle, gate, findings,
  skill, reviewer-model, and worktree tools;
- a Linux installation, update, and removal lifecycle with staging and
  recovery.

Real Codex and Claude Code CLI interoperability depends on those executables
being available in the environment, and native permission enforcement is
best-effort where a harness lacks equivalent controls.

Agent instructions and governance contracts describe the canonical engineering
cycle, which the architect agent drives end to end — with the operator's
authorization, disposition, and promotion decisions kept as explicit human
checkpoints, by design.

## Quick start

### Install on Linux

Without a checkout, install the latest stable release from the pinned bootstrap:

```bash
curl -fsSL https://raw.githubusercontent.com/kerestes/Harpia/v0.1.2/remote-install.sh | bash
```

The bootstrap binds the release metadata and both assets to one GitHub release,
verifies `SHA256SUMS`, and invokes the existing installer in a temporary
directory. It is network-dependent and its curl origin is not independently
authenticated; no-terminal installation is best-effort and prompt-dependent
operations fail clearly.

From a Harpia repository checkout, preview the installation:

```bash
./install.sh --dry-run
```

Apply the installation explicitly:

```bash
./install.sh --apply
```

The installer supports Python 3.11–3.15. A fresh installation leaves System One
undecided; configure it later with `harpia systemone set`. Valid existing
System One and model preferences are preserved on reinstall. It does not modify shell
startup files, install GPU drivers, or remove Ollaya, models, or project
files. The full lifecycle is documented in
[Installation, update, and removal](docs/installation.md).

### Update from a Harpia checkout

From the Harpia repository itself, update only the managed Python runtime:

```bash
cd /path/to/Harpia
harpia update
```

After a successful update, run `harpia dev setup` manually in the Harpia
checkout if you need to refresh contributor resources; update does not run it.

The command validates the canonical checkout and the active managed
interpreter, builds and verifies a candidate virtual environment from a
neutral directory, and promotes it with bounded recovery on failure. Details
in [Installation, update, and removal](docs/installation.md).

### Initialize a project

```bash
cd /path/to/your/project
harpia init
```

Initialization selects a registered harness, collects project information,
project-local model declarations, and repository-policy preferences. If System
One is undecided, the flow offers immediate configuration or an explicit
`none` state with a later `harpia systemone set` hint. The operator confirms
the policy before Harpia writes project or coordination data. See
[Project setup](docs/project-setup.md).

### Prepare a Harpia contributor checkout

From the Harpia repository itself:

```bash
harpia dev setup
```

Preview with `harpia dev setup --check` (add `--json` for JSON). Startup may
still write a managed log. See the setup guide for explicit repair and refresh.

Inspect reviewer assignments with `harpia models show`, installation and
project state with `harpia status`, and health with `harpia doctor`. These are
CLI commands; `harpia_status` is a separate MCP tool.

This is different from `harpia init`: it prepares the Harpia checkout as a
contributor project and installs the curated contributor profile for a
registered, selected harness. See [Project setup](docs/project-setup.md) and
[CONTRIBUTING.md](CONTRIBUTING.md).

## Repository structure

| Path | Purpose |
|---|---|
| `src/harpia/` | Python application and adapters |
| `catalog/stacks/` | Declarative technology-discovery resources |
| `libraries/agents/` | Canonical harness-neutral agent resources |
| `libraries/skills/` | Canonical portable skill resources and registry |
| `templates/` | Project, global-configuration, and stack templates |
| `docs/` | Deep-dive documentation and test reports |
| `.harpia/` | Harpia's own project context and task governance |
| `tests/` | Unit, integration, packaging, and isolated lifecycle tests |

Harpia's `.harpia/` context is its own development context. Distributable
agent and skill resources remain under `libraries/`.

## Contributing

Contributions are governed by the Harpia task protocol: install Harpia, run
`harpia dev setup` in your checkout, complete the canonical development
cycle, and open a pull request that references your promoted task, findings
bundle, and context updates. See [CONTRIBUTING.md](CONTRIBUTING.md) for the
full workflow and [AGENTS.md](AGENTS.md) for repository rules.

## Further documentation

Deep dives:

- [Installation, update, and removal](docs/installation.md)
- [Project setup](docs/project-setup.md)
- [Architecture](docs/architecture.md)
- [The development cycle](docs/development-cycle.md)
- [MCP interface](docs/mcp-interface.md)
- [System One decision support](docs/system-one.md)
- [Context and task governance](docs/governance.md)

Test reports:

- [Ollaya gate-selection report](docs/reports/ollaya-gate-selection.md)
- [System One alert-triage report](docs/reports/system-one-alert-triage.md)
- [System One finding-review report](docs/reports/system-one-finding-review.md)
- [System One history-query benchmark](docs/reports/system-one-history-query-benchmark.md)

Reference:

- [Technology catalog](catalog/stacks/README.md)
- [Agent and skill library](libraries/skills/README.md)
- [Project context index](.harpia/context/index.md)
- [Module map](.harpia/context/modules.md)
- [Contributing guide](CONTRIBUTING.md)
- [Contributor and agent instructions](AGENTS.md)

## License

Harpia is distributed under the [MIT License](LICENSE).

---

**The intelligence may be probabilistic. The engineering process should remain
accountable.**

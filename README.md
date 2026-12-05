# Harpia

### Hybrid Agent Routing & Pruned Index Context

**A project-aware, multi-model engineering framework for governed AI-assisted software development.**

*Tests preserve intent. Model diversity challenges assumptions. Structured memory preserves engineering decisions.*

Harpia is an open-source framework designed to make AI-assisted software engineering more accountable, context-aware, and governable.

It combines test-driven development, independent multi-model review, structured project memory, reusable agent resources, and Ollaya-backed decision support in a governed engineering workflow.

Harpia is built around a fundamental observation: making coding agents more autonomous does not necessarily make software engineering more reliable.

Instead of expecting a single model to understand, implement, verify, review, and remember everything, Harpia distributes these responsibilities across specialized agents, model families, deterministic application logic, and the human operator.

**The goal is not to build a better coding agent, but to build a better engineering process around coding agents.**

> **Project status:** Early-stage MVP. Core application infrastructure is implemented, canonical engineering workflows are defined, and local AI decision strategies are being experimentally evaluated. Implemented, experimental, and planned capabilities are distinguished throughout this document.

## Why Harpia?

Long-running AI-assisted development introduces engineering challenges that larger models and longer context windows alone do not necessarily solve:

- Progressive loss of task requirements during implementation.
- Model-specific interpretation biases and shared blind spots.
- Architectural drift across development sessions.
- Repeated consumption of tokens for established project knowledge.
- Redundant execution of verification operations.
- Loss of historical decisions, exceptions, and corrective actions.
- Dependence on large reasoning models for comparatively simple decisions.

Harpia approaches these problems through four complementary mechanisms:

| Mechanism | Engineering objective |
|---|---|
| Test-driven development | Preserve behavioral intent throughout implementation |
| Independent multi-model review | Reduce correlated interpretation and review failures |
| Structured tasks and context | Preserve engineering boundaries, decisions, and accountability |
| Hybrid AI architecture | Assign the appropriate computational resources to each responsibility |

These mechanisms form the foundation of Harpia's canonical engineering workflow.

## Quick start

### Install on Linux

From a Harpia repository checkout, preview the managed installation:

```bash
./install.sh --dry-run
```

Apply the installation explicitly:

```bash
./install.sh --apply
```

The installer may perform the Ollaya onboarding you authorize. It does not modify shell startup files, install GPU drivers, or remove Ollaya, models, or project files.

### Initialize a project

```bash
cd /path/to/your/project
harpia init
```

Initialization collects project information, model declarations, and governance preferences.

The operator confirms the project policy before Harpia writes project or registry data.

Harpia initializes project metadata and structured context, registers the project, and materializes canonical planner, discovery-skill, and reviewer resources for supported harnesses.

Full stack scaffolding is not implemented yet.

## Repository resource ownership

- `catalog/` contains declarative technology-discovery data, not executable workflows.
- `libraries/` contains distributable harness-neutral agent and skill resources.
- `templates/` contains starter project and global-configuration files.
- `.harpia/` contains Harpia project context and task governance.
- `build/`, `dist/`, and `*.egg-info/` are ignored generated packaging artifacts, not canonical source.

Canonical planner and agent materialization is implemented under the `agents` runtime boundary; `scaffolding` remains the bounded file-application boundary.

### Configure your models

Harpia separates agent responsibilities from the models assigned to those responsibilities.

During initialization, model identifiers must be entered exactly as recognized by the configured agent harness.

For example:

```text
openai/gpt-5.6-luna
```

This is an illustrative harness-specific identifier, not a universal model name.

For independent review, Harpia recommends selecting two distinct model families, preferably from different providers and different from the implementation model.

The available models and their exact identifiers depend on your harness configuration.

### Use the MCP server

```bash
harpia-mcp
```

The server communicates over `stdio`.

Its current tools expose application status, read-only technology proposals, individual technology catalog lookup, and structured task-metadata signing.

The MCP server does not independently authorize implementation or write task files through the signing operation.

### Develop Harpia

Harpia targets Python 3.11–3.15 and uses `uv`:

```bash
uv sync --group dev
uv run harpia --version
```

## Foundational engineering premises

Harpia is motivated by two engineering hypotheses concerning the behavior of large language models.

These hypotheses guide the architecture and provide directions for future empirical validation.

### 1. Capture understanding before implementation introduces context drift

An LLM needs sufficient relevant context to establish a useful interpretation of an engineering task.

Too little context may produce incomplete understanding. Additional implementation details, tool outputs, generated code, and long interactions may subsequently compete with the original requirements for the model's attention.

Harpia is motivated by the hypothesis that there is a useful window of contextual understanding during which the developer agent is particularly well positioned to translate requirements into executable specifications.

Rather than relying on the model to preserve this understanding throughout the entire implementation, Harpia's governance protocol requires test-driven development for behavioral changes.

The developer agent first acquires the relevant context, understands the approved requirements, and expresses the expected behavior through tests before implementing the corresponding functionality.

```text
Focused context acquisition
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

Tests become durable engineering artifacts that can expose subsequent deviations from the intended behavior, even when the agent no longer maintains the same level of contextual focus.

**TDD is not merely a testing methodology in Harpia. It is a mechanism for preserving the agent's understanding of the task.**

This premise does not assume that all models exhibit a universal attention peak at a particular token count. The location, duration, and effectiveness of such a contextual window remain subjects for empirical investigation.

Tests also cannot preserve requirements that were never understood or translated into assertions. Independent review and architectural governance therefore remain essential.

### 2. Exploit model diversity to reduce correlated errors

Every language model has learned interpretation patterns, preferences, and limitations.

A model reviewing its own implementation may reproduce the assumptions that led to an original defect.

Assigning different roles to instances of the same model can provide useful separation of responsibilities, but does not necessarily eliminate shared interpretation biases.

Harpia's preferred engineering configuration therefore uses three distinct model families:

```text
                  Approved task
                       |
                       v
              Developer — Model A
                       |
                       v
                Verified changes
                       |
             +---------+---------+
             |                   |
             v                   v
      Reviewer — Model B   Reviewer — Model C
             |                   |
             +---------+---------+
                       |
                       v
              Consolidated findings
```

For example, a GPT-family model may implement a change, while Qwen and Kimi-family models independently review it.

The objective is to expose the implementation to different reasoning and interpretation patterns, increasing the opportunity to identify:

- Functional defects.
- Missing requirements.
- Incorrect assumptions.
- Architectural violations.
- Security concerns.
- Insufficient test coverage.
- Unauthorized scope expansion.

Independent reviewers produce their initial findings without consuming each other's assessments.

Harpia treats model diversity as a risk-reduction strategy, not a guarantee of statistical independence or software correctness.

When heterogeneous models are unavailable, the workflow can operate with reduced diversity. Separate reviewer roles remain useful, but the intended cross-family review benefit cannot be assumed.

## The canonical engineering cycle

Harpia defines a task-centered engineering protocol coordinated by an architect agent.

Preconfigured agents and skills establish responsibilities, behavioral expectations, authority boundaries, and communication conventions across the workflow.

Within a configured agent environment, the operator can invoke the established protocol with an instruction such as:

> Proceed with the canonical cycle.

This is an agent-level instruction, not a standalone CLI command.

The architect uses the active task as the shared engineering contract and coordinates implementation, verification, independent review, specialist assessment, corrective work, and contextual maintenance.

```mermaid
flowchart TD
    O[Human operator] --> A[Architect]
    A --> T[Approved active task]
    T --> D[Developer: tests and implementation]
    D --> V[Architect: execute verification suite]
    V --> R1[Independent reviewer 1]
    V --> R2[Independent reviewer 2]
    V --> G[Authorized specialist gates]
    R1 --> F[Consolidate findings]
    R2 --> F
    G --> F
    F --> H{Operator disposition}
    H -->|Corrective work| D
    H -->|Proceed| C[Context Reviewer]
    C --> P[Architect validation]
    P --> E[Authorized task promotion]
```

### Centralized verification, distributed analysis

The architect owns the centralized verification stage.

After the relevant test suite has passed, the architect communicates the verification evidence to the reviewers and selected specialist gates.

A typical delegation can include:

> The relevant test suite has already been executed successfully. Treat these results as the verification baseline. Do not rerun the suite during this review.

This convention allows independent reviewers and specialist gates to focus on their analytical responsibilities rather than repeating identical verification operations.

Where supported by the configured harness, these assessments can run concurrently.

The shared verification evidence must correspond to the repository state under review. Corrective changes may require renewed verification, and reviewers may report insufficient or inconsistent evidence.

The objectives are to reduce duplicated computation, unnecessary tool calls, repeated context consumption, and total workflow latency.

### Specialist quality gates

Not every task requires the same validation.

Harpia defines specialized governance roles for concerns such as:

| Gate | Responsibility |
|---|---|
| QA Engineer | Behavioral coverage and verification quality |
| Security Reviewer | Vulnerabilities and security boundaries |
| Database Reviewer | Persistence, schemas, and data integrity |
| MCP Specialist | Protocol and integration contracts |
| Design Reviewer | Design and architectural consistency |

Relevant specialist gates are selected according to the task's scope and operator authorization.

Automatic gate selection through deterministic mapping and local AI decision support is an experimental direction, not an implemented production MCP capability.

The canonical engineering cycle is currently expressed through agent instructions, skills, task templates, and project governance. Harpia does not yet provide a fully automated orchestration engine.

## Task-centered governance

The active task is the operational center of the engineering cycle.

```text
.harpia/tasks/current.md
```

Instead of distributing authoritative requirements across transient conversations, Harpia establishes a shared, structured task record.

The task template provides a place to define and preserve:

- Stable task identity.
- Objectives, scope, and explicit non-goals.
- Authorized files and changes.
- Acceptance criteria.
- Verification requirements and evidence.
- Review responsibilities and selected gates.
- Corrective-task lineage.
- Operator decisions and authorized bypasses.
- Completion evidence and lifecycle status.

Agents share the same engineering contract without necessarily consuming the same complete context or having the same authority.

### Human authority and explicit bypasses

Engineering governance must accommodate real-world exceptions.

The operator may authorize deviations from the canonical workflow, including bypassing particular validation stages.

Such decisions must remain visible and traceable.

A skipped verification operation must not be reported as successfully completed. An authorized exception must not silently become a general architectural rule.

Harpia aims to preserve not only what was implemented, but also why particular decisions were made and which validation boundaries were explicitly modified.

### Structured task signatures through MCP

Harpia exposes a task-signature operation through its MCP server.

The `sign_task` operation validates and normalizes compact task metadata into a structured representation.

The task signature provides a foundation for consistent indexing, task identity, corrective lineage, and future historical retrieval.

The signing operation does not require the complete task body, write task files, authorize implementation, or provide cryptographic authentication.

Structured metadata makes it possible to reason about engineering history without systematically loading every historical task in full.

## Structured project memory

Harpia distinguishes two complementary forms of project knowledge:

| Project context | Task history |
|---|---|
| What is currently true? | What happened previously? |
| Current architecture | Previous architectural decisions |
| Verified implementation state | Implementation and correction history |
| Module ownership | Historical task scope |
| Applicable decisions | Exceptions and bypass events |

Both are valuable, but they serve different retrieval purposes.

### Indexed context

Project knowledge is maintained under:

```text
.harpia/context/
├── index.md
├── current_state.md
├── architecture.md
├── modules.md
└── decisions.md
```

The context index provides selective routing to relevant project knowledge.

Agents should load the documents necessary for their responsibilities rather than systematically reload the entire project memory.

The context documents distinguish verified implementation facts, architectural boundaries, module responsibilities, and engineering decisions.

### Context Reviewer

Harpia defines a dedicated `context-reviewer` role responsible for maintaining the project's structured knowledge.

Before final task promotion, the Context Reviewer evaluates whether completed work requires changes to the existing project context.

Its responsibility is to reconcile project knowledge with the verified repository state, replace obsolete facts, preserve relevant architectural decisions, and avoid unnecessary duplication.

Project context should describe what is currently true rather than become an indefinitely growing chronological development log.

**Context must be maintained, not merely accumulated.**

[Explore the project context index](.harpia/context/index.md).

### Historical task intelligence

Structured task signatures provide the foundation for a planned historical retrieval capability.

The architect should eventually be able to ask questions such as:

- Why was this architecture selected?
- Has a similar implementation already been rejected?
- Which corrective task addressed this module?
- Did the operator authorize a previous validation bypass?
- What security exceptions were previously accepted?
- Which engineering decisions are relevant to the current task?

The proposed retrieval architecture combines deterministic candidate selection with compact metadata classification and conditional full-task expansion.

The objective is to provide relevant historical evidence without reconstructing the entire project history inside a large model's context window.

Production historical-task search is not implemented yet.

## Hybrid AI architecture

Harpia explores a division of computational responsibilities inspired by fast, bounded decision-making and more deliberate reasoning.

```mermaid
flowchart TD
    A[Architect and active task] --> S1[System One: specialized decision support]
    A --> S2[System Two: engineering reasoning]
    S1 --> C[Classification and context selection]
    S1 --> H[Historical evidence retrieval]
    S1 --> G[Gate and finding triage]
    S2 --> D[Architecture and implementation]
    S2 --> R[Independent multi-model review]
    C --> E[Engineering evidence]
    H --> E
    G --> E
    D --> E
    R --> E
    E --> V[Deterministic validation and governance]
    V --> O[Human authority]
```

*Conceptual target architecture, including experimental and planned capabilities.*

### System One — bounded decision support

Many engineering operations do not require a large generative reasoning model.

Harpia investigates the use of smaller, specialized models for operations such as:

- Technology candidate evaluation.
- Context relevance classification.
- Historical-task filtering.
- Specialist gate recommendation.
- Review-finding triage.
- Structured classification and decision support.

Harpia currently integrates Ollaya for its implemented catalog-backed decision flow.

Additional System One applications have been experimentally investigated and remain part of the production roadmap.

System One provides recommendations and structured evidence. It does not independently authorize implementation, dismiss review findings, approve architectural changes, or promote tasks.

### System Two — deliberate engineering reasoning

More capable models are assigned to responsibilities requiring deeper contextual interpretation:

- Architecture.
- Complex implementation planning.
- Test design.
- Software implementation.
- Independent code review.
- Architectural and specialist assessment.
- Consolidation of engineering evidence.

These models may run locally or through remote inference services, depending on their capabilities and the project's configuration.

### Deterministic governance

Probabilistic intelligence operates within explicit application and governance boundaries.

| Component | Responsibility |
|---|---|
| Deterministic application logic | Typed contracts, validation, identity, bounded writes |
| System One | Specialized classification and decision support |
| System Two | Complex reasoning and engineering assessment |
| Human operator | Authorization, exceptions, and final decisions |

**AI proposes. Engineering evidence informs. Governance authorizes.**

Harpia also investigates specialized AI decision support for:

- [Gate selection](docs/ollaya-gate-selection.md)
- [Alert triage](docs/system-one-alert-triage.md)
- [Review-finding assessment](docs/system-one-finding-review.md)

These exploratory studies inform the architecture and future application capabilities. They are not presented as completed production features or conclusive evidence of effectiveness.

## From local inference to multi-model engineering infrastructure

Harpia's hybrid architecture is designed around the principle that different engineering responsibilities require different kinds of intelligence and computational resources.

A small classification model does not necessarily need the same hardware allocation as a complex reasoning model.

Independent reviewers do not necessarily need to share the same inference provider or model family.

This creates an opportunity to evolve from individual AI-assisted development sessions toward a persistent multi-model engineering environment.

A high-performance local deployment could investigate:

- Persistent residency of specialized System One models.
- Concurrent inference across heterogeneous model families.
- Independent local implementation and review workloads.
- Hardware-aware model routing and resource allocation.
- Reduced dependence on remote inference services.
- Reduced model loading and unloading overhead.
- Shared AI engineering services for development teams.

A conceptual deployment might distribute responsibilities as follows:

```text
              Harpia engineering environment
                           |
          +----------------+----------------+
          |                                 |
          v                                 v
   Dedicated System One              System Two inference
   Specialized small models          Local / remote models
          |                                 |
   Context selection                 Architecture
   Task classification               Implementation
   Gate recommendations              Independent reviews
          |                                 |
          +----------------+----------------+
                           |
                    Project governance
                           |
               Structured engineering memory
```

The current development environment includes a consumer-grade AMD Radeon RX 9060 XT with 16 GB of VRAM and 32 GB of system memory.

Limited VRAM makes concurrent model residency and competing inference workloads practical engineering concerns.

Higher-capacity GPUs, multi-GPU systems, or unified-memory AI workstations could enable broader experimentation with model diversity, persistent inference services, and parallel agent workloads.

The objective is not merely to run larger models locally, but to investigate whether distributing intelligence across specialized models and hardware resources can improve engineering efficiency and reliability.

Hardware-aware routing, concurrent local multi-model execution, and end-to-end resource optimization remain research and development objectives.

Actual deployment capacity depends on model size, quantization, context allocation, inference backend, and available computational resources.

Harpia does not currently guarantee fully offline operation, complete data privacy, or automatic hardware scheduling.

## What Harpia does today

### Project initialization

`harpia init` writes project metadata and a context skeleton, registers the project, and materializes canonical planner, `project-discovery`, and independent reviewer resources for supported harnesses.

### Catalog-backed technology discovery

The `decide_stack` use case evaluates project requirements against a declarative technology catalog and returns read-only technology proposals.

A proposal is not an approved or implemented stack.

The `check_stack_compatibility` operation looks up one technology at a time. It does not validate complete stack combinations.

[Explore the technology catalog](catalog/stacks/README.md).

### Reusable agents and skills

Harpia distributes 82 portable, harness-neutral skills and a separate agent library.

Typed skill composition can use:

- Agent responsibilities.
- Approved plans.
- Task or invocation context.
- Verification requirements.

The objective is to provide relevant engineering knowledge without systematically injecting every available skill into every agent's context.

Selecting a skill does not grant execution permissions.

Harpia separates portable resources from harness-specific materialization for OpenCode, Codex, and Claude Code.

[Explore the agent and skill library](libraries/skills/README.md).

### MCP interface

The local `stdio` server exposes status, technology discovery, individual catalog lookup, and structured task-signature operations to compatible clients.

The CLI and MCP adapters share application contracts and use cases.

### Managed installation lifecycle

Harpia provides explicit preview and apply paths for installing and removing its managed Linux runtime.

## Implementation status

Harpia distinguishes implemented application capabilities from agent-level governance protocols, exploratory research, and future automation.

| Capability | Status |
|---|---|
| Project initialization and registration | Implemented |
| Project policy configuration | Implemented |
| Structured context initialization | Implemented |
| Canonical reviewer materialization | Implemented |
| Declarative technology catalog | Implemented |
| Ollaya-backed technology proposals | Implemented |
| Individual technology catalog lookup | Implemented |
| MCP task-metadata signing | Implemented |
| Typed agent and skill composition | Implemented |
| Linux installer lifecycle | Implemented |
| Test-driven engineering protocol | Governance protocol |
| Independent multi-model review | Governance protocol |
| Canonical engineering cycle | Governance protocol |
| Specialist quality gates | Governance protocol |
| Context Reviewer lifecycle | Governance protocol |
| Historical-task retrieval research | Exploratory |
| Automatic gate-selection research | Experimental |
| Review-finding triage | Experimental |
| Production historical-task search | Planned |
| Complete stack compatibility evaluation | Planned |
| Stack-driven developer identity generation | Planned |
| Automatic stack-specific materialization | Planned |
| Hardware-aware execution | Planned |
| Fully automated orchestration | Not implemented |

## Application architecture

Harpia is implemented as a small Python application with explicit architectural boundaries.

```text
CLI adapter -----\
                  -> typed request -> application use case
MCP adapter -----/                         |
                                 decider -> proposal/result
                                 approved plan -> bounded writer
```

The decider proposes and evaluates; it does not write project files.

The scaffolder owns authorized, bounded project-file writes.

Configuration, project context, tasks, and technology catalogs are file-based.

Harpia deliberately avoids introducing a database or generic dynamic plugin runtime where simpler application boundaries are sufficient.

The application provides structured engineering capabilities, while canonical agent instructions define how those capabilities participate in the broader development lifecycle.

## Roadmap

### 1. Complete stack implementation

Complete stack-specific skills, developer identity generation, technology compatibility evaluation, and authorized project scaffolding.

### 2. Intelligent gate selection

Combine deterministic task-scope mapping with specialized local AI classification to recommend relevant optional review gates.

Operator authorization remains explicit.

### 3. Review-finding intelligence

Identify potentially inconsistent findings, missing evidence, scope violations, and criterion mismatches.

The objective is to assist engineering assessment, not autonomously adjudicate or dismiss findings.

### 4. Historical task retrieval

Implement production retrieval using structured task signatures, deterministic candidate selection, compact metadata classification, and conditional expansion.

Preserve access to previous engineering decisions, corrective cycles, and authorized exceptions without unnecessarily expanding the architect's context.

### 5. High-performance local and hybrid execution

Investigate model residency, concurrent inference, heterogeneous model allocation, resource contention, and local versus remote workload distribution.

Evaluate the practical relationship between available hardware resources, model diversity, inference latency, and engineering outcomes.

### 6. Empirical engineering validation

Evaluate the foundational premises through reproducible experiments:

- Test-first versus implementation-first workflows.
- Requirement preservation during long development sessions.
- Homogeneous versus heterogeneous model review.
- Unique defect discovery and correlated review failures.
- Token consumption and end-to-end workflow latency.
- Redundant verification overhead.
- Local inference resource utilization.

These are research and development objectives. No delivery dates or unmeasured performance improvements are promised.

## Documentation

- [Technology catalog](catalog/stacks/README.md)
- [Agent and skill library](libraries/skills/README.md)
- [Project context index](.harpia/context/index.md)
- [Module map](.harpia/context/modules.md)
- [Contributor and agent instructions](AGENTS.md)
- [Ollaya gate-selection report](docs/ollaya-gate-selection.md)
- [System One alert-triage report](docs/system-one-alert-triage.md)
- [System One finding-review report](docs/system-one-finding-review.md)

## Development checks

```bash
uv run pytest
uv run ruff check .
uv run mypy
uv build --wheel
```

Run the following command for current CLI options:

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

## License

Harpia is distributed under the [MIT License](LICENSE).

---

**The intelligence may be probabilistic. The engineering process should remain accountable.**

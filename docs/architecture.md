# Architecture

Harpia keeps protocol adapters, application behavior, decision support, and
filesystem writes separate. This page covers the code architecture and how
agents and skills are composed. For the maintained engineering state of this
repository, see the [project context index](../.harpia/context/index.md).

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
| `decider` | Provider-backed structured decision support (Ollaya, Jev, or explicit none) |
| `catalog` | Versioned YAML technology and question resources |
| `agents` | Agent registry, role planning, and native materialization |
| `skills` | Skill registry, composition, loading, and materialization |
| `permissions` | Effective capability and scope resolution |
| `scaffolding` | Bounded project-file application and rollback |
| `config` | Project/global configuration, local instance resolution, and the central coordination index |
| `install` | Linux onboarding, staging, continuation, registration, update, and removal |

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

Selecting a skill does not grant execution permission. Effective
permissions are resolved separately and are narrowed by systemic
protections, project policy, task scope, component scope, invocation scope,
and harness capabilities.

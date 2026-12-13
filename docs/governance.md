# Context and task governance

Harpia separates current project knowledge from task history:

```text
.harpia/
├── context/
│   ├── index.md
│   ├── current_state.md
│   ├── architecture.md
│   ├── modules.md
│   ├── decisions.md
│   ├── objectives.md
│   └── observability.md
└── tasks/
    ├── current.md
    ├── past/
    │   └── findings/
    ├── backlog/
    └── future/
```

The context index routes agents to relevant, maintained facts. The task
record defines the current scope and evidence. Context describes what is
true now; task history records what happened, why decisions were made, and
which exceptions were authorized.

Only archived task records (`.harpia/tasks/past/`) and findings bundles are
shared through pull requests; the active task and the local instance
identity are local state. The contribution workflow is documented in
[CONTRIBUTING.md](../CONTRIBUTING.md).

The `context-reviewer` maintains the context after implementation and
review. Context should be maintained rather than accumulated as an
unbounded activity log.

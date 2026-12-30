# The development cycle

Harpia has two different agent flows — project bootstrap and normal
development — and one canonical, task-centered engineering cycle. This page
documents the flows, the architect-level commands that drive them, and the
development commands used in the Harpia repository itself.

## Agent pipeline

### Project bootstrap

`planner` and `adopter` are initialization agents. They are not inserted
into every development task.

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

The `planner` is used to understand and plan an empty project. The
`adopter` is used to inspect and establish Harpia context around an
existing codebase. Both are invoked during project initialization when
appropriate; they are not the normal implementation path.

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
reports, it calls the advisory `harpia_review_findings` operation before
operator disposition. The operation is advisory: pending, uncertain, or
unavailable results remain visible and do not correct findings, change
severity, or promote a task. The mandatory reviewer pair and final context
review are separate from optional gate selection. The final context review
also runs the context-health audit: size alerts against the index's advisory
lines, decision lifecycle, creation conditions, and growth drift; justified
splits, retirements, and consolidations are applied in the same pass, and the
audit never rewrites context automatically.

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

Use this only after the plan and scope have been approved. The architect
then creates or activates the task contract, delegates the named
implementation role, runs the declared verification, launches independent
review, consolidates findings, runs the advisory finding analysis, and
waits for operator disposition.

### Analyze unresolved questions

```text
Are there any open questions remaining?
```

This is the final open-question analysis before implementation. The
architect re-reads the approved plan, decisions, context, repository, and
relevant tests, then reports only unresolved decisions that could affect
the implementation.

This instruction does not:

- authorize implementation;
- delegate agents;
- launch reviews;
- create or modify the active task;
- promote a task.

Generic instructions such as "continue" do not replace the explicit
authorization to start the canonical cycle.

## Development commands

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

The contribution workflow — installing Harpia, preparing a contributor
checkout, and opening pull requests that reference a promoted task — is
documented in [CONTRIBUTING.md](../CONTRIBUTING.md).

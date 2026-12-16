# Future tasks

Local, optional planning only. These files do not authorize implementation and
are not loaded as active context.

## Governance-only reorganization

On 2026-11-30, the operator requested a governance-only reorganization of the
future-task cards. The 2026-11-28 operator override authorizes only future-task
planning artifacts; it does not authorize application changes, delegation,
implementation, review, promotion, or creation or modification of
`.harpia/tasks/current.md`.

Completed or superseded cards were removed from this directory. Their
implementation and review evidence remains in `.harpia/tasks/past/`.

## Operator-authorized installer refactoring plan

On 2026-12-02, the operator asked for the five planned installer-refactoring
tasks to be recorded here and added an onboarding behavior requirement: Ollaya
discovery must inform the user's choice, not silently choose localhost when a
different existing endpoint may be preferred. The five cards below are bounded
planning artifacts only; they do not authorize application changes or start a
canonical task cycle.

This planning work uses the operator's 2026-11-28 governance-only override,
limited to `.harpia/tasks/future/**`. The task-authoring skill workflow,
implementation agent, independent reviewers, optional gates, application
behavior verification, and context-reviewer handoff are skipped. The architect
must structurally verify the planning files and report this override and its
skipped stages. No application files or `.harpia/tasks/current.md` may be
created or changed under this override.

## Current planned sequence

| Order | Task | Status |
|---|---|---|
| 1 | `012-installer-paths-and-contracts.md` | Planned |
| 2 | `013-selectable-ollaya-onboarding.md` | Planned |
| 3 | `014-installer-staging-lifecycle.md` | Planned |
| 4 | `015-installer-managed-finalization.md` | Planned |
| 5 | `016-installer-integration-and-context.md` | Planned |

The sequence is intentionally serial: each task builds on the module boundaries
or behavior established by its predecessor. In particular, task 2 supersedes
the historical onboarding rule that only offered an alternate endpoint after
the local endpoint was unavailable. It preserves the separate explicit
authorization required before running the official Ollaya installer or
downloading a model.

The existing `install/manifest.py` has no discovered production caller or
focused test. Its removal or archival disposition is deliberately not included
in these five refactoring tasks; it requires a separate explicit decision and
must not be inferred from this plan.

## System One provider evolution

On 2026-12-07, the operator requested a dedicated planning sequence for making
System One optional, centralizing provider construction, supporting installation
without a decider, adding secure installation-time credential storage, and
adding Jev/TypeSafe through the provider-neutral System One boundary.

The cards under `system-one-evolution/` are planning-only unless marked promoted
below. Unpromoted cards do not authorize implementation, delegation, review,
gate selection, or changes to `.harpia/tasks/current.md`. The sequence
preserves the existing Ollaya configuration, makes `provider: none` explicit,
keeps credentials out of configuration values and continuation state, and
postpones Jev onboarding until the neutral contract and secure secret-store
boundary exist. Jev runtime credentials are resolved only through Harpia's
keyring-backed secret-store protocol; runtime code must not read process
environment credentials. Deterministic provider tests use synthetic values and
fake/mock boundaries, never live services or external provider programs.

| Order | Task | Status |
|---|---|---|
| 1 | `system-one-evolution/001-explicit-optional-system-one-configuration.md` | Promoted (evidence: `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-CONFIG-001.md`) |
| 2 | `system-one-evolution/002-central-decider-factory-and-unavailable-contract.md` | Promoted (record: `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-DECIDER-002.md`) |
| 3 | `system-one-evolution/003-installation-without-system-one.md` | Promoted (evidence: `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-INSTALLATION-003.md`) |
| 4 | `system-one-evolution/004-provider-neutral-system-one-boundary.md` | Planned |
| 5 | `system-one-evolution/005-secure-installation-credential-storage.md` | Deprecated; corrective replacement promoted (`.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-CORR-001.md`) |
| 6 | `system-one-evolution/006-jev-runtime-provider.md` | Promoted (record: `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-JEV-RUNTIME-006.md`; corrective record: `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001.md`) |
| 7 | `system-one-evolution/007-jev-installation-onboarding.md` | Planned |
| 8 | `system-one-evolution/008-multi-provider-hardening-and-regression.md` | Planned |

Task 003 was authorized and promoted on 2026-12-07. Its implementation,
verification, reviews, operator disposition, and final context handoff are
recorded in the linked past task. Task 005 was also promoted on 2026-12-07;
its archive preserves the original implementation and review evidence, records
the accepted LOW concurrency residual, and now records the superseding operator
decision and corrective-task replacement. The correction removes the runtime
environment override while preserving keyring storage and non-echo input. Tasks
004 and 006-008 remain planning-only. The corrective replacement was promoted
on 2026-12-08; its accepted Low inventory/scope-attribution observation remains
an unresolved residual, not a corrected finding.

## Additional installer MCP registration follow-up

On 2026-12-02, the operator requested a separate planned follow-up after task 016
to verify and report MCP registration outcomes. It covers OpenCode registration
postcondition validation and prevents warnings for unavailable, unselected
Codex/Claude Code harnesses. The new card is
`017-installer-mcp-registration-observability.md`; it remains planning-only and
does not authorize implementation.

This card was authored under the operator's 2026-11-28 governance-only override,
limited to `.harpia/tasks/future/**`. The task-authoring skill workflow,
implementation agent, independent reviewers, optional gates, application
behavior verification, and context-reviewer handoff are skipped. Structural
verification of the planning artifact is the only validation performed.

## Hermetic test isolation follow-up

On 2026-12-04, the operator requested a detailed correction proposal and a
read-only scan of tests for writes outside their temporary fixtures. The scan
identified an uninstall-script test that inherited the real `HOME` while
applying a fake uninstall, plus CLI logging and packaging build artifacts that
can affect the checkout or user state. The bounded plan is
`018-hermetic-test-isolation.md`.

This is a planning-only standard-task proposal; it does not authorize
implementation. It was created under the operator's 2026-11-28 future-task
planning override. Task-authoring workflow, implementation, review, gates,
application verification, and context-reviewer handoff are skipped; structural
verification is the only validation performed. The active task currently
overlaps two candidate test files, so do not start implementation or modify
`.harpia/tasks/current.md` until that task is resolved.

## Test-suite quality follow-up

On 2026-12-14, the operator requested a future review of test-suite quality
and cost. The bounded planning card is
`019-test-suite-quality-and-performance-review.md`. It covers measured cost,
duplicated scenarios, oversized fixtures, brittle prose assertions, heavy
integration tests, determinism, and bounded subprocess/timeout behavior. It
remains planning-only and does not authorize implementation.

## Other planned sequence

| Order | Task | Status |
|---|---|---|
| 1 | `005-check-stack-compatibility.md` | Promoted; compositional support lookup |
| 2 | `011-agent-role-permission-and-skill-library.md` | Planned; general agent foundation |
| 3 | `006-stack-agent-and-skill-libraries.md` | Planned; stack-selected resources |
| 4 | `007-mcp-implement-stack.md` | Planned; depends on resource resolution |
| 5 | `010-end-to-end-planner-workflow.md` | Planned verification after the implementation workflow |

The canonical planner and the selected-harness planner/discovery materialization
are already implemented. Stack-selected agents and skills are a separate future
scope and must not be confused with the canonical planner resources.

## Removed completed or superseded planning cards

The following cards are represented by promoted or completed records in
`.harpia/tasks/past/` and are no longer active future planning:

- `001-mcp-runtime-and-harness-registration.md`
- `002-A-initial-project-bootstrap-and-project-policy.md`
- `002-B-dynamic-agent-materialization.md`
- `002-canonical-planner-agent.md`
- `002-C-canonical-planner-and-init-integration.md`
- `003-project-registry-and-init.md`
- `005-mcp-decide-stack.md`
- `006-mcp-implement-stack.md`
- `007-opencode-project-integration.md`
- `008-codex-project-integration.md`
- `009-claude-code-project-integration.md`

The old `006-mcp-implement-stack.md` card was replaced by the narrower
`007-mcp-implement-stack.md` card after separating compatibility checking and
stack-selected resource preparation.

The `004-stack-catalog-and-frameworks.md` card was cancelled by the operator on
2026-11-30. Harpia will not pin complete technology combinations. The existing
technology catalog remains the compositional authority for individual
technology relationships; version support is deferred because it would add
unapproved complexity.

The general agent foundation in
`011-agent-role-permission-and-skill-library.md` precedes stack-selected agent
and skill resources. It defines role boundaries and loading; it does not
implement `implement_stack`.

## Direct architect-agent adjustment

On 2026-11-30, the operator explicitly authorized a governance-only adjustment
to `.opencode/agents/architect.md`. The scope includes semantic recognition of
the final open-question command, including minor grammar and typographical
variation, and its English response template for identifying unresolved
decisions before a development cycle. The same adjustment allows clear,
unambiguous semantic equivalents of the canonical-cycle authorization while
retaining the prohibition on ambiguous or generic approval. No application
implementation, task creation, delegation, review, gate, promotion, or context
handoff was performed for this adjustment.

## Skipped stages

No task-authoring skill, implementation agent, independent reviewer, optional
gate, application verification, or context-reviewer handoff was used for this
reorganization. Structural verification of the future planning files is the
only validation performed under the operator override.

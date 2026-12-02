---
name: software-architecture
description: Applies software architecture principles, SOLID, modularity, dependency direction, and design-pattern tradeoffs to real systems.
---

# Software Architecture

Software architecture is the arrangement of responsibilities, boundaries,
dependencies, and runtime decisions that determines how a system changes and
operates. Use this skill to analyze or shape a system design, review a proposed
structure, or decide where behavior belongs. Architecture is not a folder
template or a pattern-selection exercise.

## Core design principles

### Cohesion and coupling

- Put behavior and data that change together behind a clear owner. A module
  should expose a small contract that protects its invariants, not leak its
  storage schema or internal types.
- Prefer high cohesion and low, explicit coupling. Count cross-boundary calls,
  shared mutable state, duplicated rules, and dependency cycles as evidence of
  coupling; do not judge architecture by file count.
- Keep policy and domain decisions independent from transport, framework,
  persistence, and vendor APIs where that separation protects meaningful
  behavior or enables a real alternative.
- Make dependencies point toward stable policy. Put abstractions at genuine
  boundaries, and let a composition root wire concrete implementations.

### SOLID as diagnostic heuristics

- **Single Responsibility:** split a component when it has multiple independent
  reasons to change; do not split every method or data type into a service.
- **Open/Closed:** add an extension point when multiple real variants or
  independent change are expected. Do not create plugin systems for hypothetical
  future requirements.
- **Liskov Substitution:** implementations of an interface must preserve its
  observable promises, failure behavior, and invariants.
- **Interface Segregation:** keep contracts focused on what a consumer needs;
  avoid broad interfaces that force unrelated dependencies or methods on every
  implementation.
- **Dependency Inversion:** high-level policy should not depend directly on
  volatile infrastructure details when an explicit port or adapter provides a
  valuable seam. Do not add an interface around every class.

Use SOLID to explain a concrete coupling or change-cost problem, not as a
checklist requiring a refactor.

## Boundary and architecture patterns

Choose a pattern by matching the problem and its forces:

| Pattern | Useful when | Cost or warning |
|---|---|---|
| Layered architecture | A small application has clear presentation, application, and data responsibilities | Layers become ceremony if every call is only pass-through |
| Modular monolith | One deployable system needs explicit domain ownership and controlled dependencies | Modules are only real boundaries when imports and ownership are respected |
| Ports and adapters / hexagonal | Application policy must remain independent of external protocols or replaceable infrastructure | Ports without multiple boundary concerns can become redundant indirection |
| Adapter | An external or harness-specific contract differs from the internal typed contract | Keep translation at the boundary; do not spread vendor types inward |
| Strategy | Several meaningful algorithms or policies must be selected behind one stable behavior | Avoid dynamic loading when a small explicit branch or direct composition suffices |
| Factory | Construction has meaningful variation or invariants that should be centralized | A factory that only calls a constructor adds no design value |
| Repository | Persistence behavior needs a domain-facing collection/query boundary | Do not wrap an ORM mechanically or hide queries needed by the use case |
| Decorator | Cross-cutting behavior must wrap a stable contract without changing callers | Middleware, interceptors, or framework features may already own the concern |
| CQRS | Read and write models have materially different needs or scale | Do not split commands and queries just to rename methods |

These are options, not defaults. A monolith, function, or direct dependency is
often the simpler and more maintainable design.

## Common architectural smells

- **Business logic in transport code:** controllers, CLI commands, and MCP tools
  make inconsistent decisions or cannot reuse the same use case.
- **Anemic boundary with leaking internals:** consumers depend on ORM entities,
  storage schemas, or vendor exceptions.
- **Shared mutable “common” module:** unrelated domains depend on one central
  module that accumulates rules and becomes a change bottleneck.
- **Dependency cycle:** a lower-level module must know a higher-level module to
  complete its behavior.
- **Shotgun change:** one business rule requires edits across many unrelated
  modules because ownership is unclear.
- **Speculative abstraction:** extension points, generic registries, factories,
  or service boundaries exist without a second real use or a concrete quality
  attribute they protect.
- **Distributed monolith:** services are split into deployment units but retain
  synchronous, coordinated changes and shared state.
- **Framework as domain:** framework conventions leak into business decisions
  that should remain stable when the adapter or framework changes.

For each smell, identify observed evidence, its actual cost, and the smallest
change that addresses it. A smell by itself does not authorize a rewrite.

## Trade-off reasoning

Compare candidate designs against the qualities that matter in the specific
system: correctness, security, changeability, testability, performance,
availability, operability, team ownership, and deployment constraints.
Identify which qualities conflict; state the consequences, failure modes, and
reversibility of each option. Do not invent traffic, team size, latency,
compliance, or scale requirements.

Prefer the smallest design that protects a demonstrated boundary. Keep
adapters thin, business rules owned by the application/domain layer, persistence
behind its actual owner, and filesystem/network effects explicit. If a
cross-cutting choice is unresolved, present options and their consequences
instead of turning a preference into an architectural rule.

## Further reading

- [Microsoft: Common web application architectures](https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures)
- [Microsoft: Architectural principles](https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/architectural-principles)
- [Microsoft: Design patterns](https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/architectural-principles#design-patterns)

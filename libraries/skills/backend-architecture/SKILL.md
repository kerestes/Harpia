---
name: backend-architecture
description: Reasons about backend ownership boundaries, request flow, consistency, and integration choices across transport, application, domain, and persistence.
---

# Backend Architecture

Backend architecture is about who owns a decision or state transition, and how
an operation crosses boundaries without leaking unstable details. Start from
real change pressure, transaction needs, failure modes, and deployment facts.
Do not begin by assigning every noun a layer, service, repository, or interface.

## Place responsibilities by what they own

- **Transport adapters** own protocol mechanics: parsing the transport,
  authentication integration, protocol status/results, and translation to the
  application's request shape.
- **Application/use-case components** own operation coordination: the sequence
  of decisions, which capabilities are called, and which result the operation
  promises.
- **Domain components** own invariants that must hold regardless of which
  entrypoint invokes them. A rule is not a domain rule merely because it uses
  business vocabulary.
- **Persistence components** own storage mechanics, queries, and persistence
  constraints. The application or domain owner still decides what those
  constraints mean for the operation.
- **Integration adapters** own protocol and vendor details for external systems.
  Translate their errors and data before those details become internal
  application contracts.

These are responsibilities, not mandatory directories or class names. A small
application may combine them in a component while preserving clear ownership.
Split components when independent change, failure isolation, transaction
boundaries, or multiple entrypoints make the separation valuable.

## Trace dependencies and state

For an operation, draw the actual path from entrypoint to state change and back.
At each crossing, ask:

- Is the dependency direction pointing toward stable policy, or does application
  logic import a volatile framework/vendor API?
- Does this boundary translate between two contracts, or merely rename types?
- Who owns the transaction, and what is guaranteed if a later step fails?
- Is the data read from a source of truth, a cache, or a potentially stale copy?
- Can an effect be repeated safely after timeout, redelivery, or uncertain
  completion?
- Does the caller receive a result that accurately reflects partial success?

Do not describe a sequence of database and remote-system operations as atomic
unless the implementation provides that guarantee. For cross-system workflows,
make intermediate states, compensation, retries, and idempotency explicit;
`transactions-and-concurrency` and `queue-processing` cover those specialized
concerns.

## Choose an architecture shape from the forces

- **Layered or modular monolith:** useful when one deployable application has
  clear responsibilities and module ownership. Layers become needless ceremony
  when every call is a pass-through.
- **Ports and adapters:** useful when application behavior must remain
  independent of changing protocols or infrastructure. A port is valuable when
  it protects policy or a real boundary, not just because an implementation
  might someday change.
- **Separate service/process:** useful when independent deployment, scaling,
  ownership, or fault isolation pays for network contracts and operational
  complexity. A process split alone does not create independent ownership.
- **Asynchronous workflow:** useful when the caller need not wait for completion
  or work must survive process/request lifetimes. It introduces acceptance,
  status, delivery, duplicate, retry, and observability semantics.

Compare options against the qualities that actually matter: correctness,
security, changeability, latency, throughput, availability, operations, and team
ownership. Do not invent traffic, team size, latency targets, or availability
budgets to justify a preferred pattern.

## Diagnose backend-specific smells

- **Transport-owned policy:** another entrypoint duplicates rules or behaves
  differently.
- **Infrastructure leakage:** application contracts expose ORM entities,
  framework request objects, driver exceptions, or vendor response types.
- **Unclear transaction owner:** callers cannot tell which writes commit
  together, or a success response follows a failed required write.
- **Chatty remote composition:** one operation makes sequential remote calls
  without a demonstrated consistency or latency reason.
- **False atomicity:** local rollback is assumed to undo an already completed
  remote effect.
- **Generic repository/service layers:** wrappers hide useful queries or
  duplicate framework facilities without protecting a domain boundary.
- **Premature service split:** a network boundary adds independent failure and
  deployment costs without independent lifecycle or ownership.

For each smell, identify observed evidence and the smallest correction that
addresses the actual cost. Do not treat a pattern or architecture diagram as
evidence by itself.

`software-architecture` covers system-wide design principles and pattern
trade-offs. This skill applies those ideas to backend request flow, state, and
integration boundaries.

## Further reading

- [Microsoft: Architectural principles for web applications](https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/architectural-principles)
- [Microsoft Azure Architecture Center: cloud design patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/)

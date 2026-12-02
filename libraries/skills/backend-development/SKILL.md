---
name: backend-development
description: Builds backend behavior by following a request through transport, application logic, and owned side effects without coupling rules to a framework.
---

# Backend Development

Backend development turns an incoming operation into a correct, observable
result while keeping transport mechanics separate from application decisions.
The framework may be MVC, a message consumer, a CLI adapter, or another
entrypoint; the underlying concerns are similar, but their APIs and lifecycles
are not interchangeable.

## Follow the operation

Think of a backend operation as a path:

1. **Receive** input at a transport boundary. Decode protocol-specific values
   and establish caller or message context.
2. **Translate** those values into the application concepts the operation needs.
   Do not make application logic depend on a framework request object.
3. **Execute** the use case: apply business rules, coordinate owned dependencies,
   and make decisions that must be consistent across entrypoints.
4. **Apply effects** through the component that owns persistence, a remote call,
   a queue, or another external boundary.
5. **Present** the outcome in the transport's terms: a response, message
   acknowledgement, or other protocol result.

Keep the path visible. A controller or handler should normally coordinate the
operation, not hide a second application architecture in private helper methods.
Conversely, do not create an application service for a trivial pass-through
unless it provides a meaningful ownership or composition boundary.

## Implementation choices that matter

- **Make dependencies explicit.** Constructor/function parameters reveal what a
  component needs and make replacement at a boundary possible. Avoid locating
  arbitrary dependencies from global state deep inside application behavior.
- **Keep lifetimes aligned.** Request-scoped state, transactions, and clients
  must not escape their owning operation unless a deliberate longer-lived
  component manages them.
- **Propagate cancellation and deadlines.** Pass them through cancellable
  operations where supported. Do not claim that a caller can cancel work if a
  downstream operation ignores cancellation.
- **Treat remote calls as fallible.** Timeouts, partial failure, duplicate
  delivery, and uncertain completion are normal integration conditions. A retry
  is safe only when the operation's semantics make it safe; queue-specific
  delivery and retry design belongs to `queue-processing`.
- **Keep state changes and their result coherent.** Know which component owns a
  transaction or consistency guarantee. Do not report success before required
  effects have succeeded, and do not imply atomicity across independent systems.
- **Prefer explicit, typed outcomes.** Represent ordinary expected outcomes in
  the application's established result model. Reserve exceptions for exceptional
  control flow according to the host language and project convention; the
  boundary-specific treatment belongs to `backend-validation-and-errors`.
- **Keep infrastructure details at the edge.** Convert database, framework, or
  vendor-specific types and failures before they become application contracts.
  Persistence-specific modeling and safety belong to the relevant database
  skills.

## Common implementation traps

- A route handler contains business rules that a second entrypoint silently
  reimplements.
- A data-access helper decides business policy because it is convenient to put
  the rule beside the query.
- A “service” only forwards every argument and result, adding a layer but no
  ownership or behavior.
- A catch-all exception handler returns success-shaped defaults or hides a
  partially completed operation.
- A fire-and-forget call uses request-scoped state after the request is over.
- A performance fix introduces caching, parallelism, or batching without
  checking consistency, ordering, resource use, and failure behavior.

Use the smallest structure that makes the operation's decisions, owners, and
effects clear. The architecture skill should be used for broader boundary
choices; this skill focuses on implementing behavior through those boundaries.

## Further reading

- [Microsoft Azure Architecture Center: API implementation](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-implementation)
- [Microsoft Azure Architecture Center: asynchronous request-reply pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/async-request-reply)

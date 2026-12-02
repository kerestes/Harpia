---
name: csharp
description: C# guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# C#

C# is a statically typed language whose compiler, target framework, and runtime
are related but separate compatibility surfaces. Before using a language feature
or API, inspect `TargetFramework`, `LangVersion`, `global.json`,
`Directory.Build.props`, the SDK used by CI, and package lock files. A newer SDK
may compile code for an older target; it does not make newer base-class APIs
available to that target. Follow the repository's nullable, analyzer, naming,
and test conventions instead of modernizing unrelated files.

## Express contracts in types

- Give public and internal boundaries explicit parameter and return types.
  Use nullable annotations to communicate possible absence, but remember they
  are compile-time analysis, not runtime validation. Validate data from HTTP,
  JSON, configuration, databases, and other processes before trusting it.
- Prefer a small immutable `record` or `record struct` for value-like data when
  value equality is intended. Records are not a mechanical replacement for
  mutable ORM entities, identity-based objects, or classes with lifecycle
  invariants. Choose `class` or `struct` from ownership, copying, identity, and
  allocation semantics rather than fashion.
- Put invariants at construction or a named factory boundary. Do not expose
  mutable collections that let callers invalidate an object's state; decide
  deliberately whether a copied collection is shallow or deep.
- Use enums or closed discriminated representations when the set of cases is
  known. Pattern matching can make branching exhaustive, but retain a safe
  fallback when data crosses a versioned or untrusted boundary that can contain
  a future value.
- Prefer generic constraints and interfaces that express what an algorithm
  requires. Avoid `object`, casts, and reflection when a typed contract is
  practical. A broad generic abstraction is not automatically more reusable
  than a direct method.

## Async, cancellation, and resource ownership

- Make I/O paths asynchronous end to end when the underlying API supports it.
  Pass the caller's `CancellationToken` through each cancellable operation and
  treat cancellation as a separate outcome from timeout, not-found, or
  infrastructure failure.
- `Task` represents asynchronous work and is the normal return type.
  `ValueTask` can avoid allocations for a proven frequently synchronous path,
  but has more restrictive consumption rules; do not use it as a default
  optimization or await the same instance repeatedly.
- Avoid `.Result`, `.Wait()`, and sync-over-async in request paths. Do not use
  `Task.Run` to disguise blocking I/O. `async void` is for event-handler
  signatures only; otherwise callers cannot await completion or observe
  exceptions.
- Do not launch detached tasks from a request or capture request-scoped services
  beyond their lifetime. Background work needs an explicit owner, cancellation,
  shutdown, retry, and failure policy.
- Dispose resources that the component created and owns with `using`,
  `await using`, or a clear `try/finally`. Do not dispose injected shared
  services. Distinguish ownership from borrowing, especially for streams,
  database connections, and `IAsyncDisposable` collaborators.
- Avoid locks across `await`. Select a synchronization primitive based on the
  protected invariant; `lock` is for short synchronous critical sections, not
  asynchronous coordination.

## Exceptions, collections, and LINQ

- Throw exceptions for exceptional failures, not ordinary control flow. Catch
  only when the current boundary can recover, add useful context, translate to
  a stable domain/API error, or clean up. Preserve the original exception with
  `InnerException`; do not silently replace it with a message-only exception.
- Do not catch `Exception` or `OperationCanceledException` broadly and continue
  as if work succeeded. If cancellation is translated, preserve the caller's
  cancellation semantics.
- LINQ queries over `IEnumerable<T>` may be deferred. Enumerating twice may
  repeat I/O, observe changed state, or consume a one-shot iterator; materialize
  deliberately when snapshot semantics are required. `IQueryable<T>` may
  translate only a subset of operators to a remote provider, so inspect the
  generated query and avoid crossing the provider boundary accidentally.
- Prefer an explicit loop when it makes mutation, short-circuiting, exception
  behavior, or control flow easier to understand. Do not optimize readable code
  with clever query chains without measurement.
- Use `Dictionary<TKey,TValue>`/`HashSet<T>` only when key equality and
  comparers match the domain. Do not assume case folding, culture, or ordering
  behavior; choose ordinal or culture-aware comparison intentionally.

## Modern language features and maturity

The Microsoft C# version history and feature-status pages are the source for
language maturity; the target framework and installed SDK determine whether a
project can use a feature. For example, Microsoft's C# 15 documentation
describes collection-expression arguments, union types, closed hierarchies,
extension indexers, labeled `break`/`continue`, and static interface members
supported on older runtimes. Those features are associated with the .NET 11
SDK and `net11.0`; do not introduce them into a project merely because the
current documentation describes them. The updated memory-safety model remains
explicitly preview and requires opt-in flags. Its preview status is not
equivalent to the status of the other C# 15 features.

When a newer feature could improve code:

1. Check the project's target, `LangVersion`, SDK, compiler diagnostics, and
   CI toolchain.
2. Verify whether the feature is stable, preview, or experimental in the
   version-matched documentation and whether its needed runtime APIs exist.
3. Consider readability, deployment support, analyzers, and library consumers.
4. Use it only when the task and supported target allow it; do not silently
   retarget the project or enable preview mode.

## Verification

Test behavior at public boundaries: null/invalid input, equality and invariants,
async success/failure/cancellation, resource cleanup, and collection edge
cases where they matter to the change. Use the repository's own SDK and test
commands. A unit test cannot prove a framework's dependency-injection lifetime,
database translation, or HTTP pipeline ordering; add an appropriate integration
test for those boundaries when they are in scope. Avoid tests coupled to private
implementation details.

Version-matched reference starting points:

- [What's new in C# 15](https://learn.microsoft.com/dotnet/csharp/whats-new/csharp-15)
- [C# language versioning](https://learn.microsoft.com/dotnet/csharp/language-reference/configure-language-version)
- [.NET What's new](https://learn.microsoft.com/dotnet/core/whats-new/)
- [C# feature status](https://github.com/dotnet/roslyn/blob/main/docs/Language%20Feature%20Status.md)

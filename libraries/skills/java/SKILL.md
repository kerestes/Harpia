---
name: java
description: Java guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Java

Write Java against the project's declared source release, API target, and
JVM/runtime—not the newest JDK installed. Build tools can compile with a newer JDK
while targeting an older API, and preview flags are tied to a specific release.
Inspect `pom.xml`/Gradle files, wrapper, toolchains, `--release` or equivalent,
module descriptors, test engine, and CI settings before selecting syntax or
APIs. Preserve package boundaries and project conventions.

## Types, identity, and state

- Use records for transparent data carriers whose value equality matches the
  domain. Records are not an automatic fit for mutable entities, lifecycle
  objects, framework proxies, or types whose identity matters.
- Put invariants in constructors, factories, or value types so invalid states
  cannot be constructed through ordinary APIs. Defensively copy mutable
  collections at ownership boundaries; an unmodifiable view over a mutable
  backing collection is not an immutable snapshot.
- Use `Optional<T>` primarily as a return value for a possibly absent result.
  Avoid `Optional` fields/parameters where it complicates serialization,
  persistence, or call sites. Do not collapse “not found,” “invalid,” and
  “failed” into an empty optional.
- Prefer sealed interfaces/classes and pattern matching when the set of domain
  alternatives is deliberately closed. Consider compatibility when consumers
  may add implementations in a separate module or release.
- Preserve generic type information. Raw types and unchecked casts defer
  failures to runtime; if unavoidable at an interoperability boundary, confine
  and validate the cast in one small adapter.
- Use generics to encode collection and API element types at compile time;
  prefer a bounded type parameter when an algorithm depends on a specific
  capability rather than casting from `Object`.
- Use `BigDecimal` for decimal business values, with scale, rounding, and
  currency rules defined by the domain. Do not construct it from a binary
  `double` when decimal input semantics matter.

## Exceptions, resources, and time

- Use checked exceptions only when callers can reasonably recover or must
  handle the declared failure. Translate infrastructure exceptions at the
  owning boundary without losing the cause. Do not catch `Throwable` or
  `Exception` broadly as a substitute for a recovery policy.
- Use try-with-resources for owned `AutoCloseable` resources. If interruption
  is caught and cannot be propagated, restore the interrupt flag before
  returning or translating the failure.
- Use `LocalDate` for calendar dates, `Instant` for absolute instants, and a
  zone-aware type where a business rule depends on a named time zone. Do not
  silently treat local wall time as UTC.
- Inject a `Clock` where domain behavior depends on “now”; this makes time
  rules testable. Avoid mixing application-clock decisions with database
  `now()` in one invariant unless the contract defines the relationship.

## Collections, streams, and concurrency

- Use streams when a pipeline improves clarity. A stream is single-use, may be
  lazy, and should not hide side effects. A loop is often clearer for early
  exits, stateful accumulation, checked failure handling, or debugging.
- Be explicit about encounter order, mutability, null handling, and duplicate
  keys when collecting. `toList()` and collector choices have different
  mutability contracts; do not expose an accidental mutable internal list.
- Define thread-safety and ownership for shared objects. Immutability helps
  share state but does not make a mutable collaborator safe. Avoid synchronizing
  on public objects or holding locks during blocking I/O.
- Use `ExecutorService`, `CompletableFuture`, or virtual threads according to
  the runtime, workload, cancellation, and failure model. Virtual threads make
  blocking concurrency cheaper; they do not increase database or remote-service
  capacity and do not make CPU-bound work faster. Measure and apply bounded
  admission where downstream resources are finite.
- Treat `ThreadLocal` as lifecycle-sensitive state. Ensure cleanup on pooled
  threads and do not assume context propagates through every executor or
  asynchronous boundary.

## Recent Java platform developments

The official Dev.java and OpenJDK materials identify Java 25 as the current
LTS release in the checked material. Java 25 finalizes compact source files
and instance `main` methods (JEP 512), which can simplify small entry programs.
Stream Gatherers (JEP 485) were finalized in Java 24; they support custom
intermediate stream operations. Neither feature changes the usual preference
for clear, testable application structure. Verify the project's release before
adopting either API.

Foreign Function & Memory (FFM) is a supported API in modern JDKs for
interoperability, but it carries native-memory lifetime and safety obligations;
prefer ordinary Java APIs unless a measured integration need justifies crossing
that boundary. Virtual threads, structured concurrency, scoped values, and
other concurrency APIs have different release/maturity histories: consult the
JEP status for the exact JDK and never enable preview features by implication.

For any recent feature, check the feature's JEP, final/preview status, compiler
release, and runtime support. A newer JDK on a developer machine is not
evidence that a library or deployment target supports the feature.

## Verification

Use the repository wrapper (`./mvnw`/`./gradlew`) when present. Run the
project's build and test engine; confirm tests were discovered, not merely that
the command exited successfully. Test equality/invariants, resource closure,
exception translation, time boundaries with a fixed `Clock`, and concurrency
at the public behavior boundary where relevant. Avoid mocking simple value
objects or asserting private implementation steps.

Version-matched reference starting points:

- [Learn Java](https://dev.java/learn/)
- [Java 25 platform evolution](https://dev.java/learn/first-steps/evolution/)
- [JDK release notes](https://www.oracle.com/java/technologies/javase/jdk-relnotes-index.html)
- [JEP index and status](https://openjdk.org/jeps/0)

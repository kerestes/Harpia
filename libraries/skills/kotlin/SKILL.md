---
name: kotlin
description: Kotlin guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Kotlin

Write Kotlin against the project's declared Kotlin version, JDK target,
build tool, and platform. Inspect the Gradle or Maven wrapper, the version
catalog or build file, toolchain settings, compiler options, language
version, and every Java interoperability surface before using an API. This
guidance covers Kotlin on the JVM; Android, Kotlin Multiplatform, and
Native targets follow their own platform distributions and are separate
decisions. Do not copy code from the newest documentation into a project
pinned to an older compiler.

## Null safety and Java interop

- Kotlin's null safety ends at Java platform types. A Java API can return a
  value the Kotlin type system presents as non-null while still returning
  `null` at runtime. Treat platform types as untrusted input: validate them
  at the interoperability boundary and convert to Kotlin types once, in one
  small adapter, instead of spreading checks across callers.
- Avoid `!!` as flow control. It converts a missing value into an opaque
  failure far from the cause. Prefer explicit checks, `require` at
  construction boundaries, or a modeled absent result, and decide whether
  `null`, an empty collection, or a default object carries the same meaning
  in the domain. Collapsing those cases hides real distinctions.
- Java methods do not declare checked exceptions, and Kotlin does not
  require handling them. Assume any Java call can throw; translate
  infrastructure exceptions at the owning boundary without losing the cause,
  and document failure modes in KDoc where the contract depends on them.
- Read-only collection interfaces are views, not snapshots. A `List`
  obtained from a mutable Java collection or a mutable Kotlin collection
  can still change underneath the reader. Copy defensively where the
  callee must observe a stable state, and do not expose the mutable backing
  collection through a read-only-typed return.
- Use value classes for identifiers and units whose primitive representation
  would lose meaning, sealed hierarchies when the set of alternatives is
  deliberately closed, and objects or enums only where identity semantics
  match the domain. Data class equality covers only primary-constructor
  properties; arrays and body properties need an explicit decision.
- Declaration-site variance (`in`/`out`) is part of an API's contract, not
  an implementation detail: it decides which assignments type-check at
  every call site. Use star projections when an API genuinely accepts any
  element type, and remember that extension functions resolve by the
  receiver's static type — an extension imported for convenience can hide
  a dependency that Java callers, and other Kotlin callers, cannot see.

## Coroutines, Flow, and final/open

- Structured concurrency is the default ownership model: a scope owns its
  children, and cancelling or completing the scope finishes the work.
  Launch where a lifecycle owner exists. Detached global scopes hide
  cancellation and failure ownership; use a supervisor scope only when one
  child's failure must not cancel its siblings, and record that choice.
- Choose the dispatcher from the execution model. Blocking JDBC, file I/O,
  or legacy libraries belong on a bounded I/O dispatcher; CPU-bound work
  belongs on a compute dispatcher. Blocking a constrained dispatcher stalls
  every coroutine queued behind it.
- Cancellation is cooperative. Long loops and blocking segments must reach
  suspension points or check for cancellation, and `CancellationException`
  must be rethrown rather than converted into a domain failure. Wrap only
  final cleanup in a non-cancellable block, and guarantee resource release
  in `finally`.
- Flow is cold: collection drives upstream work. Bound the collection
  lifetime to the owning lifecycle, stop collecting when the owner stops,
  and treat upstream exceptions as stream failures unless a catch operator
  deliberately converts them into values.
- `StateFlow` conflates around a current value, while `SharedFlow` shares
  emitted values under an explicit replay and buffer-overflow strategy.
  Choose that strategy deliberately; slow collectors observe different
  values under each, and the defaults are not interchangeable.
- A child failure cancels its scope's siblings unless a supervisor scope
  isolates them. `CoroutineExceptionHandler` sees only failures that
  escape structured propagation; it is not a substitute for deciding where
  failures are handled.
- Classes are final by default, which changes the Java interoperability
  contract: proxy-based frameworks and mocking libraries cannot subclass a
  final class. Mark `open` deliberately at documented extension points
  (framework beans, intended test doubles) and keep leaf domain types
  final. When a library silently fails to proxy a final type, inspect the
  type modifiers before adding configuration.

## Version differences that change code

Training-era and legacy examples often predate current compiler behavior;
the installed line decides which code is valid.

- The K2 compiler has been the default since the 2.0 line. Inference,
  diagnostics, and analysis performance differ from the legacy compiler
  that much older material assumes; verify examples against the project's
  compiler, not against remembered snippets.
- The 2.3 line (December 2025) introduced a mechanism for detecting
  unused return values and improved context-sensitive resolution, which
  remains experimental. Experimental APIs require opt-in and can change;
  do not build stable surfaces on them by default.
- The 2.4 line (June 2026) promotes context parameters, explicit backing
  fields, and part of the annotation use-site target work to stable, and
  stabilizes the `UUID` standard-library API. Frameworks now build on
  context parameters (see the `ktor` skill), so a language feature can be
  gated by compiler version. A 2.3.20 overload-resolution change can also
  make overloads that differ only by context parameters ambiguous; the
  2.4 line adds explicit context arguments as the opt-in resolution.
- Each release line has its own support window on the official releases
  page. Check the end-of-support date of the line a project targets
  before standardizing new work on it; older lines are not maintained
  equally.

## Kotlin 2.5.0 developments (checked 2026-12-15)

Read this section as a bridge over training lag. A model's training may
end before the 2.3–2.5 lines, so features described here can be newer than
training suggests, while patterns from training may use APIs that the
installed version changed. The project's installed compiler and the
official documentation for its exact version outrank recall.

The official release record shows Kotlin 2.5.0 released on December 2,
2026. That line stabilizes Kotlin/Wasm, name-based destructuring in
`only-syntax` mode, an unused-return-value checker, and compile-time
constant handling. Kotlin/Wasm is outside the JVM scope of this guidance.
Verify compiler and target support on the release page before adopting any
of these features, and check the per-line support window rather than
assuming every release line is equally maintained.

An unused-return-value checker can make previously silent ignored results
visible after an upgrade. Treat new warnings of that kind as review signals
about discarded failures or results, not as noise to suppress globally.

## Verification

Use the repository wrapper (`./gradlew` or `./mvnw`) when present and run
the project's build and test engine; confirm tests were discovered, not
merely that the command exited successfully. Test null boundaries at Java
interoperability points, cancellation and cleanup of structured scopes,
Flow completion and early termination, exception translation, and equality
contracts of data types. Avoid asserting private implementation steps or
mocking simple value types.

Version-matched reference starting points:

- [Kotlin documentation](https://kotlinlang.org/docs/home.html)
- [Null safety](https://kotlinlang.org/docs/null-safety.html)
- [Coroutines guide](https://kotlinlang.org/docs/coroutines-guide.html)
- [Kotlin releases](https://kotlinlang.org/docs/releases.html)
- [What's new in Kotlin 2.4.0](https://kotlinlang.org/docs/whatsnew24.html)
- [What's new in Kotlin 2.5.0](https://kotlinlang.org/docs/whatsnew25.html)

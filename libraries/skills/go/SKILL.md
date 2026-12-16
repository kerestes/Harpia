---
name: go
description: Go guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Go

Go guidance is toolchain-bound: the `go` directive in `go.mod` selects the
language version every package in the module compiles under, and later
releases changed semantics that older code depends on. First identify the
installed toolchain, the `go` and `toolchain` lines, the module path and
dependencies (including any `replace` directives), whether a `go.work`
workspace is present, and the version CI actually builds with. Never
transplant an API or idiom from the newest documentation into a module
pinned to an older language version without checking that version.

## Modules and toolchain selection

- Put no framework entity between the application and the stdlib by
  default: `net/http`, `log/slog`, `context`, and `errors` own the HTTP,
  logging, cancellation, and failure contracts unless a real project
  decision adopts more. Every external module is long-lived API surface;
  adopt it for a boundary the stdlib does not reach, not for convenience
  wrappers around stdlib behavior.
- Raising the `go` directive is a compatibility decision, not bookkeeping.
  It raises the minimum toolchain every consumer needs, and some bumps
  change semantics (loop-variable capture in Go 1.22, range-over-func
  iterators in Go 1.23). Decide the bump explicitly and re-run the full
  suite under the new language version.
- The `toolchain` line (Go 1.21+) can make the local toolchain download
  and switch to a newer release automatically. Pin or suppress that
  behavior deliberately in reproducible CI (`GOTOOLCHAIN`) instead of
  letting a developer machine silently build with a different compiler
  than production.
- Keep `internal/` for code that must not become importable API, keep
  packages small and acyclic, and resist a `utils` or `helpers` package:
  a shared dependency with no domain name becomes a dumping ground that
  every package couples to.

## Concurrency ownership

- Whoever starts a goroutine owns stopping it. Launch where a lifecycle
  owner exists (a server, a worker pool, a request handler), and give the
  goroutine a way to finish: a `context` it observes, a done channel, or a
  bounded work queue. Detached fire-and-forget goroutines hide failures
  and leak for the life of the process.
- The sender closes a channel; receivers never do. Prefer direction types
  (`chan<-`, `<-chan`) in signatures so ownership is visible at the call
  site. An unbuffered channel is a rendezvous with backpressure; a
  buffered channel is a burst allowance with a stated capacity and a
  stated overflow policy. Neither is a default.
- Early return is the classic goroutine leak: a loop that fans work out to
  unbuffered channels and returns on the first error strands every sender
  still blocked. On any early-exit path, cancel the context or drain the
  results the senders are blocked on; do not assume the garbage
  collector can reclaim a blocked goroutine.
- Share memory by communicating, or synchronize explicitly with
  `sync.Mutex`, `sync.RWMutex`, or atomics when shared state is the
  design. Maps and slices are not safe for concurrent use; protect them
  or confine them to one goroutine and hand out copies.
- Cancellation is cooperative: long loops, blocking reads, and retries
  observe `ctx.Done()` or take the context as a parameter. A goroutine
  that ignores its context cannot be stopped by its owner.

## Context propagation

- Pass `context.Context` as the first parameter of functions that do I/O,
  block, or spawn work, and name it `ctx`. Do not store a context in a
  struct, do not pass `nil`, and do not create `context.Background()` in
  leaf code; the caller that owns the deadline or cancellation creates
  it, and the callee only derives from it.
- Derive with cancellation (`WithCancel`, `WithTimeout`,
  `WithDeadline`) at the layer that owns the budget, and always call the
  returned cancel function. `context.AfterFunc` runs cleanup without
  dedicating a goroutine to it when the installed version provides it.
- Carry only request-scoped metadata in a context (trace identity,
  authenticated caller, request deadline). If a value is needed for the
  life of the process or the life of a module, it belongs in a field or a
  parameter, not in the context tree.
- HTTP handlers take the request context (`r.Context()`) as the
  cancellation root for downstream work; client disconnect must be able
  to stop database queries and downstream calls instead of running them
  to completion.

## Interfaces, errors, and generics

- Define interfaces where they are consumed, by the package that needs
  the behavior, and keep them small: one to three methods. Accept an
  interface and return a concrete type, so callers depend on the smallest
  contract they use and implementations stay replaceable in tests
  without a mock framework.
- Treat errors as values with a stated contract. Return them last,
  check them immediately, and never discard one silently. Wrap with
  context at the layer that knows what was being attempted:
  `fmt.Errorf("loading user %s: %w", id, err)`. Use `errors.Is` for
  sentinel comparisons and `errors.As` (or the generic `errors.AsType`
  where the installed version provides it) for typed errors; reserve
  sentinel errors for conditions callers branch on programmatically and
  typed errors for failures that carry data.
- Wrapping is not logging: wrap once at each layer that adds meaning,
  and let the boundary decide presentation. Do not print and return the
  same error, and do not convert a failure into a plausible zero value.
  `errors.Join` (Go 1.20+) combines independent failures when the
  contract reports all of them.
- Panic only for programmer errors that make continued execution unsafe
  (broken invariants, impossible states). Use `recover` at worker and
  HTTP boundaries where a panic must become a reported failure, never as
  ordinary control flow inside application logic.
- Use generics sparingly, where one algorithm genuinely serves several
  types with a shared contract: type parameters are constraints callers
  must satisfy, and a generic abstraction invented before the second or
  third real use case usually costs more than the duplication it
  removes. Prefer the standard `slices`, `maps`, and `cmp` packages
  (Go 1.21+) over hand-written generic helpers for common operations.

## Structs, slices, and maps

- Design for useful zero values: a struct that is correct when zero
  avoids constructors and nil checks spread across callers. Keep pointer
  and value receivers consistent within a type, and use pointer receivers
  only when the method mutates, is large, or must preserve identity.
- `append` may alias the backing array: two slices that share capacity
  overwrite each other's tail. Copy defensively where a callee must not
  observe or mutate the caller's elements, and state whether a returned
  slice is a snapshot or a view.
- A nil map reads and ranges safely but panics on write; initialize maps
  at construction. Treat `nil` and empty slices as different values:
  they serialize differently (`null` vs `[]` in JSON), range the same,
  and compare differently with `==` against a literal only in the first
  case. Choose one meaning per API and document it.
- Embedding composes behavior but also promotes methods into the outer
  type's API; embed only when the promoted surface is intended public
  contract. Guard integer narrowing, float equality, and time/duration
  units at conversion boundaries instead of scattering casts.

## HTTP and logging on the stdlib

- `net/http` routing has been method- and pattern-aware since Go 1.22
  (`GET /items/{id}`, `r.PathValue`): use `ServeMux` patterns when the
  module's language version supports them instead of hand-rolled path
  splitting, and compose middleware as
  `func(http.Handler) http.Handler` values around the mux.
- Configure server timeouts deliberately (`ReadHeaderTimeout` at
  minimum), shut down gracefully with `Server.Shutdown` under a bounded
  context, and let handler cancellation follow `r.Context()`. Authentication
  middleware establishes identity; object-level authorization still
  belongs in the handler or service that loads the resource.
- `log/slog` (Go 1.21+) is the structured logging contract: build the
  handler and level from configuration, attach stable attributes (not
  formatted strings) at the call site, carry request identity through
  the context or an explicit handler, and keep secrets, tokens, and
  personal data out of the attributes. A discarded or test handler is a
  configuration choice, not a missing import.

## Go 1.26 developments (checked 2026-12-15)

Read this section as a bridge over training lag. A model's training may
end before the 1.22–1.26 lines, so constructs described here can be
newer than training suggests, while patterns from training may rely on
routing, loop semantics, or synchronization defaults the installed
version changed. The project's `go.mod` language version and the
official release notes for its exact toolchain outrank recall.

- Go 1.26 (February 2026) lets the built-in `new` take an expression as
  the initial value, which simplifies populating optional pointer fields
  for serialization, and lifts the restriction against a generic type
  referring to itself in its own type-parameter list. Both are niche
  conveniences; do not redesign APIs around them.
- The rewritten `go fix` is now the home of Go's modernizers, applying
  analyzer-based fixes (the same framework `go vet` uses) with a
  source-level inliner for explicit `//go:fix inline` directives. Run
  it as a reviewed upgrade step and read the diff; do not assume a
  fixer is behavior-preserving for application-specific call sites.
- The Green Tea garbage collector, experimental in Go 1.25, is the
  default in 1.26 (opt out with `GOEXPERIMENT=nogreenteagc`, a setting
  expected to be removed in 1.27). Throughput expectations vary by
  workload; measure on the application's own allocation profile rather
  than adopting tuning folklore.
- An experimental goroutine leak profile (`goroutineleak` in
  `runtime/pprof`, behind `GOEXPERIMENT=goroutineleakprofile`) reports
  goroutines blocked on primitives no runnable goroutine can unblock,
  and aims to be enabled by default in Go 1.27. It is feedback-seeking
  API surface: useful for diagnosing leaks, not a stable contract to
  build tooling on yet.
- `errors.AsType` adds a generic, type-safe form of `errors.As`.
  `ServeMux` trailing-slash redirects now answer 307 instead of 301,
  and `httputil.ReverseProxy.Rewrite` is the supported hook:
  `Director` is deprecated because a malicious client could remove
  hop-by-hop headers the director set. `go mod init` now defaults new
  modules to the previous minor language version, deliberately keeping
  new modules compatible with still-supported toolchains.

## Verification

Use the project's declared commands: `gofmt -l .` for formatting
surprises, `go vet ./...`, `go build ./...`, and `go test ./...`, and
confirm tests were discovered rather than only that the command exited
successfully. Run `go test -race ./...` wherever goroutines, channels,
or shared memory are involved, and treat coverage as a signal about
untested paths, not a target. Test cancellation and early-exit paths
for goroutine leaks, error wrapping with `errors.Is`/`errors.As`,
boundary serialization (including nil versus empty), and HTTP behavior
through `httptest` at the handler boundary. Benchmarks
(`testing.Benchmark`, `b.Loop` where the installed version provides
it) support a measured performance claim; they do not replace
behavioral tests.

Version-matched reference starting points:

- [Go documentation](https://go.dev/doc/)
- [Modules reference](https://go.dev/ref/mod)
- [Effective Go](https://go.dev/doc/effective_go)
- [Routing enhancements for Go 1.22](https://go.dev/blog/routing-enhancements)
- [Go 1.26 release notes](https://go.dev/doc/go1.26)
- [`net/http` package](https://pkg.go.dev/net/http)
- [`log/slog` package](https://pkg.go.dev/log/slog)

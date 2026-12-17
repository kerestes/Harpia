---
name: rust
description: Rust guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Rust

Rust guidance is toolchain- and edition-bound: the edition in
`Cargo.toml`, the `rust-version` (MSRV) declaration, an optional
`rust-toolchain.toml` pin, and the lockfile together decide which
language semantics and standard-library APIs a project may use.
First identify the installed `rustc`/`cargo` versions, the edition,
the declared MSRV, the workspace members and shared metadata, the
feature flags actually enabled, and the target and profile CI
builds with. A model trained on older Rust commonly fights the
borrow checker with patterns imported from garbage-collected
languages — cloning to appease the compiler, `Rc<RefCell<…>>`
everywhere, or explicit lifetimes on every signature. Treat a
borrow error as design feedback about ownership boundaries, not as
an obstacle to silence with clones.

## Edition, toolchain, and workspace selection

- The edition is a compatibility decision, not bookkeeping.
  Edition 2024 (stabilized in Rust 1.85) changed syntax and
  semantics that 2021 code relies on (reserved keywords, `unsafe`
  blocks and attributes, temporary lifetimes), and some newer
  language features are available only in specific editions.
  Raising an edition is a migration (`cargo fix --edition` as a
  reviewed step), followed by a full test run under the new
  edition; never mix edition-specific idioms into a module pinned
  to an older edition.
- `rust-version` (MSRV) is a contract with every consumer and with
  dependency resolution. Do not use APIs stabilized after the
  declared MSRV without raising it deliberately, and do not copy
  examples from current documentation into a project whose MSRV
  predates the API. If the workspace publishes libraries, the
  MSRV promise is public API surface.
- `rust-toolchain.toml` pins the channel, components, and targets
  a checkout uses. Pin deliberately for reproducibility and make
  CI use the same pin; a developer machine silently building with
  a newer compiler than production hides exactly the edition-
  and version-gated breakage this file warns about.
- In a workspace, inherit shared metadata (`[workspace.package]`,
  `[workspace.dependencies]`, `[workspace.lints]`) instead of
  restating versions per crate, and keep crate dependencies
  acyclic. Resist a shared crate that becomes a dumping ground
  several crates import for unrelated helpers; name crates by
  the domain they own.
- Features are additive API and dependency surface, and feature
  unification can enable code paths the local crate did not ask
  for. Declare `default` features deliberately, gate optional
  integrations behind features, and remember that a dependency's
  default features are a compatibility decision too.
- Profiles are behavior: `panic = "abort"`, opt levels, debug
  assertions, and LTO change failure handling and performance.
  Change them with a stated reason and a measurement, not as
  folklore copied between projects.

## Ownership and borrowing as design constraints

- Moves are the default and sharing is a decision. `Copy` only
  for small, plain-data types whose duplication is semantically
  free; `Clone` is an explicit cost at the call site. When the
  checker rejects a program, first ask which boundary should own
  the value, lend a slice or a reference, split a struct into
  independently borrowed fields, or return an owned value —
  reach for `Clone` only when the semantics genuinely need a
  second owner.
- Lifetimes are inferred in most signatures. Write explicit
  lifetimes where a type must store a borrow with a named
  relationship to another stored value, and treat a struct full
  of lifetime parameters as a design smell: prefer owned data,
  indices into an arena type, or a shorter-lived borrow.
- Shared mutable state is not an escape hatch. `Rc<RefCell<…>>`
  and `Arc<Mutex<…>>` imported from other languages' habits turn
  compile-time ownership errors into runtime lock-ordering and
  poisoning questions. Use interior mutability where dynamic
  sharing is the real semantics (`RefCell` for single-threaded
  re-entrant access, `Mutex`/`RwLock` across threads), keep lock
  scopes short, never hold a lock across an `.await`, and state
  who may hold which lock when.
- `unsafe` is allowed only behind a documented safety contract:
  the safety invariants the block relies on, stated in a comment
  or doc comment at the smallest surface that needs it, with a
  safe abstraction encapsulating the unsafe operations. `unsafe`
  is never a performance shortcut and never the fix for a borrow
  error; if the contract cannot be stated, the design is wrong.

## Traits, generics, and API contracts

- Traits are contracts callers depend on; generics are the
  default dispatch. Prefer a generic parameter with the smallest
  bounds that express the contract, and use `dyn Trait` only
  where heterogeneity, recursion, or a plugin boundary genuinely
  requires it — after checking the trait is actually
  dyn-compatible in the installed version.
- `async fn` in traits has been stable since Rust 1.75, but the
  resulting traits are not automatically dyn-compatible, and
  recursive async trait methods need explicit boxing. Do not
  design a dyn-compatible async service trait from training
  recall; verify against the installed compiler and edition.
- Choose associated types when there is exactly one sensible
  implementation per type and type parameters when callers mix
  implementations. Accept `impl Trait` in argument position for
  flexibility you intend to keep, and return concrete types from
  public functions so callers depend on the smallest surface.
- Model states with enums and newtypes so invalid states are
  unrepresentable: a validated identifier, a non-empty name, or
  a two-step workflow belong in types, not in a `bool` flag
  threaded through functions. Wrapper types also give validation
  and formatting one owner instead of repeating checks.
- A public API is a semver surface even inside a workspace.
  Mark structs and enums `#[non_exhaustive]` when you intend to
  evolve them without breaking consumers, keep trait bounds as
  small as the contract allows, and treat every new public item
  as permanent.

## Errors, panics, and failure contracts

- Split error handling by layer, conditional on what the project
  actually adopts: a library crate exposes a typed error enum
  (the `thiserror` derive is the usual mechanism) that preserves
  sources with `#[source]`/`#[from]`; an application composes
  errors with context at its boundary (the `anyhow` pattern)
  where the concrete error no longer crosses a public API.
  Do not let application-level context types leak into library
  signatures, and do not force either crate on a project that
  has not adopted it.
- Errors are values with a stated contract: propagate with `?`
  and map at the layer that knows what was being attempted,
  preserving the source chain for diagnosis. Never discard a
  `Result` silently and never convert a failure into a plausible
  default value; the boundary that renders the failure decides
  what the caller may see.
- `unwrap()`/`expect()` belong in tests and at proven program
  invariants, with the invariant stated in the message. Panic
  only for programmer errors that make continued execution
  unsafe; `catch_unwind` is not control flow, and code that
  must survive panics across a boundary (FFI, task spawns) says
  so explicitly. Remember that `panic = "abort"` profiles remove
  unwinding entirely.

## Async ownership

- An `async fn` is a lazy state machine: nothing runs until it
  is polled, and dropping the future cancels the work at the
  next await point. Whoever spawns a task owns its lifecycle:
  spawn only where an owner stores the handle and can join,
  abort, or deliberately detach it with a stated reason.
  Fire-and-forget tasks hide failures and leak past shutdown
  exactly like detached goroutines in other ecosystems.
- Fan-out collects through an owner: when the project adopts
  Tokio (conditional guidance — the runtime is the project's
  choice, recorded where the binary is built), `JoinSet` is the
  structured way to spawn several tasks and consume their
  results or failures in one place. Cancellation is cooperative:
  long loops and retries must observe their cancellation signal,
  and `select!` arms must be written so the losing branch cannot
  leave a half-applied mutation behind — state changes that
  span an await point need rollback or idempotence.
- Blocking work stalls the runtime. Synchronous file I/O, a
  blocking client, and CPU-bound computation inside a handler
  block executor workers for every concurrent task; move them
  to `spawn_blocking` with a bounded admission, or use async
  clients end to end. `Send`/`Sync` errors at await points are
  the checker describing shared-state ownership: shorten the
  borrow, clone an `Arc` handle deliberately, or restructure —
  never silence them with a hand-written `unsafe impl Send`.
- Async code composes with the same ownership rules as
  synchronous code: futures may borrow across await points
  within one task, and anything that must outlive the await
  belongs to an owned state type, not to a stack reference.

## Rust 2024 developments (checked 2026-12-16)

Read this section as a bridge over training lag. Rust ships on a
train of roughly six weeks between minor releases, so even a
recently trained model is several releases behind, and features
are gated by edition and channel as much as by compiler version.
The project's pinned edition, MSRV, and the release notes for
its exact toolchain outrank recall; check `rustc --version` and
the versioned documentation before using any API below.

- Edition 2024 stabilized in Rust 1.85 (February 2025) together
  with async closures. Projects still on 2021 keep 2021
  semantics, and idioms learned from 2024 examples — or workarounds
  learned for 2021 — must not be transplanted across editions
  without checking which edition governs the crate.
- Let chains (`if let … && let … && condition`) stabilized in
  Rust 1.88 (June 2025) for the 2024 edition only. A newer
  compiler does not make let chains available to a 2021 crate,
  and training-era code written around nested `if let` pyramids
  is no longer the only option in a 2024 project.
- Async closures (`async |x| { … }`, stable since 1.85) still
  capture by the closure's normal ownership rules; they do not
  make borrowing across await points free, and they do not turn
  an async trait method into a dyn-compatible object.
- Recent minor lines (through the 1.9x–1.100 range current at
  this writing) keep stabilizing standard-library APIs and
  lints at train pace. Treat any specific API remembered from
  training as unverified until the versioned docs for the
  project's exact toolchain confirm it, and prefer the APIs the
  installed standard library documents over helper crates that
  exist only to backfill older compilers.

## Verification

Use the project's declared commands: `cargo fmt --check` for
formatting drift, `cargo clippy` at the lint level the project
configures (warnings are the contract, not noise to silence
line by line), `cargo test` for unit, integration, and doc
tests, and `cargo build` for the targets CI actually ships.
Confirm the test binaries actually contain the tests you
expect rather than trusting a green exit code. Where `unsafe`
or unsafe-adjacent concurrency is present, run the project's
Miri configuration if it adopts one, and keep the safety
contract comment next to every unsafe block it covers. Exercise
the failure paths the checker cannot see: error chains and
their sources, cancellation and abort of spawned tasks, lock
scopes that must not span awaits, and edition/MSRV upgrades
re-run under the new language version before they land.

Version-matched reference starting points:

- [The Rust Programming Language book](https://doc.rust-lang.org/book/)
- [The Rust Reference](https://doc.rust-lang.org/reference/)
- [The Cargo Book](https://doc.rust-lang.org/cargo/)
- [Rust release notes](https://doc.rust-lang.org/stable/releases.html)
- [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/)
- [Standard library documentation](https://doc.rust-lang.org/std/)

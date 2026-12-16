---
name: python
description: Python guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Python

Python favors readable, composable objects and explicit ownership, but its
dynamic runtime means annotations do not enforce input types. First inspect the
supported Python range in project metadata, the lockfile/environment manager,
the configured interpreter in CI/deployment, import layout, type checker, and
test runner. A syntax feature can require a newer interpreter than a package's
runtime API; do not infer compatibility from the local `python` command.

With FastAPI selected, Pydantic models are the transport contract: this
skill owns Python language guidance, while the `fastapi` definition skill
owns the HTTP/ASGI boundary where those models validate requests and
responses.

## Types, data, and API boundaries

- Use annotations to express public contracts and generic relationships.
  Prefer built-in generics and union syntax only when they fit the supported
  Python baseline. Keep runtime validation at trust boundaries; a type checker
  does not validate JSON, environment variables, or database rows.
- Use `Protocol` for structural interfaces when consumers need behavior rather
  than a concrete class. Avoid creating protocols for one implementation or
  adding a layer that only renames a function.
- Choose dataclasses, enums, `TypedDict`, or ordinary classes from the data's
  mutability, identity, validation, and serialization needs. A frozen dataclass
  prevents field reassignment but does not deep-freeze nested lists/dicts.
- Distinguish missing, `None`, empty values, and false values. Use a unique
  sentinel when a function must distinguish “argument omitted” from “explicitly
  set to None”; document that behavior in the type and test it.
- Mutable defaults are shared between calls. Use `None` or a default factory
  and avoid mutable module-level state unless shared ownership is intentional.
- Copying containers is usually shallow. If nested values are mutable, decide
  who owns them and whether sharing or a defensive deep copy is intended.

## Iteration, context management, and errors

- Iterators and generators are lazy and generally single-pass. Do not consume
  the same iterator once for a check and again for the result. Materialize when
  snapshot behavior or repeated traversal is required; consider the memory cost.
- Use context managers for resources whose cleanup must happen on success and
  exceptions (`with`/`async with`). Make the owner responsible for closing a
  resource; do not close a caller-owned file/socket unless the contract says so.
- Catch the narrowest exception that the current layer can handle. Preserve
  the cause with `raise ... from exc` when translating. Avoid returning a
  plausible default after an unexpected failure or catching `BaseException`
  except for deliberate cleanup/re-raise boundaries.
- Import-time work runs during tests, CLI startup, worker process creation, and
  tooling imports. Keep network, filesystem, and environment effects behind
  explicit calls or application startup boundaries.

## Concurrency and asynchronous code

- `async def` does not make synchronous I/O non-blocking. Use async-capable
  clients for I/O concurrency; move CPU-bound work to an explicitly designed
  process/thread boundary only when measured and permitted.
- Await tasks whose results or errors affect correctness. Define cancellation,
  timeout, cleanup, and exception ownership. Do not suppress
  `asyncio.CancelledError` and then report success.
- Use `asyncio.TaskGroup` for related concurrent work when the Python baseline
  supports it and child failure should cancel sibling work. Use a bounded
  semaphore/queue when concurrency needs a limit; creating an unbounded task per
  input is not backpressure.
- In threaded code, do not assume the GIL protects multi-step invariants or
  third-party native code. Shared mutable state still needs synchronization.
  Free-threaded CPython builds are a separate compatibility/performance target,
  not a switch to make for ordinary application work.
- Document whether values and clients are safe to share across threads/tasks.

## Python 3.15 developments (checked 2026-12-02)

The official Python 3.15 “What’s New” documentation identifies 3.15 as stable
and describes, among other changes, explicit lazy imports (PEP 810), built-in
`frozendict` and `sentinel` types, unpacking in comprehensions, UTF-8 as the
default text encoding, and a new profiling package. These changes do not imply
that an existing project's minimum Python version should change.

- Explicit `lazy import` defers import-time execution until first use. Consider
  it only for startup paths with a measured import cost; delayed `ImportError`
  and module initialization side effects move to first access, which may make
  failures harder to localize.
- `frozendict` is a new immutable built-in mapping and is not a `dict` subclass.
  Prefer the abstract `Mapping` contract when accepting read-only mappings;
  check serialization and library type assumptions before adopting it.
- UTF-8 becomes the default when `encoding` is omitted in Python 3.15. For
  stable behavior across supported versions and platforms, specify the intended
  encoding at file/stream boundaries rather than relying on a version default.
- The new built-in `sentinel` can clarify APIs where omitted and explicit
  values differ. Preserve compatibility for older targets with the project's
  existing sentinel pattern.
- New profiling facilities do not replace measurement discipline: choose
  sampling or deterministic profiling based on the question and overhead,
  and do not optimize from an unrepresentative fixture.

Check the version-matched “What’s New”, deprecation, and support-lifecycle
documentation before using any feature. Preview or implementation-specific
features are not a package baseline unless the project explicitly selects them.

## Verification

Use the repository's configured formatter, type checker, and test command.
Test public behavior, error translation, iterator consumption, async
cancellation, and resource cleanup where relevant. Keep test fixtures isolated;
do not make tests depend on import order, wall-clock time, locale, or external
services. Prefer the actual public boundary for serialization and command-line
behavior instead of mocking every internal helper.

Version-matched reference starting points:

- [What’s New in Python 3.15](https://docs.python.org/3/whatsnew/3.15.html)
- [Python version status](https://devguide.python.org/versions/)
- [Typing documentation](https://docs.python.org/3/library/typing.html)
- [Asyncio tasks and task groups](https://docs.python.org/3/library/asyncio-task.html)

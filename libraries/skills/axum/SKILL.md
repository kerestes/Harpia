---
name: axum
description: Axum guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Axum

Axum is an HTTP routing and request-handling library: Tower owns
service and middleware composition, Hyper owns the HTTP protocol,
Tokio (where the project adopts it) owns the runtime, and Axum
owns routing, extractors, handlers, and response conversion.
First identify the installed Axum, axum-core, axum-extra, Tower,
tower-http, Hyper, and Tokio versions, which Axum features are
enabled (`json`, `query`, `form`, `multipart`, `ws`, `macros`,
`tokio`), the state type, and how the application is served. When
the approved plan
selects `rust`, the `rust` definition skill owns language-level
and async-ownership guidance and this skill owns the HTTP
boundary; the two compose, and neither duplicates the other.
Do not copy examples from the newest documentation into a
project pinned to an older major: the 0.7-to-0.8 migration
changed route syntax and several extractor locations that
training-era examples still use.

## Handlers are transport translators

- A handler binds and validates input through extractors,
  establishes the caller's authenticated identity, invokes one
  application operation, and maps the outcome to a response.
  Domain rules, multi-step orchestration, and object-level
  authorization after loading the resource belong to the
  application operation, not to handler bodies or extractor
  plumbing.
- Extractor order is execution order, and only the last
  extractor in a signature may consume the request body.
  Implement `FromRequestParts` for extractors that read headers,
  path, query, or extensions; implement `FromRequest` only for
  the one extractor that owns the body. A rejection from any
  extractor short-circuits before the handler runs, so input
  shape failures never reach application code.
- Keep transport types at the boundary: deserialize into wire
  structs, translate explicitly into application types, and do
  not let a database row or a domain aggregate double as the
  response body. Serializers and field naming are the published
  wire contract; changing them is a breaking API change even
  when handler code is untouched.

## Extractors are the input boundary

- Path parameters use the current route syntax (`/{id}` for one
  segment, `/{*rest}` for a wildcard) in the 0.8 line; the older
  `/:id` and `/*rest` syntax panics at route registration.
  Query, form, and JSON extraction failures are client errors
  with stable, documented shapes: status, body, and the fields
  a rejection names are observed behavior for clients, not
  debug output to reshape casually. Do not leak extractor
  internals, SQL, or source errors into rejection bodies.
- Deserialization is not validation. Types, unknown-field
  strictness, and requiredness decide what *parses*; domain
  constraints (ranges, uniqueness, cross-field rules) are
  validated in the handler or application operation after
  extraction, with failures mapped to the documented client
  error. Set body limits deliberately (`DefaultBodyLimit` per
  route where uploads differ) — an unbounded body extractor is
  an admission-control defect, not a convenience.
- Authentication extractors establish identity from a validated
  credential and fail before the handler; they do not by
  themselves authorize each resource. Object-level checks run
  after the resource loads, and choosing 403 versus 404 follows
  the disclosure contract, not convenience. Cookie-authenticated
  mutations need CSRF protection; CORS is a browser exposure
  policy, never authentication or authorization.

## State, routing, and composition

- `State<T>` is typed at compile time through `Router::with_state`
  and extractor substate through `FromRef`; prefer it over
  request extensions for anything the handlers require, since a
  missing state fails compilation instead of a request. State is
  shared and cloned per request handling, so keep it cheap:
  `Arc`-wrapped pools, clients, and configuration behind handles,
  never per-request construction and never interior-mutable
  request data smuggled through shared state.
- Routers compose by merging and nesting, and both operations
  have fallback and layer semantics that surprise when learned
  from memory: nested routers inherit fallbacks under the rules
  of the installed version, and a route served through
  `route_layer` runs middleware only when the route matches,
  while `Router::layer` also wraps fallbacks and unmatched
  paths. Nested and merged routers must agree on the state
  type; use `FromRef` substates instead of forcing one router
  shape on every module.
- Declare the fallback and the method-not-allowed behavior the
  API promises (version permitting) instead of inheriting
  defaults from whichever router was composed last. Route and
  method conflicts are programmer errors caught at registration
  in current lines; treat a startup panic about routes as a
  failed deployment gate, not as runtime trivia.

## Middleware: Tower layers, where order is behavior

- Middleware is a Tower layer around a service; the layer
  applied last runs outermost (first on the way in, last on the
  way out). Name the intended order — tracing, authentication,
  body limits, compression — and apply layers in an order that
  makes that sequence readable in the composition code. Order
  bugs present as auth running after body parsing, traces
  missing the authenticated identity, or limits enforced after
  the expensive work already happened.
- Use `middleware::from_fn` and `from_fn_with_state` when the
  middleware needs extractors or state, and Tower layers from
  `tower-http` (conditional on adoption) for the standard
  concerns: request-id and trace layers carry correlation
  without logging credentials or tokens, timeout and
  concurrency-limit layers are admission control with a stated
  bound, and compression is a content-negotiation decision with
  CPU cost. A limit layer with no stated number is not a limit.
- Middleware that short-circuits (authentication, rate limits)
  must produce the same stable error shape as handler errors;
  clients must not learn two dialects of failure from one API.

## Responses and error translation

- `IntoResponse` is the single translation point from
  application outcomes to the wire. Map the domain error type
  to `(StatusCode, stable public body)` in one place; log the
  full error chain server-side with the request correlation,
  and return only the documented public shape. Serialization
  failure of a success response is a server error (current
  lines answer 500 for a failed `Json` conversion) — never a
  partial body.
- Tuple responses and `IntoResponseParts` compose status,
  headers, and body; keep security headers, cache policy, and
  content type in that composition rather than scattering
  header manipulation across handlers. Redirect constructors
  and other fallible conversions must not panic on request
  data in current lines; where an older line panics, validate
  before constructing.
- Serving HTML is a conditional project choice, not an Axum
  feature: if the project adopts a templating crate (Askama,
  Maud, Tera, or another recorded choice), the handler returns
  the rendered markup through the same `IntoResponse` boundary,
  template engines never access the database or apply domain
  rules, and a rendering failure is a logged 500 with no
  template internals in the body. This skill elects no canonical
  templating stack; the project's adoption decision names one
  where the handler lives.

## Serving, lifecycle, and streaming

- `axum::serve(listener, app)` runs the server until it is
  stopped; graceful shutdown is opt-in, not automatic. Call
  `.with_graceful_shutdown(signal_future)` on the serve future,
  where the application supplies the signal future (for example
  a Tokio ctrl-c/terminate future, where the project adopts
  Tokio): only then does shutdown stop accepting new connections
  and drain in-flight work instead of dropping it, and the
  serve future's connection tasks have an owner that shutdown
  joins. Blocking calls and CPU-bound
  work inside handlers stall Tokio workers for every concurrent
  request; use the async clients end to end or move bounded
  blocking work to `spawn_blocking`, per the `rust` skill.
- WebSocket and server-sent-event handlers own long-lived
  tasks: the upgrade handler authenticates before accepting,
  send queues are bounded so a slow consumer cannot grow memory
  without limit, and close is explicit — current lines removed
  `WebSocket::close`, so send the close message deliberately
  and cancel the socket's tasks on teardown.
- Listener and serve options are version-sensitive (see the
  developments section): read the installed version's `serve`
  documentation for timeouts, connection limits, and executor
  customization instead of copying startup code from a newer
  example. Production readiness also includes the server
  timeouts the deployment actually enforces; do not rely on
  library defaults you have not read.

## Axum 0.8 developments (checked 2026-12-16)

Read this section as a bridge over training lag. A model's
training may end on the 0.7 line, so code recalled from memory
can use route syntax that panics, extractor paths that moved
crates, and APIs that no longer exist. The project's pinned
versions in `Cargo.lock` and the changelog for its exact minor
outrank recall; the 0.8 line current at this writing (0.8.x,
MSRV 1.80 from 0.8.9) is the baseline, with the next line still
unreleased on the main branch at the checked date.

- The 0.8 line (matchit 0.8) replaced `/:param` and `/*wildcard`
  with `/{param}` and `/{*wildcard}`; the old syntax panics at
  startup on purpose. Handlers and services added to a router
  must be `Sync` in 0.8, and path tuple deserializers now check
  parameter counts exactly.
- Extractors moved across crates: `Host` and the typed-header
  family live in `axum-extra` (with its features enabled), not
  in `axum`. `WebSocket::close` was removed in favor of explicit
  close messages, and WebSocket message payloads moved to
  `Bytes`-based variants in the 0.8 release candidates.
- `axum::serve` became generic over listener and IO types;
  `Serve::tcp_nodelay` disappeared in favor of listener
  extension APIs. `Router::reset_fallback` (0.8.4),
  trailing-character rejection for JSON bodies and specific
  multipart limit errors (0.8.5), and WebSocket subprotocol
  selection helpers (0.8.9) exist only from those minors on —
  check the minor, not just the major.
- The unreleased main line at the checked date moves the serve
  implementation into a `tower-serve` crate behind the same
  public paths, adds a default header-read timeout to `serve`,
  sets TCP_NODELAY on accepted connections, and introduces an
  executor trait for customizing connection-task spawning.
  Treat all of it as unreleased: verify against the installed
  version before relying on any of it.

## Verification

Use the project's declared test runner and confirm tests were
discovered. Exercise the HTTP boundary against the real router
with `tower::ServiceExt::oneshot`-style tests — no network
listener needed — asserting status, headers, and body for
routing and path parameters, each extractor's rejection shape,
authentication negatives (unauthenticated, wrong caller for the
object, cross-tenant access), and the public error body proving
no internal detail leaks. Test middleware order observably (a
header or span each layer contributes), state substate
extraction, and body-limit rejections; cover graceful-shutdown
and streaming teardown where lifecycle code exists, with
bounded timeouts so a hung stream fails fast. Run the `rust`
skill's declared `cargo` commands (`cargo test`, `cargo clippy`
at the project lint level) and treat compile errors from
`#[debug_handler]` — where the `macros` feature is enabled —
as diagnostics about handler trait bounds, not as noise.

Version-matched reference starting points:

- [Axum documentation](https://docs.rs/axum/latest/axum/)
- [Axum changelog](https://github.com/tokio-rs/axum/blob/main/axum/CHANGELOG.md)
- [Axum repository and examples](https://github.com/tokio-rs/axum)
- [Tower documentation](https://docs.rs/tower/latest/tower/)
- [tower-http documentation](https://docs.rs/tower-http/latest/tower_http/)
- [Tokio tutorial](https://tokio.rs/tokio/tutorial)

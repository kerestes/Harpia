---
name: ktor
description: Ktor guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Ktor

Ktor is a coroutine-first HTTP toolkit whose behavior is composed from
modules, plugins, and an engine. First identify the installed Ktor, Kotlin,
and coroutine versions; the server engine (Netty, Jetty, Tomcat, servlet,
or CIO); the startup path (`EngineMain` with configuration, or an embedded
server call); and the application modules it loads. Plugin installation
order and engine choice are observable behavior, not setup trivia.

## Modules, plugins, and routing

- An application module composes `install` calls and routing. Plugins
  intercept the request/response pipeline at defined phases, so the order
  of installation determines which plugin sees, transforms, or short-circuits
  a call first. Install the narrowest plugin set that owns a concern
  (content negotiation, authentication, compression, CORS) and keep the
  module readable as the application's transport contract.
- Route handlers are transport translators. They bind and validate input,
  establish the caller's authenticated identity, invoke an application
  operation, and choose the response status, headers, and body. Domain
  rules, authorization decisions, and multi-step orchestration belong to
  application services, not to route lambdas or plugin hooks.
- Treat typed path and query parameters, bodies, and headers as an input
  boundary. Missing or malformed values map to the documented client-error
  contract; serialization and content-negotiation failures are client
  errors unless the server configuration is at fault. Do not leak exception
  types or stack details into error bodies.
- Authentication plugins establish identity; they do not by themselves
  authorize each resource. Check object-level access per route after
  authentication when policy depends on the resource owner or state. A
  hidden link or an undocumented route is not access control.
- Choose `ContentNegotiation` serializers as a versioned contract. DTOs at
  the transport boundary stay independent from domain types so a wire
  format change does not rewrite application objects.

## Coroutine handler lifecycle

- Route handlers execute as coroutines on the engine's dispatcher. Calling
  blocking code — legacy JDBC, synchronous file I/O, a blocking client —
  inside a handler stalls engine threads and delays unrelated requests.
  Move blocking work to a bounded dispatcher with `withContext` and record
  the admission limit; finite downstream resources do not gain capacity
  from extra coroutines.
- Cancellation follows the call. When a client disconnects or a timeout
  fires, the handler coroutine is cancelled; cooperative code observes it
  at suspension points. Responding after an `await` may fail if the call
  was cancelled, and resources acquired during handling (streams,
  transactions, pooled connections) must be released in `finally` or a
  `use` block that runs on cancellation as well as success.
- Never launch detached work from a handler without an owner. Fire-and-
  forget children outlive the call, escape request-scoped failure handling,
  and disappear silently on shutdown. Use the application scope with an
  explicit error path, or a durable job mechanism after commit when the
  work must survive the response.
- Application lifecycle is module-owned: databases, pools, and clients are
  created during module installation and must close on application
  shutdown. Development-mode conveniences such as auto-reload are not
  production behavior and must not be relied on for correctness.

## Version and engine differences that change code

- The 2.x-to-3.0 major migration (October 2024) removed the `Locations`
  plugin (use the `Resources` plugin with the serialization plugin
  instead), removed `commandLineEnvironment()` (parse arguments with
  `CommandLineConfig`), and removed the `ktor-server-host-common`
  module. Follow the official migration guide for the target major and
  never mix artifacts across majors in one build.
- The 3.4 line (January 2026) adds Zstd compression as a dedicated module
  and runtime OpenAPI route annotations as an experimental module that
  requires opt-in. Experimental modules can change without the stability
  promise of the core plugin set.
- The 3.6 line's typed authentication builds on Kotlin context
  parameters, so the feature is gated by the language version: it
  requires Kotlin 2.4 or the corresponding compiler option in that line.
  A framework feature can therefore be unavailable even when the Ktor
  version is current, if the Kotlin version is not.
- Engines are not interchangeable. Netty, Jetty, Tomcat/servlet
  containers, and CIO differ in HTTP/2, WebSocket, streaming, and limit
  behavior. The test host runs calls in-process without a socket or the
  production engine's event loop, so engine behavior is proven only
  against the real engine.

## Ktor 3.6.0 developments (checked 2026-12-15)

Read this section as a bridge over training lag. A model's training may
end before the 3.4–3.6 lines, so features described here can be newer than
training suggests, while 2.x-era patterns from training may name plugins
and functions that 3.x removed. The installed artifacts and the official
documentation for the exact release in use outrank recall.

The official release record shows Ktor 3.6.0 released on September 17,
2026, with the 3.6.2 patch following on November 25, 2026. The 3.6.0 line
adds experimental HTTP/3 support for the Netty engine, experimental typed
authentication with an OpenID Connect plugin, more efficient route
handlers, and finer control over `ContentNegotiation`. The typed
authentication scheme API is experimental and, in 3.6.0, uses Kotlin
context parameters; the existing `install(Authentication)` API remains
supported. Verify engine, Kotlin version, and experimental maturity before
adopting any of these APIs, and read the patch notes of the exact release
in use rather than carrying assumptions across minor versions.

## Verification

Test through the test host (`ktor-server-test-host` with `testApplication`)
using the same modules the application installs, asserting status, headers,
serialized body, validation errors, and authentication outcomes at the
observable boundary. Mock external services at the application boundary or
with the test host's external-service support, and keep the test client's
plugins aligned with the production contract. The test host does not prove
real-engine behavior: also run the production build against the real
engine to verify startup, ports, TLS, and streaming behavior.

Version-matched reference starting points:

- [Ktor documentation](https://ktor.io/)
- [Ktor releases](https://ktor.io/docs/releases.html)
- [Migrating from 2.2.x to 3.0.x](https://ktor.io/docs/migrating-3.html)
- [What's new in Ktor 3.6.0](https://ktor.io/docs/whats-new-360.html)
- [Authentication](https://ktor.io/docs/server-auth.html)
- [Testing in Ktor Server](https://ktor.io/docs/server-testing.html)

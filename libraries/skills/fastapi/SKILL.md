---
name: fastapi
description: FastAPI guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# FastAPI

FastAPI is an ASGI API framework: Starlette owns transport and routing,
Pydantic owns the data contract, and application code owns the domain.
First identify the installed FastAPI, Pydantic (v2 line), and Starlette
versions, the Python baseline, the ASGI server that runs the app, and
whether the project configures lifespan startup, routers, or dependency
overrides. When the approved plan selects `python`, the `python`
definition skill owns language-level guidance and this skill owns the
HTTP/ASGI boundary; the two compose, and neither duplicates the other.
Do not copy examples from the newest documentation into a project
pinned to older majors without checking that major's behavior.

## The transport contract: Pydantic models at the boundary

- Request and response models are the published wire contract, separate
  from domain and persistence types. Declare what crosses the HTTP
  boundary once — path/query/header/body parameters and the response
  body — and translate to application types explicitly instead of
  letting a database model double as the response schema.
- Decide aliasing once, at the model layer, and keep it consistent:
  field aliases, `populate_by_name`, and serialization aliases are
  contract decisions, not per-endpoint preferences. A client generated
  from the OpenAPI schema must not need endpoint-specific knowledge.
- Set strictness deliberately at trust boundaries (for example forbidding
  unknown fields on write models) and remember that validation errors
  are part of the contract: status, shape, and locations are observed
  behavior for clients, not debug output to reshape casually.
- Defaults, omission, and `null` are three distinct inputs. Which one a
  field produces depends on the installed FastAPI/Pydantic behavior
  (see the developments section): read the installed version's rules
  before relying on a default being validated, applied, or marked as
  explicitly set.
- Compute response fields and serializers in the model layer, keep
  secrets and internal identifiers out of response models, and do not
  hand-edit generated clients: generated code is owned by the
  generation step, and its boundary types are reviewed there.

## Dependencies and application lifecycle

- `Depends` is the composition root for request-scoped work: a
  dependency declares what it needs (settings, a session, the caller
  identity) and sub-dependencies build the graph. Keep ownership
  explicit — whoever creates a resource closes it — and prefer the
  `Annotated[...]` declaration style where the installed version
  supports it, so the dependency is visible in the signature instead of
  hidden in a default.
- Yield dependencies own setup and teardown around the handler.
  Cleanup must also run when the handler raises or the request is
  cancelled; do not put correctness-critical release logic only on the
  success path, and verify the installed version's cancellation cleanup
  before relying on it for transactional boundaries.
- Application-scoped resources (connection pools, shared HTTP clients,
  caches) belong to the lifespan: create them at startup, publish them
  through `app.state` or lifespan dependencies where the installed
  version provides them, and close them at shutdown. Per-request
  dependencies stay cheap and stateless; a dependency that opens a new
  client or pool per request has the wrong owner.
- `dependency_overrides` is the test seam for the dependency graph:
  override the narrowest dependency a test must replace, and restore
  overrides in fixtures. If production code reaches for overrides to
  work around an untestable graph, the graph — not the test — is the
  defect.

## Async handlers and blocking work

- `async def` does not make blocking work non-blocking. A synchronous
  database driver, file I/O, an HTTP client without async support, or
  CPU-bound computation inside an async handler stalls the event loop
  for every concurrent request. Declare such endpoints `def` (FastAPI
  runs them in a threadpool) or move the work to an explicitly designed
  thread/process boundary; record the choice where the handler lives.
- Synchronous dependencies are executed in a threadpool too, so a sync
  dependency is a legitimate boundary for sync clients — but the
  threadpool is bounded, and admitting unbounded blocking work into it
  queues its own denial of service.
- Use async-capable clients end to end on async paths (async database
  driver, `httpx.AsyncClient`): mixing a sync client into an async
  handler reintroduces the stall one call at a time. Await the calls
  whose results affect correctness, propagate cancellation to
  downstream clients, and never swallow `asyncio.CancelledError` and
  then report success.
- WebSocket handlers follow the same ownership rules: the connection
  lifecycle owns its tasks, authentication happens before accepting
  (or immediately after, with an explicit close), and handler teardown
  cancels the work the connection spawned.

## Routing, OpenAPI, and error translation

- Compose routers deliberately: `APIRouter` prefixes, tags, and
  dependencies are the versioning and ownership structure of the API.
  Changing a path, a response model, or a required parameter is a
  breaking contract change even when the handler code is untouched.
- Treat the generated OpenAPI document as the published contract.
  Security schemes declared in it describe the authentication mechanism;
  they do not enforce anything. Enforcement lives in the dependency
  that validates the credential, and object-level authorization lives
  in the handler or service after the resource is loaded — a route that
  only checks "is authenticated" authorizes every caller for every
  object.
- Translate failures at the boundary: domain and infrastructure
  exceptions become the documented HTTP status and body, with no stack
  traces, SQL, or internal identifiers leaked. Authenticate before
  revealing whether a resource exists when the disclosure contract
  requires it, and choose 403 versus 404 from that contract, not from
  convenience.
- Cookie-authenticated mutations need CSRF protection; CORS is a
  browser exposure policy, not authentication, authorization, or CSRF
  defense. Keep credentials and tokens out of logs, error bodies, and
  OpenAPI examples.

## FastAPI late-2026 developments (checked 2026-12-15)

Read this section as a bridge over training lag. A model's training may
end before the 0.14x–0.16x lines, so features and breaking changes
described here can be newer than training suggests, while patterns
from training may rely on parameter, default, or dependency behavior
the installed version changed. The project's pinned FastAPI, Pydantic,
and Starlette versions and the official release notes outrank recall.

The FastAPI project now publishes an official coding-agent skill, and
recent releases were shaped by version-aware generation of framework
examples. This Harpia skill is original guidance adapted to Harpia's
process, not a copy of that material; when the installed version
offers a feature this skill describes as conditional, verify it in
that version's release notes before using it.

- Lifespan dependencies arrived in 0.166.0 (December 2026), `Annotated`
  dependencies inside `dependencies=` lists in 0.167.0, and
  `@contextmanager`/`@asynccontextmanager` dependencies in 0.168.0.
  Older projects keep using yield dependencies and lifespan handlers;
  do not mix the generations without checking upgrade notes.
- Configurable request body size limits (0.164.0) and form parsing
  limits (0.165.0) are explicit configuration in current lines.
  Applications that previously relied on server-level defaults should
  set and test the limits the deployment actually enforces.
- The deprecated `**extra` keyword arguments were removed from
  parameter helpers (`Path`, `Query`, `Header`, `Cookie`, `Body`,
  `Form`, `File`) in 0.155.0; unknown keyword arguments now raise
  `TypeError`. JSON Schema extras belong in `json_schema_extra`.
- Request-parameter defaults are no longer validated unless
  `validate_default=True` is set (0.148.0), and JSON `null` is now
  distinguished from an omitted field (0.151.0): nullable types accept
  explicit `null`, non-nullable types reject it even with a default.
  Clients and tests written against the older conflation break here.
- Native OpenTelemetry support is in the framework (0.142.0), but
  automatic exporter configuration from `OTEL_*` environment variables
  became opt-in (0.143.0): set `FASTAPI_OTEL_AUTO_CONFIGURE=true` or
  configure telemetry explicitly where the old automatic behavior is
  expected. Python 3.15 support and the Pydantic 2.14 line landed in
  0.162.x, which also dropped Python 3.10.

## Verification

Use the project's declared test runner and confirm tests were
discovered. Exercise the HTTP boundary with `TestClient` or `httpx`
against the ASGI app — routing, parameter and body validation,
response models, status codes, and error bodies — rather than calling
handlers directly. Cover dependency overrides in fixtures, lifespan
startup and shutdown (resources created once, closed once), yield
dependency cleanup on handler failure and cancellation, and negative
security cases (unauthenticated, wrong caller for the object,
cross-tenant access). Where a handler is synchronous because its
dependency blocks, test that the blocking path is actually exercised
off the event loop, and diff the generated OpenAPI document when a
contract change is intended.

Version-matched reference starting points:

- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [FastAPI release notes](https://fastapi.tiangolo.com/release-notes)
- [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/)
- [Pydantic documentation](https://docs.pydantic.dev/latest/)
- [Starlette documentation](https://www.starlette.io/)
- [HTTPX documentation](https://www.python-httpx.org/)

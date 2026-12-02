---
name: aspnet-core-mvc
description: ASP.NET Core MVC expertise for controllers, model binding, validation, Razor views, filters, middleware, security, async request handling, and MVC tests.
---

# ASP.NET Core MVC

ASP.NET Core MVC is a server-side web framework built around routing,
controllers/actions, model binding and validation, action filters, results, and
Razor views. This skill covers MVC views and controller-based APIs; it does not
collapse them into Razor Pages, Minimal APIs, or Blazor. The project's actual
target framework and established design are authoritative: use matching
Microsoft documentation for version-specific details.

## Identify the application model and target

- Inspect the solution and project manifests (`.sln`, `.csproj`), `global.json`,
  `Directory.Build.props`/`targets`, NuGet lockfiles when present, package
  references, runtime configuration, and the repository's
  restore/build/test scripts. The target framework and installed SDK are
  separate facts; do not infer one from the other.
- Confirm MVC registration and endpoint shape in `Program.cs` and existing
  controllers/views. `AddControllersWithViews` commonly signals MVC views,
  while `AddControllers` commonly signals controller APIs, but follow actual
  registrations and routes rather than relying on one string.
- Choose Microsoft Learn documentation for the project's target framework.
  Avoid using an API or option from a newer release until compatibility is
  verified against the project target.

## Request and application boundaries

- A controller is a UI/HTTP boundary. Group related actions, bind request data,
  invoke application services, and choose an MVC result. Keep business
  decisions, persistence queries, and integration orchestration in the service
  or application boundary that owns them.
- Use constructor injection for dependencies shared by actions. Keep
  dependencies explicit; avoid resolving arbitrary services from
  `HttpContext.RequestServices` inside application logic.
- Use `IActionResult`/`Task<IActionResult>` when actions return different MVC
  results. Use typed action results for API controllers when they improve the
  declared response contract. Make redirects, views, files, status-only results,
  and serialized response bodies intentional.
- Keep controller concerns distinct: MVC controllers returning views inherit
  the view-capable `Controller`; API controllers normally use `ControllerBase`
  with `[ApiController]` when the selected app model uses its conventions.
  Preserve local conventions rather than migrating controller style by fashion.
- Use filters for MVC action-level cross-cutting concerns when their lifecycle
  is the right boundary. Use middleware for request-pipeline-wide concerns;
  do not move every cross-cutting behavior into a filter or custom middleware.

## Routing, model binding, and validation

- Make route templates, route names, and HTTP method attributes unambiguous.
  Avoid exposing internal database shape as the public route or input model.
- Specify `[FromRoute]`, `[FromQuery]`, `[FromHeader]`, `[FromForm]`, or
  `[FromBody]` when source ambiguity matters. An input formatter owns the
  request body; binding-source attributes on its individual properties do not
  change where that body is read.
- Bind dedicated request/view models rather than persistence entities. This
  limits overposting and prevents clients from setting server-owned fields such
  as identifiers, owner IDs, approval status, and calculated values.
  `[Bind]` can constrain posted form binding, but it does not constrain JSON
  input formatters and is not a substitute for an API input model.
- Treat model binding errors and business validation as different concerns.
  MVC records binding/validation errors in `ModelState`; a view action should
  return the view with the input and errors when invalid. `[ApiController]`
  can produce automatic 400 responses for invalid model state; preserve or
  deliberately define that API contract.
- Client-side validation improves usability; server-side validation remains
  authoritative. Put cross-field/domain invariants in the domain or
  application owner when they must hold outside one MVC form.
- Choose status/results and error details from the existing public contract.
  Do not leak exception messages, stack traces, secrets, or private records.

## Razor views and forms

- Prefer strongly typed `@model` view models. Keep views focused on rendering
  and user interaction; do not place persistence or domain decisions in Razor.
- Razor encodes ordinary string expressions for HTML output. Treat
  `Html.Raw`/`IHtmlContent` as an explicit trust boundary; never render
  untrusted user/model text as raw HTML.
- Use Tag Helpers and the existing form conventions for field names,
  validation messages, links, and forms. A control's `name` participates in
  form binding; an `id` alone does not submit a value.
- State-changing cookie-authenticated forms need the application's
  antiforgery protection. Preserve generated antiforgery tokens and validate
  them server-side; do not assume hidden or disabled UI controls provide
  security.
- Keep views case-matched to controller/action and filesystem conventions so
  view lookup works on case-sensitive deployment filesystems.

## Middleware, identity, and authorization

- Middleware order controls request and response execution. Inspect the actual
  `Program.cs` pipeline before changing it; error handling must wrap downstream
  components, and ordering of CORS, authentication, authorization, antiforgery,
  routing, caching, and endpoint mapping is behaviorally significant.
- Respect response-started semantics: set headers and status before the response
  starts, and do not assume middleware can change a committed response after
  `next`.
- `WebApplication` may add some middleware implicitly. Do not insert duplicate
  middleware merely because a sample shows explicit calls; first determine
  what the host currently registers and what the feature requires.
- Authentication establishes identity; authorization decides access. Enforce
  resource ownership/permissions on the server after loading the resource when
  the decision depends on that resource. Hiding an Edit/Delete link is only a
  UI affordance, never the authorization check.
- Do not assume `[Authorize]` alone handles resource-based decisions before
  the resource is available. Use the application's existing policy/handler
  boundary and preserve its 401/challenge versus 403/forbid behavior.
- Never store `HttpContext` beyond the request, use it concurrently from
  parallel work, or capture request-scoped services in fire-and-forget work.
  Long-running background work belongs to an explicitly designed hosted
  service/queue boundary, not a detached controller `Task.Run`.

## Async behavior and resource use

- Make I/O-bound controller and service call paths asynchronous end to end.
  Pass request cancellation (`CancellationToken`/`RequestAborted`) through
  cancellable work when the downstream API supports it.
- Avoid `.Result`, `.Wait()`, sync request/response body access, and
  `Task.Run` around synchronous I/O; these do not make a blocking API
  asynchronous and can starve the thread pool. This is sync-over-async.
- Do not buffer unbounded request/response bodies or return huge collections
  without considering pagination or streaming. Bound work according to the
  existing contract; do not invent numeric limits.
- Use `IHttpClientFactory` or the project's established client lifecycle for
  outbound HTTP. Do not allocate and dispose an `HttpClient` per request.
- Optimize only measured hot paths. Async database access, fewer unnecessary
  round trips, projection of needed data, and pagination are common first
  checks; pooling, compiled queries, and caches add complexity and need
  evidence.

## MVC-specific testing

- Exercise routing, model binding, filters, authorization, antiforgery, result
  status/headers, and rendered or serialized output through the project's MVC
  integration-test setup when those behaviors change.
- Include invalid type conversion, missing/extra fields, invalid model state,
  unauthorized and forbidden resource access, not-found results, and
  validation redisplay/API error behavior where relevant.
- Test use-case and domain rules at their owning layer; an MVC integration
  test is not a replacement for domain tests, and a controller unit test
  cannot prove middleware ordering.
- Keep request-scoped dependencies correctly scoped in tests and avoid live
  identity providers, databases, or external HTTP services unless a separate
  authorized integration check explicitly requires them.

## Official reference map

Use the official Microsoft page matching the actual target framework, then
consult only the relevant topic:

- [ASP.NET Core MVC controllers and actions](https://learn.microsoft.com/aspnet/core/mvc/controllers/actions)
- [Model binding](https://learn.microsoft.com/aspnet/core/mvc/models/model-binding)
- [Model validation](https://learn.microsoft.com/aspnet/core/mvc/models/validation)
- [Middleware and ordering](https://learn.microsoft.com/aspnet/core/fundamentals/middleware)
- [Razor syntax and output encoding](https://learn.microsoft.com/aspnet/core/mvc/views/razor)
- [ASP.NET Core best practices](https://learn.microsoft.com/aspnet/core/fundamentals/best-practices)
- [Authorization and resource-protected data](https://learn.microsoft.com/aspnet/core/security/authorization/secure-data)

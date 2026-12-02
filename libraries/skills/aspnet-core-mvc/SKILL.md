---
name: aspnet-core-mvc
description: ASP.NET Core MVC guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# ASP.NET Core MVC

ASP.NET Core MVC covers controller-based HTTP APIs and server-rendered MVC
views. Distinguish it from Razor Pages, Minimal APIs, and Blazor; they share
hosting infrastructure but have different activation, binding, rendering, and
testing contracts. Inspect the `.csproj` target, `global.json`, package
references, `Program.cs`, endpoint mappings, controllers, filters, views, and
existing tests. SDK availability is not the application's target framework.

## Request, binding, and validation

- Treat controllers as transport/view boundaries: bind an explicit input model,
  invoke the use-case/service that owns business decisions, and return a
  contract-appropriate `IActionResult`/typed result/view. Do not expose an ORM
  entity as a write request model.
- Explicitly choose route/query/header/form/body sources when ambiguity matters.
  A JSON input formatter owns the request body; property-level binding
  attributes do not prevent JSON overposting. Use narrow DTOs and server-owned
  values for IDs, ownership, approval, and computed fields.
- Separate format/binding errors, input validation, and domain invariants.
  Binding and validation errors populate `ModelState`; domain rules belong in
  the owner that must enforce them for every caller.
- `[ApiController]` can automatically produce a 400 response for invalid model
  state. Preserve the existing status/error representation, or change it only
  as an approved contract decision. For views, redisplay input and validation
  messages safely; client-side validation is usability, never authority.
- Route templates, HTTP methods, names, and status codes are observable API.
  Avoid ambiguous route constraints and leaking database shape through
  parameters or response types.

## MVC views and output

- Use strongly typed view models and keep database queries, authorization, and
  domain decisions out of Razor expressions. Controller/action and view-file
  naming/casing affects view lookup, especially on case-sensitive deployment
  systems.
- Razor encodes normal string expressions for HTML contexts. `Html.Raw`,
  `IHtmlContent`, or custom encoders are trust boundaries; encoding HTML text
  does not make content safe for JavaScript, CSS, URLs, or attributes.
- Form control `name` participates in model binding; an `id` alone does not
  submit the value. Preserve validation summaries, field names, and posted
  values when returning an invalid form.
- Cookie-authenticated state-changing forms require antiforgery protection.
  Hidden/disabled inputs and hidden navigation links are not authorization.
- Choose filters for action-level lifecycle behavior and middleware for
  request-pipeline-wide concerns. Do not move logic to a filter merely because
  it runs near a controller action.

## Middleware, identity, and asynchronous work

- Inspect the actual `Program.cs` order before changing exception handling,
  routing, CORS, authentication, authorization, antiforgery, caching, or
  endpoint mapping. Ordering changes behavior; the host may also add middleware
  implicitly, so avoid duplicate registrations without evidence.
- Authentication establishes identity; authorization decides access. When
  access depends on a loaded resource, authorize against that resource on the
  server. Preserve the contract distinction between unauthenticated (challenge)
  and authenticated-but-forbidden (forbid).
- Keep `HttpContext`, request-scoped services, and mutable request data inside
  the request lifetime. Do not capture them in fire-and-forget work or access
  them concurrently from parallel tasks.
- Make I/O asynchronous end to end and pass `HttpContext.RequestAborted` or
  `CancellationToken` to downstream operations that support cancellation.
  Avoid `.Result`, `.Wait()`, `Task.Run` around synchronous I/O, and detached
  tasks; these can starve the thread pool and lose failures.
- Reuse the project's HTTP-client lifetime (`IHttpClientFactory` or existing
  client abstraction); do not allocate a new `HttpClient` per request.

## Tests that match the MVC boundary

For changes in scope, exercise route selection, model binding, invalid
conversion, validation redisplay/API errors, authorization, antiforgery,
filters/middleware ordering, status/headers, and rendered or serialized output.
Use an integration test for middleware and routing behavior; a controller unit
test cannot prove host pipeline ordering. Test domain rules at their owning
layer. Avoid live identity providers, databases, and remote APIs unless an
approved integration test requires them.

## Recent .NET release notes

Microsoft's ASP.NET Core .NET 11 release notes were inspected on 2026-12-02.
They include continued MVC/endpoint changes alongside many Blazor features.
Use the release notes matching the actual target rather than applying a
Blazor-specific change to MVC. For shared framework behavior, check
version-matched middleware, Identity, validation, routing, and authorization
documentation. The .NET 11 SDK's presence alone does not authorize retargeting
an MVC application.

Version-matched reference starting points:

- [ASP.NET Core MVC](https://learn.microsoft.com/aspnet/core/mvc/)
- [ASP.NET Core middleware](https://learn.microsoft.com/aspnet/core/fundamentals/middleware/)
- [Model binding](https://learn.microsoft.com/aspnet/core/mvc/models/model-binding/)
- [Model validation](https://learn.microsoft.com/aspnet/core/mvc/models/validation/)
- [ASP.NET Core .NET 11 release notes](https://learn.microsoft.com/aspnet/core/release-notes/aspnetcore-11)

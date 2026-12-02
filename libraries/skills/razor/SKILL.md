---
name: razor
description: Razor guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Razor

Razor is syntax used by more than one ASP.NET Core host: MVC views, Razor
Pages, and Razor components. The same `@` syntax does not mean they share
lifecycle, routing, state, or authorization behavior. Identify whether the
project uses MVC view rendering, Razor Pages, Blazor components, or a mixture
before applying a host-specific API.

## Rendering and trust boundaries

- Use a typed view model or component parameter contract. Keep database access,
  authorization, and domain decisions in the application boundary that owns
  them; render already-authorized data.
- Ordinary Razor string expressions are HTML-encoded. `Html.Raw`,
  `IHtmlContent`, and `MarkupString` bypass normal encoding and therefore need
  a documented trusted/sanitized source. HTML encoding is not authorization
  and is not sufficient for JavaScript, CSS, URL, or attribute contexts.
- Prefer Tag Helpers for MVC/Razor Pages HTML helpers and components with
  explicit parameters for interactive UI. Ensure generated form names, IDs,
  labels, validation messages, and antiforgery tokens match the server
  binding contract.
- MVC view components have their own invocation/lifecycle boundary; use a
  view component for a reusable rendering unit with data acquisition owned
  outside the template, not as a substitute for an application service.
- Keep layouts, partials, sections, and components focused on composition.
  Do not hide persistence queries, remote calls, or non-idempotent effects in
  render expressions; rendering may occur more than once.
- Make loading, empty, unavailable, error, and success states explicit for
  interactive components. Avoid duplicate mutable state between parent and
  child; define which side owns a value and how updates flow.
- Component lifecycle methods can run during prerender and again during
  interactivity. Avoid duplicate external side effects; use the host's
  supported persistent-state or idempotency mechanisms if work must survive
  the transition.

## Host-specific differences

- MVC views generally render for an HTTP request and return an MVC result.
  Preserve controller/view-model ownership and case-correct view lookup.
- Razor Pages combine page handlers with a page model and are not MVC
  controllers by another name.
- Blazor components have render modes and component lifecycle/state semantics.
  Server-only services and secrets must not cross into a WebAssembly/client
  bundle. JS interop requires a browser lifecycle and should not run during
  static prerender when the browser is unavailable.
- A component API, Tag Helper, or view feature may exist only in the matching
  ASP.NET Core target. Do not infer availability from current SDK docs.

## Recent ASP.NET Core guidance

The Microsoft ASP.NET Core .NET 11 release notes were inspected on
2026-12-02. They include Razor/Blazor improvements such as URL-based
QuickGrid navigation, static-SSR validation/persistence behavior, and updated
component APIs. These are host-specific: do not apply a Blazor component
feature to an MVC view or Razor Page. Verify the target framework, render mode,
and release notes for the exact host before adopting it.

## Verification

Test rendered HTML for output encoding, conditional states, form field names,
validation, and generated URLs. Component tests should cover lifecycle and
interaction states; MVC/Razor Pages tests should exercise the actual route and
result. Use a framework integration test for middleware, authorization, and
antiforgery. Unit testing a view-model helper does not prove a template
compiles in the deployment host.

Version-matched reference starting points:

- [Razor syntax for MVC views](https://learn.microsoft.com/aspnet/core/mvc/views/razor)
- [Razor components](https://learn.microsoft.com/aspnet/core/blazor/components/)
- [ASP.NET Core .NET 11 release notes](https://learn.microsoft.com/aspnet/core/release-notes/aspnetcore-11)

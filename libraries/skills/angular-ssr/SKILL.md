---
name: angular-ssr
description: Configures and operates Angular server-side and hybrid rendering, from server entry and per-route modes through hydration, transfer state, caching, deployment, and production verification.
---

# Angular SSR

This contextual skill concerns making server-side rendering (SSR),
hybrid rendering, or prerendering actually work in an Angular
application: the server build and entry point, per-route render modes,
where code executes, how server-fetched data reaches the client, and how
the result is cached and deployed. Use `frontend-ssr-csr-hybrid` when the
placement decision itself (server, browser, or both, per route) is still
open, and the definition `angular` skill for component, signal, form,
HTTP, and routing guidance that applies in every mode. This skill is
loaded on demand for SSR work; a client-rendered project does not need it.

## Decide and configure the rendering setup

- Identify the installed Angular major first. Server rendering options,
  builder configuration, and entry-point conventions differ by era;
  confirm option names and defaults in the installed major's SSR guide
  instead of copying configuration from current documentation into an
  older project.
- Locate the server-side entry and the build targets that produce the
  server bundle and the browser bundle. A project that cannot produce and
  run its server build has no SSR to reason about, whatever the source
  configuration suggests.
- Assign render modes per route where the installed version supports
  per-route configuration: fully client-rendered, server-rendered per
  request, or prerendered at build time. Choose by data sensitivity,
  freshness, and personalization, not by habit; an identity-specific page
  must never be served from a shared prerendered or cached variant.
- Treat enabling SSR as an operational decision: server rendering adds a
  runtime that executes component code per request, with its own
  deployment, scaling, and failure surface. Do not enable it incidentally
  for a page that gains nothing from server output.

## Execution boundary and hydration

- Component code runs on the server during SSR. Browser-only globals
  (`window`, `document`, `localStorage`, direct DOM access) are
  unavailable there; guard platform-specific code with the platform
  checks the installed major provides, and assume view-phase behavior
  differs on the server unless the documentation for that major says
  otherwise. Verify empirically with the production build — development
  rendering hides exactly these failures.
- The first client render must agree with the server-produced document,
  or hydration mismatches follow. Sources of disagreement are
  nondeterminism from time, randomness, locale, and changing data, and
  browser-only branches taken during initialization. Make initial values
  deterministic, or deliberately defer client-only differences until
  after hydration.
- Lifecycle and initialization code executes in both environments for
  SSR routes. Work that assumes a browser (subscriptions to DOM events,
  measurements, focus manipulation) belongs on the client; work that
  assumes a server (environment secrets, server-only providers) must
  never reach the browser bundle or the serialized page.

## Data fetching and transfer state

- Decide who fetches each datum. Data fetched during server rendering
  and needed again for the first client render should cross through the
  transfer-state mechanism the installed major provides (for example
  `HttpTransferState` and its helpers) instead of being fetched twice,
  with one stated owner and freshness rule for the transferred value.
- Anything serialized into the page is public to the browser. Never
  transfer credentials, tokens, or privileged payloads; the server
  re-validates identity and authorization on the API calls that matter,
  regardless of what the page assumed.
- Reactive data fetching (`httpResource` in current documentation) runs
  under the same boundary rules: confirm the installed major supports it
  in SSR routes, and define loading, error, and empty states for both
  the server-rendered and hydrated phases.

## Caching and deployment

- Server rendering is per-request compute. Public, slow-changing pages
  belong behind prerendering or shared caching with explicit cache keys;
  personalized or identity-dependent output must carry private cache
  semantics and include every identity dimension in the key. HTTP,
  framework, and CDN caches are distinct layers; invalidating one does
  not refresh the others.
- Deployment shape constrains SSR: a long-lived Node server, a
  serverless function, and an edge runtime differ in filesystem access,
  environment injection, startup cost, and request limits. Confirm the
  project's adapter supports the configured modes before relying on
  them, and keep server-only configuration in the server environment,
  never in browser-reachable configuration.
- Server render failures need a defined outcome: an error document, a
  client-rendered fallback, or a failed request — chosen deliberately.
  A fallback that silently degrades to client rendering changes the
  security and data-exposure properties of the page and must be a
  decision, not an accident of catches.

## Verification in production shape

- Unit tests cannot establish hydration, transfer-state, or cache
  behavior. Build the production server bundle, run the production
  server, and verify: direct URL load and refresh for SSR routes,
  hydration without mismatch errors in a real browser, deep links,
  loading and error fallbacks, and behavior when server rendering fails.
- Test cache isolation with at least two identities or locales when
  output varies by either, and inspect the served document for data that
  should never have been serialized to the browser.
- State exactly which routes, modes, and environments were exercised;
  development-mode rendering is not evidence for production SSR.

## Related skills

- `angular` covers component, signal, RxJS, form, HTTP, and routing
  guidance in all rendering modes.
- `frontend-ssr-csr-hybrid` decides where code and data execute when the
  placement itself is the open question.
- `hybrid`, `client-rendered`, and `server-rendered` describe the usage
  modes this skill configures for Angular.
- `frontend-testing` and `frontend-accessibility` cover browser
  verification and accessible rendered output.

Version-matched reference starting points:

- [Server-side & hybrid rendering](https://angular.dev/guide/ssr)
- [HTTP Client](https://angular.dev/guide/http)
- [Rendering on the Web](https://web.dev/articles/rendering-on-the-web)
- [Keeping up to date](https://angular.dev/update)

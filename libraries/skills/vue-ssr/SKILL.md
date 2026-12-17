---
name: vue-ssr
description: Configures and operates Vue server-side and hybrid rendering, from per-request app creation and streaming render through hydration, serialized state, caching, deployment, and production verification.
---

# Vue SSR

This contextual skill concerns making server-side rendering (SSR) work
in a Vue application: creating a fresh application instance per
request, the server entry and the streaming render, where code
executes, how server-fetched data and state reach the client, and how
the result is cached and deployed. Use `frontend-ssr-csr-hybrid` when
the placement decision itself (server, browser, or both, per route) is
still open, and the definition `vue` skill for component, reactivity,
form, and HTTP guidance that applies in every mode. This skill is
loaded on demand for SSR work; a client-rendered project does not need
it. A project that adopts Nuxt delegates routing, data fetching, and
server conventions to that meta-framework; this skill covers raw Vue
SSR mechanics and does not configure Nuxt.

## Decide and configure the rendering setup

- Identify the installed Vue major first. Server renderer APIs, build
  integration, and hydration behavior differ by generation; confirm
  option names and defaults in the installed major's SSR guide instead
  of copying configuration from current documentation into an older
  project.
- Locate the two builds SSR needs: the client build the browser loads
  and the server build the entry point runs (for example a Vite SSR
  build with the Vue plugin), plus the client manifest that maps
  modules to the assets a rendered page must preload. A project that
  cannot produce and run its server build has no SSR to reason about,
  whatever the source configuration suggests.
- Raw Vue has no built-in per-route render-mode configuration. The
  application renders on the server as a whole; per-route hybrid
  placement (client-rendered routes inside a server-rendered app) is a
  framework-level or server-routing decision, not a Vue option to
  switch on. Choose the placement per route from data sensitivity,
  freshness, and personalization, and name who owns that decision
  before building it.
- Treat enabling SSR as an operational decision: server rendering
  executes component code per request, with its own deployment,
  scaling, and failure surface. Do not enable it incidentally for a
  page that gains nothing from server output.

## Execution boundary, isolation, and hydration

- Create a fresh app instance per request (`createSSRApp`), and a
  fresh router and fresh state store per request where the project
  adopts them. Module-level singletons are shared across requests in
  a long-lived server process: state, caches, or identities stored
  there leak one visitor's data into another's page. Request-scoped
  values (URL, headers, cookies, authenticated caller) enter through
  the server entry as explicit inputs, never as ambient globals the
  components read behind the entry's back.
- Component code runs on the server during SSR. Browser-only globals
  (`window`, `document`, `localStorage`, direct DOM access) are
  unavailable there, and lifecycle differs by environment: setup
  runs on the server, `onMounted` and browser listeners run only on
  the client. Guard platform-specific code explicitly, fetch data
  that must be in the first HTML through `onServerPrefetch` (or the
  project's data layer) so the render resolves it, and verify
  empirically with the production build — development rendering
  hides exactly these failures.
- The first client render must agree with the server-produced
  document, or hydration mismatches follow. Sources of disagreement
  are nondeterminism from time, randomness, locale, and changing
  data, and browser-only branches taken during initialization. Make
  initial values deterministic, or deliberately defer client-only
  differences until after hydration. Deferred `Teleport` (Vue 3.5+)
  and streaming fallbacks are placement decisions with their own
  hydration contract; confirm the installed major supports the form
  in use.
- In Vapor-compiled components (Vue 3.6, opt-in; see the `vue`
  skill), hydration and slot behavior follow the Vapor rules, not
  the virtual-DOM ones: slot invocation is not a side-effect-free
  probe, and invoking a slot to inspect it can claim streamed or
  server DOM. Do not mix VDOM hydration assumptions into a Vapor
  region, or introduce Vapor into an SSR route, without verifying
  the installed release's hydration support.

## Streaming render and serialized state

- Prefer the streaming server renderer (`renderToPipeableStream`)
  where the installed version provides it: the shell can be sent at
  `onShellReady` while async boundaries (`Suspense` fallbacks)
  stream in. Once the shell is sent, status and headers
  are committed; errors after that point cannot change the response
  they are already part of, and need a defined mid-stream outcome.
  `renderToString` is the buffered alternative whose whole document
  waits for the slowest boundary.
- Decide who fetches each datum. Data fetched during server
  rendering and needed again for the first client render should
  cross to the client exactly once, as serialized state with one
  stated owner and freshness rule, instead of being fetched twice
  with the risk of disagreeing.
- Anything serialized into the page is public to the browser.
  Serialize with a mechanism that escapes content safely for inline
  script context, and bound the payload size; never interpolate raw
  JSON or HTML into the document template. Never transfer
  credentials, tokens, or privileged payloads, and remember the
  server re-validates identity and authorization on the API calls
  that matter regardless of what the page assumed.
- Server routing pushes the request URL into the per-request router
  and waits for readiness before rendering, so redirects, unmatched
  routes, and guards that depend on the request produce a deliberate
  server outcome (redirect, error page, or not-found document)
  rather than a half-rendered shell.

## Caching and deployment

- Server rendering is per-request compute. Public, slow-changing
  pages belong behind static generation or shared caching with
  explicit cache keys; personalized or identity-dependent output
  must carry private cache semantics and include every identity
  dimension in the key. HTTP, framework, and CDN caches are distinct
  layers; invalidating one does not refresh the others.
- Deployment shape constrains SSR: a long-lived Node server, a
  serverless function, and an edge runtime differ in streaming
  support, filesystem access (the HTML template and client manifest
  must be reachable), environment injection, startup cost, and
  request limits. Confirm the project's adapter supports the
  configured streaming and rendering modes before relying on them,
  and keep server-only configuration in the server environment,
  never in browser-reachable configuration.
- Server render failures need a defined outcome: an error document,
  a client-rendered fallback, or a failed request — chosen
  deliberately, including for failures that occur after streaming
  has begun. A fallback that silently degrades to client rendering
  changes the security and data-exposure properties of the page and
  must be a decision, not an accident of catches.

## Verification in production shape

- Unit tests cannot establish hydration, serialized-state, cache, or
  cross-request isolation behavior. Build the production client and
  server bundles, run the production server, and verify: direct URL
  load and refresh for SSR routes, hydration without mismatch errors
  in a real browser, deep links, loading and streaming fallbacks,
  and behavior when server rendering fails.
- Test request isolation with sequential requests for two identities
  (or locales): no state, cache entry, or serialized payload from the
  first response may appear in the second. Test cache isolation the
  same way, and inspect the served document for data that should
  never have been serialized to the browser.
- State exactly which routes, environments, and rendering modes were
  exercised; development-mode rendering is not evidence for
  production SSR.

## Related skills

- `vue` covers component, reactivity, form, HTTP, and routing
  guidance in all rendering modes.
- `frontend-ssr-csr-hybrid` decides where code and data execute when
  the placement itself is the open question.
- `hybrid`, `client-rendered`, and `server-rendered` describe the
  usage modes this skill configures for Vue.
- `frontend-testing` and `frontend-accessibility` cover browser
  verification and accessible rendered output.

Version-matched reference starting points:

- [Server-side rendering guide](https://vuejs.org/guide/scaling-up/ssr.html)
- [SSR API reference](https://vuejs.org/api/ssr.html)
- [Vue Router server-side rendering](https://router.vuejs.org/guide/advanced/ssr.html)
- [Rendering on the Web](https://web.dev/articles/rendering-on-the-web)

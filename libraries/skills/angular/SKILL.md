---
name: angular
description: Angular guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Angular

Angular guidance is era-bound: APIs, defaults, and configuration differ
across major versions. First identify the installed `@angular/core` and
CLI majors from the project's package file and lockfile, the TypeScript
version, whether the application is standalone-based or NgModule-based,
whether it uses Zone.js or zoneless change detection, and whether
server-side rendering is configured. Never transplant an API from the
newest documentation into an older major without checking that major's
guide and upgrade notes.

## Components, templates, and signals

- Newer generated applications commonly combine standalone components,
  signals, zoneless change detection, and `OnPush`; older projects may
  still be NgModule and zone based. Confirm each trait from the project's
  own configuration instead of assuming it. Keep modules, providers, and
  bootstrap consistent with the era the project actually uses.
- Angular application code is TypeScript in modern majors. When the
  approved plan selects `typescript`, its definition skill composes with
  this one and owns compiler and configuration guidance; this skill owns
  Angular framework behavior and does not duplicate it.
- Use signals for local and component state and `computed` for values
  derived from other signals; derive during read rather than synchronizing
  copies with effects. Signal-based inputs (`input()`, `model()`) belong
  to majors that support them; the decorator form remains valid where the
  project era uses it. Newer reactivity APIs such as `linkedSignal` and
  `resource` exist in current documentation; verify the installed major
  exposes them before use.
- Under `OnPush` and zoneless change detection, inputs are compared by
  identity and template updates follow signal writes and marked
  boundaries. Mutating an object behind the same reference and expecting
  the view to refresh is a defect; pass a new reference or update the
  signal that owns the value.
- Keep state at the narrowest owner that coordinates its consumers, and
  use stable identity for repeated elements. Strict template checking
  turns binding mismatches into compile-time signals: fix the binding
  contract instead of suppressing the check or casting through `any`.

## Signals, RxJS, and state

- Effects synchronize with external systems — subscriptions, imperative
  widgets, browser APIs — and need cleanup. Derived values belong in
  `computed`; state that merely mirrors another source belongs in neither.
  An effect that writes signals in response to other signals usually
  signals a modeling error.
- RxJS remains the stream vocabulary for events, timers, and multi-step
  asynchronous flows. Bridge explicitly with the interop helpers the
  installed major provides (`toSignal`, `toObservable`,
  `takeUntilDestroyed`) instead of hand-rolled subscriptions whose
  teardown the component lifecycle cannot see, and prefer `async` pipe or
  signal reads in templates over imperative subscription bookkeeping.
- Operator choice is race semantics. Search-like flows that supersede an
  in-flight request belong on `switchMap`; debounce only where delayed
  commitment is the product behavior, and `catchError` at the boundary
  that owns recovery, not silently in the middle of a stream. A
  subscription that can outlive its component must carry an explicit
  teardown tied to destruction.
- Keep shared state narrow. Signals in a service cover simple
  application-wide values; when the project adopts NgRx, the signal-based
  store (`@ngrx/signals`) fits feature-local state with less boilerplate
  than the classic action/effect store, which remains common in older
  codebases. Do not introduce a state library to hold component-local
  state.
- For accessible interactive primitives, prefer the component
  infrastructure the project already adopts (Angular CDK/Material
  overlays, focus management, ARIA behavior) over hand-rolled DOM and
  keyboard handling, and keep its version aligned with the Angular major.

## HTTP and API communication

- Treat `HttpClient` responses as typed DTOs at the transport boundary,
  separate from component view models. Provisioning differs by era —
  application-config providers in standalone applications, the HTTP
  module in NgModule applications — and interceptors follow the same
  split (functional interceptors in current majors, class interceptors in
  legacy). Match the project's era; do not mix both styles.
- Interceptors own cross-cutting transport concerns: authentication
  headers, token refresh, and error translation. A refresh flow must be
  single-flight — concurrent 401s share one refresh and replay, queued
  requests fail with the refresh outcome — and must never loop. Map
  failures before they reach components: network errors, HTTP status
  classes, and backend error bodies become distinct, actionable outcomes,
  with credentials and tokens kept out of logs and error surfaces.
- Retry only idempotent operations, with a bounded policy; blindly
  retrying a non-idempotent POST duplicates effects the server may have
  already applied. Tie request lifetime to its owner: a superseded search
  or a destroyed component cancels the in-flight call instead of
  overwriting newer state with a stale response.
- Current documentation describes reactive fetching with `httpResource`;
  confirm the installed major supports it before adopting, and give every
  reactive fetch explicit loading, error, and empty states. Base URLs and
  environment configuration come from the project's configuration
  boundary, never from constants scattered through components. When the
  project generates a client from an API contract (for example OpenAPI),
  generated code is owned by the generation step: review its boundary
  types and errors, and do not hand-edit generated files.

## Forms and dependency injection by era

- Choose reactive forms for complex, dynamic, or programmatically tested
  validation and template-driven forms only for simple cases. Validation
  ownership is shared with the backend contract: client checks improve
  feedback, server errors map back to fields, and the server re-validates
  every invariant.
- Dependency injection providers have scope semantics: tree-shakable
  root services are application singletons, while component-scoped
  providers create per-subtree instances. Choose the narrowest scope that
  matches the state lifetime, inject through constructors, and avoid
  service-locator access that hides the dependency graph.

## Routing and rendering boundaries

- Client-side route guards are navigation UX, not authorization. The
  server must authenticate and authorize every request and mutation;
  hidden routes, disabled buttons, and client state are not access
  control.
- Server-side rendering is opt-in configuration, not a detail to enable
  incidentally. The boundary rules are: no browser-only globals during
  server rendering, deterministic first render so hydration agrees with
  the server document, and no secrets or privileged data serialized into
  the page. Configuring and operating SSR or hybrid rendering — server
  entry, per-route render modes, transfer state, caching, deployment —
  belongs to the contextual `angular-ssr` skill, used together with
  `frontend-ssr-csr-hybrid` when the placement decision itself is open.
- If the project is not configured for SSR, treat it as client-rendered:
  do not introduce server-only files, transfer-state assumptions, or
  server APIs that the build does not support.

## Angular v22 developments (checked 2026-12-15)

Read this section as a bridge over training lag. Much training material —
and many remembered examples — describe the NgModule and Zone.js era,
while current majors center standalone components, signals, and zoneless
change detection. The project's installed major outranks remembered
examples, in both directions: new APIs may be absent from older projects,
and older patterns may still be valid where the project uses them.

The official Angular documentation checked on this date is the v22 line.
The Angular team now publishes official agent skills (`angular-developer`
and `angular-new-app`, listed on the Angular agent-skills page and also
distributed through skills.sh) covering signals-based reactivity, forms,
injection, routing, SSR, accessibility, testing, and CLI tooling. This
Harpia skill is original guidance adapted to Harpia's process, not a copy
of that material. New guide areas in the v22 documentation, such as
Angular Aria and WebMCP, still require per-major availability checks
before adoption in a project.

## Verification

Use the commands the project declares in its package file — build, test,
lint, and type-check via its Angular CLI or wrapper scripts — rather than
assuming command names, and confirm tests were discovered and ran. Test
observable state transitions, user interactions, form validation and
server-error mapping, accessibility labels and focus, and HTTP
loading/error/empty states, including interceptor behavior such as
authentication refresh and error translation. Cancellation matters:
superseded requests must not overwrite newer state. Use browser tests for
routing, refresh and deep links, and — only when SSR is configured — the
angular-ssr verification path against the production build.

Version-matched reference starting points:

- [Angular documentation](https://angular.dev/overview)
- [Signals](https://angular.dev/guide/signals)
- [Forms](https://angular.dev/guide/forms)
- [HTTP Client](https://angular.dev/guide/http)
- [Reactive data fetching with httpResource](https://angular.dev/guide/http/http-resource)
- [Server-side rendering](https://angular.dev/guide/ssr)
- [Keeping up to date](https://angular.dev/update)
- [Angular Agent Skills](https://angular.dev/ai/agent-skills)

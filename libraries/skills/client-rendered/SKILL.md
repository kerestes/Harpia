---
name: client-rendered
description: Client-rendered UI guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Client-rendered UI

In client-side rendering (CSR), the browser executes JavaScript to produce or
update the visible interface. The server still owns authorization and durable
business decisions. Identify the data/API contract, browser baseline, bundler
targets, navigation model, and state owner before changing client behavior.
Pure CSR has no server-rendered markup to hydrate; do not mix hydration
assumptions into a client-only route.

## State and network lifecycle

- Model the full request state: idle, loading, success, empty, stale, and
  failure as appropriate. Do not use one boolean to represent multiple
  concurrent requests or ambiguous states.
- Keep state at the narrowest owner that coordinates consumers. Derive values
  from source state instead of storing duplicate copies that can drift.
- Encode URL state intentionally. Search, filters, pagination, and navigation
  should survive refresh/share when required by the product contract.
- Handle stale responses: when query input changes quickly, an earlier response
  may arrive last and overwrite newer state. Use request identity, cancellation,
  or sequencing to ensure only the current result is committed.
- Abort/navigation cancellation is not a server error. Prevent an aborted
  request from showing a misleading user-facing failure, but do not assume
  aborting the browser request rolls back server-side work.
- Prevent duplicate submissions where the operation is not idempotent. Disable
  controls only as a UX aid; the server must enforce authorization and
  idempotency as required.
- Avoid request waterfalls when independent data can be loaded in parallel.
  Bound concurrency and preserve error ownership; launching every fetch at once
  can overload the API.

## DOM, accessibility, and resilience

Use framework escaping or safe DOM methods. `innerHTML` with user data can
create XSS; prefer `textContent`, DOM node creation, or a reviewed sanitizer.
HTML escaping is context-specific and does not make a URL safe.

Use semantic links, buttons, forms, and labels. Preserve focus after updates,
announce important asynchronous status accessibly, and keep keyboard
interaction equivalent to pointer interaction. Avoid making essential actions
available only after hover or client-side state initialization.

Client-only rendering can delay meaningful content, produce a blank shell when
JavaScript fails, and make search/preview behavior depend on client execution.
Measure Core Web Vitals and bundle size in representative production builds;
do not assume CSR is faster or more interactive simply because it uses a
client framework.

## Recent browser and framework behavior

Browser APIs and JavaScript syntax are adopted on different schedules. Check
the actual supported browser matrix and build transforms. A transpiler can
rewrite syntax but may not provide the runtime API or identical behavior.
Frameworks may introduce new scheduling, caching, or navigation features;
verify whether a feature is stable and host-supported before relying on it.

## Verification

Test user-visible loading/error/empty/stale states, keyboard focus, URL
navigation, retry/cancellation, and duplicate-action behavior at the browser
boundary when those are in scope. Use deterministic network fixtures and
isolated browser state. Component tests do not prove browser history,
accessibility tree, or real navigation semantics; choose a browser test for
those contracts.

Version-matched reference starting points:

- [WHATWG HTML Living Standard](https://html.spec.whatwg.org/)
- [MDN Web Accessibility](https://developer.mozilla.org/en-US/docs/Web/Accessibility)
- [Rendering on the Web](https://web.dev/articles/rendering-on-the-web)
- [Browser compatibility data](https://developer.mozilla.org/en-US/docs/Web/JavaScript)

---
name: hybrid
description: Hybrid rendering guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Hybrid rendering

Hybrid rendering combines server-produced output with browser-owned behavior.
Map which modules execute on the server, in the browser, or in both contexts;
identify which data crosses serialization boundaries and which cache owns each
result. Server-only credentials, database clients, and privileged modules must
not enter a client bundle.

## Execution and state boundaries

- Treat server/client boundaries as security and serialization boundaries.
  Pass the minimum display data to the client and reconstruct privileged
  behavior on the server; never trust a client-supplied identity or mutation
  decision.
- Hydration requires the initial browser render to match server markup.
  Time, random values, locale, browser-only APIs, and nondeterministic data can
  cause mismatches. Make initial state deterministic and defer browser-only
  work until the supported client lifecycle.
- Keep interactive boundaries narrow. Large client subtrees increase shipped
  JavaScript and can pull server-only dependencies across the boundary.
- Define ownership for state available in both places. Avoid independently
  loading and mutating the same entity on server and client without a clear
  source of truth and reconciliation rule.
- Streaming and partial rendering create intermediate UI states. Ensure
  fallbacks do not disclose protected data and that errors after headers are
  sent have a deliberate recovery/telemetry path.

## Caching and navigation

Cache keys must include every response-affecting input, including identity,
tenant, locale, authorization, and feature flags. A server component can still
produce user-specific output that becomes unsafe if shared-cache semantics are
wrong.

Define invalidation when a mutation changes data shown in cached server output
or client state. Framework cache tags, path revalidation, router caches, and
HTTP caches are separate mechanisms; do not assume one invalidates the others.
Measure waterfalls and duplicate fetches across server/client boundaries.

## Framework-specific evolution

Frameworks evolve server components, streaming, partial prerendering, and cache
APIs independently. A change to a framework's cache model can alter execution
time, personalization, and navigation behavior; consult the skill and
version-matched release notes for the selected framework before changing it.
Do not treat one framework's cache directives or feature maturity as a
cross-framework rendering standard.

## Verification

Test both direct URL loads and client navigation, server/client error states,
hydration determinism, cache isolation across users/locales, mutation
invalidation, and production build behavior where relevant. Development mode
may hide production caching, streaming, or asset behavior. Use browser tests
for hydration/interaction and server integration tests for response/cache
contracts.

Version-matched reference starting points:

- [WHATWG HTML Living Standard](https://html.spec.whatwg.org/)
- [Rendering on the Web](https://web.dev/articles/rendering-on-the-web)
- [Next.js 16.4 Cache Components](https://nextjs.org/blog/next-16-4)

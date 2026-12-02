---
name: server-rendered
description: Server-rendered UI guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Server-rendered UI

In server rendering, the server produces an HTML document (or response
fragment) for a request. Identify which data is fetched at request time, which
content is static/cached, and which actions require client code. A template
extension alone does not prove that the complete route is server-rendered:
frameworks may combine server output, client components, streaming, and
hydration.

## Request-to-document contract

- Treat URL, headers, cookies, query parameters, and form data as input
  contracts. Validate at the server boundary and authorize access before
  loading or embedding protected data.
- Return the correct status, headers, canonical URL, and content type for
  success, validation failure, not-found, unauthenticated, and forbidden
  states. Do not encode errors solely in a successful HTML response if the
  HTTP contract should say otherwise.
- Preserve query/filter/form state deliberately. POST/redirect/GET is useful
  after successful mutations when it prevents accidental resubmission; define
  how validation failures preserve safe input.
- Prefer native anchors, forms, labels, and buttons. Progressive enhancement
  means core navigation and actions remain understandable when optional
  JavaScript fails, not that every feature must function without scripting.
- Render explicit loading, empty, unavailable, error, and success states.
  Streaming can deliver a shell before all content, but its fallbacks and
  partial response behavior are user-visible and should be tested.

## Security, caching, and performance

HTML generated on the server is not automatically safe. Use context-appropriate
encoding, avoid raw untrusted HTML, and never embed secrets or authorization
tokens in markup or hydration payloads.

Cache keys and `Vary` behavior must include every response-affecting dimension:
identity/tenant, locale, cookies, authorization, query filters, and content
version where applicable. A cache-control mistake can disclose one user's
response to another. Private responses should not use shared caches unless the
cache partitioning contract is proven.

SSR moves work to request latency and server capacity. Measure database
round-trips, template work, serialization size, and cold-start behavior before
optimizing. Avoid performing the same data fetch independently in both server
and client components.

## Framework-specific evolution

Streaming, partial prerendering, server components, cache directives, and
resume APIs are framework/version features, not universal SSR standards.
Identify the selected framework and consult its version-matched documentation
before applying caching or streaming assumptions. Keep this skill focused on
server-rendered HTTP/document behavior; use the framework-specific skill for
its release features and upgrade path.

## Verification

Exercise the actual HTTP response: status, headers, HTML, links/forms, security
headers, and loading/error/empty states. Test direct navigation and refresh,
not only client-side navigation. Verify cache behavior across identities and
locales with isolated fixtures. Accessibility checks should inspect semantic
HTML and keyboard-relevant markup; a template unit test alone cannot establish
browser behavior.

Version-matched reference starting points:

- [WHATWG HTML Living Standard](https://html.spec.whatwg.org/)
- [Rendering on the Web](https://web.dev/articles/rendering-on-the-web)
- [Next.js 16.4 release notes (framework-specific Cache Components example)](https://nextjs.org/blog/next-16-4)

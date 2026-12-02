---
name: frontend-ssr-csr-hybrid
description: Analyzes where frontend code and data execute and how server/client boundaries affect security, consistency, caching, and navigation.
---

# Frontend SSR CSR hybrid

Frontend rendering may produce output on the server, in the browser, or in both
places. This skill reasons about execution consequences; it does not recommend
server rendering, client rendering, or hybrid rendering as a universal default.
Framework and runtime behavior varies by version and deployment target.

## Map execution and data flow

For each route/data path, identify which modules run on the server, in the
browser, or in both; what values cross the boundary; and who owns the result,
refresh, and failure. Examine:

- **Trust:** only send the browser data it needs to render and interact. Keep
  credentials, privileged modules, and authorization decisions server-owned.
  Treat every browser-supplied identity or mutation choice as untrusted.
- **Serialization:** specify the values that cross the boundary and validate
  their serialized form, omission/null behavior, size, and safety. Server-only
  objects do not become safe client data merely because a framework can
  serialize them.
- **Initial document:** when server output is hydrated, identify nondeterminism
  from time, randomness, locale, browser APIs, or changing data. Ensure the
  initial client render agrees with the document or deliberately defer the
  client-only difference. A purely client-rendered route has no hydration
  contract.
- **State ownership:** determine which side is the source of truth after
  navigation or mutation. Define refresh/reconciliation instead of keeping
  independent copies that silently diverge.
- **Caches:** name the owner, key dimensions, freshness/invalidation rules, and
  whether output is public or identity-specific. Include every response-
  affecting value (such as user, tenant, locale, or authorization) in the
  isolation model. HTTP, framework, route, and client caches are distinct
  layers; invalidating one does not imply the others are refreshed.
- **Navigation and partial output:** consider direct URL load, refresh,
  client-side navigation, loading fallbacks, partial/streamed output, and
  failures after response output begins.

## Compare rendering placement

Compare options against known needs: first meaningful content, interactivity,
data sensitivity, personalization, cache behavior, navigation, browser support,
and deployment/runtime capabilities. State the consequence and unknowns for
each boundary. Do not claim that one mode is automatically faster, more secure,
or better for search visibility.

Common failures include private responses served from a shared cache, secrets
included in a client bundle or serialized payload, mismatched initial markup,
duplicate server/client fetches with inconsistent owners, stale output after a
mutation, and fallbacks that reveal protected data or leave the user without a
recovery path.

Choose evidence that crosses the boundary in question: inspect server-produced
output and build artifacts for data exposure; use a browser for hydration and
navigation; isolate identities/locales when evaluating cache separation; and
exercise the production build/runtime when development behavior differs. A
unit test cannot establish production cache isolation or browser hydration.
State exactly what environment and paths were exercised.

Do not silently enable a framework feature, change rendering mode, or assume a
cache default. If placement, identity dimensions, invalidation ownership, or
deployment support is unknown and affects safety or correctness, identify the
missing fact before recommending a boundary change.

## References

- [Rendering on the Web](https://web.dev/articles/rendering-on-the-web)

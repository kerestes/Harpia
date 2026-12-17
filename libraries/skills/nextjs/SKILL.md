---
name: nextjs
description: Next.js guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Next.js

Next.js combines React with server rendering, routing, data/cache behavior,
build tooling, and deployment conventions. First identify the installed Next.js,
React/React DOM, and Node versions; determine whether the project uses App
Router (`app/`) or Pages Router (`pages/`), its rendering mode, and deployment
target. The two routers have different data fetching, layouts, request APIs,
and migration constraints. New Next.js applications are TypeScript-first:
generated projects are TS/TSX, so when the plan selects `typescript` its
definition skill owns compiler and typing guidance, and this skill owns
Next.js routing, rendering, data, and cache behavior.

## Server/client and routing boundaries

- In App Router, Server Components are the default. Keep data access and
  secrets on the server; mark a narrow `"use client"` boundary only where
  browser state/events are needed. Do not import server-only packages into a
  client module.
- A Client Component may still be pre-rendered. Guard browser-only APIs until
  they are available and keep the first client render deterministic to avoid
  hydration mismatch.
- Route handlers and Server Actions are transport boundaries, not automatic
  authorization. Validate every input and check the caller's access on the
  server for every mutation. Do not trust hidden fields, client route state, or
  a prior page check.
- Understand which routing model owns a page. Avoid mixing Pages Router
  `getServerSideProps`/`getStaticProps` patterns with App Router conventions.
- Keep layouts, loading/error/not-found boundaries, metadata, and route
  handlers at the framework-defined file locations. A file convention can
  alter the entire route tree.

## Data fetching, caching, and navigation

Treat cache behavior as application semantics. For each fetch/query, identify
whether it is request-time, cached, revalidated, or user-specific; determine
the cache key and invalidation owner. Never share tenant/private data through a
cache key that omits identity or authorization dimensions.

Fetch independently parallelizable data concurrently while preserving
authorization and failure ownership. Avoid request waterfalls and unnecessary
client bundles. Mutations must invalidate or refresh affected server/cache
state according to the framework version; invalidation APIs are not
interchangeable across major/minor releases.

Test direct navigation, refresh, client navigation, loading/error boundaries,
deep links, and production behavior. Development mode may mask cache,
streaming, bundling, or server/client boundary errors.

## Next.js 16.4 developments (checked 2026-12-02)

The official 16.4 release notes describe Cache Components as a newer model
combining opt-in cache annotations, server/client navigation caching, and
partial prefetching. In 16.4 the model was recommended for new applications
and was expected to become the default in 17; existing projects still need
version-specific migration review. The same release adds `ensureStatic` for
build-time guarantees, `navigation()`/`prefetch()` for deferring work during
prefetch, and an agent-assisted upgrade workflow. Some compiler/cache tooling
remains explicitly experimental.

These features can change when code executes, what is cached, and whether a
route incurs request-time compute. Do not adopt `'use cache'`, partial
prefetching, or new APIs merely to match the latest docs. Verify the project's
installed version, cache isolation requirements, deployment adapter, and
security advisories first.

## Verification

Use the repository's build, lint, type-check, and test commands. Test
server/client module boundaries, authorization on mutations, cache
isolation/invalidation, serialization, not-found/error handling, direct URL
refresh, and production build/runtime where relevant. Browser tests establish
navigation and hydration behavior that unit tests cannot.

Version-matched reference starting points:

- [Next.js documentation](https://nextjs.org/docs)
- [Next.js 16.4 release notes](https://nextjs.org/blog/next-16-4)
- [Next.js upgrade guide](https://nextjs.org/docs/app/guides/upgrading)
- [Next.js security releases](https://nextjs.org/blog)

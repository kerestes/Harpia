---
name: javascript
description: JavaScript guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# JavaScript

JavaScript language features and host APIs have separate compatibility
lifecycles. Determine whether each module runs in a browser, Node.js, a worker,
or a shared package; globals, module resolution, network APIs, and security
boundaries differ. Inspect `package.json` (`type`, `exports`, `engines`),
lockfiles, bundler/transpiler targets, CI, and supported browsers. Do not
assume ESM/CommonJS from a filename alone when package scope or tooling changes
its interpretation.

In Vue single-file components written in JavaScript, props and emits are
checked with runtime validators rather than compile-time types; the `vue`
definition skill owns Vue behavior in both JavaScript and TypeScript
projects and is selected independently of the language skill.

## Values, objects, and runtime validation

- Distinguish missing properties, `undefined`, `null`, and empty values. Optional
  chaining prevents a particular access error; it does not validate data or
  prove that the rest of the object has the expected shape.
- Use strict equality for ordinary comparisons and explicitly normalize data
  when the domain has case, locale, or numeric-format rules. Avoid truthiness
  checks when `0`, `false`, or `""` are meaningful values.
- JavaScript objects are mutable references. Decide which layer owns mutation,
  avoid sharing mutable values across asynchronous work, and copy only when a
  clear ownership boundary requires it.
- Parsed JSON is `unknown` data from a contract perspective. Validate required
  properties, types, enums, and nested shapes before using it as domain state.
  Type declarations or TypeScript casts do not validate runtime payloads.
- Object property enumeration rules are not a substitute for an explicit
  protocol schema. Use arrays for ordered data and explicit serialization
  formats for wire contracts.

## Modules and asynchronous flow

- Use the module format already established by the package. ESM and CommonJS
  differ in loading, interop, top-level await, and export behavior; package
  `exports` can constrain consumers even when a file exists.
- A Promise settles once, but it can remain pending indefinitely. Give every
  asynchronous operation an owner for rejection, cancellation/abort, timeout,
  and cleanup. Avoid floating promises whose failure is unobserved.
- `Promise.all` rejects on a failing member but does not automatically cancel
  all sibling work. Use `Promise.allSettled` when independent results should be
  collected, or explicit cancellation when siblings should stop. Preserve the
  original error and distinguish expected cancellation from failure.
- The event loop does not make CPU-heavy JavaScript parallel. Move measured
  CPU-bound work to an approved worker/process boundary; keep message transfer,
  shared memory, and shutdown behavior explicit.
- Use `AbortController`/`AbortSignal` when the selected API supports it, and
  remove listeners/timers in `finally` or an equivalent lifecycle hook.
  Cancellation is advisory: verify that the underlying work actually stops.

## Browser and host boundaries

- Treat DOM insertion as an output-encoding boundary. Prefer `textContent`,
  DOM construction, or a framework's safe interpolation; raw HTML requires an
  explicit trusted-source/sanitization policy.
- User-controlled URLs, redirects, selectors, and HTML are data, not trusted
  instructions. Validate them at the owning boundary.
- Browser APIs are host-specific. Guard browser globals when code may also run
  during server rendering or in workers; do not make import-time access to
  `window` or `document` a hidden module requirement.
- Clean up event listeners, observers, timers, and subscriptions when their
  owner unmounts or completes. Avoid retaining DOM nodes, request objects, or
  closures longer than their lifecycle.

## Recent language/runtime changes

As checked on 2026-12-02, the ECMAScript specification and host release
channels remain the source of truth for feature status. Newer JavaScript APIs
may appear first in one engine or behind a flag; transpilation can transform
syntax but does not polyfill every runtime API or behavioral semantic. Node.js
26.0.0 enabled Temporal by default and includes V8 14.6, but Node 26's release
channel/LTS status and the project's pinned Node version must be checked before
using it. Temporal offers explicit date/time types, but application timezone,
calendar, and serialization contracts still need design.

For every newer language proposal or built-in:

1. Check TC39 status (proposal stage versus accepted ECMAScript edition).
2. Check the specific browser/Node versions supported by the project.
3. Distinguish syntax transpilation from runtime API availability.
4. Add a compatibility fallback only when the task and support policy require
   one; do not silently broaden browser support or add a dependency.

## Verification

Use project-configured lint, type-check, unit, and browser/integration tests.
Exercise serialization/parsing, rejection/cancellation, empty and stale
responses, and host boundaries relevant to the change. Test observable behavior
rather than implementation details or just a mocked Promise. Do not rely on
network access or a specific execution order unless the contract says so.

Version-matched reference starting points:

- [ECMAScript specification](https://tc39.es/ecma262/)
- [MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
- [Node.js 26 release notes](https://nodejs.org/en/blog/release/v26.0.0)
- [ECMAScript proposals and status](https://github.com/tc39/proposals)

---
name: react
description: React guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# React

React renders a UI from component state and props, but the rendering host and
framework determine routing, data fetching, server rendering, and deployment.
Inspect the installed `react`/`react-dom` versions, renderer (DOM/native),
framework, compiler, TypeScript configuration, and lint rules before using an
API. Keep components pure: render may run more than once, be interrupted, or
be replayed in development. In TypeScript projects the code is TSX —
typed props, state, and hooks — and the `typescript` definition skill, when
the plan selects it, owns compiler and typing guidance; this skill owns
React rendering behavior in both JavaScript and TypeScript projects, and
types do not relax the purity, cleanup, or runtime-safety rules below.

## State, identity, and component design

- Keep state at the narrowest owner that coordinates all consumers. Derive
  values during render where possible instead of synchronizing redundant state
  with effects.
- Keys represent stable identity among siblings. Use a domain key when items
  can reorder, insert, or delete; array indexes can attach state to the wrong
  item.
- Lift state only when multiple components truly coordinate. Context is useful
  for broad stable dependencies, not a universal replacement for explicit
  props or server state.
- Keep render pure and avoid mutation of props/state. Use functional state
  updates when new state depends on the previous value. Remember that updates
  may be batched and closures capture the render's values.
- Hooks must be called in the same order at the top level. Custom hooks should
  encapsulate reusable stateful behavior, not hide unrelated side effects.

## Effects, events, and async data

- Effects synchronize with external systems (subscriptions, imperative widgets,
  browser APIs). They are not a general data-flow or “after render” mechanism.
  Derive calculations in render; handle user actions in event handlers.
- Include reactive dependencies and return cleanup for subscriptions, timers,
  observers, and connections. Do not silence dependency linting to force an
  effect to run once; stabilize the correct value or restructure the effect.
- Prevent stale responses when inputs change during a request. Abort or ignore
  outdated work and distinguish cancellation from a displayed error.
- Use Suspense and Error Boundaries only for the documented resource/error
  types and renderer scope. A component error boundary does not catch every
  event-handler or asynchronous callback error.
- Controlled and uncontrolled inputs have different ownership. Choose one
  intentionally, preserve labels/focus, and test validation and submission
  states.

## Performance and modern React

Measure before memoizing. `memo`, `useMemo`, and `useCallback` add dependency
and invalidation complexity; they are useful only when their inputs and
consumer behavior make them effective. Use the React Profiler/DevTools to
identify expensive renders.

React 19.2 (released October 2025) added `<Activity>`, `useEffectEvent`,
React Performance Tracks, and server-rendering resume/partial-pre-render
capabilities. `useEffectEvent` is for non-reactive event logic called from an
Effect; do not use it to bypass dependency correctness. `<Activity>` can
preserve hidden UI state and defer work, but it affects lifecycle and resource
use. Partial prerendering/resume APIs depend on the host/framework integration.
Verify installed React/React DOM versions and current status before using
these APIs.

React Compiler, Server Components, Actions, and View Transitions have separate
compiler/host maturity. Do not assume an experimental or canary API is
available in a plain React app or supported by its framework.

## Verification

Test observable state transitions, user interactions, accessibility labels and
focus, async loading/error/cancel behavior, and server/client differences
where used. Use component tests for local UI behavior and browser/integration
tests for routing, hydration, forms, and actual user workflows. Avoid tests
that assert private hook calls or render counts without a measured performance
contract.

Version-matched reference starting points:

- [React Learn](https://react.dev/learn)
- [React API reference](https://react.dev/reference/react)
- [React 19.2 release](https://react.dev/blog/2025/10/01/react-19-2)
- [React blog and release updates](https://react.dev/blog)

---
name: frontend-architecture
description: Reasons about frontend component boundaries, data and UI state ownership, navigation, and lifecycle from the application's actual change pressures.
---

# Frontend architecture

Frontend architecture determines where view, interaction, navigation, and data
responsibilities live. Start from the running application's actual routes,
components, state lifetimes, and change pressure; do not begin by assigning
every concept its own layer. Framework APIs and file conventions are
implementation details of the selected stack.

## Trace a user journey

Follow an interaction from entry to result: URL or entry point, route
resolution, view composition, state reads, user event, data operation, and
rendered outcome. Mark each transition where state changes, data crosses a
boundary, or a failure can occur. For each responsibility, identify:

- **Navigation owner:** route matching, URL parsing, query/filter state, history,
  and route-level loading/not-found/failure behavior.
- **View owner:** composition and presentation. Reuse a view where its meaning
  and change lifecycle are stable, not merely because its markup looks similar.
- **Interaction-state owner:** the narrowest owner that coordinates all
  consumers. Keep ephemeral input, open/closed state, and focus-local state
  close to the interaction; use the URL for shareable or reload-persistent
  state when that is part of the product behavior.
- **Data owner:** the source of truth and the boundary that reads, transforms,
  submits, or refreshes it. Keep remote/server state distinct from local
  presentation state and define how they reconcile.

Describe data flow downward and intent/result flow upward. A nested view should
not reach into unrelated siblings, silently own route policy, or duplicate the
same remote entity in separate mutable stores. Lift state only when multiple
consumers must coordinate the same fact.

## Choose the smallest useful boundary

- Group code when it changes together or shares a lifecycle. Split it when
  independent change, reuse, testing, or failure ownership makes the boundary
  valuable.
- Prefer explicit inputs/outputs and events over hidden global coupling. Do not
  add a wrapper component, hook, store, facade, or generic service that only
  renames a call or forwards every argument.
- Keep route-specific decisions at the route boundary. Keep reusable
  presentation independent of one route's URL, remote provider, or business
  policy.
- Make the owner of pending, validation, empty, failure, and mutation outcomes
  explicit. Avoid several booleans that allow impossible or contradictory
  states.
- Identify lifecycle and execution assumptions: can the view be recreated,
  navigated away from, rendered without browser APIs, or reused with different
  identity/data? Place cleanup and refresh responsibility with the owner whose
  lifetime matches the work.
- Treat product interaction, visual direction, accessibility needs, and API
  semantics as constraints to preserve, not architectural decisions to invent.

## Compare options and identify smells

Compare proposed options against observed constraints: number of consumers,
change frequency, state lifetime, route/deep-link needs, async failure handling,
and testability. Name the smallest change that improves clarity and the costs
it adds. Keep a concise boundary sketch of the actual entrypoint, owners, and
data/event flow; an architecture diagram alone is not evidence.

- **God view:** one component owns unrelated routes, data requests, form rules,
  and visual rendering; identify which concerns actually change independently.
- **State ping-pong:** the same value is copied between parent, child, URL, and
  remote cache without a clear source of truth or reconciliation rule.
- **Route leakage:** reusable controls know route names or manipulate global
  navigation in ways callers cannot see.
- **Premature reuse:** visually similar views have different meaning or
  lifecycle, making one component accumulate switches and special cases.
- **Ceremonial layers:** wrappers or abstractions have no distinct owner,
  validation, lifecycle, or replacement boundary.
- **Unclear failure ownership:** several components catch, suppress, or display
  the same failure inconsistently.

Do not choose a structural pattern merely because it is fashionable. If a
decision depends on unknown product behavior, data ownership, security
requirements, or framework capabilities, state the dependency and leave it
unresolved rather than inventing a contract.

## Further reading

- [MDN: Client-side web APIs and application behavior](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Client-side_JavaScript)
- [React: Thinking in React](https://react.dev/learn/thinking-in-react) (React projects only)

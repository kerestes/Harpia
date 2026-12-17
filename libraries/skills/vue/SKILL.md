---
name: vue
description: Vue guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Vue

Vue guidance is major- and build-tool-bound: APIs, defaults, and even
the rendering model differ across versions and compilations. First
identify the installed Vue major from the package file and lockfile,
the build tool and its version (typically Vite) and configuration, the
TypeScript setup when the project uses it, whether components are
written with `<script setup>` or the legacy Options API, and whether
the project adopts Vue Router, a state library, or server rendering.
Server-side rendering operations and the Nuxt meta-framework are
separate decisions outside this skill. Never transplant an API from
the newest documentation into an older major without checking it.

## Composition API and component ownership

- New Vue code uses the Composition API with `<script setup>`: top-level
  bindings are exposed to the template automatically, and the compiler
  macros (`defineProps`, `defineEmits`, `defineModel`, `defineExpose`,
  `defineOptions`) declare the component's contract in the script
  block. Read that block as the component API: what is exposed, what
  is emitted, and what stays private.
- Legacy Options API components are maintained in their own style.
  Confirm each component's era from the project itself instead of
  assuming it, keep new code in the project's established style, and
  do not mix the APIs inside one component.
- State lives at the narrowest owner that coordinates its consumers.
  Component-local state stays in the component; logic shared by
  several components moves into a composable with explicit inputs, a
  returned contract, and cleanup registered with the owning scope
  (`onUnmounted`, `onScopeDispose`). A composable that secretly reads
  globals or router state has hidden inputs its callers cannot see.
- Keep single-file components single-responsibility: template,
  presentation state, and the component contract in the SFC;
  data-access and reusable logic in composables or services. A
  component that fetches, transforms, stores, and renders in one file
  cannot be tested or reused at any of those boundaries.

## Reactivity ownership

- `ref` owns a reassignable value (primitives, replaced objects);
  `reactive` owns an object graph mutated in place. Destructuring a
  `reactive` object severs reactivity unless `toRefs` is used, and
  replacing a `reactive` variable rather than mutating it silently
  detaches every consumer. Choose from the mutation model the code
  actually uses, and keep the choice stable per state owner.
- `computed` is derived state: pure, cached, and recomputed when its
  dependencies change. Side effects, fetching, and mutation belong in
  watchers or event handlers, not in a computed getter; an effect
  that writes the state it derives from usually signals a modeling
  error.
- `watch` names its sources explicitly; `watchEffect` infers them and
  is warranted only when the tracked set is genuinely implicit.
  Async watchers are race surfaces: register cleanup (`onCleanup`,
  `AbortController`, scope disposal) so a superseded run cannot
  overwrite newer state, and bind subscriptions, listeners, and
  timers to the component or scope lifecycle so they end with it.
- Props are read-only input. Mutating a prop object in place, or
  reassigning a destructured prop, breaks the parent-child contract;
  communicate upward with emits or a `defineModel` binding, and keep
  two-way bindings for the values that are genuinely two-way.

## Props, emits, models, and slots

- Type the contract at the boundary: typed props and emits when the
  project uses TypeScript, runtime validators when it does not. The
  template is compiled against these declarations, so a mismatch
  (wrong prop name, payload shape, or case) is a contract defect to
  fix at the declaration, not by loosening it to accept anything.
- Events are part of the API: declare every emitted event, keep names
  consistent with the project's convention (kebab-case in templates,
  camelCase in script), and treat payloads as DTOs with the same
  discipline as props. `defineModel` declares the v-model surface,
  including modifiers, instead of hand-rolled `modelValue`/
  `update:modelValue` pairs.
- Slots are the composition contract: scoped slot props are typed
  data flowing downward, and slot content belongs to the parent's
  scope. Do not inspect slot output by invoking it to decide whether
  to render a fallback; render the `<slot>` and let the template
  machinery own fallback behavior.
- Template refs expose the child's public instance, not its internals.
  Prefer props, emits, and exposed methods (`defineExpose`) over
  reaching into a child through a ref, and verify the installed
  major's ref API (`useTemplateRef` in the 3.5 line) before adopting
  it in an older project.

## Templates and SFC boundaries

- Keep template logic declarative: conditionals and bindings in the
  template, derivations in `computed`, behavior in methods or
  composables. Expression-heavy templates hide the reactive graph and
  re-run on every parent render.
- Give repeated elements a stable `key` derived from identity, not
  array index, whenever the list can reorder, filter, or paginate.
  `v-if` removes and recreates the subtree; `v-show` toggles display
  and keeps state — choose by mount cost and state-retention needs,
  not by habit.
- Forms keep native semantics: a real `<form>` with labeled controls,
  keyboard-operable inputs, and submit behavior. Client validation
  improves feedback; the server re-validates every invariant, and
  server errors map back to fields explicitly.
- Accessibility is component behavior, not decoration: labels,
  focus management for dialogs and route changes, visible focus,
  and keyboard paths that do not depend on pointer-only handlers.
  Prefer the accessible primitives the project already adopts over
  hand-rolled ARIA on generic elements.

## TypeScript and tooling composition

- When the approved plan selects `typescript` alongside `vue`, the
  `typescript` definition skill owns compiler and configuration
  guidance and this skill owns Vue behavior; the `<script setup
  lang="ts">` block is where the two compose. When the plan is
  JavaScript-only, the same component contracts are declared with
  runtime prop validators instead. Vue is selected independently of
  the language either way.
- Know whether the project's build actually type-checks: Vite
  transpiles TypeScript without checking it, while `vue-tsc` checks
  SFCs including template bindings. A project that only transpiles
  has no template-level type safety, whatever the editor shows.
- Types do not validate data at runtime. API responses, storage
  reads, and route params are untrusted input until narrowed by a
  schema or guard at the fetch boundary; typed props describe the
  component contract, they do not sanitize what enters it.

## HTTP, routing, and shared state (conditional)

- Data fetching is owned by the composable or service layer, not
  scattered through components: responses are typed DTOs at that
  boundary, and every fetch exposes explicit loading, error, and
  empty states. Tie request lifetime to its owner — a superseded
  search or a destroyed component cancels the in-flight call instead
  of overwriting newer state — and retry only idempotent operations
  under a bounded policy.
- Adopt Vue Router only when the project routes: navigation guards
  are user-experience flow, not authorization. The server
  authenticates and authorizes every request regardless of hidden
  routes or disabled buttons.
- Adopt a state library such as Pinia only when state is genuinely
  shared application-wide; component-local and feature-local state
  stays in components and composables. A global store used as a
  component dumping ground recreates the coupling the Composition
  API exists to remove. Server-side rendering and Nuxt are not
  adopted by implication: without that configuration, treat the app
  as client-rendered and do not introduce server-only assumptions.

## Vue 3.5 and 3.6 developments (checked 2026-12-15)

Read this section as a bridge over training lag. A model's training
may predate the 3.5 and 3.6 lines, so APIs described here can be
newer than training suggests, while remembered examples may rely on
Options API patterns or reactivity behavior the installed major
changed. The project's installed Vue version and the official
documentation for its major outrank recall. Most training-era and
community examples still describe the virtual-DOM rendering model;
that remains Vue's default, and the 3.6 line adds an opt-in
alternative rather than replacing it.

- The 3.5 line (the stable line through most of 2026) makes
  destructured props reactive, adds `useTemplateRef` for typed
  template refs, and supports deferred `Teleport`. Confirm the
  installed minor before using any of them; older projects need the
  props-object or string-ref forms.
- Vue 3.6 entered its release-candidate phase in July 2026 with
  Vapor Mode's intended feature set complete, plus a major
  reactivity refactor (based on alien-signals) that improves
  performance and memory use. Vapor Mode compiles template-only and
  `<script setup>` SFCs directly to DOM operations with no virtual
  DOM, drastically reducing baseline bundle size in pure Vapor
  applications (`createVaporApp`).
- Vapor is opt-in and a subset: the Options API,
  `app.config.globalProperties`, `v-memo`, and component-instance
  surface (`$el`, `$props` on template refs) are unsupported,
  `getCurrentInstance()` returns `null`, custom directives use a
  different interface, and delegated events never reach `document`
  when an ancestor calls `stopPropagation()`. Mixed VDOM/Vapor apps
  need the interop plugin and have rough edges with VDOM component
  libraries; the release notes recommend distinct regions per
  rendering mode. Do not introduce Vapor syntax into a VDOM project,
  or VDOM-only APIs into a Vapor region, without an explicit
  project decision and per-major verification.

## Verification

Use the commands the project declares in its package file — build,
test, lint, and type-check via its wrapper scripts rather than
assuming command names — and confirm tests were discovered and ran.
When `vue-tsc` is part of the declared pipeline, run it: a green
Vite build alone proves only transpilation. Test observable state
transitions, form validation and server-error mapping, accessibility
labels and focus behavior, and HTTP loading/error/empty states,
including cancellation: a superseded request must not overwrite
newer state. Use browser tests for routing, refresh, and deep links
only when the project adopts a router.

Version-matched reference starting points:

- [Vue documentation](https://vuejs.org/guide/introduction.html)
- [Reactivity fundamentals](https://vuejs.org/guide/essentials/reactivity-fundamentals.html)
- [`<script setup>` reference](https://vuejs.org/api/sfc-script-setup.html)
- [Vue TypeScript overview](https://vuejs.org/guide/typescript/overview.html)
- [Vue core releases](https://github.com/vuejs/core/releases)

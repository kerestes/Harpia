---
name: frontend-development
description: Implements maintainable web interfaces by connecting user actions, view state, and rendered behavior to the application's existing contracts.
---

# Frontend development

Frontend implementation connects user intent to visible, predictable results.
Use the framework, language, rendering mode, visual system, and interaction
patterns already established by the application. Focus on the frontend behavior
and preserve the application's existing user-facing and technical contracts.

## Build from the user's action

For each interaction, trace:

1. **Entry:** how the user reaches the view (route, link, form, or in-place
   action) and what input or state is already present.
2. **Intent:** the control and event that express what the user wants. Use native
   links for navigation, buttons for actions, and form controls for input.
3. **Work:** the state owner that validates, transforms, submits, or coordinates
   the operation. Keep presentation separate from side effects when that
   boundary already exists in the codebase.
4. **Outcome:** the visible success, empty, validation, unavailable, or failure
   result, including whether the user can retry, correct input, or leave.

Implement a complete user-visible transition, not just its happy-path markup.
Keep state at the narrowest owner that coordinates its consumers. Derive values
from their source rather than storing synchronized copies. When asynchronous
inputs can change, prevent an older result from replacing a newer one. Keep
loading indicators and disabled controls connected to the operation they
represent; do not use them as authorization or correctness controls.

## Preserve the web application's contracts

- Follow existing route, URL, component/template, styling, and asset
  conventions. URL state should survive refresh or sharing when the product's
  behavior requires it.
- Keep server decisions authoritative for identity, permissions, prices,
  inventory, and other protected or durable outcomes. Client-side checks are
  feedback, not enforcement.
- Treat API, URL, storage, and user-provided values as untrusted. Use the
  framework's safe text binding or DOM APIs; do not interpolate untrusted
  content as executable markup. Validate URL schemes and destinations where
  user-controlled URLs are accepted.
- Preserve useful browser behavior: navigation history, focus, form semantics,
  and operation without pointer-only affordances.
- Avoid adding dependencies, global state, generic wrappers, or speculative
  abstractions unless they solve a demonstrated compatibility or ownership
  problem.
- Consider rendered output and asset cost. Split or defer work only when the
  existing build/runtime supports it and the resulting loading behavior remains
  understandable.

## Common defects to prevent

- A control appears interactive but has no meaningful result or feedback.
- An error is rendered as empty or successful content, hiding a failed operation.
- A result from a previous search/filter overwrites the current user's result.
- A form loses input or focus on a recoverable failure without explaining what
  needs attention.
- A client-only state change breaks refresh, back/forward navigation, or a
  direct link that previously worked.
- A screenshot or component test is treated as proof of behavior it did not
  exercise.

When expected user behavior or a server contract is genuinely ambiguous, do
not invent a success condition. Preserve the current behavior where possible
and state which unresolved product or API decision prevents a reliable
implementation.

---
name: frontend-testing
description: Tests frontend behavior through user-visible states, interactions, and integration boundaries without coupling assertions to component internals.
---

# Frontend Testing

Frontend tests should answer what a person can do and observe, not how many
private component methods ran. Choose the lightest environment that can
faithfully exercise the behavior: a pure view-model rule, a component with its
real template, a router/application boundary, or a browser journey.

## Test rendered behavior

- Render the real component/template when the claim concerns displayed content,
  enabled/disabled controls, conditional state, or accessible semantics.
- Drive the same user interaction the feature supports: keyboard, pointer, form
  submission, navigation, or an assistive-technology-relevant control.
- Assert the resulting state and user-visible output, including loading,
  empty, error, success, and authorization states that matter to the feature.
- For forms, test input, validation feedback, submission, and recovery after a
  failed response. Do not assert only that a handler or service mock was called.
- At application boundaries, verify the integration contract such as route
  selection, request mapping, or state transition; keep remote services
  controlled unless their real integration is the behavior under test.

## Preserve accessibility and resilience

- Query controls by accessible role and name where the test framework supports
  it; this helps validate user-facing semantics and reduces brittle selectors.
- Include keyboard and focus behavior when an interaction depends on it.
  Accessibility-specific evaluation belongs to `frontend-accessibility`.
- Avoid tests that depend on exact markup nesting, CSS class names, or framework
  implementation details unless that detail is an explicit interface.
- Use deterministic fixtures and wait for the state change being asserted.
  Avoid fixed delays and global shared state.
- For viewport-specific or pixel-level appearance, use
  `visual-regression-testing`; for real browser execution and browser APIs, use
  `playwright-browser-testing`.

## Know what the test proves

A component test can prove rendering and interaction under its test
environment; it cannot prove browser layout, server rendering, or real network
behavior. A mocked API response proves the frontend's response to that fixture,
not the live provider's contract. Keep a small number of end-to-end paths for
critical user journeys and preserve faster tests for focused state behavior.

## Further reading

- [Testing Library: Guiding Principles](https://testing-library.com/docs/guiding-principles/)
- [W3C: WAI-ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/)

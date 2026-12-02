---
name: playwright-browser-testing
description: Exercises frontend behavior in a real browser with Playwright, using stable user-facing locators, state-based waits, and isolated browser contexts.
---

# Playwright Browser Testing

Use Playwright when browser behavior is part of the claim: navigation, browser
APIs, form submission, cookie/session behavior, rendering, or a critical user
journey. Component tests are usually faster for isolated state logic. This
skill does not select Playwright for a project that has not adopted it.

## Drive the browser through user-facing behavior

- Prefer locators by role, accessible name, label, or placeholder when they
  represent the user's interaction. Use a test ID when a stable non-semantic
  hook is genuinely needed; avoid selectors tied to generated CSS classes or
  DOM nesting.
- Assert the resulting user-visible state after the action: page/route,
  content, enabled state, response, or persisted effect that the scenario
  requires.
- Use Playwright's locator/action auto-waiting and explicit condition waits.
  Avoid fixed sleeps and broad `networkidle` waits when the application keeps
  background connections open.
- Use browser contexts to isolate cookies, storage, permissions, and
  authenticated state between scenarios.
- Keep test data and service responses deterministic. Stub an external service
  when its live behavior is not the claim; use a controlled integration
  environment when provider/browser interaction itself matters.

## Diagnose failures accurately

- On failure, capture the relevant trace, screenshot, console/network details,
  and browser/runtime version when available.
- Treat screenshots as diagnostic evidence. Pixel comparison and baseline
  review belong to `visual-regression-testing`.
- Distinguish application failure from a browser-launch, server-startup,
  network, or fixture failure. Do not convert an unavailable browser into a
  passing test.
- Keep browser tests focused on critical paths; test combinatorial validation
  rules and pure transformations at faster layers.

## Further reading

- [Playwright: Locators](https://playwright.dev/docs/locators)
- [Playwright: Auto-waiting](https://playwright.dev/docs/actionability)
- [Playwright: Browser contexts](https://playwright.dev/docs/browser-contexts)

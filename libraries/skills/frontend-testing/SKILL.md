---
name: frontend-testing
description: Tests frontend behavior through user-visible states, interactions, and integration boundaries without coupling assertions to component internals.
---

# Frontend Testing

Frontend tests should answer what a person can do and observe, not how many
private component methods ran. Start with a concrete risk or claim, identify
the boundary that could fail, then choose the lightest environment that
exercises that boundary. A browser test that mocks away routing or rendering
cannot prove those behaviors merely because it uses a browser.

## Choose the test boundary

- **Pure rule:** exercise a formatter, reducer, validator, or state transition
  with representative inputs and edge cases when rendering is not part of the
  claim.
- **Rendered component/template:** render the actual view for conditional
  content, form feedback, control state, accessible names, and local
  interactions. Trigger the way a user interacts and assert the resulting
  visible state.
- **Application/route:** exercise route selection, URL parsing, navigation,
  request mapping, or coordination across views. Keep remote services
  deterministic unless their live integration is the behavior being tested.
- **Real browser journey:** exercise browser history, focus, browser APIs,
  hydration, real layout, cookie/session behavior, or a critical end-to-end
  path when that is the claim. Use stable user-facing locators and waits for
  observable conditions rather than arbitrary time delays.
- **Visual comparison:** compare an intentional baseline under controlled
  viewport, state, and data. Inspect the changed region; a pixel difference
  alone is not a functional or accessibility finding.

At every layer, cover only states relevant to the risk: pending, empty, error,
success, stale, validation, authorization, and recovery may each be distinct.
For forms, test entering values, feedback, submission, and recovery after a
failed response—not only a service mock call. Include the event source
(keyboard, pointer, submit, navigation) that matters to the behavior.

## Keep tests deterministic and diagnostic

- Query by accessible role/name or label when supported; use a stable explicit
  hook only when no user-facing locator represents the intended target.
- Assert observable outcomes rather than exact markup nesting, CSS class names,
  private method calls, or render counts unless those are intentional contracts.
- Use deterministic fixtures, isolated state, and waits for the condition under
  test. Avoid fixed sleeps, broad network-idle assumptions for apps with
  persistent connections, and shared mutable test data.
- For asynchronous UI, control response ordering when stale-response behavior
  matters. Test cancellation only where the frontend owns it; a cancelled
  browser request does not prove a server mutation was rolled back.
- Avoid asserting implementation artifacts such as a service mock call when
  rendered user behavior can be asserted. Keep mocks at the external boundary
  rather than replacing the component or route whose behavior is under test.
- Avoid large snapshots as the only assertion. They can expose change but
  rarely explain which user outcome is protected.
- Keep shared browser state isolated between cases, particularly cookies,
  storage, locale, viewport, permissions, and seeded data.

## State what the evidence establishes

- A pure test proves the tested rule for its inputs; it does not prove the rule
  is connected to the UI.
- A component test proves rendering/interaction in its test environment; it
  does not prove real browser layout, history, hydration, or assistive technology.
- A mocked API proves the frontend response to that fixture, not the live
  provider's contract or availability.
- A browser test proves the exercised path in that browser, data, and
  environment; it does not prove every viewport, identity, or failure mode.
- A visual diff detects a difference, not whether that difference is a defect
  or whether controls work.

Choose a small number of browser journeys for high-risk cross-boundary
behavior, then keep focused tests at faster layers for local rules and states.
Do not duplicate every combinatorial input across end-to-end tests.

Separate product failures from test-environment failures: server startup,
browser launch, missing fixture, and unavailable external services are not
passing assertions. Report what did not run and do not infer behavior outside
the tested browser, state, identity, data, and viewport.

---
name: visual-regression-testing
description: Detects unintended visual changes by comparing the same approved UI states under controlled viewport, data, and rendering conditions.
---

# Visual Regression Testing

Visual regression testing compares rendered appearance against an intentional
baseline. A screenshot difference is a signal to inspect, not proof of a defect:
the difference may be intended, environmental noise, or an unstable rendering
condition.

## Make comparisons meaningful

- Capture the same route, state, viewport, device scale, locale, color scheme,
  font availability, and deterministic data as the approved baseline.
- Compare stable UI states. Wait for the relevant content and fonts to render;
  control animations, timestamps, cursors, randomized content, and other
  volatile regions using the project's established mechanism.
- Use baselines that correspond to accepted product behavior. Update a baseline
  only after the visual change is understood and approved; never regenerate
  snapshots merely to silence a diff.
- Review the changed regions in context, not only an aggregate pixel score.
  Examine clipping, alignment, typography, wrapping, contrast, overlays, and
  responsive changes relevant to the surface.
- Preserve the diff artifact and the environment information needed to
  reproduce it. Use the project's existing comparison threshold; do not invent
  a universal pixel tolerance.

## Keep visual and functional evidence distinct

A matching screenshot cannot prove that controls work, navigation is correct,
content is accessible, or an API integration succeeds. Pair visual comparison
with behavioral tests for interactive changes. A browser automation path can be
provided by `playwright-browser-testing`; this skill owns comparison and
interpretation of visual baselines.

## Further reading

- [Playwright: Visual comparisons](https://playwright.dev/docs/test-snapshots)
- [W3C: Web Content Accessibility Guidelines](https://www.w3.org/WAI/standards-guidelines/wcag/)

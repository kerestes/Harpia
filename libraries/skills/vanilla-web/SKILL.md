---
name: vanilla-web
description: Vanilla Web guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Vanilla Web

Native HTML, CSS, and JavaScript provide browser behavior without a component
framework. Semantic HTML provides behavior before recreating it: anchors navigate,
buttons act, forms submit, labels name controls, and headings expose document
structure. Inspect existing build tooling and supported browsers; “vanilla”
does not imply no dependencies or no compatibility requirements.

## HTML and interaction

- Choose the element that matches the action. A `<button>` is for an action;
  an `<a href>` is for navigation. Generic `<div>` click handlers lose native
  keyboard, focus, context-menu, and accessibility behavior.
- Associate labels with controls, group related fields, and expose validation
  errors next to the relevant control. Preserve the form's server-side
  validation and authorization contract.
- Progressive enhancement keeps important content/actions understandable
  when optional JavaScript fails. Prefer native navigation/forms and enhance
  behavior after the document is usable.
- Manage focus when replacing content, opening/closing dialogs, or presenting
  errors. Support keyboard operation, visible focus, contrast, zoom/reflow, and
  reduced-motion preferences.
- Prefer URL APIs, `URLSearchParams`, and `FormData` over manual parsing of
  encoded strings. Preserve browser history semantics when changing client
  state reflected in the URL.

## DOM safety and lifecycle

Treat strings from users, APIs, and storage as untrusted. Use `textContent`,
`createElement`, and explicit attributes rather than concatenating into
`innerHTML`. `innerHTML` is not safe merely because data came from an API.
Validate allowed URL schemes and destinations.

Scope event listeners, observers, and timers to the DOM node/component
lifecycle and remove them when the view is replaced. Prefer event delegation
for stable parent nodes when it reduces listener churn without obscuring
ownership. Avoid global mutable state for per-view data.

Native form validation can improve feedback but is client-controlled and can
be bypassed. The server remains authoritative. For custom widgets, implement
the complete keyboard/focus/ARIA pattern from WAI-ARIA APG rather than adding
roles to a generic element and stopping there.

## CSS and browser platform

Use responsive layouts and CSS features supported by the target browser
matrix. Test zoom, narrow viewports, keyboard focus, forced colors, and
reduced-motion behavior when relevant. Avoid relying on CSS order or
specificity accidents; use the existing design tokens and cascade layers if
the project has them.

HTML, CSS, and JavaScript standards evolve independently from browser
implementation. Check compatibility data before adopting new APIs, CSS
selectors, view transitions, or origin-trial features. A proposal or
experimental API is not a portable web platform contract.

## Verification

Test semantic markup and interactions in a real browser for the affected
states. Include no-JavaScript or blocked-resource behavior where progressive
enhancement is part of the task. Automated accessibility checks are useful
signals but do not replace keyboard and screen-reader-oriented review.

Version-matched reference starting points:

- [WHATWG HTML Living Standard](https://html.spec.whatwg.org/)
- [WAI-ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/)
- [MDN Web APIs](https://developer.mozilla.org/en-US/docs/Web/API)
- [MDN browser compatibility data](https://developer.mozilla.org/en-US/docs/MDN/Writing_guidelines/Page_structures/Compatibility_tables)

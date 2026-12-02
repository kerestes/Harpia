---
name: frontend-accessibility
description: Evaluates and improves whether people can perceive, understand, navigate, and operate web interfaces across input methods and assistive technologies.
---

# Frontend accessibility

Accessibility is whether a person can complete a meaningful task, not whether
markup contains a particular ARIA attribute or an automated scanner is quiet.
Evaluate the actual content, controls, states, and recovery path. Prefer native
HTML behavior; custom controls inherit the responsibility to reproduce the
relevant interaction and accessibility semantics.

## Establish what is being evaluated

Start with one or more user goals: find information, complete a form, change a
setting, navigate, recover from an error, or understand a live update. Trace
each goal through its entry point, controls, feedback, and completion. Include
the states that change access: validation, loading, disabled, expanded,
selected, unavailable, error, and success.

Record the environment for claims that depend on it: browser, viewport,
keyboard or pointer, and assistive technology where available. Do not imply
that a screen reader or platform was tested if it was not. When a project has
an established accessibility target, use that target; do not silently claim
legal or standards conformance from a partial check.

## Structure, names, and relationships

- Use elements according to their native purpose: headings for hierarchy,
  landmarks for page regions, links for navigation, buttons for actions, and
  form controls for input. A clickable generic container does not inherit
  native keyboard, focus, or activation behavior.
- Keep heading levels meaningful and page landmarks identifiable. Repeated
  landmarks may need distinct labels when users cannot otherwise tell them
  apart.
- Give each control a programmatic name that describes its purpose. Associate
  visible labels with fields; do not use placeholder text as the only label.
  Icon-only controls need an accessible name, and decorative icons should not
  create duplicate or misleading names.
- Preserve relationships between instructions, groups, errors, and controls.
  Group related fields with the native grouping semantics where appropriate.
- Use ARIA only to express a real role, name, state, or relationship that native
  HTML does not already provide. ARIA does not add keyboard behavior, focus,
  validation, or a working interaction by itself.
- Provide text alternatives according to image purpose: informative images
  need equivalent meaning; decorative images should not burden the reading
  order; functional images need an alternative describing the action. Complex
  charts or diagrams need the underlying information in an accessible form.

## Keyboard, focus, and interaction patterns

Complete the user goal without a pointer. Check that every action is reachable,
has an understandable focus indicator, follows a usable order, and can be
activated with the expected keyboard input. Ensure sticky headers, dialogs,
menus, and overlays do not hide the focused control.

- Use native buttons, links, inputs, and selects before building a custom
  widget. Native controls supply established keyboard and platform behavior.
- For a custom composite widget (for example, tabs, menu, listbox, or grid),
  implement the complete interaction model: entry, movement among items,
  activation/selection, exit, disabled items, and announced state. Follow the
  relevant WAI-ARIA Authoring Practices pattern rather than inventing key
  behavior.
- When a dialog opens, place focus where it supports the dialog's purpose,
  keep keyboard navigation within a modal dialog, provide a usable close
  action, and return focus to the invoking control when it still exists.
- When navigation or an in-place update replaces the current context, decide
  whether focus should remain, move to a new heading, or return to an invoking
  control. Do not move focus merely because data refreshed.
- Do not make hover the only way to reveal or operate content. Provide an
  equivalent keyboard and touch path.

## Forms, validation, and error recovery

- Give every field a persistent label and state input requirements before
  submission where possible. Do not communicate required, invalid, or selected
  status by color alone.
- Identify errors in text and associate each message with its field. When
  submission fails, expose which fields need correction and preserve valid
  user-entered values where safe.
- Set invalid state semantics only while a field is invalid, and ensure the
  announced description points to the relevant message. A red border without
  an identified error does not explain the problem.
- Keep error recovery operable by keyboard. If focus moves to an error summary,
  provide links or another clear path to the invalid fields; avoid both lost
  focus and repeated, confusing announcements.
- Distinguish client-side feedback from server validation. A field that passed
  browser checks can still receive a server error; show that outcome accessibly.
- For multi-step forms, expose progress and the current step, preserve context
  across steps, and state what remains before completion.

For example, the label and error relationship must exist in the rendered
document, not only in a visual design:

```html
<label for="email">Email address</label>
<input id="email" name="email" type="email"
       aria-invalid="true" aria-describedby="email-error">
<p id="email-error">Enter an email address in the expected format.</p>
```

Set `aria-invalid="true"` only while invalid, and ensure the message is
specific, accurate, and does not expose sensitive values.

## Dynamic content and status changes

When content changes without a page load, determine whether users need to be
notified and whether focus should stay in place. Announce concise status such
as results loaded, an item saved, or a form error when the change would
otherwise be missed. Do not announce every keystroke, full result list, or
frequent background refresh.

- Use a polite status announcement for non-urgent updates; reserve assertive
  interruption for time-sensitive information that genuinely requires
  immediate attention.
- Keep status text available in the document and expose it with suitable
  semantics. A live-region attribute added after the update may not announce
  that update in every assistive-technology combination.
- Represent expanded/collapsed, selected, checked, busy, and disabled state
  consistently in both behavior and exposed semantics.
- Loading indicators need a meaningful status when waiting affects task
  completion. Do not repeatedly move focus to a spinner.
- If an update removes the focused element, restore focus to a meaningful
  successor or stable owner; never leave keyboard focus stranded on `body`
  without an intentional reason.

A concise, non-urgent update can use a persistent status container:

```html
<p role="status" aria-atomic="true">Three results loaded.</p>
```

Create or render the status container before updating its text when practical.
Do not use assertive alerts for routine success messages; interruptions can
make the rest of the interface difficult to follow.

## Visual access, zoom, and motion

- Check text and essential graphical/control contrast in their actual
  foreground, background, opacity, and interaction states. WCAG 2.2 AA
  reference ratios are 4.5:1 for ordinary text, 3:1 for large text, and 3:1
  for required non-text visual information; apply the standard's definitions
  and exceptions rather than inferring compliance from a palette label.
- Convey information with more than color alone. Verify focus, error, selected,
  and chart states remain distinguishable without relying only on hue.
- Enlarge text to 200% and check that content and controls remain available.
  Check reflow at a 320 CSS-pixel viewport width (the WCAG 2.2 reflow criterion)
  without loss of information or two-dimensional scrolling, except for content
  whose meaning or use requires two-dimensional layout.
- Check orientation changes and text-spacing overrides when they are relevant
  to the interface; content should not disappear solely because the viewport
  or text presentation changed.
- Ensure focus is visible and not obscured by sticky or fixed content.
- Respect reduced-motion preferences for non-essential motion. Avoid flashing
  content that can trigger seizures; do not use motion as the sole signal for
  state change.
- Ensure icons, controls, and touch targets are distinguishable and operable.
  WCAG 2.2 AA's minimum target-size criterion is 24 by 24 CSS pixels subject
  to its stated exceptions; a product may choose larger targets for practical
  touch use.

## Evaluate evidence honestly

Use complementary evidence rather than treating one tool as an accessibility
verdict:

1. Inspect rendered semantics, names, relationships, and state for the
   affected content.
2. Operate the complete path with a keyboard and inspect focus movement,
   visible focus, and recovery.
3. Check text resizing, reflow, contrast, non-color cues, and motion for the
   actual relevant states.
4. When available and relevant, evaluate the flow with the target
   screen-reader/browser combinations. State exactly which combinations and
   paths were exercised.
5. Use automated checks to detect supported machine-verifiable issues in the
   tested DOM. Review each result; automated checks cannot judge all meaning,
   task flow, keyboard usability, or assistive-technology output.

A static source review is not evidence of the rendered accessibility tree. A
clean automated report is not proof of accessibility or WCAG conformance. A
manual keyboard pass does not prove screen-reader compatibility. Scope each
conclusion to the actual pages, states, viewport, browser, and assistive
technology examined.

## Record actionable findings

For each barrier, capture:

- the user goal and affected route, control, or content;
- the state and reproducible sequence that exposes the barrier;
- the input method and browser/assistive technology actually used;
- what a user cannot perceive, understand, navigate, or operate;
- the smallest correction that restores equivalent access; and
- what remains untested or depends on a product decision.

Distinguish a confirmed barrier from a suspicion that needs browser or
assistive-technology evidence. Prefer an explanation of the failed user task
over an isolated ARIA prescription. Do not claim overall conformance based on
selected pages or a checklist.

## Further reading

- [W3C: Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)
- [W3C: WAI-ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/)
- [W3C: WAI tutorials](https://www.w3.org/WAI/tutorials/)

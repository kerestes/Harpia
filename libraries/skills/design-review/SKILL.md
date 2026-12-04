---
name: design-review
description: Teaches reviewers to evaluate visual hierarchy, interaction clarity, responsive behavior, accessibility, and state feedback.
---

# Design review

Visual review evaluates whether an interface helps people perceive the
important information, understand available actions, and complete the intended
journey. Attractive styling alone is not evidence of good design: hierarchy,
content, interaction, accessibility, and responsive behavior must work
together.

## Hierarchy and visual communication

Follow the user's primary question or action through the screen. Check whether
the most important content is prominent, related information is grouped, and
secondary actions remain distinguishable without competing for attention.
Typography, spacing, alignment, color, and density should communicate structure
rather than decorate it.

Look for:

- competing headings or calls to action with no clear priority;
- repeated card, border, or color treatments that flatten meaningful
  distinctions;
- important status or validation conveyed by color alone;
- text density, line length, contrast, or type size that impedes scanning;
- controls whose appearance does not communicate their affordance or state; and
- content whose real meaning is obscured by placeholder-like visual hierarchy.

## Interaction, state, and recovery

Evaluate the complete interaction, not only its initial or successful frame.
Controls should communicate what will happen; progress, disabled state,
success, empty, validation, unavailable, and failure states should match the
operation. A recoverable failure should preserve useful input and make the next
step understandable.

Check keyboard reachability, visible focus, logical focus order, semantic
controls, zoom/reflow, and interaction without a pointer. Motion should aid
orientation or feedback and respect reduced-motion preferences. Labels,
instructions, and error messages should be available to assistive technology
and related to the control they describe.

## Responsive behavior and evidence

Inspect the same user task at relevant viewport sizes and zoom levels.
Responsive design is not just a narrower layout: it may change content
priority, navigation, touch target spacing, text wrapping, and the placement of
actions. Check that responsive changes do not hide essential information,
create horizontal scrolling, or reorder content in a misleading way.

Screenshots establish only the rendered states and viewports shown. They do
not prove keyboard behavior, screen-reader semantics, focus management,
interaction results, or every responsive breakpoint. Browser interaction and
accessibility evidence are needed for those claims. Distinguish a visual defect
from an integration failure or a missing product decision; do not infer
unapproved brand or product requirements.

The design-reviewing agent defines its authority, scope, evidence procedure, and
reporting behavior.

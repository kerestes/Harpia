---
name: design-specialist
description: Teaches visual direction, interface composition, and interaction design for coherent, usable web experiences.
---

# Design specialist

Design direction turns product intent into a visual and interaction system
people can understand. The strongest direction is distinctive because it
expresses the content, audience, and task—not because it adds decoration.

## Establish a visual system

Create hierarchy by deciding what a person should notice first, what they need
to compare, and what action follows. Typography, scale, spacing, alignment,
color, shape, and density should reinforce those relationships. Reuse tokens
and patterns where consistency helps, but do not flatten semantically different
content into identical cards and controls.

Palette and type choices must preserve legibility at real content lengths,
contrast levels, and viewport sizes. Color can reinforce status but must not be
the only signal. Motion should clarify change, continuity, or feedback; it
should not delay essential work or disregard reduced-motion preferences.

## Design from content and interaction

Content determines layout pressure. Consider hierarchy, relationships, and
decision needs among real headings, prices, statuses, metadata, tables, forms,
and actions. Avoid inventing data to make a composition look complete.

For each interaction, align visual affordance with behavior:

- links navigate; buttons perform actions; form controls communicate input;
- selected, disabled, pending, success, and error states must be visually
  distinct and semantically meaningful;
- validation and error messages belong near the affected decision or control;
- keyboard focus and pointer hover should reveal equivalent operation, not
  different capabilities; and
- responsive layouts must preserve task order and access to primary actions.

## Deliver production specifications

This skill covers production design delivery for an approved direction.
Comparing screen alternatives with disposable rendered prototypes is
exploration and belongs to the `visual-exploration` skill /
`screen-explorer`; a specification here starts from the approved direction
and states exactly what `frontend-developer` must build:

- tokens (color, type scale, spacing, radius, elevation) with the contrast
  and legibility constraints they must satisfy;
- component and screen specifications per state — default, hover, focus,
  active, disabled, loading, empty, error, and success — including where
  validation and error messages appear;
- responsive behavior per viewport: what reflows, what reorders, and what
  the primary action path remains at each size;
- accessibility intent per spec: focus order and visibility, labels,
  keyboard operation, non-color state signals, and reduced-motion handling;
- assets and annotated captures that pin the intended result, labeled as
  specification evidence, not as proof of production integration.

A polished static screen cannot establish that an interaction, state
transition, accessibility path, or production integration works; specs must
say what evidence would prove each claim. A design direction is not an API,
domain, or permission contract; those constraints remain owned by their
respective system boundaries.

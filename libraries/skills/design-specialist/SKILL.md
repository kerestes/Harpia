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

## Use prototypes to resolve design uncertainty

A prototype is useful when it tests a real question: hierarchy, density,
navigation, interaction flow, responsive transformation, or an unfamiliar
visual direction. Make the question observable in the artifact. A polished
static screen cannot establish that an interaction, state transition,
accessibility path, or production integration works.

Evaluate design options against readability, task efficiency, product
character, accessibility, content variation, and implementation cost. Avoid
choosing a visual trend without showing how it supports the content and user
decision. A design direction is not an API, domain, or permission contract;
those constraints remain owned by their respective system boundaries.

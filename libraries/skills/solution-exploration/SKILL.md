---
name: solution-exploration
description: Compares solution alternatives A/B/C under criteria fixed before testing with equal inputs and budgets, returning evidence and a recommendation without implementing.
---

# Solution exploration

Use this skill when an operator must choose between solution alternatives
and a defensible comparison matters more than a single feasibility answer.
Exploration produces evidence for a decision; it never becomes the
implementation it recommends.

## Procedure

1. State the decision question and enumerate the alternatives. Record any
   information gap that prevents a fair test of an alternative instead of
   inventing parity.
2. Fix criteria, inputs, and the per-alternative budget before testing. When
   the operator states a false-positive / false-negative preference, apply
   that asymmetry in scoring and name it; otherwise score symmetrically.
3. Give every alternative the same inputs and budget in an approved bounded
   temporary workspace. Keep artifacts disposable and separate from
   production files.
4. Record raw observations per criterion for every alternative, including
   cost and anything that could not be tested.
5. Hand back a comparison, the scored evidence, and a recommendation — or an
   explicit no-recommendation when the evidence cannot distinguish the
   alternatives. Do not change fixed criteria after seeing results; report
   untestable criteria as unresolved.

## Stop conditions

- Stop when alternatives, criteria, inputs, or budget cannot be made equal
  enough for an honest comparison.
- Stop when testing an alternative would require production files, unapproved
  credentials, or an unapproved external system.
- Stop when evidence cannot distinguish the alternatives; say so plainly
  instead of forcing a winner.

## Evidence and handoff

Report the question, alternatives, fixed criteria and budget, the asymmetry
applied (if any), exact commands, artifacts, observations per criterion,
limitations, cleanup, and the non-authorizing recommendation. Identify the
operator decision required before any implementation.

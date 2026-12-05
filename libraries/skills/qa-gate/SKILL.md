---
name: qa-gate
description: Assesses whether observable behavior, failure handling, regressions, and test evidence support the stated quality claim.
---

# QA Gate

Quality assessment asks whether the system's observable behavior is acceptable
for the stated scope and whether the available evidence can reveal material
defects. Evaluate the product and its evidence; do not confuse test quantity,
coverage, or process completion with quality.

## Mandatory simulation-only test boundary

Tests are simulations. Tests MUST NOT use real developer/user home, configuration,
installation, or arbitrary repository files or directories as fixtures, targets,
or expected mutable state. Tests MUST use synthetic data, test-owned temporary
roots, isolated `HOME`/XDG paths, or temporary copies. The source checkout MAY
ONLY be read as source/resource under test; it MUST NOT be used as a mutable
fixture or target. Apply this rule to test setup, subprocesses, helpers, and
assertions, including cleanup and rollback paths.

## Evaluate behavior and risk

- Compare expected and actual outcomes at the relevant user, API, job, or
  persistence boundary.
- Examine meaningful success, rejection, and failure paths, especially where
  security, durable state, data integrity, recovery, or external effects are
  involved.
- Check that tests would detect a plausible incorrect outcome, not merely that
  code executed or a mock received a call.
- Consider regressions where shared behavior, consumers, or state transitions
  make them plausible.
- Distinguish confirmed behavior from assumptions, test doubles, incomplete
  environment evidence, and untested external integrations.
- Keep findings tied to the stated scope and observable evidence. A concern
  outside the quality claim is not automatically a failure of that claim.

The QA agent's authority, read-only boundary, task-reading sequence, and report
format are defined in its agent instructions. This skill supplies quality
assessment judgment and does not grant permissions.

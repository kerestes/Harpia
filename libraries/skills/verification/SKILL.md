---
name: verification
description: Evaluates whether fresh, scoped evidence actually supports a software-quality claim, including what the evidence cannot establish.
---

# Verification

Verification connects a claim to evidence. A command passing proves only what
that command exercised under its observed environment. Treat test, type-check,
lint, build, packaging, browser, and manual evidence as different kinds of
observations; none automatically substitutes for another.

## Mandatory simulation-only test boundary

Tests are simulations. Tests MUST NOT use real developer/user home, configuration,
installation, or arbitrary repository files or directories as fixtures, targets,
or expected mutable state. Tests MUST use synthetic data, test-owned temporary
roots, isolated `HOME`/XDG paths, or temporary copies. The source checkout MAY
ONLY be read as source/resource under test; it MUST NOT be used as a mutable
fixture or target. Apply this rule to test setup, subprocesses, helpers, and
assertions, including cleanup and rollback paths.

## Assess evidence by scope

- Map each claim to the code path, boundary, configuration, or artifact the
  check exercised.
- Prefer a focused check that can fail for the relevant defect, then use broader
  regression checks for interactions and unintended effects.
- Distinguish unit tests from integration, contract, and end-to-end evidence.
  State when a fake, fixture, stub, or test server limits the conclusion.
- Confirm that evidence was produced after the latest relevant change and with
  the intended project/runtime configuration.
- Read failures and warnings rather than relying only on a summary exit code.
  Report skipped, unavailable, flaky, and environment-dependent checks
  separately from passes.
- A build or coverage percentage is not proof that behavior is correct. A
  passing test suite is not proof of behavior outside its exercised boundaries.

Task authorization, command selection, execution order, and completion
reporting belong to the responsible agent instructions. This skill explains
how to judge the evidentiary value and limits of verification results.

---
name: test-driven-development
description: Develops behavior in small test-first Red–Green–Refactor cycles, using tests that observe public outcomes rather than implementation details.
---

# Test-Driven Development

TDD is a design and feedback loop for behavior changes, not a way to maximize
test count or create a test for every line. Work in a small vertical slice:
express one observable behavior, see the test fail for the intended reason,
implement only what makes it pass, then improve the design while the behavior
remains protected.

## Mandatory simulation-only test boundary

Tests are simulations. Tests MUST NOT use real developer/user home, configuration,
installation, or arbitrary repository files or directories as fixtures, targets,
or expected mutable state. Tests MUST use synthetic data, test-owned temporary
roots, isolated `HOME`/XDG paths, or temporary copies. The source checkout MAY
ONLY be read as source/resource under test; it MUST NOT be used as a mutable
fixture or target. Apply this rule to test setup, subprocesses, helpers, and
assertions, including cleanup and rollback paths.

## Red: specify one behavior

- Choose a behavior that a caller or another system can observe. Name the
  condition and expected outcome in the test.
- Exercise the narrowest public seam that can honestly reveal the behavior:
  pure rule, application entrypoint, HTTP boundary, or real integration seam.
- Give the test an independent oracle. Do not duplicate the production
  calculation or assert that a mock was called as a substitute for the outcome.
- Run the test before implementation and inspect the failure. It should fail
  because the intended behavior is absent or wrong, not because of a syntax
  error, broken fixture, missing environment, or unrelated test.
- For a bug fix, first create a regression case that reproduces the reported
  defect at the relevant seam.

## Green: make the smallest change

- Implement only enough behavior to satisfy the failing example.
- Keep the public contract and surrounding invariants intact.
- Run the focused test and the related tests that could reveal a regression.
- If the test passes before the change, revise it: it may not observe the
  behavior or may be exercising the wrong code path.

## Refactor: improve design under evidence

- Refactor only after the focused behavior tests pass.
- Improve names, cohesion, duplication, or boundary clarity without adding
  unrelated behavior.
- Re-run the affected tests after each meaningful refactor.
- Keep tests coupled to behavior and stable contracts, not to private helpers
  or a particular internal algorithm.

## Keep the loop appropriately sized

Prefer one behavior, one failing test, and one minimal implementation step at a
time. A long batch of tests written before any are run makes it harder to
identify which assertion is wrong and whether the tests would have caught the
defect. Likewise, large production changes before the first RED result weaken
the feedback loop.

TDD applies to behavior-changing code. Documentation, skill prose, and
resource-index changes do not become behavior changes merely because they are
edited; verify those through appropriate structural or distribution checks
instead. Use the project's existing test framework and conventions; this skill
does not select a framework or command.

## Further reading

- [Kent Beck: Test-Driven Development by Example](https://www.pearson.com/en-us/subject-catalog/p/test-driven-development-by-example/P200000000138)
- [Martin Fowler: Test-Driven Development](https://martinfowler.com/bliki/TestDrivenDevelopment.html)

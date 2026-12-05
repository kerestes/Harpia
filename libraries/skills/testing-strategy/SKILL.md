---
name: testing-strategy
description: Selects test evidence by behavioral risk and boundary, and designs assertions that can distinguish correct behavior from plausible defects.
---

# Testing Strategy

A test is useful when its observation can disagree with an incorrect
implementation. Start from the behavior and risk, identify the boundary that
can expose it, and choose the smallest test that provides credible evidence.
Test count, line coverage, and a named testing level are not evidence by
themselves.

## Mandatory simulation-only test boundary

Tests are simulations. Tests MUST NOT use real developer/user home, configuration,
installation, or arbitrary repository files or directories as fixtures, targets,
or expected mutable state. Tests MUST use synthetic data, test-owned temporary
roots, isolated `HOME`/XDG paths, or temporary copies. The source checkout MAY
ONLY be read as source/resource under test; it MUST NOT be used as a mutable
fixture or target. Apply this rule to test setup, subprocesses, helpers, and
assertions, including cleanup and rollback paths.

## Start with the claim and oracle

State the externally meaningful claim in terms of input, observable outcome,
and relevant state or effects. Then ask what plausible defect would violate
that claim and whether the test would fail for it.

- Prefer public behavior: returned result, protocol response, persisted state,
  emitted message, or meaningful absence of an effect.
- Use an independent expected result. Repeating the production algorithm in
  the assertion can reproduce the same defect and falsely pass.
- Include rejection and failure behavior when it changes the caller's decision,
  security outcome, consistency, or recovery path.
- Avoid assertions on private calls, incidental ordering, exact exception
  wording, or internal structure unless those are themselves a stable contract.
- A regression test should reproduce the defect through the boundary where it
  was observed, then verify the corrected outcome.

## Choose the boundary that can prove the claim

| Test boundary | Good evidence for | Does not prove by itself |
|---|---|---|
| Pure function or domain rule | Decisions, invariants, transformations, and state transitions | Framework wiring, serialization, or real dependency semantics |
| Application/use-case boundary | Coordination, authorization decisions, and effects through controlled ports | Transport behavior or a real database contract |
| Adapter/API boundary | Routing, binding, serialization, protocol results, and adapter translation | Production database isolation or every deployment condition |
| Integration boundary | Real interaction between selected components such as application and database | Full user journeys or unrelated external-system behavior |
| Consumer/provider contract | Agreement on an independently owned interface | Provider's complete implementation correctness |
| End-to-end journey | A small number of critical paths through the configured system | Precise fault localization or broad state-space coverage |

Name what is real and what is replaced in an integration test. Use a real
collaborator when its protocol, transaction, serialization, or lifecycle is the
thing that can fail. Replace a remote or costly boundary when its realness adds
little evidence and the substitute preserves the behavior relevant to the
claim. A test with a mock at the boundary under examination does not prove that
boundary works.

## Select test data and doubles deliberately

- Keep fixtures minimal, realistic for the asserted behavior, and isolated
  between tests. Use synthetic data for identity, authorization, and privacy
  scenarios.
- Use a stub for a controlled response, a fake for useful stateful behavior,
  and a mock only when verifying an interaction is the actual claim.
- Keep fakes behaviorally honest. A fake without transactions cannot prove
  rollback; an in-memory repository cannot prove database constraints or
  concurrency semantics.
- Control clocks, randomness, generated IDs, and external responses when they
  affect the result. Prefer synchronization on observable completion over
  sleeps.
- Avoid shared mutable fixtures and order-dependent cleanup. A persistent flake
  is a test-design or product defect to investigate, not acceptable noise.

## Use broader techniques only when their premise holds

Example-based tests are effective when important cases can be named. A
property-based test is useful when a universal invariant has a compact,
independent oracle and the input space is broad; generators must cover relevant
boundaries and failures must shrink to understandable examples. Fuzzing is
useful when the input seam, oracle, engine, and resource bounds are defined.
Neither technique replaces examples for specific regressions or contracts.

Do not impose a unit/integration/end-to-end percentage. Invest where risk and
the cost of missed defects justify the evidence, and keep slower tests focused
enough to diagnose.

## Interpret evidence within its limits

Coverage can identify unexecuted code but cannot establish that assertions
detect wrong behavior. Mutation testing can reveal some weak assertions but
does not prove correctness. A green fake-based test does not establish a
third-party or database guarantee. A screenshot does not establish functional
behavior. State exactly which boundary and failure modes the evidence supports.

For browser-specific behavior, use `playwright-browser-testing`; for visual
comparison, use `visual-regression-testing`; for persistence semantics, use
`persistence-testing`; for the tests-first development loop, use
`test-driven-development`.

## Further reading

- [Martin Fowler: Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html)
- [Martin Fowler: Contract Test](https://martinfowler.com/bliki/ContractTest.html)
- [OWASP: Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

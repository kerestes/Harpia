---
name: review-contract
description: Teaches reviewers to trace change claims to observable contracts, affected paths, consumer impact, and evidence.
---

# Change review

A useful review tests whether a change preserves the promises that matter and
whether its evidence would expose a plausible defect. It is not a search for
preferred style or a second implementation plan.

## Trace promises to behavior

Start from an observable claim: a user-visible result, API response, data
invariant, CLI outcome, protocol message, or documented compatibility
guarantee. Follow the relevant path through inputs, decisions, state changes,
and outputs. Check both the changed implementation and the boundaries that
translate or persist the behavior.

Compare the old and proposed behavior. Look for:

- changed defaults, accepted values, error meanings, ordering, or state
  transitions that consumers may observe;
- failure paths that now leave partial state, hide an error, or report success
  before a required effect completes;
- new assumptions about ordering, retries, identity, persistence, or external
  systems;
- shared code whose other callers are not represented in the changed files;
- tests that assert an implementation detail while missing the promised result.

Do not treat a type, comment, task sentence, or test name as proof that the
running behavior meets the contract. Find the executable path and the oracle
that observes its result.

## Judge impact and evidence

For each plausible concern, connect the changed condition to a concrete
failure: what input or state triggers it, which promise is violated, and who
or what is affected. A hypothetical without a supported path is not a
confirmed defect.

Distinguish among:

- **Defect:** observed or directly demonstrated behavior violates a concrete
  contract or invariant.
- **Risk:** a plausible failure path exists, but available evidence does not
  establish that it occurs.
- **Unknown:** a required contract, consumer, environment, or evidence source
  is unavailable.
- **Preference:** a different design may be attractive, but no current promise
  or correctness property is broken.

A passing test proves only the path and conditions it exercised. A fake can
show application branching but not a real database lock; a unit test can show
serialization of one value but not consumer compatibility. Match the strength
of each conclusion to the boundary actually observed.

## Review the smallest meaningful surface

Trace dependencies and consumers far enough to establish the impact, but keep
the finding tied to the changed contract. Prefer a specific counterexample or
missing invariant over broad requests to “add more tests,” “improve
architecture,” or rewrite unrelated code. When two concerns share one cause
and remedy, treat them as one underlying issue rather than duplicate findings.

The reviewing agent defines task intake, read-only authority, severity labels,
and report format. This skill provides the reasoning used to evaluate changes;
it does not define the agent's workflow or permissions.

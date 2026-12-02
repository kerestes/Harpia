# System One Review-Alert Triage Experiment

## Status

This document records an analysis-only design and experiment for a
System-One-assisted review-alert layer. It does not implement review
classification, change task governance, launch agents, correct findings, or
promote tasks.

The experiment was authorized as a documentation-only change while another
task was active in the repository. The scope of the override is limited to
recording the alert-triage proposal and its test results under `docs/`.

Skipped stages:

- implementation agent;
- independent reviewers;
- optional application gates;
- context-reviewer handoff;
- application behavior verification;
- modification of `.harpia/tasks/current.md`;
- automatic correction or promotion.

The report is not evidence that any skipped stage passed.

## Objective

The objective was not to determine whether a reviewer finding is true, false,
or ready for correction. The objective was to detect inconsistencies that
deserve attention:

```text
planned task
    + acceptance criteria
    + reviewer claim
    + reviewer evidence
    + proposed solution
        -> possible review alert
```

An alert is therefore a warning about the relationship between the finding and
its supplied context. It is not confirmation of the finding.

## Proposed triage model

The System One layer evaluates independent typed dimensions:

```text
evidence_relation
scope_relation
reachability
solution_proportionality
criterion_relation
```

The questions use `Choice` responses rather than asking for a direct
correction verdict.

### Evidence relation

```text
aligned
inconsistent
insufficient
unclear
```

### Scope relation

```text
within
outside
conflict
unclear
```

### Reachability

```text
reachable
unreachable
evidence_missing
unclear
```

### Solution proportionality

```text
proportionate
overengineering
defensive_only
scope_expansion
unclear
```

### Criterion relation

```text
aligned
mismatch
missing
unclear
```

The model must receive the task scope, acceptance criteria, reviewer
assertions, and evidence as separate untrusted data fields. It must not be
asked to decide whether the finding should be corrected.

## Alert statuses

The deterministic wrapper should expose three primary outcomes:

```text
alert_detected
human_review_required
no_suspicion_detected
```

`no_suspicion_detected` does not mean that the finding is correct. It means
that no tested inconsistency was detected with sufficient confidence.

If a dimension has low probability separation or missing input, the wrapper
must use `human_review_required` rather than infer a neutral result.

## Alert classes

The proposed alert vocabulary is:

```text
EVIDENCE_INCONSISTENCY
SCOPE_CLAIM_INCONSISTENCY
CRITERION_MISMATCH
REACHABILITY_CONFLICT
INSUFFICIENT_EVIDENCE
OVERENGINEERING_CANDIDATE
DEFENSIVE_ONLY_CANDIDATE
SOLUTION_SCOPE_EXPANSION
DUPLICATE_CANDIDATE
ROOT_CAUSE_CONFLICT
SEVERITY_EVIDENCE_MISMATCH
ENVIRONMENT_PRODUCT_CONFUSION
OPERATOR_DECISION_DEPENDENCY
```

An alert class describes a reason for attention. For example,
`SCOPE_CLAIM_INCONSISTENCY` means that the reviewer's scope assertion does not
clearly agree with the task scope. It does not mean that an out-of-scope
deviation has been confirmed.

## Suggested result shape

```json
{
  "status": "alert_detected",
  "alerts": [
    {
      "type": "OVERENGINEERING_CANDIDATE",
      "dimension": "solution_proportionality",
      "probabilities": {
        "proportionate": 0.12,
        "overengineering": 0.81,
        "defensive_only": 0.03,
        "scope_expansion": 0.02,
        "unclear": 0.02
      },
      "evidence_refs": [
        "reviewer.proposed_solution",
        "task.acceptance_criteria"
      ],
      "requested_check": "Determine whether the proposed correction exceeds the accepted task boundary."
    }
  ],
  "original_finding_preserved": true,
  "finding_confirmed": false,
  "finding_rejected": false,
  "automatic_correction": false,
  "automatic_promotion": false
}
```

## Experiment protocol

The experiment used the remote Ollaya instance:

```text
Endpoint: http://100.84.71.9:11435/api/decide
Model:    winnow:e4b
```

Each request contained the five independent typed questions in one
`/api/decide` request. The model returned a probability distribution for each
question and no generated output tokens.

The benchmark contained:

- 24 curated cases;
- 12 calibration cases;
- 12 held-out cases;
- 6 additional probes based on archived Harpia review findings;
- scope conflicts, missing evidence, unreachable claims, overengineering,
  defensive-only proposals, criterion mismatches, and supported deviations.

The benchmark artifact was written outside the repository at:

```text
/tmp/opencode/harpia-alert-triage-benchmark.json
```

The artifact passed:

```text
python3 -m json.tool /tmp/opencode/harpia-alert-triage-benchmark.json
benchmark_json_validation_exit=0
```

## Results

### Conservative policy

The calibration split selected the following exploratory acceptance rule:

```text
dominant probability >= 0.90
and margin over the second option >= 0.10
```

Held-out results:

```text
accepted dimension decisions: 18/60 = 30%
correct accepted decisions:   18/18 = 100%
alert precision:              100%
alert recall:                 10%
```

This policy is highly conservative. It generates few automatic alerts, but the
accepted alerts were correct for every held-out oracle label in this small
curated benchmark.

### Higher-coverage policy

An exploratory lower threshold was also measured:

```text
dominant probability >= 0.75
and margin over the second option >= 0.20
```

Held-out results:

```text
accepted dimension decisions: 30/60 = 50%
correct accepted decisions:   27/30 = 90%
alert precision:              87.5%
alert recall:                 36.8%
```

The trade-off is clear: more coverage produces more false alerts.

### Raw historical review probe

Six archived Harpia review findings were also tested. Evidence and criterion
relations were often classified with strong confidence. Scope relations became
`unclear` when the task whitelist and task context were not supplied explicitly.
This is a useful safety behavior, but it confirms that scope cannot be inferred
reliably from the finding text alone.

## Honest assessment

### Viable

The design is viable as a conservative review-alert and prioritization layer.
Its strongest properties are:

1. it detects relationships rather than declaring finding truth;
2. it supports multiple independent alert dimensions;
3. it can abstain instead of forcing a verdict;
4. it can identify possible overengineering and defensive-only proposals;
5. it preserves reviewer evidence and finding identity;
6. it does not need authority over correction, promotion, or severity.

### Not demonstrated

The experiment does not demonstrate:

1. reliable autonomous finding adjudication;
2. reliable automatic correction decisions;
3. production calibration;
4. broad recall of every relevant inconsistency;
5. statistical confidence from real independently labeled reviews.

The benchmark oracle was manually authored for the experiment and is not an
independent ground truth set. The thresholds are exploratory measurements, not
approved Harpia contracts.

## Recommended acceptance boundary

The first implementation, if separately authorized, should be limited to a
read-only alert analysis:

```text
review reports
    -> typed alert dimensions
    -> deterministic abstention and alert mapping
    -> operator-facing attention report
```

It must not:

- change the finding's severity;
- mark a finding as true or false;
- create a correction task;
- launch or bypass a reviewer or gate;
- alter `.harpia/tasks/current.md`;
- promote a task;
- modify application files.

## Final verdict

**Viable as a high-precision review-alert assistant.**

**Not viable as an autonomous review judge.**

The conservative policy is suitable for highlighting suspicious relationships
and sending uncertain cases to human review. A larger benchmark using
independently annotated real review reports is required before selecting
production thresholds or claiming reliable recall.

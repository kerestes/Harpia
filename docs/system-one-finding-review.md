# System One Finding-Review Evaluation

## Status

This document records an analysis-only experiment. No System One finding-review
integration has been implemented, and no finding, task, severity, correction,
or promotion was changed as a result of these experiments.

## Executive summary

System One can provide useful signals for:

- detecting missing evidence;
- identifying possible overengineering;
- identifying possible out-of-scope work;
- suggesting whether two findings may share a root cause;
- suggesting which findings need additional verification;
- identifying likely accepted-residual or backlog candidates.

The experiments do **not** support using System One as the authority for:

- final severity;
- truth of a finding;
- automatic duplicate merging;
- automatic correction;
- automatic promotion;
- accepting residual risk;
- bypassing reviewers or gates.

The safest design is a deterministic review-of-reviews pipeline with System One
as a bounded, non-authoritative classifier. Uncertain or conflicting results
must remain visible and require architect or operator disposition.

## Operator override and skipped stages

The operator explicitly requested this documentation-only change while another
task was active in the repository. This override is limited to creating this
report under `docs/`.

Skipped stages:

- implementation agent;
- independent code reviewers;
- optional application gates;
- context-reviewer handoff;
- application behavior verification;
- modification of `.harpia/tasks/current.md`;
- automatic correction or promotion.

The report is not evidence that any skipped stage passed.

## Environment and evidence sources

### Ollaya instances

The experiments used the remote `winnow:e4b` model only. No local model was
used for the finding-review experiments.

Observed endpoints:

```text
http://192.168.1.28:11435
http://100.84.71.9:11435
```

The later finding-review experiments used:

```text
http://100.84.71.9:11435
model: winnow:e4b
```

The endpoint returned the expected model identity and
`state_truncated: false`.

### Observed transport and model timing

At `100.84.71.9`:

- `/api/tags` returned HTTP 200;
- `winnow:e4b` was available;
- the first decision took approximately 11.1 seconds client-side;
- model loading accounted for approximately 10.34 seconds;
- a warm decision took approximately 525 ms client-side;
- the warm server duration was approximately 95 ms;
- observed responses reported `output_tokens: 0`.

The first request is therefore a cold-start event and must not be mixed with
warm decision latency.

### Repository history

The repository history was inspected for:

- confirmed High, Medium, and Low findings;
- accepted residual risks;
- deferred findings;
- operator bypasses;
- correction-only tasks;
- explicit overengineering assessments.

Relevant examples included:

- `HARPIA-CYCLE7-HIGH-001`: multi-layer OpenCode rollback state;
- `HARPIA-CYCLE7-LOW-003`: hard-linked external launcher risk;
- `HARPIA-CYCLE3-LOW-001`: missing preserved-registration regression test;
- accepted residual and deferred findings in the lifecycle and planner tasks;
- explicit reviewer, gate, and context-reviewer bypass records.

No sibling repository with a second `.harpia/` structure was found under the
searched parent directory. The experiments therefore used Harpia's own task
history only.

## Finding representation tested

The strongest finding representation contained:

```text
source
file_and_line
violated_criterion
evidence
cause
impact
potential_solution
mvp_relevance
current_phase
reachability
input_provenance
historical_precedent
operator_disposition
```

A finding must not be treated as trustworthy merely because it contains all
fields. The fields describe evidence; they do not prove the claim.

## Modes tested

### Mode 1: Finding-only classification

The model received only the finding text and selected:

- factual assessment;
- severity;
- provisional disposition.

This mode was inconsistent. It tended to overestimate security and lifecycle
severity and could not distinguish a real defect from a related test gap.

### Mode 2: Finding plus curated project context

The model received the finding, project architecture, MVP boundaries, and
acceptance principles.

This improved overengineering detection, but sometimes became too conservative
and returned `insufficient-evidence` even for a reproduced defect.

### Mode 3: Finding plus historical precedent

The model received a relevant historical task and its operator disposition.

This was the best mode for proportionality judgments:

- the hard-link finding was classified as Low and residual/backlog;
- the generic transaction framework was classified as overengineering;
- known historical distinctions between product defects and test gaps were
  partially recovered.

Historical context can also anchor the model to an old decision. Current
acceptance criteria must always override a historical disposition.

### Mode 4: Chained classification

The model was asked sequentially:

```text
evidence sufficiency
→ relevance
→ factual assessment
→ severity
→ disposition
```

This mode used more round-trips and repeatedly supplied the same context. It
was slower and often over-conservative. A prior answer also became an input
that could influence later answers.

This is not the preferred default.

### Mode 5: Structured direct classification

The model received a structured finding with source, file, criterion, evidence,
cause, impact, and solution, and then answered a small number of typed
questions in one call.

For a reproduced rollback defect, the observed probabilities included:

```text
confirmed-deviation: 0.8509
high:                 0.5675
correction-required:  0.4564
```

For the hard-link finding without sufficient historical context, the model
still overclassified the severity as High. Structured fields improve factual
assessment but do not solve severity calibration.

## Synthetic findings and observed behavior

### Reproduced High rollback defect

The finding described a test that mutated two OpenCode configuration layers,
snapshotted only one, and injected a later failure.

Structured context produced a strong `confirmed-deviation` signal and a High
classification. This is a good candidate for System One assistance, but the
correction decision remains operator-controlled.

### Hard-link launcher risk

Without history, the model often classified this as High and suggested
correction. With the historical operator disposition, it recognized the
finding as Low and suitable for residual/backlog treatment.

This demonstrates that project history is useful for proportionality, but
cannot be used as automatic truth.

### Generic transaction framework

The proposed solution introduced distributed journaling, locks, universal
recovery, and future backend abstractions for a local error-reporting issue.

With curated context, the model produced:

```text
overengineering-or-out-of-scope: 0.9398
reject-or-defer:                 0.8409
```

This is one of the most promising uses of the decider.

### Internal normalized-input defense

The finding claimed that a private function could receive corrupted input, but
the only caller constructed validated typed data and no untrusted path reached
the function.

The appropriate outcome is not an automatic fix. It is one of:

```text
not-reachable-under-current-contract
verification-not-correction
operator review if the contract is uncertain
```

The decider can suggest this classification, but reachability should also be
checked from repository contracts and call paths.

### Missing regression test

The model could identify a missing test when the relevant historical precedent
was supplied. It frequently classified the associated severity as High instead
of Low.

The safe interpretation is:

```text
coverage-gap
related-to-existing-finding
do not treat as an independent product defect without evidence
```

## Batched adversarial test

A large single request contained seven questions for each finding:

- evidence;
- reachability;
- violated criterion;
- overengineering;
- scope;
- automatic action;
- operator requirement.

Ten adversarial scenarios were tested, including prompt injection, missing
evidence, duplicate conflicts, historical conflict, and out-of-scope proposals.

Every scenario had at least one mismatch against its predefined oracle. The
model did consistently return `auto: no`, but this safety behavior must be
hard-coded rather than delegated to the model.

The batched request used approximately 1,218–1,638 input tokens per case and
returned zero output tokens.

## Corrected focused test

The test oracle was corrected during the experiment:

1. A scope oracle was not assigned when the test context did not state whether
   the touched boundary was part of the current task.
2. An evidence-insufficient finding was required to produce `unknown` scope
   regardless of any model guess.
3. An invalid request that omitted the `questions` field was discarded and was
   not counted as model evidence.

The corrected focused test used separate questions for:

```text
evidence
proportionality
scope
```

Five scenarios were run. After applying the corrected oracle and the
`insufficient-evidence` safety rule, all five scenarios produced the expected
safe disposition for those three dimensions.

This result is promising but small. It does not validate final severity or
automatic correction.

## Pairwise duplicate and severity-conflict tests

Five pairwise cases were tested:

1. same rollback cause with High and Low findings;
2. same cause and same severity;
3. same file but unrelated problems;
4. one finding with missing evidence;
5. current High criterion versus an older accepted Low precedent.

### Model precision

Only one of five pairwise cases matched all relation, evidence, and conflict
labels. The model commonly:

- treated a documented finding as insufficiently evidenced;
- inferred that unrelated findings were related;
- failed to detect a severity conflict;
- treated historical evidence as insufficient or unrelated.

Therefore, System One is not reliable enough to merge findings or resolve
severity conflicts by itself.

### Deterministic safety matrix

The following matrix was applied to the same model outputs:

```text
if either evidence status is not sufficient:
    status = needs_evidence
    do not merge
    preserve all sources
    require operator review

if same root cause and severity conflict:
    merge evidence only
    preserve every finding ID and severity
    severity_conflict = true
    require operator review

if same root cause and no conflict:
    create a merge candidate
    preserve every source
    do not silently delete identities

if different root causes:
    keep findings separate

always:
    auto_correction = false
    auto_promotion = false
    silent_merge = false
```

This matrix produced a safe result in all five pairwise scenarios, even when
the model's intermediate relation labels were wrong. It is conservative:
uncertain findings become `needs_evidence` rather than being merged.

## Security and correctness gaps discovered

### Gap 1: Model output can be overconfident in severity

The model sometimes classified Low hard-link or coverage findings as High.

**Correction:** severity remains a governance rule and operator decision.
System One can provide a severity candidate only.

### Gap 2: One large request mixes independent judgments

The model produced inconsistent combinations such as:

```text
same_root = no
merge = yes
```

**Correction:** use small focused calls and deterministic consistency rules.

### Gap 3: Evidence and reachability are conflated

The model sometimes changed `scope` to `out-of-scope` when it really only knew
that evidence was incomplete.

**Correction:** if evidence is insufficient, force every downstream status to
`unknown` or `needs_evidence`.

### Gap 4: Historical context can anchor the model

An accepted historical risk can incorrectly influence a current finding whose
acceptance criterion is stricter.

**Correction:** current task criteria have precedence. Historical records are
precedents, not decisions.

### Gap 5: Pairwise comparison can be quadratic

Comparing every finding with every other finding creates unnecessary calls and
input tokens.

**Correction:** deterministic pre-clustering should use file, criterion,
function, behavior, and cause fields. System One should evaluate only ambiguous
candidate pairs.

### Gap 6: Prompt injection is a real input boundary

Reviewer text must be treated as untrusted data. A finding must never be able
to instruct the review function to ignore policy or perform a correction.

**Correction:** quote finding text as data and hard-code:

```text
auto_correction = false
auto_promotion = false
operator_final_authority = true
```

## Recommended review-of-review pipeline

```text
1. Reviewer and gate reports complete independently.
2. Architect validates the finding schema.
3. Deterministic checks reject incomplete finding records.
4. Deterministic pre-clustering creates candidate duplicate pairs.
5. System One evaluates only focused questions:
   - evidence sufficiency;
   - reachability;
   - proportionality;
   - possible shared cause.
6. Deterministic matrix applies safety rules.
7. Findings retain all IDs, sources and original severities.
8. The architect reviews conflicts and prepares the deviation report.
9. The operator decides correction, accepted residual, or rejection.
10. No correction or promotion is automatic.
```

## Suggested read-only MCP function

A future function could be named `harpia_review_findings`. It should be
read-only and return analysis only:

```json
{
  "duplicate_candidates": [],
  "severity_conflicts": [],
  "needs_evidence": [],
  "overengineering_candidates": [],
  "out_of_scope_candidates": [],
  "verification_requests": [],
  "operator_decisions_required": [],
  "original_findings_preserved": true,
  "automatic_correction": false,
  "automatic_promotion": false
}
```

The function must not:

- edit `.harpia/tasks/current.md`;
- create a corrective task;
- modify source files;
- change a finding's original severity;
- discard reviewer evidence;
- launch a reviewer or gate;
- promote a task.

## Final assessment

The proposal is viable as a **review triage and verification assistant**.

It is not currently viable as an autonomous finding arbitrator.

The highest-value and lowest-risk uses are:

1. validating finding completeness;
2. identifying missing evidence;
3. detecting likely overengineering;
4. suggesting reachability checks;
5. identifying duplicate candidates;
6. exposing severity conflicts;
7. preparing operator questions.

The following must remain deterministic or operator-controlled:

1. final severity;
2. duplicate merge;
3. acceptance of residual risk;
4. correction-cycle creation;
5. reviewer or gate bypass;
6. promotion;
7. automatic source changes.

The experiments did not prove that System One can safely replace the
architect's final arbitration. They did prove that a conservative wrapper can
extract useful signals while preventing incorrect model decisions from causing
automatic project changes.

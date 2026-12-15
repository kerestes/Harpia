---
participant_id: qa-regression-reviewer
task_id: HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 3b1b7ca1d8bb596b1866ac273a9431e6ca19e15d91147c6cd31bb90c9b064352
findings:
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001-QA-001
  level: Low
  position: 0
  summary: QA-002 segment recording cannot distinguish per-language framework scoring from scoring all frameworks once
  cause: The decide test records one flat framework-candidate sequence and slices it by assumed per-language lengths, while its fake scores every language, so segment boundaries are inferred rather than observed and a global-once mutant reproduces the exact flat sequence.
  impact: A regression that hoists framework scoring out of the per-language loop would pass the strengthened QA-002 test yet score and return frameworks belonging to unscored or unresolved languages; current production behavior is correct, so this is undetected-regression risk, not a live defect.
  potential_solution: 'Add a subset-language case to the decide test, mirroring the existing primary-database noul fake pattern at tests/test_decide_stack.py:150-168: return Noul for one language''s score candidate (for example python) while other languages score, then assert that language''s framework (django) is absent from both recorded backend_framework candidate ids and result.backend_frameworks, while a multi-framework segment such as php still records exactly symfony and laravel. Alternatively record an observable segment boundary in the fake. No production change is indicated.'
  references:
  - tests/test_decide_stack.py:67
  - tests/test_decide_stack.py:84
  - tests/test_decide_stack.py:21
  - src/harpia/engine/use_cases/decide_stack.py:174
  - .harpia/tasks/current.md:94
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 3b1b7ca1d8bb596b1866ac273a9431e6ca19e15d91147c6cd31bb90c9b064352

## Finding Low — HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001-QA-001

- Level: Low
- Position: 0
- Summary: QA-002 segment recording cannot distinguish per-language framework scoring from scoring all frameworks once
- Cause: The decide test records one flat framework-candidate sequence and slices it by assumed per-language lengths, while its fake scores every language, so segment boundaries are inferred rather than observed and a global-once mutant reproduces the exact flat sequence.
- Impact: A regression that hoists framework scoring out of the per-language loop would pass the strengthened QA-002 test yet score and return frameworks belonging to unscored or unresolved languages; current production behavior is correct, so this is undetected-regression risk, not a live defect.
- Evidence: tests/test_decide_stack.py:67-89 builds a flat framework_candidate_ids list and slices expected segments by offset, with no observed segment boundary, and tests/test_decide_stack.py:21-33 FakeService returns ScoreDecision for every candidate so all five languages are always scored. Supplemental isolated /tmp mutant checks (not the repo suite): the every-framework-for-every-language mutant failed this test at the offset/total assertion, but a global-once mutant that scores all framework_items a single time passed the QA-002 test and all 17 tests in the copied test_decide_stack.py, test_mcp_decide_stack.py and test_decider.py files. A subset-language probe (python language scoring returns Noul) showed correct code excludes django from framework calls and result, while the global-once mutant includes django for the unscored python language.
- References:
  - tests/test_decide_stack.py:67
  - tests/test_decide_stack.py:84
  - tests/test_decide_stack.py:21
  - src/harpia/engine/use_cases/decide_stack.py:174
  - .harpia/tasks/current.md:94
- Violated criterion: QA-002 required outcome (.harpia/tasks/current.md:94-96): recording-service assertion capturing per-language backend_framework score-candidate ids per segment, only that language's frameworks scored; and acceptance (.harpia/tasks/current.md:133-134) that each accepted finding is pinned by a focused test.
- Detail: The new recording assertion does distinguish the originally stated mutants: scoring every framework for every language repeats the flat sequence and fails the final offset assertion, and scoring a wrong language's framework changes segment content. It structurally cannot distinguish correct per-language scoring from scoring the full framework_items list once, because both produce the identical flat candidate sequence (spring-boot, aspnet-core-mvc, django, express, symfony, laravel) when the fake scores all languages and the real catalog orders frameworks grouped by language. The slicing at tests/test_decide_stack.py:84-89 assumes the expected boundaries instead of observing them, and score calls carry no language marker (the prompt at src/harpia/decider/sequential.py:123-126 names only the candidate). The subset probe proves the mutant is observably wrong rather than equivalent: with python unresolved, correct code scores and returns frameworks only for java, csharp, javascript and php, while the global-once mutant also scores and returns django. My mutant runs were supplemental checks in disposable /tmp copies and are not claimed as repo-suite evidence; the architect-recorded full suite was not rerun.
- Potential solution: Add a subset-language case to the decide test, mirroring the existing primary-database noul fake pattern at tests/test_decide_stack.py:150-168: return Noul for one language's score candidate (for example python) while other languages score, then assert that language's framework (django) is absent from both recorded backend_framework candidate ids and result.backend_frameworks, while a multi-framework segment such as php still records exactly symfony and laravel. Alternatively record an observable segment boundary in the fake. No production change is indicated.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 289.6650180045981
- Token usage: input: 2131; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.78; margin=0.67; probabilities: aligned=0.78, inconsistent=0.11, insufficient=0.1, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.78; margin=0.59; probabilities: conflict=0.02, outside=0.19, unclear=0.01, within=0.78
  - reachability: choice=evidence_missing; dominant_probability=0.52; margin=0.16; probabilities: evidence_missing=0.52, reachable=0.36, unclear=0.07, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.97, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.54; margin=0.27; probabilities: aligned=0.54, mismatch=0.27, missing=0.17, unclear=0.02

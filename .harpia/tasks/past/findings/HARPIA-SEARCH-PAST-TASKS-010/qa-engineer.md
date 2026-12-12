---
participant_id: qa-engineer
task_id: HARPIA-SEARCH-PAST-TASKS-010
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_dc037e2ed67d43fbb84b26efea080402
submission_sha256: d19d57bddef0f72cdec230be84c4801a4f392efc4cb8b694e0d8882c70c56612
findings:
- id: QA-010-001
  level: Low
  position: 0
  summary: Out-of-range relevance probabilities (e.g. 5.0, -0.5) are accepted and returned instead of degrading the decider lot
  cause: _evaluate_lot validates that probability values are numeric, non-bool, finite and that the mapping contains 'relevant', but never range-checks them to the probability domain 0..1 (src/harpia/engine/use_cases/search_past_tasks.py:198-203).
  impact: A malformed answer from a non-conforming or injected DecisionService silently drives tier-then-probability ordering and is reported to the caller as relevance_probability 5.0 / -0.5 (engine result and MCP payload) instead of the labeled decider_unavailable keyword fallback promised for malformed answers. Practical exposure through the shipped providers is bounded because the Ollaya and Jev clients already enforce 0..1 at parse time, which is why this is Low rather than higher.
  potential_solution: In _evaluate_lot, require every probability value (at minimum the 'relevant' value) to satisfy 0 <= float(value) <= 1, raising _DeciderUnavailable otherwise so the whole window falls back with decider_unavailable. Add >1 and <0 responders to the existing parametrized degradation tests in tests/test_search_past_tasks.py.
  references:
  - src/harpia/engine/use_cases/search_past_tasks.py:198
  - tests/test_search_past_tasks.py:854
  - src/harpia/decider/ollaya_client.py:85
  - src/harpia/decider/jev_client.py:357
  - .harpia/tasks/current.md:94
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA-010-002
  level: Informational
  position: 1
  summary: Shipped tests cannot distinguish whole-window multi-lot fallback or window-external keyword counts; current behavior is correct but the evidence is thinner than the criteria claim
  cause: The decider-failure parametrization uses two candidates in a single lot (tests/test_search_past_tasks.py:893-920), so a plausible per-lot fallback defect (keeping earlier lots' relevant results when a later lot fails) would pass. The 205-candidate window test asserts matched/evaluated/relevant/returned/truncated (tests/test_search_past_tasks.py:788-796) but never asserts keyword_match_counts, so counts computed only over the 200-candidate window would also pass.
  impact: 'No present behavior defect was observed: both distinctions were verified supplementally (probes P1 and P4 below). The risk is regression blindness: the two subtlest parts of the acceptance contract (whole-window degradation across lots, and counts exact over all matched files rather than only evaluated ones) are not locked in by the shipped tests that the architect''s suite evidence relies on.'
  potential_solution: 'Add a shipped test with at least 21-25 candidates whose fake decider fails on the second lot, asserting diagnostics decider_unavailable, relevant_count 0, keyword rank_mode and null relevance for the whole window. Assert keyword_match_counts == {''alpha'': 205} (or equivalent) in the existing evaluated-window test.'
  references:
  - tests/test_search_past_tasks.py:888
  - tests/test_search_past_tasks.py:772
  - src/harpia/engine/use_cases/search_past_tasks.py:259
  - src/harpia/tasks/past_search.py:274
  - .harpia/tasks/current.md:92
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-engineer
- Task: HARPIA-SEARCH-PAST-TASKS-010
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_dc037e2ed67d43fbb84b26efea080402
- Submission SHA-256: d19d57bddef0f72cdec230be84c4801a4f392efc4cb8b694e0d8882c70c56612

## Finding QA-010-001

- Level: Low
- Position: 0
- Summary: Out-of-range relevance probabilities (e.g. 5.0, -0.5) are accepted and returned instead of degrading the decider lot
- Cause: _evaluate_lot validates that probability values are numeric, non-bool, finite and that the mapping contains 'relevant', but never range-checks them to the probability domain 0..1 (src/harpia/engine/use_cases/search_past_tasks.py:198-203).
- Impact: A malformed answer from a non-conforming or injected DecisionService silently drives tier-then-probability ordering and is reported to the caller as relevance_probability 5.0 / -0.5 (engine result and MCP payload) instead of the labeled decider_unavailable keyword fallback promised for malformed answers. Practical exposure through the shipped providers is bounded because the Ollaya and Jev clients already enforce 0..1 at parse time, which is why this is Low rather than higher.
- Evidence: Supplemental QA probe P2 in /tmp/opencode/HARPIA-SEARCH-PAST-TASKS-010/qa-engineer/probe_qa.py (FixedClient returning relevant=5.0 for TASK-HI and -0.5 for TASK-NEG): engine diagnostics=() (no decider_unavailable), results ordered TASK-HI then TASK-NEG with relevance_probability [5.0, -0.5], and search_past_tasks_payload propagated [5.0, -0.5]. Shipped degradation tests cover non-finite and bool probabilities but no out-of-range case (tests/test_search_past_tasks.py:854-867 responder definitions, parametrized at 875-887). Code inspection: search_past_tasks.py:198-203 checks only isinstance/finite/'relevant' in probabilities. Upstream mitigation: src/harpia/decider/ollaya_client.py:85-91 and src/harpia/decider/jev_client.py:357-358 reject probabilities outside 0..1.
- References:
  - src/harpia/engine/use_cases/search_past_tasks.py:198
  - tests/test_search_past_tasks.py:854
  - src/harpia/decider/ollaya_client.py:85
  - src/harpia/decider/jev_client.py:357
  - .harpia/tasks/current.md:94
- Violated criterion: Acceptance criterion: provider-unavailable, failing, malformed, or incomplete decider answers degrade the whole window to deterministic keyword order with diagnostic decider_unavailable; answers are strictly validated (current.md Included and Acceptance sections). A probability outside 0..1 is malformed by definition.
- Detail: The engine treats the DecisionService result as a trust boundary everywhere else: exact key-set equality (line 188), valid choice membership (193), numeric non-bool finite values (199-202). The single missing check is the value domain. In probe P2 a two-candidate relevant answer set with probabilities {relevant: 5.0} and {relevant: -0.5} passed validation, produced diagnostics=(), mode=decider, and the nonsensical probabilities reached both SearchPastTasksHit.relevance_probability and the MCP payload verbatim, also determining which candidate ranked first within the same tier. Because the configured Ollaya/Jev clients reject such values during response parsing, the realistic production trigger is a future/alternate DecisionService implementation or a provider-response shape change that bypasses those parsers; the search use case is the last boundary that promises strict validation and labeled degradation, so the check belongs there for defense in depth, consistent with review_findings which filters values to 0..1 (search for the 0 <= value <= 1 condition in src/harpia/engine/use_cases/review_findings.py around line 312).
- Potential solution: In _evaluate_lot, require every probability value (at minimum the 'relevant' value) to satisfy 0 <= float(value) <= 1, raising _DeciderUnavailable otherwise so the whole window falls back with decider_unavailable. Add >1 and <0 responders to the existing parametrized degradation tests in tests/test_search_past_tasks.py.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 282.55473299941514
- Token usage: {"input": 2578, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.97, "margin": 0.95, "probabilities": {"aligned": 0.97, "inconsistent": 0.02, "insufficient": 0.01, "unclear": 0.0}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.96, "margin": 0.93, "probabilities": {"conflict": 0.01, "outside": 0.03, "unclear": 0.0, "within": 0.96}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.84, "margin": 0.77, "probabilities": {"evidence_missing": 0.07, "reachable": 0.84, "unclear": 0.02, "unreachable": 0.07}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.65, "margin": 0.33, "probabilities": {"defensive_only": 0.32, "overengineering": 0.01, "proportionate": 0.65, "scope_expansion": 0.02, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.98, "margin": 0.96, "probabilities": {"aligned": 0.98, "mismatch": 0.02, "missing": 0.0, "unclear": 0.0}}

## Finding QA-010-002

- Level: Informational
- Position: 1
- Summary: Shipped tests cannot distinguish whole-window multi-lot fallback or window-external keyword counts; current behavior is correct but the evidence is thinner than the criteria claim
- Cause: The decider-failure parametrization uses two candidates in a single lot (tests/test_search_past_tasks.py:893-920), so a plausible per-lot fallback defect (keeping earlier lots' relevant results when a later lot fails) would pass. The 205-candidate window test asserts matched/evaluated/relevant/returned/truncated (tests/test_search_past_tasks.py:788-796) but never asserts keyword_match_counts, so counts computed only over the 200-candidate window would also pass.
- Impact: No present behavior defect was observed: both distinctions were verified supplementally (probes P1 and P4 below). The risk is regression blindness: the two subtlest parts of the acceptance contract (whole-window degradation across lots, and counts exact over all matched files rather than only evaluated ones) are not locked in by the shipped tests that the architect's suite evidence relies on.
- Evidence: Supplemental probe P1 (/tmp/opencode/HARPIA-SEARCH-PAST-TASKS-010/qa-engineer/probe_qa.py): 25 candidates, fake decider raising on the second lot; result diagnostics=('decider_unavailable',), relevant_count=0, all 25 hits rank_mode=keyword with null relevance, deterministic order preserved, tree unchanged. Supplemental probe P4: 205 matched candidates; matched_count=205, evaluated_count=200, keyword_match_counts={'alpha': 205}, truncated_evaluated=True, offset 195 returned 5 with has_more=False. Shipped tests: tests/test_search_past_tasks.py:875-920 (single-lot two-candidate failures) and tests/test_search_past_tasks.py:772-804 (window test without a keyword_match_counts assertion).
- References:
  - tests/test_search_past_tasks.py:888
  - tests/test_search_past_tasks.py:772
  - src/harpia/engine/use_cases/search_past_tasks.py:259
  - src/harpia/tasks/past_search.py:274
  - .harpia/tasks/current.md:92
- Violated criterion: Evidence gap against the acceptance criteria requiring whole-window degradation on any decider failure (current.md Acceptance: malformed/incomplete answers degrade the whole window) and exact per-keyword matched counts on controlled trees; the shipped tests do not by themselves distinguish these behaviors from the plausible per-lot/window-scoped defects. Observed behavior itself satisfies both criteria per supplemental probes P1 and P4.
- Detail: The failing-decider tests are otherwise strong (eight responder shapes: exception, missing key, extra key, invalid choice, missing relevant probability, non-finite, bool, None response), but each runs with exactly two candidates, i.e. one lot of 20. The whole-window property only becomes observable when an early lot succeeds and a later lot fails: code at search_past_tasks.py:257-270 discards the merged dict on any exception, which probe P1 confirmed end-to-end (25 candidates, failure injected on lot index 1, 2 provider calls made, full keyword fallback). Likewise past_search.py:274-275 accumulates keyword_match_counts over every matched candidate before the 200-window slice in the use case (search_past_tasks.py:234); probe P4 confirmed the count is 205, but the shipped window test would still pass if counts were window-scoped to 200. Adding both assertions converts already-correct behavior into regression-proof evidence; no production change is required for this finding.
- Potential solution: Add a shipped test with at least 21-25 candidates whose fake decider fails on the second lot, asserting diagnostics decider_unavailable, relevant_count 0, keyword rank_mode and null relevance for the whole window. Assert keyword_match_counts == {'alpha': 205} (or equivalent) in the existing evaluated-window test.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 269.4129060037085
- Token usage: {"input": 2495, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.96, "margin": 0.94, "probabilities": {"aligned": 0.96, "inconsistent": 0.02, "insufficient": 0.02, "unclear": 0.0}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.93, "margin": 0.87, "probabilities": {"conflict": 0.01, "outside": 0.06, "unclear": 0.0, "within": 0.93}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.69, "margin": 0.44, "probabilities": {"evidence_missing": 0.25, "reachable": 0.69, "unclear": 0.03, "unreachable": 0.03}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.69, "margin": 0.47, "probabilities": {"defensive_only": 0.22, "overengineering": 0.01, "proportionate": 0.69, "scope_expansion": 0.08, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.94, "margin": 0.89, "probabilities": {"aligned": 0.94, "mismatch": 0.05, "missing": 0.01, "unclear": 0.0}}

---
participant_id: reviewer
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-005
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 879c4c2ba680265eaa2ba0ced26f1b0f79ca88f9ba0364afc2588b75c220dc00
findings:
- id: test-seam-migrations-exceed-recorded-scope
  level: Low
  position: 0
  summary: Monkeypatch-seam migrations extend beyond the recorded deviation set and the per-file test scope annotations
  cause: Moving _decision_service/_dispatch_decision into runtime.py and translator helpers into their owning modules invalidated test seams patched via server.*; five test files needed retargeting, but the architect gate recorded only the three files outside the permitted set, while two permitted files annotated '(translator import targets only)' also received monkeypatch-target changes.
  impact: 'The recorded deviation list understates the change surface: a reader of the task would believe test_mcp_review_findings.py and test_mcp_search_past_tasks.py changed only translator import targets. No behavioral impact: assertions are unchanged and every retarget restores the original fake''s effectiveness.'
  potential_solution: Amend the recorded deviation entry in the task to itemize all five affected test files and both change classes (import-target retargets and monkeypatch-seam retargets), and either extend the acceptance criterion's carve-out to name monkeypatch seam targets explicitly or record an explicit architect/operator acceptance of that reading. No code change is required.
  references:
  - tests/test_mcp_review_findings.py:491
  - tests/test_mcp_search_past_tasks.py:458
  - tests/test_mcp_decide_stack.py:177
  - tests/test_migration_chain.py:117
  - tests/test_mcp_resume_findings.py:123
  - .harpia/tasks/current.md:284
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: server-compat-bindings-beyond-composition-root
  level: Low
  position: 1
  summary: server.py retains dispatcher/runtime/_decision_service/_dispatch_decision compat bindings beyond 'composition root only', and _decision_service is now a dead re-export seam with changed patch semantics
  cause: Untouched tests across the suite patch dispatch seams through server.* (module-object attribute patches on server.dispatcher and server.runtime, plus one direct call of mcp_server._dispatch_decision); moving the seams to runtime.py would otherwise break them, so the composition root keeps four re-exports in __all__ instead of retargeting a dozen untouched test files.
  impact: server.py is not strictly the enumerated 'composition root only' surface. A future test patching server._decision_service would silently have no effect on dispatch (runtime._dispatch_decision resolves _decision_service from runtime's globals), while patching server.dispatcher or server.runtime remains effective through shared module objects. No current test does the former, so there is no live defect today.
  potential_solution: Either narrow the compat surface to the seams actually consumed by untouched tests (dispatcher, runtime, _dispatch_decision) and drop _decision_service from __all__, documenting that patches of _decision_service must target harpia.adapters.mcp.runtime; or keep all four and record the changed patch semantics next to the binding. A cleaner alternative - dropping the bindings entirely and retargeting untouched test seams - belongs to a follow-up card since those test files are outside this task's perimeter.
  references:
  - src/harpia/adapters/mcp/server.py:16
  - src/harpia/adapters/mcp/server.py:23
  - src/harpia/adapters/mcp/runtime.py:75
  - src/harpia/adapters/mcp/runtime.py:86
  - tests/test_mcp_decision_cache.py:99
  - .harpia/tasks/current.md:289
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-005
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 879c4c2ba680265eaa2ba0ced26f1b0f79ca88f9ba0364afc2588b75c220dc00

## Finding Low — test-seam-migrations-exceed-recorded-scope

- Level: Low
- Position: 0
- Summary: Monkeypatch-seam migrations extend beyond the recorded deviation set and the per-file test scope annotations
- Cause: Moving _decision_service/_dispatch_decision into runtime.py and translator helpers into their owning modules invalidated test seams patched via server.*; five test files needed retargeting, but the architect gate recorded only the three files outside the permitted set, while two permitted files annotated '(translator import targets only)' also received monkeypatch-target changes.
- Impact: The recorded deviation list understates the change surface: a reader of the task would believe test_mcp_review_findings.py and test_mcp_search_past_tasks.py changed only translator import targets. No behavioral impact: assertions are unchanged and every retarget restores the original fake's effectiveness.
- Evidence: Per-file git diffs show only import lines and monkeypatch target lines changed, with zero assertion edits. tests/test_mcp_review_findings.py:491 and tests/test_mcp_search_past_tasks.py:458,508,532,566 retarget server._decision_service -> mcp_runtime._decision_service; tests/test_mcp_decide_stack.py:177-178 retargets result_payload -> status_catalog; tests/test_migration_chain.py:117 retargets _decision_service; tests/test_mcp_resume_findings.py:123 retargets the schema constant to findings_schemas. All retargets were necessary: patching server._decision_service would now silently no-op because runtime._dispatch_decision resolves _decision_service from runtime's globals (src/harpia/adapters/mcp/runtime.py:86-87).
- References:
  - tests/test_mcp_review_findings.py:491
  - tests/test_mcp_search_past_tasks.py:458
  - tests/test_mcp_decide_stack.py:177
  - tests/test_migration_chain.py:117
  - tests/test_mcp_resume_findings.py:123
  - .harpia/tasks/current.md:284
- Violated criterion: Perimeter/acceptance criterion 'No files outside adapters/mcp/** and the listed focused MCP tests changed, except test import targets above': monkeypatch seam targets are not 'import targets', and the permitted-files annotation '(translator import targets only)' for tests/test_mcp_review_findings.py and tests/test_mcp_search_past_tasks.py is exceeded.
- Detail: The refactor's structural moves (definitions relocated to runtime.py and domain modules) necessarily broke test seams that patched names through the server module namespace. Inspecting every test diff confirms the migrations are uniform in kind: import retargets and monkeypatch target retargets only, no assertion, fixture, or behavioral change. The architect gate recorded this deviation class but itemized only the three files outside the originally listed permitted set (tests/test_mcp_decide_stack.py, tests/test_mcp_resume_findings.py, tests/test_migration_chain.py). In fact the same seam-migration class also touched two files inside the permitted set whose scope annotation was '(translator import targets only)': tests/test_mcp_review_findings.py (one _decision_service monkeypatch retarget plus _REVIEW_FINDINGS_OUTPUT_SCHEMA import retarget) and tests/test_mcp_search_past_tasks.py (four _decision_service monkeypatch retargets plus schema/translator import retargets). Judged severity honestly: the changes themselves are forced, behavior-preserving, and the least invasive way to keep the tests honest (the alternative — leaving them patched against now-dead seams — would make them silently stop faking the decider); the deviation is therefore one of record accuracy and of a narrow literal reading of the acceptance criterion, not of test integrity. That is why it is Low rather than Medium: no criterion's protected behavior is at risk, but the whitelisted-scope record is demonstrably incomplete.
- Potential solution: Amend the recorded deviation entry in the task to itemize all five affected test files and both change classes (import-target retargets and monkeypatch-seam retargets), and either extend the acceptance criterion's carve-out to name monkeypatch seam targets explicitly or record an explicit architect/operator acceptance of that reading. No code change is required.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 633.5123260005275
- Token usage: input: 2588; output: 270
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.78; margin=0.63; probabilities: aligned=0.78, inconsistent=0.06, insufficient=0.15, unclear=0.01
  - scope_relation: choice=conflict; dominant_probability=0.63; margin=0.34; probabilities: conflict=0.63, outside=0.07, unclear=0.01, within=0.29
  - reachability: choice=reachable; dominant_probability=0.55; margin=0.22; probabilities: evidence_missing=0.33, reachable=0.55, unclear=0.06, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.81; probabilities: defensive_only=0.05, overengineering=0.0, proportionate=0.88, scope_expansion=0.07, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.8; margin=0.62; probabilities: aligned=0.8, mismatch=0.18, missing=0.01, unclear=0.01

## Finding Low — server-compat-bindings-beyond-composition-root

- Level: Low
- Position: 1
- Summary: server.py retains dispatcher/runtime/_decision_service/_dispatch_decision compat bindings beyond 'composition root only', and _decision_service is now a dead re-export seam with changed patch semantics
- Cause: Untouched tests across the suite patch dispatch seams through server.* (module-object attribute patches on server.dispatcher and server.runtime, plus one direct call of mcp_server._dispatch_decision); moving the seams to runtime.py would otherwise break them, so the composition root keeps four re-exports in __all__ instead of retargeting a dozen untouched test files.
- Impact: server.py is not strictly the enumerated 'composition root only' surface. A future test patching server._decision_service would silently have no effect on dispatch (runtime._dispatch_decision resolves _decision_service from runtime's globals), while patching server.dispatcher or server.runtime remains effective through shared module objects. No current test does the former, so there is no live defect today.
- Evidence: src/harpia/adapters/mcp/server.py:16 imports _decision_service/_dispatch_decision/mcp from .runtime and src/harpia/adapters/mcp/server.py:23-30 exports _decision_service, _dispatch_decision, dispatcher, runtime in __all__; dispatcher and runtime are otherwise unused by server code (imports at server.py:10-11 exist only for the re-export). Implementations live at src/harpia/adapters/mcp/runtime.py:75-87. A repo-wide grep of tests shows ~40 seam usages via server.dispatcher (module-object patches, still effective), one direct call mcp_server._dispatch_decision at tests/test_mcp_decision_cache.py:99-100 (same function object, still effective), and zero remaining references to server._decision_service. The five tests that previously patched server._decision_service were migrated to mcp_runtime._decision_service (finding at position 0).
- References:
  - src/harpia/adapters/mcp/server.py:16
  - src/harpia/adapters/mcp/server.py:23
  - src/harpia/adapters/mcp/runtime.py:75
  - src/harpia/adapters/mcp/runtime.py:86
  - tests/test_mcp_decision_cache.py:99
  - .harpia/tasks/current.md:289
- Violated criterion: Objective and target layout: 'server.py: composition root only - mcp instance from runtime, deterministic register_* calls in exact inventory order, and main()' (the four compat bindings exceed that enumeration); also the architect gate record's justification that untouched tests 'patch those seams via server.*' holds for dispatcher/runtime/_dispatch_decision but not for _decision_service, which no test patches.
- Detail: The schema and translator re-exports mandated for removal are indeed gone (verified: no stale adapters.mcp.translator/schemas references anywhere). The four retained bindings are not schema/translator re-exports, but they do exceed the 'composition root only' enumeration in the task's target layout. Judged severity honestly: retaining them is the smaller deviation versus editing 12+ untouched, out-of-perimeter test files, the bindings preserve every live seam consumer (verified individually: module-object patches on server.dispatcher and server.runtime remain effective because they mutate shared module objects, and the direct mcp_server._dispatch_decision call still reaches runtime's implementation), and the architect recorded the deviation explicitly. Two wrinkles keep this from being purely informational: (1) the record's stated reason is partly inaccurate - _decision_service is retained but no untouched test patches it, so that binding is dead weight; (2) it is a latent trap, because patching server._decision_service used to fake the decider for all tools (HEAD: _dispatch_decision resolved _decision_service via server's globals) and now silently does nothing, a semantic change invisible to readers of __all__. Low severity: no current behavior or test is wrong, but the scope deviation is real and the trap is concrete for future test authors.
- Potential solution: Either narrow the compat surface to the seams actually consumed by untouched tests (dispatcher, runtime, _dispatch_decision) and drop _decision_service from __all__, documenting that patches of _decision_service must target harpia.adapters.mcp.runtime; or keep all four and record the changed patch semantics next to the binding. A cleaner alternative - dropping the bindings entirely and retargeting untouched test seams - belongs to a follow-up card since those test files are outside this task's perimeter.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 398.384963999888
- Token usage: input: 2584; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.85; margin=0.73; probabilities: aligned=0.85, inconsistent=0.12, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.57; margin=0.25; probabilities: conflict=0.32, outside=0.11, unclear=0.0, within=0.57
  - reachability: choice=reachable; dominant_probability=0.74; margin=0.62; probabilities: evidence_missing=0.12, reachable=0.74, unclear=0.06, unreachable=0.08
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.9; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.94, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.47; margin=0.03; probabilities: aligned=0.47, mismatch=0.44, missing=0.06, unclear=0.03

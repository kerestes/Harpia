---
participant_id: qa-regression-reviewer
task_id: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 4a87c503a30a7943c64d457d91afd612b8ffad0ce17e4571753108a9316bb956
findings:
- id: QA-REG-CORR-001
  level: High
  position: 0
  summary: Public downstream regression evidence remains skipped
  cause: The correction removed the card-005 skip markers from test_init.py but left directly affected live resolver, stack/binding, and diagnostics tests skipped; the new System One tests invoke the shared helper directly with monkeypatched set_system_one rather than exercising init and dev setup through their public use-case boundaries.
  impact: The reported 356-pass focused perimeter and 1803-pass full suite do not establish the acceptance behavior for strict project-harness precedence across reviewer resolution, skill binding, and diagnostics, nor do they prove that both init and dev setup actually delegate the two System One branches and persist the intended result. A regression in a flow caller can pass while the helper tests remain green.
  potential_solution: Restore or replace the directly affected skipped tests with isolated public use-case/MCP tests using real schema-v2 project metadata and synthetic global configuration. Exercise init and dev_setup once for each System One branch, assert no-reask after a persisted decision, assert local model prompting with empty global preferences, and run reviewer resolution, bind_skills, implement_stack, and diagnostics with a project harness different from global state.
  references:
  - .harpia/tasks/current.md:103-115
  - .harpia/tasks/current.md:148-167
  - .harpia/tasks/current.md:242-254
  - tests/test_init.py:767-794
  - tests/test_init.py:1436-1458
  - tests/test_reviewer_model_resolution.py:193-274
  - tests/test_skill_binding_mcp.py:89-100
  - tests/test_diagnostics.py:54-60
  - tests/test_agent_routing_phase3.py:219-221
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA-REG-CORR-002
  level: Medium
  position: 1
  summary: System One interaction-factory failures still leak raw exception text
  cause: configure_undecided_system_one invokes interaction.system_one_interaction() outside the sanitizing try/except that wraps set_system_one.
  impact: A failing interaction factory can expose arbitrary exception text or paths and bypass the bounded System One diagnostic contract, causing init/dev setup to surface an implementation exception instead of the declared sanitized failure.
  potential_solution: Include interaction-factory creation in the same bounded exception mapping as set_system_one, with explicit EOF/StopIteration/KeyboardInterrupt cancellation wording and a fixed non-cancellation failure message. Add a synthetic factory-failure test through both affected flow boundaries and assert the raw path is absent.
  references:
  - src/harpia/engine/use_cases/harness_selection.py:141-151
  - src/harpia/engine/use_cases/harness_selection.py:152-175
  - tests/test_init.py:1461-1479
  - .harpia/tasks/current.md:159-160
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-REG-CORR-003
  level: Low
  position: 2
  summary: Shared harness selection still aborts on invalid adapter answers
  cause: select_registered_harness catches ValueError and TypeError from choose_harness and immediately raises HarnessSelectionError instead of retrying; only the Typer-specific _choose_harness helper loops.
  impact: A non-Typer interaction implementing the typed init/dev setup boundary can lose the entire flow after one invalid answer, contrary to the retry contract. The terminal CLI path is improved, but the shared boundary remains non-repeatable for other adapters and custom interactions.
  potential_solution: Define the retry ownership explicitly and enforce it at the shared boundary or require a typed non-throwing answer protocol. If the selector owns retries, loop on invalid answer/ValueError with a bounded actionable message and reserve EOF/StopIteration for cancellation; add a custom interaction regression that returns a valid registered harness after one invalid answer.
  references:
  - src/harpia/engine/use_cases/harness_selection.py:82-103
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:26-44
  - tests/test_init.py:1482-1500
  - .harpia/tasks/current.md:157-158
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 4a87c503a30a7943c64d457d91afd612b8ffad0ce17e4571753108a9316bb956

## Finding High — QA-REG-CORR-001

- Level: High
- Position: 0
- Summary: Public downstream regression evidence remains skipped
- Cause: The correction removed the card-005 skip markers from test_init.py but left directly affected live resolver, stack/binding, and diagnostics tests skipped; the new System One tests invoke the shared helper directly with monkeypatched set_system_one rather than exercising init and dev setup through their public use-case boundaries.
- Impact: The reported 356-pass focused perimeter and 1803-pass full suite do not establish the acceptance behavior for strict project-harness precedence across reviewer resolution, skill binding, and diagnostics, nor do they prove that both init and dev setup actually delegate the two System One branches and persist the intended result. A regression in a flow caller can pass while the helper tests remain green.
- Evidence: I inspected the frozen diff and task evidence. The architect recorded 356 passed/50 skipped for the corrective perimeter and 1803 passed/71 skipped for the full suite. `grep` still finds 51 `No global harness` skip markers under tests/, including 15 in tests/test_reviewer_model_resolution.py, 15 in tests/test_skill_binding_mcp.py, 16 in tests/test_diagnostics.py, and the directly affected stack/binding test at tests/test_agent_routing_phase3.py:219-221. The new System One test calls configure_undecided_system_one directly and monkeypatches set_system_one (tests/test_init.py:1436-1458); no init or dev_setup public-flow test asserts both branches. The empty-global init test uses a stub whose choose_agents returns [] and only asserts the final artifact state (tests/test_init.py:767-794), so it would also pass if the prompt were omitted.
- References:
  - .harpia/tasks/current.md:103-115
  - .harpia/tasks/current.md:148-167
  - .harpia/tasks/current.md:242-254
  - tests/test_init.py:767-794
  - tests/test_init.py:1436-1458
  - tests/test_reviewer_model_resolution.py:193-274
  - tests/test_skill_binding_mcp.py:89-100
  - tests/test_diagnostics.py:54-60
  - tests/test_agent_routing_phase3.py:219-221
- Violated criterion: Focused tests directly cover project-harness precedence and both System One branches through the affected flows; relevant previously skipped card-005 tests are restored or replaced; and existing behavior outside the accepted finding scope remains intact.
- Detail: The implementation changes the downstream consumers, but the focused perimeter does not include the skipped resolver/skill-binding/diagnostics integration cases and the remaining full-suite skips are not equivalent evidence. In particular, test_init.py:1436-1458 proves only that the helper constructs a request with the factory-less interaction and chooses none; it cannot fail if initialize_project or dev_setup stops calling the helper. Similarly, test_init.py:767-794 proves an empty model list in the resulting project but not that interactive init collected a local answer, because the test double silently returns an empty list. The skipped live tests are precisely the public downstream paths changed by this correction. The pass counts therefore overstate correction completeness for these acceptance criteria.
- Potential solution: Restore or replace the directly affected skipped tests with isolated public use-case/MCP tests using real schema-v2 project metadata and synthetic global configuration. Exercise init and dev_setup once for each System One branch, assert no-reask after a persisted decision, assert local model prompting with empty global preferences, and run reviewer resolution, bind_skills, implement_stack, and diagnostics with a project harness different from global state.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 189.7524810010509
- Token usage: input: 2162; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.87; margin=0.79; probabilities: aligned=0.87, inconsistent=0.04, insufficient=0.08, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=evidence_missing; dominant_probability=0.55; margin=0.3; probabilities: evidence_missing=0.55, reachable=0.17, unclear=0.03, unreachable=0.25
  - solution_proportionality: choice=proportionate; dominant_probability=0.8; margin=0.61; probabilities: defensive_only=0.0, overengineering=0.01, proportionate=0.8, scope_expansion=0.19, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Medium — QA-REG-CORR-002

- Level: Medium
- Position: 1
- Summary: System One interaction-factory failures still leak raw exception text
- Cause: configure_undecided_system_one invokes interaction.system_one_interaction() outside the sanitizing try/except that wraps set_system_one.
- Impact: A failing interaction factory can expose arbitrary exception text or paths and bypass the bounded System One diagnostic contract, causing init/dev setup to surface an implementation exception instead of the declared sanitized failure.
- Evidence: I ran the permitted task-specific isolated probe `uv run python /tmp/opencode/HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001/qa_systemone_factory_probe.py`; it printed `OSError: /secret/factory-path`. The synthetic config had provider=undecided, confirm_system_one returned True, and system_one_interaction raised OSError('/secret/factory-path'). The existing sanitization test only monkeypatches set_system_one to fail (tests/test_init.py:1461-1479), so it does not cover this factory boundary.
- References:
  - src/harpia/engine/use_cases/harness_selection.py:141-151
  - src/harpia/engine/use_cases/harness_selection.py:152-175
  - tests/test_init.py:1461-1479
  - .harpia/tasks/current.md:159-160
- Violated criterion: Unexpected System One errors do not expose raw exception text and cancellation is reported distinctly.
- Detail: The factory lookup and call occur before the try beginning at line 152. Therefore OSError, ValueError, or cancellation raised while constructing the delegated SystemOneInteraction escapes configure_undecided_system_one without conversion to HarnessSelectionError. initialize_project and dev_setup only translate HarnessSelectionError at their delegation boundary, so this path can reach the adapter as an unbounded exception. The corrected test proves sanitization only after the factory has returned and set_system_one itself raises.
- Potential solution: Include interaction-factory creation in the same bounded exception mapping as set_system_one, with explicit EOF/StopIteration/KeyboardInterrupt cancellation wording and a fixed non-cancellation failure message. Add a synthetic factory-failure test through both affected flow boundaries and assert the raw path is absent.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 174.26657699979842
- Token usage: input: 1838; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.65; probabilities: evidence_missing=0.16, reachable=0.81, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0

## Finding Low — QA-REG-CORR-003

- Level: Low
- Position: 2
- Summary: Shared harness selection still aborts on invalid adapter answers
- Cause: select_registered_harness catches ValueError and TypeError from choose_harness and immediately raises HarnessSelectionError instead of retrying; only the Typer-specific _choose_harness helper loops.
- Impact: A non-Typer interaction implementing the typed init/dev setup boundary can lose the entire flow after one invalid answer, contrary to the retry contract. The terminal CLI path is improved, but the shared boundary remains non-repeatable for other adapters and custom interactions.
- Evidence: I ran the permitted isolated probe `uv run python /tmp/opencode/HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001/qa_probe.py`; it printed `calls=1; error=Invalid harness selection; choose one of the registered harnesses. No project files were written.` The interaction raised ValueError once and would have returned a valid registered harness on its second call, demonstrating no retry. The focused test covers only TerminalInitInteraction.choose_harness (tests/test_init.py:1482-1500), not the shared selector's invalid-answer path.
- References:
  - src/harpia/engine/use_cases/harness_selection.py:82-103
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:26-44
  - tests/test_init.py:1482-1500
  - .harpia/tasks/current.md:157-158
- Violated criterion: Invalid harness answers retry without discarding the flow; cancellation remains distinct from invalid input.
- Detail: The shared selector has a single choose call. EOF and StopIteration are distinguished as cancellation, but ValueError and TypeError are converted into a terminal invalid-selection error. This means the correction relies on every adapter implementing its own retry loop, while the typed interaction boundary still accepts an implementation that reports invalid input by raising. The terminal helper's green retry test does not prove the engine boundary will retry or preserve prior flow state.
- Potential solution: Define the retry ownership explicitly and enforce it at the shared boundary or require a typed non-throwing answer protocol. If the selector owns retries, loop on invalid answer/ValueError with a bounded actionable message and reserve EOF/StopIteration for cancellation; add a custom interaction regression that returns a valid registered harness after one invalid answer.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 175.38463500022772
- Token usage: input: 1826; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.72; probabilities: evidence_missing=0.12, reachable=0.84, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

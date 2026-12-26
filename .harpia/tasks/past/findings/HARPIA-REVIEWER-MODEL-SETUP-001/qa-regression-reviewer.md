---
participant_id: qa-regression-reviewer
task_id: HARPIA-REVIEWER-MODEL-SETUP-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: ed53b4657767d0f9081418955a5aafc97aab16152f70d573097880a0911eb90a
findings:
- id: QA-001
  level: Medium
  position: 0
  summary: Repeating interactive developer setup with empty model answers replaces existing local reviewer selections
  cause: The repeat setup displays existing local selections only as information, passes global preferences to the shared initial-setup prompts, and persists their empty selection rather than retaining the existing declarations.
  impact: A successful repeat setup can discard both previously chosen local reviewer models and change subsequent live reviewer assignments to global models or harness defaults, contrary to repeatability and preservation of existing command behavior.
  potential_solution: Preserve existing local choices by default on repeat setup, and offer an explicit way to clear them and use global fallback; add a second-run assertion over persisted project configuration and live resolution.
  references:
  - tests/test_reviewer_model_lifecycle.py:165
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:71
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:315
  - src/harpia/engine/use_cases/dev_setup.py:584
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-REVIEWER-MODEL-SETUP-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: ed53b4657767d0f9081418955a5aafc97aab16152f70d573097880a0911eb90a

## Finding Medium — QA-001

- Level: Medium
- Position: 0
- Summary: Repeating interactive developer setup with empty model answers replaces existing local reviewer selections
- Cause: The repeat setup displays existing local selections only as information, passes global preferences to the shared initial-setup prompts, and persists their empty selection rather than retaining the existing declarations.
- Impact: A successful repeat setup can discard both previously chosen local reviewer models and change subsequent live reviewer assignments to global models or harness defaults, contrary to repeatability and preservation of existing command behavior.
- Evidence: The regression test first runs setup with old-one/old-two and reruns with two empty inputs, then explicitly asserts the resulting output resolves both slots to global and not the previous models. The presenter documents that empty responses select global preferences; the engine passes these responses on as selected_agents.
- References:
  - tests/test_reviewer_model_lifecycle.py:165
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:71
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:315
  - src/harpia/engine/use_cases/dev_setup.py:584
- Violated criterion: Preserve existing command semantics; fresh isolated project regressions must cover repeated behavior and changes after setup.
- Detail: After a successful setup specifying two local overrides, a second interactive setup with blank inputs resolves to installation global preferences rather than leaving the selected project overrides intact. The existing test codifies the changed behavior instead of detecting this loss; when there are no installation preferences, both reviewers fall back to harness defaults. Unlike the previous suggestion flow, no separate confirmation to discard prior project-local choices is required. The prompt does explain blank fallback, so this is not an undisclosed prompt meaning, but it is a destructive change to the repeated setup behavior and preservation of configured assignments.
- Potential solution: Preserve existing local choices by default on repeat setup, and offer an explicit way to clear them and use global fallback; add a second-run assertion over persisted project configuration and live resolution.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 1163.7288709971472
- Token usage: input: 1694; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.89; probabilities: conflict=0.05, outside=0.01, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.87; margin=0.76; probabilities: evidence_missing=0.11, reachable=0.87, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.87; probabilities: aligned=0.93, mismatch=0.06, missing=0.01, unclear=0.0

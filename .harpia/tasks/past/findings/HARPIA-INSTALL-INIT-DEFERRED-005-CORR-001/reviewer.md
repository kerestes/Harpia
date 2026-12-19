---
participant_id: reviewer
task_id: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: b92495e171883426db669dcba28bbdcd464835e910db0ec88b610575048f219d
findings:
- id: REVIEWER-CORR-005-001
  level: Medium
  position: 0
  summary: Focused evidence still omits required dev-setup model validation and downstream harness-precedence paths
  cause: The corrective tests add terminal retry coverage only through TerminalInitInteraction and add helper/System One/dev-setup safety checks, but they do not exercise invalid project-local model input through TerminalDevSetupInteraction or assert that downstream consumers choose the persisted project harness when global state differs.
  impact: The implementation may currently handle these cases through shared code, but the explicit corrective acceptance criterion is not proven for both init and dev setup, and project-harness precedence in implement_stack, bind_skills, and reviewer resolution remains vulnerable to regression without a failing oracle.
  potential_solution: Add a focused dev-setup CLI/interaction test that feeds an invalid model identifier followed by a valid one and asserts the actionable retry output, and add downstream consumer tests with conflicting global/project harness values that assert the persisted project harness is used. Restore or replace only directly relevant skipped card-005 tests where they cover these same contracts.
  references:
  - tests/test_init.py:1482-1500
  - tests/test_dev_setup.py:1711-1771
  - tests/test_init.py:1430
  - .harpia/tasks/current.md:148-156
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: b92495e171883426db669dcba28bbdcd464835e910db0ec88b610575048f219d

## Finding Medium — REVIEWER-CORR-005-001

- Level: Medium
- Position: 0
- Summary: Focused evidence still omits required dev-setup model validation and downstream harness-precedence paths
- Cause: The corrective tests add terminal retry coverage only through TerminalInitInteraction and add helper/System One/dev-setup safety checks, but they do not exercise invalid project-local model input through TerminalDevSetupInteraction or assert that downstream consumers choose the persisted project harness when global state differs.
- Impact: The implementation may currently handle these cases through shared code, but the explicit corrective acceptance criterion is not proven for both init and dev setup, and project-harness precedence in implement_stack, bind_skills, and reviewer resolution remains vulnerable to regression without a failing oracle.
- Evidence: Repository inspection finds the invalid harness/model retry test only in tests/test_init.py, where it drives TerminalInitInteraction (tests/test_init.py:1482-1500). tests/test_dev_setup.py contains no invalid model input/retry case; its model-related test at lines 1711-1742 checks rendered preferences, and the injected _DevSetupInteraction at lines 1745-1771 returns declarations directly rather than exercising terminal validation. The only direct use of selected_project_harness in the corrective test changes is the one-element assertion in tests/test_init.py:1430; no focused test sets a global harness different from project metadata and observes implement_stack, bind_skills, or reviewer resolution. The task explicitly requires focused tests for invalid model input in init and dev setup and project-harness precedence (current.md:148-156), while the recorded perimeter still reports 50 skips.
- References:
  - tests/test_init.py:1482-1500
  - tests/test_dev_setup.py:1711-1771
  - tests/test_init.py:1430
  - .harpia/tasks/current.md:148-156
- Violated criterion: Acceptance criteria require focused tests for project-harness selection/precedence and project-local model collection with invalid input and bounded retry/actionable output for both init and dev setup.
- Detail: This is an evidence-quality deviation, not a claim that the shared implementation is demonstrably wrong. The terminal implementation uses the shared _choose_project_model helper, so the init test gives some indirect confidence, and the dev-setup production path calls the same interaction surface. However, the criterion says the evidence must cover both entrypoints, and no test invokes TerminalDevSetupInteraction.choose_agents with an invalid first answer followed by a valid answer. Likewise, selected_project_harness now supplies the downstream consumers, but the corrective tests do not create the contract's important conflict case (a persisted project harness versus a different global harness) and observe each downstream path. The full-suite and focused-perimeter pass therefore cannot distinguish these missing cases from a regression in the dev-setup adapter or downstream precedence wiring.
- Potential solution: Add a focused dev-setup CLI/interaction test that feeds an invalid model identifier followed by a valid one and asserts the actionable retry output, and add downstream consumer tests with conflicting global/project harness values that assert the persisted project harness is used. Restore or replace only directly relevant skipped card-005 tests where they cover these same contracts.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 219.88860199780902
- Token usage: input: 2065; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.78; margin=0.57; probabilities: aligned=0.78, inconsistent=0.01, insufficient=0.21, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=evidence_missing; dominant_probability=0.84; margin=0.7; probabilities: evidence_missing=0.84, reachable=0.14, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.88; probabilities: aligned=0.93, mismatch=0.02, missing=0.05, unclear=0.0

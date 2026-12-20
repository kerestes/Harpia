---
participant_id: security-reviewer
task_id: HARPIA-INSTALL-INIT-DEFERRED-005
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: f1a79a13df9448388c185c840fba14d080193eb07fabb8cfa9952f0a6c09b636
findings:
- id: SEC-INIT-DEV-001
  level: Low
  position: 0
  summary: Non-check developer setup can bypass undecided System One
  cause: 'The developer-setup use case only calls configure_undecided_system_one when both request.check is false and request.interaction is non-null. A normal non-check DevSetupRequest with no interaction therefore selects a registered harness and continues to planning and writes without enforcing the undecided-provider decision. Init does not have this bypass: it delegates unconditionally after harness selection.'
  impact: An internal/programmatic caller (or a future adapter that omits its interaction) can materialize the Harpia contributor profile and project metadata while the installation-wide System One remains undecided. This violates the intended configuration gate and leaves a project in a state that appears prepared even though its shared decision provider was never configured or explicitly declined.
  potential_solution: For every non-check developer-setup request, require an interaction and call configure_undecided_system_one after harness selection; if interaction is absent, fail with a bounded DeveloperSetupError before metadata planning or writes. Keep the current skip only for check previews (especially check+JSON), and add a focused regression asserting that an undecided config plus interaction=None in non-check mode fails without creating project files.
  references:
  - src/harpia/engine/use_cases/dev_setup.py:481-497
  - src/harpia/engine/use_cases/harness_selection.py:126-160
  - src/harpia/engine/use_cases/initialize_project.py:458-469
  - .harpia/tasks/current.md:159-161
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-INSTALL-INIT-DEFERRED-005
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: f1a79a13df9448388c185c840fba14d080193eb07fabb8cfa9952f0a6c09b636

## Finding Low — SEC-INIT-DEV-001

- Level: Low
- Position: 0
- Summary: Non-check developer setup can bypass undecided System One
- Cause: The developer-setup use case only calls configure_undecided_system_one when both request.check is false and request.interaction is non-null. A normal non-check DevSetupRequest with no interaction therefore selects a registered harness and continues to planning and writes without enforcing the undecided-provider decision. Init does not have this bypass: it delegates unconditionally after harness selection.
- Impact: An internal/programmatic caller (or a future adapter that omits its interaction) can materialize the Harpia contributor profile and project metadata while the installation-wide System One remains undecided. This violates the intended configuration gate and leaves a project in a state that appears prepared even though its shared decision provider was never configured or explicitly declined.
- Evidence: I executed a supplemental isolated check using a temporary Harpia checkout under /tmp/opencode/HARPIA-INSTALL-INIT-DEFERRED-005, a validated global config with provider undecided and one registered OpenCode harness, and DevSetupRequest(project_root=root, interaction=None, check=False). The call returned DevSetupResult and created root/.harpia/project.yml; no System One interaction or delegation was possible. This was not a repository-suite rerun and did not modify the repository.
- References:
  - src/harpia/engine/use_cases/dev_setup.py:481-497
  - src/harpia/engine/use_cases/harness_selection.py:126-160
  - src/harpia/engine/use_cases/initialize_project.py:458-469
  - .harpia/tasks/current.md:159-161
- Violated criterion: When System One is undecided, both flows offer the decision, delegate both branches to the shared System One use case, and do not ask again after a configured or explicit none state.
- Detail: The JSON check path is intentionally write-free and is correctly excluded from the System One mutation, but the condition is broader than that exception: every non-check call with interaction=None skips the delegation and proceeds. The typed request explicitly permits interaction=None, and dev_setup is an engine entrypoint, so this is a reachable contract path even though the current terminal CLI supplies TerminalDevSetupInteraction for ordinary non-check invocations. The observed write demonstrates that the omission is not merely a missing prompt; it permits all normal materialization and coordination writes.
- Potential solution: For every non-check developer-setup request, require an interaction and call configure_undecided_system_one after harness selection; if interaction is absent, fail with a bounded DeveloperSetupError before metadata planning or writes. Keep the current skip only for check previews (especially check+JSON), and add a focused regression asserting that an undecided config plus interaction=None in non-check mode fails without creating project files.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 235.2824879999389
- Token usage: input: 2027; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.83; margin=0.71; probabilities: aligned=0.83, inconsistent=0.04, insufficient=0.12, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.93; margin=0.89; probabilities: evidence_missing=0.04, reachable=0.93, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.89; margin=0.84; probabilities: defensive_only=0.05, overengineering=0.01, proportionate=0.89, scope_expansion=0.05, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

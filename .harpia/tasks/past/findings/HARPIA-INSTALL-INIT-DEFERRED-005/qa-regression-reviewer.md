---
participant_id: qa-regression-reviewer
task_id: HARPIA-INSTALL-INIT-DEFERRED-005
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 2ac7b30482326c27f0322342e664c19879be31367e67774e81c136a20f7c714c
findings:
- id: QA-REG-005-001
  level: Medium
  position: 0
  summary: Non-interactive dev setup can persist a project while System One remains undecided
  cause: The developer-setup use case only calls configure_undecided_system_one when both check is false and an interaction object is present; a normal non-check request with interaction=None therefore skips the required System One decision.
  impact: A caller using the typed developer-setup boundary can receive a successful materialized checkout even though the required System One branch was never offered or resolved. This leaves global configuration in provider=undecided and makes subsequent behavior depend on an incomplete setup, contrary to the shared init/dev setup contract.
  potential_solution: For a non-check dev setup with provider=undecided and no interaction, fail before metadata planning or writes with a bounded 'interactive System One configuration required' error, matching init. If non-interactive check mode must remain supported, keep it write-free and expose an explicit pending/undecided diagnostic rather than treating the setup as successful.
  references:
  - src/harpia/engine/use_cases/dev_setup.py:486-497
  - src/harpia/engine/requests.py:100-109
  - .harpia/tasks/current.md:159-161
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-INSTALL-INIT-DEFERRED-005
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 2ac7b30482326c27f0322342e664c19879be31367e67774e81c136a20f7c714c

## Finding Medium — QA-REG-005-001

- Level: Medium
- Position: 0
- Summary: Non-interactive dev setup can persist a project while System One remains undecided
- Cause: The developer-setup use case only calls configure_undecided_system_one when both check is false and an interaction object is present; a normal non-check request with interaction=None therefore skips the required System One decision.
- Impact: A caller using the typed developer-setup boundary can receive a successful materialized checkout even though the required System One branch was never offered or resolved. This leaves global configuration in provider=undecided and makes subsequent behavior depend on an incomplete setup, contrary to the shared init/dev setup contract.
- Evidence: I ran a custom isolated QA script with a synthetic Harpia checkout and a GlobalConfig containing one registered OpenCode harness and provider=undecided: `uv run python /tmp/opencode/HARPIA-INSTALL-INIT-DEFERRED-005/check_dev_undecided.py` returned `CUSTOM PASS: non-interactive dev setup wrote project while System One remained undecided`. The script asserted that `.harpia/project.yml` was created and the decider provider was still undecided. This was a task-specific custom check, not a repository-suite result.
- References:
  - src/harpia/engine/use_cases/dev_setup.py:486-497
  - src/harpia/engine/requests.py:100-109
  - .harpia/tasks/current.md:159-161
- Violated criterion: When System One is undecided, both flows offer the decision, delegate both branches to the shared System One use case, and do not ask again after a configured or explicit none state.
- Detail: The request contract makes interaction optional, but the normal dev_setup path treats a missing interaction as a valid execution mode. At lines 491-493, configure_undecided_system_one is guarded by `not request.check and request.interaction is not None`; the function then continues to planning and writes. The CLI's JSON check intentionally supplies no interaction, but the same omission is also accepted for a non-check engine request, where project files are written. There is no bounded failure or pending diagnostic for that case. The corresponding init flow does not silently continue: it invokes configure_undecided_system_one unconditionally after harness selection, so its _MissingInteraction fails instead. This asymmetry makes the shared init/dev setup behavior non-equivalent.
- Potential solution: For a non-check dev setup with provider=undecided and no interaction, fail before metadata planning or writes with a bounded 'interactive System One configuration required' error, matching init. If non-interactive check mode must remain supported, keep it write-free and expose an explicit pending/undecided diagnostic rather than treating the setup as successful.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 215.84638300009829
- Token usage: input: 2063; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.77; margin=0.58; probabilities: aligned=0.77, inconsistent=0.03, insufficient=0.19, unclear=0.01
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.61; probabilities: evidence_missing=0.18, reachable=0.79, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

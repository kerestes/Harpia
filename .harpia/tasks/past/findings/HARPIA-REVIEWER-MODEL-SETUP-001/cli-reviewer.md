---
participant_id: cli-reviewer
task_id: HARPIA-REVIEWER-MODEL-SETUP-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 08d82ce59d2fd539d72d977ac497155362ac319fd03752488722cc2be4e17b76
findings:
- id: CLI-REVIEWER-001
  level: Medium
  position: 0
  summary: Repeating developer setup with default answers removes existing local reviewer models
  cause: The new terminal fallback path displays existing local selections as informational and treats two empty responses as a new empty local selection rather than retaining existing declarations.
  impact: A routine repeat of setup changes reviewer launch assignments to global preferences or harness defaults, losing the previous local selection without a distinct confirmation to clear it.
  potential_solution: Offer an explicit default-preserve-existing choice on repeat setup, with a separate clear/use-global choice, while retaining distinct model prompts and accurate summaries.
  references:
  - src/harpia/engine/use_cases/dev_setup.py:584
  - src/harpia/engine/use_cases/dev_setup.py:601
  - src/harpia/engine/use_cases/dev_setup.py:738
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:71
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:315
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-REVIEWER-MODEL-SETUP-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 08d82ce59d2fd539d72d977ac497155362ac319fd03752488722cc2be4e17b76

## Finding Medium — CLI-REVIEWER-001

- Level: Medium
- Position: 0
- Summary: Repeating developer setup with default answers removes existing local reviewer models
- Cause: The new terminal fallback path displays existing local selections as informational and treats two empty responses as a new empty local selection rather than retaining existing declarations.
- Impact: A routine repeat of setup changes reviewer launch assignments to global preferences or harness defaults, losing the previous local selection without a distinct confirmation to clear it.
- Evidence: dev_setup reads existing model declarations and passes them into choose_agents_with_fallback, which ignores them for selection; the shared prompts return an empty list on two empty answers. That list is passed to the regenerated project configuration. Before this change, the one-model flow retained the first suggestion and the two-model flow defaulted to accepting suggested models.
- References:
  - src/harpia/engine/use_cases/dev_setup.py:584
  - src/harpia/engine/use_cases/dev_setup.py:601
  - src/harpia/engine/use_cases/dev_setup.py:738
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:71
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:315
- Violated criterion: Preserve existing command semantics and repeated behavior for dev setup, while presenting actual assignment and global fallback.
- Detail: For a checkout already configured with project-local models A and B, run harpia dev setup and press Enter at both model prompts. The implementation labels A and B informational only, resolves the empty list against global preferences, and persists that empty list as the project's agents. Subsequent live reviewer resolution uses the global models, or none if there are none. Although the introductory text describes the empty-input fallback, this replaces the previous default-accept-existing behavior and changes persistent configuration during a routine repeat. The modified CLI tests exercise fresh global fallback but do not establish preservation of a prior local assignment on repeated interactive setup.
- Potential solution: Offer an explicit default-preserve-existing choice on repeat setup, with a separate clear/use-global choice, while retaining distinct model prompts and accurate summaries.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 1072.8444299966213
- Token usage: input: 1726; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.86; margin=0.76; probabilities: aligned=0.86, inconsistent=0.03, insufficient=0.1, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.92; margin=0.85; probabilities: conflict=0.07, outside=0.01, unclear=0.0, within=0.92
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.63; probabilities: evidence_missing=0.16, reachable=0.79, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.89; probabilities: defensive_only=0.0, overengineering=0.01, proportionate=0.94, scope_expansion=0.05, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.9; margin=0.81; probabilities: aligned=0.9, mismatch=0.09, missing=0.01, unclear=0.0

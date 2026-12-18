---
participant_id: cli-reviewer
task_id: HARPIA-SYSTEMONE-SET-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 5dd21ac13a5588b272cee43d8f4aae9c361ca2821339a6f822c14ad628c253be
findings:
- id: CLI-CORR-001
  level: Medium
  position: 0
  summary: Explicit Jev CLI selection still prompts on closed stdin despite a valid stored credential
  cause: The CLI always supplies TerminalSystemOneInteraction, so the use case's new interaction=None reuse branch is unreachable from the command and it asks whether to replace an existing credential.
  impact: Noninteractive scripts cannot configure an explicitly selected Jev model using a valid stored credential; they fail as cancelled before validation even though no replacement consent is needed.
  potential_solution: Provide a nonterminal CLI interaction strategy that reuses the existing credential for an explicit provider/model without asking the optional replacement question, while keeping missing input and any actual replacement confirmation explicit; add a CLI-boundary test with closed stdin and synthetic collaborators.
  references:
  - src/harpia/adapters/cli/commands/system_one.py:125
  - src/harpia/engine/use_cases/set_system_one.py:347
  - src/harpia/engine/use_cases/set_system_one.py:377
  - tests/test_system_one_set.py:432
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-SYSTEMONE-SET-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 5dd21ac13a5588b272cee43d8f4aae9c361ca2821339a6f822c14ad628c253be

## Finding Medium — CLI-CORR-001

- Level: Medium
- Position: 0
- Summary: Explicit Jev CLI selection still prompts on closed stdin despite a valid stored credential
- Cause: The CLI always supplies TerminalSystemOneInteraction, so the use case's new interaction=None reuse branch is unreachable from the command and it asks whether to replace an existing credential.
- Impact: Noninteractive scripts cannot configure an explicitly selected Jev model using a valid stored credential; they fail as cancelled before validation even though no replacement consent is needed.
- Evidence: A supplemental CliRunner probe invoked systemone set --provider jev --model jev:model with empty stdin, a synthetic stored credential and fake Jev client; the real CLI passed its interaction into the real _enroll_jev and exited 1 after the replacement prompt with the cancellation message. The focused reuse test passes interaction=None directly to the use case instead of exercising CLI routing.
- References:
  - src/harpia/adapters/cli/commands/system_one.py:125
  - src/harpia/engine/use_cases/set_system_one.py:347
  - src/harpia/engine/use_cases/set_system_one.py:377
  - tests/test_system_one_set.py:432
- Violated criterion: Jev explicit provider+model with existing valid credential is usable through a nonterminal interaction contract as allowed by approved authorization semantics; truly missing required confirmation fails explicitly.
- Detail: The correction implements reuse only if interaction is None. The terminal adapter unconditionally constructs an interaction, including when stdin is closed, so _enroll_jev instead enters the interactive path and calls confirm before any discovery or liveness. The synthetic probe replaced dispatch with a wrapper calling the actual enrollment function using a fake store/client; it demonstrates the CLI-to-enrollment routing and prompt but is not a full provider integration test. Explicit replacement must still require consent; no silent replacement is proposed.
- Potential solution: Provide a nonterminal CLI interaction strategy that reuses the existing credential for an explicit provider/model without asking the optional replacement question, while keeping missing input and any actual replacement confirmation explicit; add a CLI-boundary test with closed stdin and synthetic collaborators.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 173.18627599888714
- Token usage: input: 1716; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.84; margin=0.75; probabilities: aligned=0.84, inconsistent=0.07, insufficient=0.09, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.01, outside=0.0, unclear=0.0, within=0.99
  - reachability: choice=unreachable; dominant_probability=0.67; margin=0.42; probabilities: evidence_missing=0.06, reachable=0.25, unclear=0.02, unreachable=0.67
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0

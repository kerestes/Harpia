---
participant_id: cli-reviewer
task_id: HARPIA-INSTALL-INIT-DEFERRED-005
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 89ba4f4f62f22651dcb59111ea6f09c9f03c45893f7de7a02687ad449ca2fb50
findings:
- id: CLI-INIT-LOCAL-MODEL-VALIDATION-001
  level: Medium
  position: 0
  summary: Interactive project-local model input is not surfaced as a bounded CLI validation error.
  cause: Both terminal interaction implementations construct AgentModelDeclaration directly from raw typer.prompt text. Init does not catch the resulting Pydantic ValueError at its command boundary, while developer setup collapses it to a generic cancellation/invalid message.
  impact: A user entering a model identifier containing whitespace during init receives a Rich/Pydantic traceback instead of a retryable correction, and the developer-setup path does not say what was wrong or how to correct it. Both commands fail before project writes, but the interactive contract is not actionable and init exposes implementation details.
  potential_solution: Centralize terminal project-model parsing/validation in a small interaction helper that catches AgentModelDeclaration validation failures, explains that model identifiers must be non-empty and contain no whitespace, and retries the prompt (including second-model prompts). Alternatively, catch the validation error at the init use-case/CLI boundary and map it to a bounded diagnostic, while making developer setup retain the specific correction instead of the generic cancellation text.
  references:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:317-343
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:52-76
  - src/harpia/adapters/cli/commands/project_lifecycle/init.py:27-35
  - src/harpia/engine/use_cases/dev_setup.py:571-583
  - src/harpia/config/project_config.py:109-121
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-INSTALL-INIT-DEFERRED-005
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 89ba4f4f62f22651dcb59111ea6f09c9f03c45893f7de7a02687ad449ca2fb50

## Finding Medium — CLI-INIT-LOCAL-MODEL-VALIDATION-001

- Level: Medium
- Position: 0
- Summary: Interactive project-local model input is not surfaced as a bounded CLI validation error.
- Cause: Both terminal interaction implementations construct AgentModelDeclaration directly from raw typer.prompt text. Init does not catch the resulting Pydantic ValueError at its command boundary, while developer setup collapses it to a generic cancellation/invalid message.
- Impact: A user entering a model identifier containing whitespace during init receives a Rich/Pydantic traceback instead of a retryable correction, and the developer-setup path does not say what was wrong or how to correct it. Both commands fail before project writes, but the interactive contract is not actionable and init exposes implementation details.
- Evidence: Supplemental isolated CLI run: from a synthetic init target with one registered OpenCode harness and no global model preferences, `harpia init` was supplied `bad model` at `Project agent model`. It exited 1 without project writes, but stderr ended with a Rich traceback and `ValidationError: 1 validation error for AgentModelDeclaration` / `model identifiers must not contain whitespace`. The corresponding synthetic `harpia dev setup` run exited 1 without writes and only emitted `Developer setup failed: Project-local model selection was cancelled or invalid.`; it did not identify the invalid value or the permitted format.
- References:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:317-343
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:52-76
  - src/harpia/adapters/cli/commands/project_lifecycle/init.py:27-35
  - src/harpia/engine/use_cases/dev_setup.py:571-583
  - src/harpia/config/project_config.py:109-121
- Violated criterion: CLI focus: input handling and error messages must surface invalid input with an actionable correction rather than an unhandled traceback or a generic cancellation message; this affects the active task's interactive project-local model-selection acceptance criterion.
- Detail: The new always-collect-local-model path makes raw terminal model text reachable even when global model preferences are empty. In `TerminalInitInteraction.choose_agents`, the prompted value is passed directly to `AgentModelDeclaration`; a value such as `bad model` raises Pydantic validation outside `initialize_project`'s `InitializationError` handling, so the top-level init command prints an implementation traceback. `TerminalDevSetupInteraction.choose_agents` has the same direct construction, but `dev_setup` catches the resulting ValueError and replaces it with `Project-local model selection was cancelled or invalid.`, which is still not an actionable diagnostic naming the format (non-empty, no whitespace) or asking the user to retry. The no-write behavior is good, but it does not compensate for the broken interactive error contract.
- Potential solution: Centralize terminal project-model parsing/validation in a small interaction helper that catches AgentModelDeclaration validation failures, explains that model identifiers must be non-empty and contain no whitespace, and retries the prompt (including second-model prompts). Alternatively, catch the validation error at the init use-case/CLI boundary and map it to a bounded diagnostic, while making developer setup retain the specific correction instead of the generic cancellation text.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 194.28529299875663
- Token usage: input: 2212; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.85; probabilities: aligned=0.91, inconsistent=0.02, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.94; probabilities: conflict=0.0, outside=0.03, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.86; margin=0.77; probabilities: evidence_missing=0.09, reachable=0.86, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.93; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.96, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.75; margin=0.62; probabilities: aligned=0.75, mismatch=0.13, missing=0.1, unclear=0.02

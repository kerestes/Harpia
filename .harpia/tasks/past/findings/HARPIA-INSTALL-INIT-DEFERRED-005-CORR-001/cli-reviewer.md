---
participant_id: cli-reviewer
task_id: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 28bd9ea2eb477a2572c4b1366b9a2fd3d3e30c727f1e3c3d3eb104d40657ca79
findings:
- id: CLI-CORR-001-SYSTEMONE-CANCEL
  level: Medium
  position: 0
  summary: System One cancellation via Click Abort is reported as setup failure.
  cause: configure_undecided_system_one catches EOFError, StopIteration, and KeyboardInterrupt as cancellation, but its broad Exception handlers classify click.exceptions.Abort from the Typer confirmation or onboarding prompts as a generic System One setup failure.
  impact: Ctrl-C during the undecided System One prompt or provider onboarding produces a failure diagnostic instead of a cancellation diagnostic in init/dev setup. This conflates operator cancellation with an operational error and prevents callers and scripts from distinguishing the two outcomes.
  potential_solution: Translate the adapter's Click cancellation to the engine's cancellation boundary (for example, catch click.Abort in the terminal interaction and raise the established cancellation exception, or add a shared adapter-neutral cancellation type), and handle that type before the generic Exception branch in configure_undecided_system_one. Preserve the fixed no-write cancellation diagnostic.
  references:
  - src/harpia/engine/use_cases/harness_selection.py:131-140
  - src/harpia/engine/use_cases/harness_selection.py:152-175
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:65-71
  - src/harpia/adapters/cli/commands/system_one.py:38-43
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-CORR-002-SYSTEMONE-FACTORY
  level: Medium
  position: 1
  summary: System One interaction-factory exceptions bypass sanitization.
  cause: configure_undecided_system_one invokes interaction.system_one_interaction() before the try block that sanitizes set_system_one failures. Exceptions raised by that factory are therefore propagated unchanged; the factory is also invoked for the explicit no/provider-none branch even though that branch does not need a provider interaction.
  impact: An unexpected factory error can expose raw implementation details such as filesystem paths or a traceback through init/dev setup, violating the bounded System One diagnostic contract. A factory failure can also make the explicit no branch fail even though provider none requires no interactive provider setup.
  potential_solution: Resolve the SystemOneInteraction only inside the protected error boundary and map factory failures to the same fixed sanitized failure message. For the explicit no branch, pass interaction=None (or otherwise avoid constructing the provider interaction) because provider='none' does not require prompts.
  references:
  - src/harpia/engine/use_cases/harness_selection.py:141-151
  - src/harpia/engine/use_cases/harness_selection.py:152-175
  - src/harpia/engine/requests.py:380-384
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
- Task: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 28bd9ea2eb477a2572c4b1366b9a2fd3d3e30c727f1e3c3d3eb104d40657ca79

## Finding Medium — CLI-CORR-001-SYSTEMONE-CANCEL

- Level: Medium
- Position: 0
- Summary: System One cancellation via Click Abort is reported as setup failure.
- Cause: configure_undecided_system_one catches EOFError, StopIteration, and KeyboardInterrupt as cancellation, but its broad Exception handlers classify click.exceptions.Abort from the Typer confirmation or onboarding prompts as a generic System One setup failure.
- Impact: Ctrl-C during the undecided System One prompt or provider onboarding produces a failure diagnostic instead of a cancellation diagnostic in init/dev setup. This conflates operator cancellation with an operational error and prevents callers and scripts from distinguishing the two outcomes.
- Evidence: Supplemental isolated check in /tmp/opencode/HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001/check_systemone_messages.py caused click.Abort both from the confirmation callback and from the delegated set_system_one boundary; both calls raised HarnessSelectionError with exactly 'System One setup failed; no project files were written.' rather than a cancellation message. The production terminal interactions use Typer/Click prompt functions.
- References:
  - src/harpia/engine/use_cases/harness_selection.py:131-140
  - src/harpia/engine/use_cases/harness_selection.py:152-175
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:65-71
  - src/harpia/adapters/cli/commands/system_one.py:38-43
- Violated criterion: Acceptance criterion: cancellation is reported distinctly; unexpected System One errors must be bounded and cancellation must not be reported as a generic setup failure.
- Detail: The correction distinguishes EOF/StopIteration/KeyboardInterrupt from unexpected exceptions, but Click's terminal cancellation signal is click.exceptions.Abort. TerminalInitInteraction.confirm_system_one and TerminalDevSetupInteraction.confirm_system_one call typer.confirm directly, and TerminalSystemOneInteraction uses typer.prompt/typer.confirm directly. A Ctrl-C therefore enters the broad Exception branch in configure_undecided_system_one and is converted to the same fixed failure text as an actual provider failure. The no-write suffix is useful, but the category is wrong and does not satisfy the requested cancellation-versus-invalid/failure contract.
- Potential solution: Translate the adapter's Click cancellation to the engine's cancellation boundary (for example, catch click.Abort in the terminal interaction and raise the established cancellation exception, or add a shared adapter-neutral cancellation type), and handle that type before the generic Exception branch in configure_undecided_system_one. Preserve the fixed no-write cancellation diagnostic.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 246.48844499824918
- Token usage: input: 1929; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.86; margin=0.75; probabilities: evidence_missing=0.11, reachable=0.86, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Medium — CLI-CORR-002-SYSTEMONE-FACTORY

- Level: Medium
- Position: 1
- Summary: System One interaction-factory exceptions bypass sanitization.
- Cause: configure_undecided_system_one invokes interaction.system_one_interaction() before the try block that sanitizes set_system_one failures. Exceptions raised by that factory are therefore propagated unchanged; the factory is also invoked for the explicit no/provider-none branch even though that branch does not need a provider interaction.
- Impact: An unexpected factory error can expose raw implementation details such as filesystem paths or a traceback through init/dev setup, violating the bounded System One diagnostic contract. A factory failure can also make the explicit no branch fail even though provider none requires no interactive provider setup.
- Evidence: Supplemental isolated check in /tmp/opencode/HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001/check_cli_gate.py supplied an interaction whose system_one_interaction() raised OSError('/secret/path'); configure_undecided_system_one propagated OSError with '/secret/path' unchanged. The call occurs before the function's sanitized set_system_one try/except.
- References:
  - src/harpia/engine/use_cases/harness_selection.py:141-151
  - src/harpia/engine/use_cases/harness_selection.py:152-175
  - src/harpia/engine/requests.py:380-384
- Violated criterion: Acceptance criterion: unexpected System One errors do not expose raw exception text; the explicit no branch must remain a safe delegated path.
- Detail: The implementation correctly replaces exceptions raised by set_system_one with 'System One setup failed; no project files were written.', but the preceding factory resolution is outside that protection. Any unexpected exception from the factory, including an import or adapter construction failure, escapes as its original exception. Since the factory is resolved before provider is passed to set_system_one, it is unnecessarily evaluated even when configure is false and the request will use provider='none'.
- Potential solution: Resolve the SystemOneInteraction only inside the protected error boundary and map factory failures to the same fixed sanitized failure message. For the explicit no branch, pass interaction=None (or otherwise avoid constructing the provider interaction) because provider='none' does not require prompts.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 200.5198160004511
- Token usage: input: 1773; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.72; margin=0.48; probabilities: evidence_missing=0.24, reachable=0.72, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.99, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0

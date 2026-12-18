---
participant_id: cli-reviewer
task_id: HARPIA-SYSTEMONE-SET-002
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: b5a896afddc4d0d9305808e45d5cfc3f81d5263238df26b580bbd0b8c5d31cbc
findings:
- id: CLI-002-001
  level: Medium
  position: 0
  summary: Invalid flag combinations exit 1, not the documented usage-error exit 2
  cause: Syntactic combination and empty-model validation live in the engine use case and raise SystemOneError, which the CLI maps to exit 1, while only the provider enum is validated at the CLI layer with BadParameter (exit 2).
  impact: Scripts cannot distinguish caller usage errors from operational/provider failures on this command, contradicting the exit-code contract stated in its own help; automation that retries on exit 1 may retry deterministically invalid invocations.
  potential_solution: Validate argv-known combinations (and blank --model) in the CLI layer or map a typed usage-error category to typer.Exit(2)/BadParameter before dispatch, keep operational failures at 1, and add focused CliRunner tests asserting exit_code == 2 for none+model, none+credential, ollaya+credential, and empty model while preserving exit 1 for provider/config failures.
  references:
  - src/harpia/adapters/cli/commands/system_one.py:51
  - src/harpia/adapters/cli/commands/system_one.py:103
  - src/harpia/adapters/cli/commands/system_one.py:120
  - src/harpia/engine/use_cases/set_system_one.py:751
  - tests/test_system_one_set.py:646
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-002-002
  level: Medium
  position: 1
  summary: Closed-stdin full interactive flow reports a generic failure instead of cancellation/interaction-required
  cause: The full-interactive provider selection calls install.onboarding.select_provider directly on the terminal interaction (set_system_one.py:1070-1071), bypassing the _choose/_guarded wrappers used by every other prompt, so prompt EOF/Abort exceptions from TerminalSystemOneInteraction.choose propagate unconverted to the CLI generic Exception handler.
  impact: Automation running `harpia systemone set` with stdin closed or piped-empty (the exact no-interaction case the task requires to fail explicitly) receives exit 1 with 'Unable to update System One configuration.', indistinguishable from an operational failure and contradicting the designed cancelled/interaction-required diagnostics; operators cannot tell whether to supply a terminal or investigate the provider.
  potential_solution: Route the initial provider selection through _choose/_guarded (or catch Abort/EOFError around select_provider in the use case and raise the _CANCELLED/interaction-required SystemOneError), and add a CLI test invoking `systemone set` with empty stdin asserting exit 1, the cancellation/interaction message on stderr, and unchanged config bytes.
  references:
  - src/harpia/engine/use_cases/set_system_one.py:1069
  - src/harpia/engine/use_cases/set_system_one.py:194
  - src/harpia/adapters/cli/commands/system_one.py:23
  - src/harpia/adapters/cli/commands/system_one.py:125
  - tests/test_system_one_set.py:599
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-002-003
  level: Medium
  position: 2
  summary: Undecided-state hint still tells users the now-delivered systemone set command is unavailable
  cause: UNDECIDED_HINT in global_config.py:25-28 states 'the planned harpia systemone set command is not yet available'; this task delivers that command but global_config.py is outside the task whitelist, so the hint was deliberately left stale (recorded in the task's architect inspection).
  impact: Users in exactly the undecided state the hint addresses are told the remedy does not exist by `models show`, `status`, and `doctor` output, undermining discoverability of the delivered command and misdirecting operators/scripts that parse the hint.
  potential_solution: Amend the hint (via an approved follow-up touching global_config.py and its consumers/tests) to direct undecided users to `harpia systemone set` (interactive) or the explicit --provider/--model forms, and update any tests asserting the old 'not yet available' wording.
  references:
  - src/harpia/config/global_config.py:25
  - src/harpia/engine/use_cases/model_configuration.py:112
  - src/harpia/engine/use_cases/diagnostics.py:195
  - .harpia/tasks/current.md:90
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage:
    - possibly_excessive
    alerts:
    - SOLUTION_SCOPE_EXPANSION
    diagnostics:
    - review_context_unavailable
- id: CLI-002-004
  level: Low
  position: 3
  summary: Repeated conflicting --provider flags silently last-win and write configuration
  cause: Typer/Click single-value options keep the last occurrence; the command neither declares nor documents repeat semantics, and no validation rejects multiple differing --provider (or --model) occurrences.
  impact: A script or shell mildly misassembling arguments (e.g. appending `--provider none` after `--provider ollaya --model ...`) silently executes a different, potentially destructive global change instead of receiving a clear conflicting-combination error.
  potential_solution: Either reject repeated --provider/--model occurrences (e.g. detect duplicates pre-dispatch or use a callback) with a usage error naming the flag, or explicitly document last-value-wins in --help; add a focused test pinning whichever behavior is chosen.
  references:
  - src/harpia/adapters/cli/commands/system_one.py:64
  - src/harpia/adapters/cli/commands/system_one.py:103
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-002-005
  level: Low
  position: 4
  summary: Selection and provider errors do not name the offending input or the valid range, and a single invalid selection aborts the flow
  cause: TerminalSystemOneInteraction.choose raises a bare SystemOneError('Invalid selection') on the first non-numeric/out-of-range answer without echoing the input or the 1..N range and without retrying; the CLI provider check likewise raises BadParameter without quoting the rejected value.
  impact: Interactive users who mistype once lose the whole onboarding flow and must restart, and neither error tells them what was rejected or what to enter instead; piped/automation input errors are equally opaque.
  potential_solution: Include the rejected answer and valid range in the selection error (e.g. "Invalid selection '99'; choose 1-3") and/or loop the terminal prompt on invalid input until valid input, EOF, or abort; quote the rejected provider value in the BadParameter message; add CliRunner tests for invalid-then-valid input.
  references:
  - src/harpia/adapters/cli/commands/system_one.py:28
  - src/harpia/adapters/cli/commands/system_one.py:103
  - src/harpia/engine/use_cases/set_system_one.py:199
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
- Task: HARPIA-SYSTEMONE-SET-002
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: b5a896afddc4d0d9305808e45d5cfc3f81d5263238df26b580bbd0b8c5d31cbc

## Finding Medium — CLI-002-001

- Level: Medium
- Position: 0
- Summary: Invalid flag combinations exit 1, not the documented usage-error exit 2
- Cause: Syntactic combination and empty-model validation live in the engine use case and raise SystemOneError, which the CLI maps to exit 1, while only the provider enum is validated at the CLI layer with BadParameter (exit 2).
- Impact: Scripts cannot distinguish caller usage errors from operational/provider failures on this command, contradicting the exit-code contract stated in its own help; automation that retries on exit 1 may retry deterministically invalid invocations.
- Evidence: Supplemental isolated CliRunner probes (synthetic config under /tmp/opencode): `systemone set --provider bogus` exited 2, but `--provider none --model x:y`, `--provider none --credential`, `--provider ollaya --credential`, and `--model ''` all exited 1 with the engine message. Help at system_one.py:51-58 and set_systemone docstring lines 96-102 promise 'Exit 0 on success, 1 on failure, 2 for invalid usage.' Focused test tests/test_system_one_set.py:649 asserts only `bad.exit_code != 0`, masking the distinction.
- References:
  - src/harpia/adapters/cli/commands/system_one.py:51
  - src/harpia/adapters/cli/commands/system_one.py:103
  - src/harpia/adapters/cli/commands/system_one.py:120
  - src/harpia/engine/use_cases/set_system_one.py:751
  - tests/test_system_one_set.py:646
- Violated criterion: Task Commands and behavior / Acceptance criteria: invalid combinations fail as specified, and the CLI help exit-code contract (0 success, 1 failure, 2 invalid usage) must match observable behavior so scripts can distinguish usage from operational failure.
- Detail: The pure argv-known invalid combinations (provider=none with --model or --credential; provider=ollaya with --credential) and the blank --model value are usage errors knowable before any provider contact, yet they surface through the same SystemOneError->Exit(1) path as transport failures. The provider-value check at CLI line 103-104 does produce exit 2 via typer.BadParameter, proving the intended split exists but is applied inconsistently within one command. Config-dependent rejections (e.g. --credential alone when the active provider is not Jev, --model alone for none/undecided) arguably remain operational exit 1; the finding is scoped to the argv-known cases and to the documented contract.
- Potential solution: Validate argv-known combinations (and blank --model) in the CLI layer or map a typed usage-error category to typer.Exit(2)/BadParameter before dispatch, keep operational failures at 1, and add focused CliRunner tests asserting exit_code == 2 for none+model, none+credential, ollaya+credential, and empty model while preserving exit 1 for provider/config failures.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 191.56245699923602
- Token usage: input: 1997; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.02, outside=0.01, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.89; margin=0.82; probabilities: evidence_missing=0.07, reachable=0.89, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.89; margin=0.81; probabilities: aligned=0.89, mismatch=0.08, missing=0.02, unclear=0.01

## Finding Medium — CLI-002-002

- Level: Medium
- Position: 1
- Summary: Closed-stdin full interactive flow reports a generic failure instead of cancellation/interaction-required
- Cause: The full-interactive provider selection calls install.onboarding.select_provider directly on the terminal interaction (set_system_one.py:1070-1071), bypassing the _choose/_guarded wrappers used by every other prompt, so prompt EOF/Abort exceptions from TerminalSystemOneInteraction.choose propagate unconverted to the CLI generic Exception handler.
- Impact: Automation running `harpia systemone set` with stdin closed or piped-empty (the exact no-interaction case the task requires to fail explicitly) receives exit 1 with 'Unable to update System One configuration.', indistinguishable from an operational failure and contradicting the designed cancelled/interaction-required diagnostics; operators cannot tell whether to supply a terminal or investigate the provider.
- Evidence: Supplemental isolated CliRunner probe: invoking `systemone set` with input='' printed the provider menu and prompt to stdout, then exit 1 with stderr 'Unable to update System One configuration.' (the generic handler at system_one.py:131-133), not the cancelled message at lines 125-130 nor the interaction-required message. Contrast: other prompts route through _guarded (set_system_one.py:185-211) converting EOFError/KeyboardInterrupt/OSError to the _CANCELLED SystemOneError. No focused test covers the CLI full-interactive EOF path; test_missing_interaction_fails_without_writes (tests/test_system_one_set.py:599) covers only interaction=None at the use-case layer.
- References:
  - src/harpia/engine/use_cases/set_system_one.py:1069
  - src/harpia/engine/use_cases/set_system_one.py:194
  - src/harpia/adapters/cli/commands/system_one.py:23
  - src/harpia/adapters/cli/commands/system_one.py:125
  - tests/test_system_one_set.py:599
- Violated criterion: Task criterion: 'Missing required interaction with no terminal/interaction fails explicitly, no default selection' and 'Cancellation ... do not persist configuration'; the non-interactive automation contract requires deterministic, correctly diagnosed failure with stdin closed/piped.
- Detail: No configuration was written in the probe (failure is safe), so this is a diagnostic/exit-contract defect, not a data-loss defect. The first prompt of the full flow is the only prompt not funnelled through _guarded/_choose: set_system_one.py:1071 passes the raw interaction to select_provider, whereas collaborator prompts (lines 461-468) and Jev/Ollaya selections use _choose/_confirm/_text wrappers. A standalone probe confirmed Terminal.choose raises click Abort on EOF input; whatever exact exception type reaches the top-level handler in the full app, the observable result is the generic message, meaning the Abort/EOF-specific handlers at system_one.py:125-130 are not reached for this path. Real-terminal Ctrl-C at the first prompt is likewise at risk of the generic diagnostic.
- Potential solution: Route the initial provider selection through _choose/_guarded (or catch Abort/EOFError around select_provider in the use case and raise the _CANCELLED/interaction-required SystemOneError), and add a CLI test invoking `systemone set` with empty stdin asserting exit 1, the cancellation/interaction message on stderr, and unchanged config bytes.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 174.32610700052464
- Token usage: input: 2140; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.03, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.87; margin=0.78; probabilities: evidence_missing=0.09, reachable=0.87, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Medium — CLI-002-003

- Level: Medium
- Position: 2
- Summary: Undecided-state hint still tells users the now-delivered systemone set command is unavailable
- Cause: UNDECIDED_HINT in global_config.py:25-28 states 'the planned harpia systemone set command is not yet available'; this task delivers that command but global_config.py is outside the task whitelist, so the hint was deliberately left stale (recorded in the task's architect inspection).
- Impact: Users in exactly the undecided state the hint addresses are told the remedy does not exist by `models show`, `status`, and `doctor` output, undermining discoverability of the delivered command and misdirecting operators/scripts that parse the hint.
- Evidence: src/harpia/config/global_config.py:25-28 defines the hint verbatim; it is emitted by model_configuration.py:112 (models show) and diagnostics.py:195-196 (status/doctor informational finding). The task record (.harpia/tasks/current.md:87,90) explicitly notes this stale hint remains and 'is to be treated as an explicit limitation/finding, not silently corrected.' Supplemental probe confirmed the new command is registered and runnable (`harpia systemone set --help` exit 0; `--provider none` succeeded in the focused test), so the hint's claim is now false.
- References:
  - src/harpia/config/global_config.py:25
  - src/harpia/engine/use_cases/model_configuration.py:112
  - src/harpia/engine/use_cases/diagnostics.py:195
  - .harpia/tasks/current.md:90
- Violated criterion: Task acceptance: help/discoverability must present working examples and accurate remedies at every level; an undecided user must be directed to the now-available `harpia systemone set` remedy instead of being told it is unavailable.
- Detail: This does not make the command itself malfunction; it makes the guidance surface shipped with this task wrong for the undecided cohort. Because global_config.py was outside the implementer's whitelist, the correction belongs to a follow-up/whitelist amendment by the architect rather than an unilateral edit; severity is Medium because the affected users are precisely those who need the remedy and the text affirmatively denies its existence across three commands.
- Potential solution: Amend the hint (via an approved follow-up touching global_config.py and its consumers/tests) to direct undecided users to `harpia systemone set` (interactive) or the explicit --provider/--model forms, and update any tests asserting the old 'not yet available' wording.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: possibly_excessive
- Alerts:
  - SOLUTION_SCOPE_EXPANSION (solution_proportionality): The proposed solution may expand the task scope.
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 172.6229770010832
- Token usage: input: 1812; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.84; margin=0.76; probabilities: aligned=0.84, inconsistent=0.07, insufficient=0.08, unclear=0.01
  - scope_relation: choice=outside; dominant_probability=0.6; margin=0.29; probabilities: conflict=0.08, outside=0.6, unclear=0.01, within=0.31
  - reachability: choice=reachable; dominant_probability=0.64; margin=0.42; probabilities: evidence_missing=0.22, reachable=0.64, unclear=0.05, unreachable=0.09
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.81; margin=0.62; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.19, scope_expansion=0.81, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.45; margin=0.14; probabilities: aligned=0.45, mismatch=0.31, missing=0.2, unclear=0.04

## Finding Low — CLI-002-004

- Level: Low
- Position: 3
- Summary: Repeated conflicting --provider flags silently last-win and write configuration
- Cause: Typer/Click single-value options keep the last occurrence; the command neither declares nor documents repeat semantics, and no validation rejects multiple differing --provider (or --model) occurrences.
- Impact: A script or shell mildly misassembling arguments (e.g. appending `--provider none` after `--provider ollaya --model ...`) silently executes a different, potentially destructive global change instead of receiving a clear conflicting-combination error.
- Evidence: Supplemental isolated probe: `systemone set --provider ollaya --provider none` exited 0, printed 'System One configured: provider=none ...', and the synthetic global config's provider became none; the first --provider was silently discarded. Help (system_one.py:64-95) does not state that the last value wins.
- References:
  - src/harpia/adapters/cli/commands/system_one.py:64
  - src/harpia/adapters/cli/commands/system_one.py:103
- Violated criterion: CLI scripting contract for this task: conflicting flag combinations should be rejected with a clear message rather than silently resolved, and documented behavior should match what a script observes.
- Detail: Last-occurrence-wins is a common Click default and this may match other Harpia commands, so severity is Low; but for a command whose flags select mutually exclusive global providers and can immediately persist `provider: none`, silently discarding an earlier explicit provider is a footgun the task's 'invalid combinations fail' wording arguably covers. No repository test exercises repeated options.
- Potential solution: Either reject repeated --provider/--model occurrences (e.g. detect duplicates pre-dispatch or use a callback) with a usage error naming the flag, or explicitly document last-value-wins in --help; add a focused test pinning whichever behavior is chosen.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 180.10949600102322
- Token usage: input: 1648; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.91; probabilities: aligned=0.94, inconsistent=0.03, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.03, outside=0.01, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.87; margin=0.77; probabilities: evidence_missing=0.1, reachable=0.87, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.97, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, mismatch=0.03, missing=0.01, unclear=0.04

## Finding Low — CLI-002-005

- Level: Low
- Position: 4
- Summary: Selection and provider errors do not name the offending input or the valid range, and a single invalid selection aborts the flow
- Cause: TerminalSystemOneInteraction.choose raises a bare SystemOneError('Invalid selection') on the first non-numeric/out-of-range answer without echoing the input or the 1..N range and without retrying; the CLI provider check likewise raises BadParameter without quoting the rejected value.
- Impact: Interactive users who mistype once lose the whole onboarding flow and must restart, and neither error tells them what was rejected or what to enter instead; piped/automation input errors are equally opaque.
- Evidence: system_one.py:28-35: int parse failure and range failure both raise SystemOneError('Invalid selection') with no value/range interpolation and no re-prompt loop. Supplemental probes: input '99\n' and 'abc\n' at the provider menu each exited 1 with stderr 'Invalid selection'; `--provider bogus` exited 2 with 'Provider must be ollaya, jev, or none.' but did not quote 'bogus'. Existing init prompts in this codebase retry invalid answers (current_state.md describes retry behavior for init policy prompts), so the new command is less forgiving than sibling interactive commands.
- References:
  - src/harpia/adapters/cli/commands/system_one.py:28
  - src/harpia/adapters/cli/commands/system_one.py:103
  - src/harpia/engine/use_cases/set_system_one.py:199
- Violated criterion: CLI help/error contract: error messages should name the offending input and the correction, and interactive prompting should be robust for terminal users within the task's terminal-workflow scope.
- Detail: The failure is safe (no writes on invalid selection; use-case _choose re-validates membership at set_system_one.py:199-200), hence Low. The gap is purely diagnostic and ergonomic: the menu already displays numbered options (system_one.py:26-27), so naming the valid range and the rejected answer, and optionally re-prompting until a valid/EOF answer, would align this command with the repository's other interactive prompts.
- Potential solution: Include the rejected answer and valid range in the selection error (e.g. "Invalid selection '99'; choose 1-3") and/or loop the terminal prompt on invalid input until valid input, EOF, or abort; quote the rejected provider value in the BadParameter message; add CliRunner tests for invalid-then-valid input.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 190.1510360003158
- Token usage: input: 1824; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.88; probabilities: aligned=0.93, inconsistent=0.05, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.91; margin=0.83; probabilities: conflict=0.01, outside=0.08, unclear=0.0, within=0.91
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.66; probabilities: evidence_missing=0.14, reachable=0.8, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.9; margin=0.81; probabilities: defensive_only=0.0, overengineering=0.01, proportionate=0.9, scope_expansion=0.09, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.45; margin=0.18; probabilities: aligned=0.45, mismatch=0.27, missing=0.23, unclear=0.05

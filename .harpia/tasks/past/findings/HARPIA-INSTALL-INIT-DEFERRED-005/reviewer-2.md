---
participant_id: reviewer-2
task_id: HARPIA-INSTALL-INIT-DEFERRED-005
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 0d4d369f4d261b613aeebfea111fbf4975e49950412fb2663650da75acaf0df0
findings:
- id: REVIEWER2-005-001
  level: High
  position: 0
  summary: The delivery adds no focused regression or transition tests for any new behavior; the suite totals are identical to the pre-change gate, so no oracle distinguishes correct from wrong harness-selection, deferred-System-One, or project-local-model behavior.
  cause: 'The task''s Included scope item ''Add focused regression and transition tests for both entrypoints and downstream project consumers'' was not implemented: the only test change in the diff is two fixture strings in tests/test_agent_materialization.py. The new shared boundary (select_registered_harness, configure_undecided_system_one, selected_project_harness) is referenced nowhere in tests/, the InitInteraction test stub lacks choose_harness/confirm_system_one/system_one_interaction, tests/test_dev_setup.py injects a settings double without ''registered'' or ''decider'' that triggers the production legacy_test_config carve-out, and 28 skip markers reading ''No global harness; card 005 restores safety checks'' remain in tests/test_init.py although this task is card 005.'
  impact: Every acceptance criterion describing new behavior (prompt-only-among-registered, fail-before-writes with zero registered, informational non-registered reporting, both System One branches and the no-re-ask guarantee, model collection with empty global preferences, and dev setup --check --json ambiguity handling) can regress while the recorded suite still passes. The verification evidence cannot support those criteria.
  potential_solution: Add focused tests for select_registered_harness (one registered auto-selects; multiple prompts only among registered; zero fails before writes and reports detected/compatible), both configure_undecided_system_one branches plus the no-re-ask-after-decision guarantee, project-local model collection with empty global preferences for init and dev setup, dev setup --check --json ambiguity failure staying prompt-free and diagnostic, and downstream consumers honoring the project harness. Restore or transition the 28 skipped card-005 tests, and remove the test-double carve-outs (see REVIEWER2-005-002) so the suites exercise the production paths.
  references:
  - tests/test_init.py:163
  - tests/test_init.py:774
  - tests/test_dev_setup.py:21
  - src/harpia/engine/use_cases/dev_setup.py:570
  - .harpia/tasks/current.md:255
  - .harpia/tasks/current.md:289
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: REVIEWER2-005-002
  level: Medium
  position: 1
  summary: New production compatibility fallbacks key behavior off test-double shape and can let the removed global harness.name override the project's selected harness, contradicting the task's own migration scope and precedence contract.
  cause: harness_selection._status_values and selected_project_harness contain 'old injected test doubles' fallbacks that read global_config.harness.name when a settings object lacks a 'registered' attribute, and dev_setup computes legacy_test_config from the same shape check to skip the mandated model prompt. These accommodations keep pre-redesign doubles passing instead of migrating them.
  impact: 'For any GlobalConfig-like object without a ''registered'' attribute, implement_stack, bind_skills, and resolve_reviewer_models ignore the project''s persisted harness and use the global name (isolated probe: selected_project_harness([''OpenCode''], legacy_cfg) returns ''Codex''), silently reinstating the cross-project harness drift this task exists to remove; dev setup in the same condition skips the always-ask model collection and persists installation preferences as project declarations. Production HarnessSettings always carries ''registered'', so live reachability is not established; the practical impact today is that the precedence contract is unverified and can regress undetected (compounded by REVIEWER2-005-001).'
  potential_solution: Delete the legacy-name fallbacks in _status_values and selected_project_harness and the legacy_test_config branch in dev_setup, migrating the injected test doubles to settings objects with detected/compatible/registered lists; then assert in focused tests that the project's harness always wins over any global state and that the interactive model prompt fires for every non-check dev setup.
  references:
  - src/harpia/engine/use_cases/harness_selection.py:45
  - src/harpia/engine/use_cases/harness_selection.py:121
  - src/harpia/engine/use_cases/dev_setup.py:570
  - src/harpia/engine/use_cases/implement_stack.py:111
  - src/harpia/engine/use_cases/bind_skills.py:196
  - src/harpia/engine/use_cases/resolve_reviewer_models.py:111
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: REVIEWER2-005-003
  level: Low
  position: 2
  summary: 'configure_undecided_system_one''s interaction fallback is broken: an interaction implementing the SystemOneInteraction surface without a system_one_interaction() factory is silently reduced to interaction=None, so the ''yes'' branch fails despite a working interaction being supplied.'
  cause: In the fallback chain, when 'system_one_interaction' is absent the elif only assigns None when the five SystemOneInteraction methods are missing; when they are present it never assigns the interaction itself, so the variable stays None from the getattr default.
  impact: 'For non-factory interaction objects, answering ''yes'' to the System One question aborts init or dev setup with ''System One setup failed: Interactive input is required for this System One change; no default was selected'' even though the caller supplied a complete prompt surface; the ''no'' branch is unaffected because provider ''none'' needs no prompts. Both production terminal interactions define the factory, so current CLI flows are safe; this is a latent defect in a newly shared boundary that any non-terminal adapter will hit.'
  potential_solution: In the fallback, assign system_interaction = interaction when the interaction satisfies the five-method surface and set it to None otherwise; add focused coverage for both interaction shapes in the yes and no branches.
  references:
  - src/harpia/engine/use_cases/harness_selection.py:143
  - src/harpia/engine/use_cases/harness_selection.py:146
  - src/harpia/engine/use_cases/harness_selection.py:150
  - src/harpia/engine/requests.py:351
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REVIEWER2-005-004
  level: Low
  position: 3
  summary: One invalid answer at the new harness prompt aborts the entire init or dev setup instead of retrying, breaking the established interactive prompt contract, and genuine interaction defects are reported as user cancellation.
  cause: TerminalDevSetupInteraction.choose_harness and TerminalInitInteraction.choose_harness raise ValueError on non-numeric or out-of-range input, and select_registered_harness's except (EOFError, StopIteration, ValueError, TypeError) converts that into an operation-ending HarnessSelectionError 'Harness selection was cancelled or invalid' after a single attempt.
  impact: A mistyped character at the harness menu discards all previously answered prompts and terminates the run, while sibling prompts loop on invalid input; custom interactions that raise ValueError or TypeError from choose_harness are mislabeled as user cancellation, hiding defects behind a UX message. The same abort-after-one-attempt pattern applies to the dev-setup model prompt (dev_setup.py except (ValueError, EOFError, StopIteration)).
  potential_solution: Retry invalid harness answers inside the terminal prompt implementations like _choose_permission does, reserve cancellation for EOF/abort, and narrow the selector's exception mapping so interaction defects surface as distinct diagnostics; cover both paths with focused tests.
  references:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:37
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:302
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:108
  - src/harpia/engine/use_cases/harness_selection.py:95
  - src/harpia/engine/use_cases/dev_setup.py:580
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: REVIEWER2-005-005
  level: Informational
  position: 4
  summary: System One setup failures are wrapped with raw exception text into user-facing errors, and a cancelled onboarding is reported as 'System One setup failed' while aborting the entire flow.
  cause: 'configure_undecided_system_one catches Exception around set_system_one and re-raises HarnessSelectionError(f''System One setup failed: {exc}''), embedding arbitrary exception text; the set_system_one cancellation condition is wrapped the same way and propagates as InitializationError/DeveloperSetupError, terminating the run.'
  impact: 'Expected SystemOneError text is sanitized and safe, but unexpected exceptions (for example OSError or ValidationError from the global-config write) can surface raw paths or internal detail in CLI output, deviating from the project''s fixed-category sanitized diagnostic norm. An operator who answers ''yes'' and then cancels provider selection sees ''System One setup failed: System One setup was cancelled before any configuration was saved'' and loses the entire init/dev-setup run, where the criterion only defines the yes/no branches.'
  potential_solution: Map SystemOneError categories to fixed messages and keep unexpected exception text out of the user-facing string (log it at the diagnostic boundary instead); distinguish cancellation from failure in the wording, and record the intended cancel-during-onboarding behavior in the task or context.
  references:
  - src/harpia/engine/use_cases/harness_selection.py:159
  - src/harpia/engine/use_cases/harness_selection.py:160
  - src/harpia/adapters/cli/commands/project_lifecycle/init.py:34
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-INSTALL-INIT-DEFERRED-005
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 0d4d369f4d261b613aeebfea111fbf4975e49950412fb2663650da75acaf0df0

## Finding High — REVIEWER2-005-001

- Level: High
- Position: 0
- Summary: The delivery adds no focused regression or transition tests for any new behavior; the suite totals are identical to the pre-change gate, so no oracle distinguishes correct from wrong harness-selection, deferred-System-One, or project-local-model behavior.
- Cause: The task's Included scope item 'Add focused regression and transition tests for both entrypoints and downstream project consumers' was not implemented: the only test change in the diff is two fixture strings in tests/test_agent_materialization.py. The new shared boundary (select_registered_harness, configure_undecided_system_one, selected_project_harness) is referenced nowhere in tests/, the InitInteraction test stub lacks choose_harness/confirm_system_one/system_one_interaction, tests/test_dev_setup.py injects a settings double without 'registered' or 'decider' that triggers the production legacy_test_config carve-out, and 28 skip markers reading 'No global harness; card 005 restores safety checks' remain in tests/test_init.py although this task is card 005.
- Impact: Every acceptance criterion describing new behavior (prompt-only-among-registered, fail-before-writes with zero registered, informational non-registered reporting, both System One branches and the no-re-ask guarantee, model collection with empty global preferences, and dev setup --check --json ambiguity handling) can regress while the recorded suite still passes. The verification evidence cannot support those criteria.
- Evidence: git diff --stat -- tests/ shows only tests/test_agent_materialization.py (2 insertions, 2 deletions). Recorded gate totals: 1762 passed/104 skipped before this change (.harpia/context/current_state.md models-correction record) and 1762 passed/104 skipped after (.harpia/tasks/current.md final gate; the task's first gate was 1760 passed + 2 failed, the same 1762 tests). grep over tests/ finds zero references to choose_harness, confirm_system_one, select_registered_harness, configure_undecided_system_one, or selected_project_harness. Perimeter run reports 255 passed and 83 skipped, the skips including tests/test_init.py card-005 markers.
- References:
  - tests/test_init.py:163
  - tests/test_init.py:774
  - tests/test_dev_setup.py:21
  - src/harpia/engine/use_cases/dev_setup.py:570
  - .harpia/tasks/current.md:255
  - .harpia/tasks/current.md:289
- Violated criterion: Scope Included: 'Add focused regression and transition tests for both entrypoints and downstream project consumers'; also the acceptance criterion 'Focused tests pass, the complete declared suite passes...' as meaningful evidence for the new behavior.
- Detail: The change introduces three new shared behaviors and two interactive prompt flows, yet the delivery's test delta is two YAML fixture lines. The pre-existing tests cannot exercise the new branches by construction: tests/test_init.py's GLOBAL fixture registers exactly one harness with a decided 'ollaya' provider, so select_registered_harness never prompts and configure_undecided_system_one returns at its guard; its Interaction stub inherits protocol no-op stubs for the three new methods. tests/test_dev_setup.py's GLOBAL_CONFIG double has no 'registered' attribute, which both activates the harness_selection legacy fallback and sets dev_setup's legacy_test_config flag, skipping the mandated project-local model prompt in every dev-setup test; the double has no 'decider' attribute, so the System One branch is never entered. The single-registered auto-select path and the decide-none early return are therefore the only new lines with incidental coverage. Meanwhile the 28 tests skipped with reason 'No global harness; card 005 restores safety checks' - this task's own source card - include the model and harness safety tests (three-preference slicing, wrong-harness rejection, empty-model-source emission) that the transition was supposed to restore or replace. Because the suite before and after the change contains the same 1762 outcomes, the passing gate is compatible with the new behavior being entirely broken; per the review contract this is an evidence gap on criteria whose only proof would be assertions that never run.
- Potential solution: Add focused tests for select_registered_harness (one registered auto-selects; multiple prompts only among registered; zero fails before writes and reports detected/compatible), both configure_undecided_system_one branches plus the no-re-ask-after-decision guarantee, project-local model collection with empty global preferences for init and dev setup, dev setup --check --json ambiguity failure staying prompt-free and diagnostic, and downstream consumers honoring the project harness. Restore or transition the 28 skipped card-005 tests, and remove the test-double carve-outs (see REVIEWER2-005-002) so the suites exercise the production paths.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_too_long
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

## Finding Medium — REVIEWER2-005-002

- Level: Medium
- Position: 1
- Summary: New production compatibility fallbacks key behavior off test-double shape and can let the removed global harness.name override the project's selected harness, contradicting the task's own migration scope and precedence contract.
- Cause: harness_selection._status_values and selected_project_harness contain 'old injected test doubles' fallbacks that read global_config.harness.name when a settings object lacks a 'registered' attribute, and dev_setup computes legacy_test_config from the same shape check to skip the mandated model prompt. These accommodations keep pre-redesign doubles passing instead of migrating them.
- Impact: For any GlobalConfig-like object without a 'registered' attribute, implement_stack, bind_skills, and resolve_reviewer_models ignore the project's persisted harness and use the global name (isolated probe: selected_project_harness(['OpenCode'], legacy_cfg) returns 'Codex'), silently reinstating the cross-project harness drift this task exists to remove; dev setup in the same condition skips the always-ask model collection and persists installation preferences as project declarations. Production HarnessSettings always carries 'registered', so live reachability is not established; the practical impact today is that the precedence contract is unverified and can regress undetected (compounded by REVIEWER2-005-001).
- Evidence: Isolated probe in /tmp/opencode/HARPIA-INSTALL-INIT-DEFERRED-005/probe.py: selected_project_harness(['OpenCode'], SimpleNamespace(harness=SimpleNamespace(name='Codex'))) returned 'Codex' while a settings object with 'registered' returned the project's 'OpenCode'; empty harnesses raise 'Project configuration must select exactly one harness'. Source comments state the fallback is 'only for old injected test doubles' and dev_setup names its branch 'legacy_test_config'.
- References:
  - src/harpia/engine/use_cases/harness_selection.py:45
  - src/harpia/engine/use_cases/harness_selection.py:121
  - src/harpia/engine/use_cases/dev_setup.py:570
  - src/harpia/engine/use_cases/implement_stack.py:111
  - src/harpia/engine/use_cases/bind_skills.py:196
  - src/harpia/engine/use_cases/resolve_reviewer_models.py:111
- Violated criterion: Scope Included: 'Remove project-scoped dependence on global_config.harness.name from init, developer setup, stack implementation, skill binding, reviewer resolution, and diagnostics as applicable' and 'The selected project harness is the source for project-scoped materialization, stack implementation, skill binding, and reviewer-model resolution.'
- Detail: The migration removed global_config.harness.name from the named consumers, but the shared helper reintroduces exactly that read at the boundary those consumers now call, guarded only by an attribute-shape check on the settings object. The guard makes the fallback inert for validated production HarnessSettings (which always carries detected/compatible/registered), but it defines divergent semantics for every other config-like input: the project's own persisted selection loses to a global name that the redesign declared removed. The dev_setup companion branch is worse in shape if not in reach: a required behavior ('always ask for project-local models on interactive paths') is silently switched off based on the same test-double marker, and installation preferences are persisted as project-local declarations without any question. Both accommodations exist to keep unchanged tests green, which is also why the recorded suite cannot detect drift in this contract. The operator-authorized fixture correction showed the intended direction - tests should declare the project harness and the contract should not carry a global fallback - yet the fallback was added anyway.
- Potential solution: Delete the legacy-name fallbacks in _status_values and selected_project_harness and the legacy_test_config branch in dev_setup, migrating the injected test doubles to settings objects with detected/compatible/registered lists; then assert in focused tests that the project's harness always wins over any global state and that the interactive model prompt fires for every non-check dev setup.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 214.32915799960028
- Token usage: input: 2396; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.91; margin=0.83; probabilities: conflict=0.08, outside=0.01, unclear=0.0, within=0.91
  - reachability: choice=unreachable; dominant_probability=0.49; margin=0.04; probabilities: evidence_missing=0.04, reachable=0.45, unclear=0.02, unreachable=0.49
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.86; margin=0.73; probabilities: aligned=0.86, mismatch=0.13, missing=0.01, unclear=0.0

## Finding Low — REVIEWER2-005-003

- Level: Low
- Position: 2
- Summary: configure_undecided_system_one's interaction fallback is broken: an interaction implementing the SystemOneInteraction surface without a system_one_interaction() factory is silently reduced to interaction=None, so the 'yes' branch fails despite a working interaction being supplied.
- Cause: In the fallback chain, when 'system_one_interaction' is absent the elif only assigns None when the five SystemOneInteraction methods are missing; when they are present it never assigns the interaction itself, so the variable stays None from the getattr default.
- Impact: For non-factory interaction objects, answering 'yes' to the System One question aborts init or dev setup with 'System One setup failed: Interactive input is required for this System One change; no default was selected' even though the caller supplied a complete prompt surface; the 'no' branch is unaffected because provider 'none' needs no prompts. Both production terminal interactions define the factory, so current CLI flows are safe; this is a latent defect in a newly shared boundary that any non-terminal adapter will hit.
- Evidence: Isolated probe in /tmp/opencode/HARPIA-INSTALL-INIT-DEFERRED-005/probe.py: with an interaction providing confirm_system_one plus choose/confirm/text/inform/read_secret and no factory, the SetSystemOneRequest recorded by a stubbed set_system_one carried interaction=None and provider=None.
- References:
  - src/harpia/engine/use_cases/harness_selection.py:143
  - src/harpia/engine/use_cases/harness_selection.py:146
  - src/harpia/engine/use_cases/harness_selection.py:150
  - src/harpia/engine/requests.py:351
- Violated criterion: Acceptance criterion: 'When System One is undecided, both flows offer the decision, delegate both branches to the shared System One use case...' - delegation must carry the caller's interaction so the use case can actually run its prompts.
- Detail: The code reads system_interaction = getattr(interaction, 'system_one_interaction', None); when the attribute is missing the value is None, and the elif branch (not all five methods callable -> system_interaction = None) is a no-op for both outcomes because the variable is already None. The evident intent - use the interaction itself when it satisfies the typed SystemOneInteraction protocol - has no corresponding assignment. The bug is currently masked because TerminalInitInteraction and TerminalDevSetupInteraction both expose a system_one_interaction() factory, but the fallback exists precisely for callers that do not, and the shared use case is advertised as the reusable boundary for both entrypoints and future adapters. A focused test with a factory-less full-surface interaction would expose it immediately.
- Potential solution: In the fallback, assign system_interaction = interaction when the interaction satisfies the five-method surface and set it to None otherwise; add focused coverage for both interaction shapes in the yes and no branches.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 176.6295560009894
- Token usage: input: 2128; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.04, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.69; probabilities: evidence_missing=0.12, reachable=0.81, unclear=0.02, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — REVIEWER2-005-004

- Level: Low
- Position: 3
- Summary: One invalid answer at the new harness prompt aborts the entire init or dev setup instead of retrying, breaking the established interactive prompt contract, and genuine interaction defects are reported as user cancellation.
- Cause: TerminalDevSetupInteraction.choose_harness and TerminalInitInteraction.choose_harness raise ValueError on non-numeric or out-of-range input, and select_registered_harness's except (EOFError, StopIteration, ValueError, TypeError) converts that into an operation-ending HarnessSelectionError 'Harness selection was cancelled or invalid' after a single attempt.
- Impact: A mistyped character at the harness menu discards all previously answered prompts and terminates the run, while sibling prompts loop on invalid input; custom interactions that raise ValueError or TypeError from choose_harness are mislabeled as user cancellation, hiding defects behind a UX message. The same abort-after-one-attempt pattern applies to the dev-setup model prompt (dev_setup.py except (ValueError, EOFError, StopIteration)).
- Evidence: Isolated probe: a choose_harness raising ValueError on first call produced 'Harness selection was cancelled or invalid; no project files were written.' with exactly one call recorded (no retry). Contrast interactions.py:_choose_permission, which loops with 'Invalid choice. Valid choices: ...' until valid input, matching the documented contract that configurable prompts 'retry invalid answers'.
- References:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:37
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:302
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:108
  - src/harpia/engine/use_cases/harness_selection.py:95
  - src/harpia/engine/use_cases/dev_setup.py:580
- Violated criterion: Shared interaction contract recorded in .harpia/context/architecture.md ('Configurable prompts ... retain defaults on empty input, and retry invalid answers') and the acceptance criterion that existing interaction behavior remains preserved.
- Detail: The numbered harness menu is the first configurable prompt in these flows that treats invalid input as fatal. The documented and implemented convention in the same file (_choose_permission, policy prompts) is to re-prompt until a valid answer arrives; the new prompt instead raises, and the shared selector maps the raise to a terminal 'cancelled or invalid' error that unwinds the whole command. This also conflates two distinct conditions: user cancellation (EOF) and invalid input are indistinguishable in the diagnostic, and a buggy third-party interaction raising ValueError or TypeError is presented to the operator as their own cancellation. Behavior is verified only for the raise path (probe), not for any retry path, since no test covers the prompt.
- Potential solution: Retry invalid harness answers inside the terminal prompt implementations like _choose_permission does, reserve cancellation for EOF/abort, and narrow the selector's exception mapping so interaction defects surface as distinct diagnostics; cover both paths with focused tests.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 188.1316090002656
- Token usage: input: 2148; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.89; probabilities: conflict=0.01, outside=0.05, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.85; margin=0.75; probabilities: evidence_missing=0.1, reachable=0.85, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.93; margin=0.88; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.93, scope_expansion=0.05, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.61; margin=0.41; probabilities: aligned=0.61, mismatch=0.2, missing=0.17, unclear=0.02

## Finding Informational — REVIEWER2-005-005

- Level: Informational
- Position: 4
- Summary: System One setup failures are wrapped with raw exception text into user-facing errors, and a cancelled onboarding is reported as 'System One setup failed' while aborting the entire flow.
- Cause: configure_undecided_system_one catches Exception around set_system_one and re-raises HarnessSelectionError(f'System One setup failed: {exc}'), embedding arbitrary exception text; the set_system_one cancellation condition is wrapped the same way and propagates as InitializationError/DeveloperSetupError, terminating the run.
- Impact: Expected SystemOneError text is sanitized and safe, but unexpected exceptions (for example OSError or ValidationError from the global-config write) can surface raw paths or internal detail in CLI output, deviating from the project's fixed-category sanitized diagnostic norm. An operator who answers 'yes' and then cancels provider selection sees 'System One setup failed: System One setup was cancelled before any configuration was saved' and loses the entire init/dev-setup run, where the criterion only defines the yes/no branches.
- Evidence: harness_selection.py wraps every set_system_one exception into the user-facing message via f-string; set_system_one defines fixed sanitized categories (SystemOneError 'never carries secrets') which the wrap-around reduces to free text for all other exception types. The CLI surfaces the string verbatim ('Initialization failed: {exc}' / 'Developer setup failed: {exc}').
- References:
  - src/harpia/engine/use_cases/harness_selection.py:159
  - src/harpia/engine/use_cases/harness_selection.py:160
  - src/harpia/adapters/cli/commands/project_lifecycle/init.py:34
- Violated criterion: The project's diagnostic boundary norm that failures surface as fixed sanitized categories rather than arbitrary exception text (observability/architecture logging and diagnostic boundary), applied to a newly introduced shared error path.
- Detail: The wrap exists to convert System One failures into the harness-selection error family so both entrypoints handle them uniformly, which is reasonable; the concern is the f-string interpolation of exc for exceptions outside SystemOneError's sanitized set, and the wording that labels a deliberate cancellation as a failure. The abort-on-cancel behavior itself may be an acceptable fail-closed choice (the criterion does not define the cancel-during-onboarding path and no partial state is left behind), so this finding is informational and asks only that the message categories and wording be made deliberate. Local CLI output to the invoking user limits practical exposure.
- Potential solution: Map SystemOneError categories to fixed messages and keep unexpected exception text out of the user-facing string (log it at the diagnostic boundary instead); distinguish cancellation from failure in the wording, and record the intended cancel-during-onboarding behavior in the task or context.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 224.78045400021074
- Token usage: input: 2042; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.7; margin=0.42; probabilities: conflict=0.01, outside=0.28, unclear=0.01, within=0.7
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.6; probabilities: evidence_missing=0.16, reachable=0.76, unclear=0.06, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.8; margin=0.67; probabilities: defensive_only=0.07, overengineering=0.0, proportionate=0.8, scope_expansion=0.13, unclear=0.0
  - criterion_relation: choice=mismatch; dominant_probability=0.44; margin=0.14; probabilities: aligned=0.21, mismatch=0.44, missing=0.3, unclear=0.05

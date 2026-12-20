---
participant_id: reviewer-2
task_id: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 0cb5eb9f07133835df66ebcd27c205377c28aee531fe8563dad55605ba0ba2b1
findings:
- id: REVIEWER2-CORR001-001
  level: Medium
  position: 0
  summary: Terminal cancellation at the System One prompts is reported as setup failure, and the corrective's deliberate cancellation wording is unreachable from the production terminal adapters.
  cause: The corrective maps (EOFError, StopIteration, KeyboardInterrupt) and SystemOneError text containing 'cancelled' to cancellation wording, but the production terminal interactions use typer.prompt/typer.confirm, which raise typer.exceptions.Abort (a RuntimeError) on closed stdin or interrupt. Abort matches none of the cancellation tuples in configure_undecided_system_one, select_registered_harness, initialize_project._agents, or dev_setup, and in the System One path it falls into the generic except Exception branch that emits 'System One setup failed'.
  impact: An operator who answers 'yes' to the System One question and then cancels provider onboarding with Ctrl-D or Ctrl-C is told 'System One setup failed; no project files were written.' instead of a cancellation message, conflating cancellation with failure exactly as accepted finding REVIEWER2-005-005 described. At the harness and model prompts the Abort escapes the engine maps entirely and the operator sees click's generic 'Aborted!' instead of the designed 'was cancelled; no project files were written.' wording. No state is corrupted (all aborts precede project writes), but the corrective's cancellation contract does not hold on the reachable CLI surface.
  potential_solution: Classify click/typer Abort as cancellation alongside EOFError and KeyboardInterrupt in configure_undecided_system_one, select_registered_harness, initialize_project._agents, and dev_setup (or normalize Abort to EOFError inside the terminal interaction boundary before it reaches the engine). Add focused tests that drive the terminal prompts with closed stdin and assert the distinct cancellation wording, which would have caught this.
  references:
  - src/harpia/engine/use_cases/harness_selection.py:133
  - src/harpia/engine/use_cases/harness_selection.py:137
  - src/harpia/engine/use_cases/harness_selection.py:168
  - src/harpia/engine/use_cases/harness_selection.py:172
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:31
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:49
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:66
  - src/harpia/engine/use_cases/set_system_one.py:185
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: REVIEWER2-CORR001-002
  level: Medium
  position: 1
  summary: No repository test exercises the cancellation-versus-invalid-input mapping or the System One cancellation wording, so the second halves of two acceptance criteria rest on no oracle.
  cause: Focused tests were added for prompt-level retry and for unexpected-error sanitization, but none drive select_registered_harness's except (EOFError, StopIteration) versus except (ValueError, TypeError) branches, its off-list answer check, configure_undecided_system_one's SystemOneError 'cancelled' heuristic, or the model-selection cancellation/invalid mappings in initialize_project and dev_setup.
  impact: 'Acceptance criteria 4 and 5 are only half evidenced: ''cancellation remains distinct from invalid input'' and ''cancellation is reported distinctly'' can be wrong while the recorded 356/50 perimeter and 1803/71 suite stay green. This is precisely how finding REVIEWER2-CORR001-001 (terminal Abort mislabeled as failure) survived the corrective: the mapping code has no oracle. The correct behavior I observed is proven only by my supplemental probe and disappears silently if the mappings regress.'
  potential_solution: Add focused tests that call select_registered_harness with stubs raising EOFError, ValueError, TypeError, and returning an off-list harness, asserting the distinct 'was cancelled' versus 'Invalid harness selection' messages; and tests that stub set_system_one to raise SystemOneError(_CANCELLED), a non-cancel SystemOneError, and an unexpected exception, asserting the three distinct outcomes and the absence of raw text.
  references:
  - src/harpia/engine/use_cases/harness_selection.py:88
  - src/harpia/engine/use_cases/harness_selection.py:94
  - src/harpia/engine/use_cases/harness_selection.py:160
  - src/harpia/engine/use_cases/dev_setup.py:586
  - src/harpia/engine/use_cases/initialize_project.py:271
  - tests/test_init.py:1482
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: REVIEWER2-CORR001-003
  level: Medium
  position: 2
  summary: 'Model-input coverage is incomplete for the criterion that names both entrypoints: dev-setup invalid model input has no oracle, and the init empty-preferences assertion cannot distinguish ''asked and answered empty'' from ''never asked''.'
  cause: The bounded retry helper and the engine-level ValueError/EOF mappings were only exercised through TerminalInitInteraction; no test drives invalid model input through the dev-setup entrypoint or asserts the init prompt fires when global model preferences are empty.
  impact: 'Two promised behaviors can regress without any test failing: init''s ''always ask for project-local models even when global model preferences are empty'' (reverting to an ''elif configured:'' style guard keeps every current test green) and dev-setup''s actionable bounded error for invalid model input (its message at dev_setup.py:594 is asserted nowhere). This is the same regression-detection failure mode accepted finding REVIEWER2-005-001 raised about the original delivery.'
  potential_solution: Assert on the init Interaction double's recorded events that choose_agents fired with an empty configured_models list (or use a double that fails loudly if not asked), and add a dev-setup test that feeds an invalid then a valid model through the terminal prompt (and one where a custom interaction raises ValueError, asserting the bounded actionable error and the no-write guarantee).
  references:
  - tests/test_init.py:767
  - tests/test_init.py:1482
  - tests/test_dev_setup.py:1711
  - src/harpia/engine/use_cases/initialize_project.py:268
  - src/harpia/engine/use_cases/dev_setup.py:592
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: REVIEWER2-CORR001-004
  level: Low
  position: 3
  summary: Legacy-shaped harness settings doubles keyed on the removed global name field remain in the suite, including inside the delivery's own new project-harness precedence tests.
  cause: The production fallbacks were deleted and most doubles migrated, but several injected load_global_config doubles still use the shape SimpleNamespace(harness=SimpleNamespace(name=..., model_preferences=...)), and HarnessSettings has no name field.
  impact: 'No behavior keys off the dead field anymore, so there is no live misbehavior; but the criterion''s double-fidelity clause is unmet, and the precedence tests represent ''global state'' with an attribute production can never carry, weakening their oracle: they prove a dead field is ignored rather than that any valid global harness state loses to the project''s selection.'
  potential_solution: Migrate the four doubles to the explicit detected/compatible/registered shape (a mismatching registered entry, for example registered=['OpenCode'] with project harness 'Codex', gives the precedence assertion a stronger and production-faithful meaning).
  references:
  - tests/test_agent_materialization.py:1344
  - tests/test_agent_materialization.py:1400
  - tests/test_flexible_stack_phase2.py:127
  - tests/test_mcp_search_past_tasks.py:46
  - src/harpia/config/global_config.py:91
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: REVIEWER2-CORR001-005
  level: Low
  position: 4
  summary: The System One sanitizing wrapper leaves the interaction factory call and the cancel-hint inform outside its try/except, so unexpected exceptions from those two sites reach the CLI as raw text.
  cause: configure_undecided_system_one wraps confirm() and set_system_one() in sanitizing except clauses, but interaction.system_one_interaction() is invoked at harness_selection.py:142-144 and interaction.inform(UNDECIDED_HINT) at 176-179 outside any handler; the CLI adapters catch only InitializationError and DeveloperSetupError.
  impact: An unexpected exception at either site (a defective custom interaction factory, or a BrokenPipeError from typer.echo when output is piped to a closing reader) surfaces as an unhandled traceback containing raw exception text, violating the sanitized-diagnostic norm the corrective adopted. Reachability from the stock terminal adapters is limited to the broken-pipe case; the factory case requires a non-terminal or third-party interaction.
  potential_solution: Wrap the factory call and the trailing inform (and the selector's informational inform) in the same sanitized except handling used for confirm and set_system_one, mapping abort-family exceptions to cancellation and everything else to fixed-category messages; add a focused test with a raising factory asserting no raw text escapes.
  references:
  - src/harpia/engine/use_cases/harness_selection.py:142
  - src/harpia/engine/use_cases/harness_selection.py:176
  - src/harpia/adapters/cli/commands/project_lifecycle/init.py:27
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:55
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REVIEWER2-CORR001-006
  level: Low
  position: 5
  summary: The corrected project-harness precedence wiring in bind_skills is executed by no active test, and resolve_reviewer_models' corrected path has no active precedence assertion.
  cause: The three consumers switched from global harness.name to selected_project_harness received direct precedence tests only at implement_stack; the sole test call of bind_skills sits inside a skip-marked lifecycle test, and the resolver's active use-case test asserts unrelated validation.
  impact: The strict-precedence correction can regress silently in two of the three consumers named by accepted finding REVIEWER2-005-002 without any test failing, repeating the original finding's 'precedence contract is unverified' exposure at a narrower width.
  potential_solution: Add one focused active test per consumer asserting the project's persisted harness drives materialization while a differing global registered state is ignored, or restore the skip-marked lifecycle tests whose subject is exactly this wiring if they fall within the reconciliation card's promise.
  references:
  - src/harpia/engine/use_cases/bind_skills.py:196
  - src/harpia/engine/use_cases/resolve_reviewer_models.py:111
  - tests/test_agent_routing_phase3.py:220
  - tests/test_skill_binding_mcp.py:90
  - tests/test_reviewer_model_resolution.py:245
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: REVIEWER2-CORR001-007
  level: Informational
  position: 6
  summary: The main init test double silently inherits no-op protocol stubs for the new prompt surface, leaving a latent false-pass trap in the exact area the accepted findings concerned.
  cause: InitInteraction gained choose_harness, confirm_system_one, and system_one_interaction; the tests/test_init.py Interaction subclass does not implement them and therefore inherits the Protocol's Ellipsis-bodied methods, which return None at runtime.
  impact: 'Any current or future test driving this double with a multi-registered or undecided configuration silently takes wrong branches instead of failing loudly: confirm_system_one returns None (falsy, silently answering ''no''), choose_harness returns None (surfacing as a spurious invalid-selection error), and system_one_interaction returns None (delegating without an interaction). Today''s tests avoid the trap only because the GLOBAL fixture registers one harness with a decided provider.'
  potential_solution: Give Interaction explicit implementations of the three methods that record events and raise or return deterministic values (for example, assert.fail on unexpected use or record choose_harness/confirm_system_one calls), so a test that accidentally exercises the new surface fails loudly instead of silently no-oping.
  references:
  - tests/test_init.py:55
  - tests/test_init.py:36
  - src/harpia/engine/requests.py:56
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: REVIEWER2-CORR001-008
  level: Informational
  position: 7
  summary: One skip marker explicitly naming card 005 remains unrestored and unaddressed in the corrective record.
  cause: The corrective restored the 28 skip markers reading 'No global harness; card 005 restores safety checks' in tests/test_init.py but left the identically worded marker at tests/test_cli.py:601 in place, and the task record does not mention or disposition it.
  impact: 'If the criterion''s ''relevant'' set includes init-CLI-level assertions, restoration is incomplete; if it does not, the stale reason text remains misleading to future maintainers. No behavioral gap is established: the test''s oracle is coordination output, not one of the accepted harness/System One/model criteria.'
  potential_solution: Either restore the test (the modern fixture suggests it may pass, and it would incidentally exercise the new init selection path at CLI level) or, if it is deferred deliberately, retitle its skip reason to the owning card and record the deferral in the task.
  references:
  - tests/test_cli.py:601
  - tests/test_init.py:163
  - .harpia/tasks/current.md:163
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
- Task: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 0cb5eb9f07133835df66ebcd27c205377c28aee531fe8563dad55605ba0ba2b1

## Finding Medium — REVIEWER2-CORR001-001

- Level: Medium
- Position: 0
- Summary: Terminal cancellation at the System One prompts is reported as setup failure, and the corrective's deliberate cancellation wording is unreachable from the production terminal adapters.
- Cause: The corrective maps (EOFError, StopIteration, KeyboardInterrupt) and SystemOneError text containing 'cancelled' to cancellation wording, but the production terminal interactions use typer.prompt/typer.confirm, which raise typer.exceptions.Abort (a RuntimeError) on closed stdin or interrupt. Abort matches none of the cancellation tuples in configure_undecided_system_one, select_registered_harness, initialize_project._agents, or dev_setup, and in the System One path it falls into the generic except Exception branch that emits 'System One setup failed'.
- Impact: An operator who answers 'yes' to the System One question and then cancels provider onboarding with Ctrl-D or Ctrl-C is told 'System One setup failed; no project files were written.' instead of a cancellation message, conflating cancellation with failure exactly as accepted finding REVIEWER2-005-005 described. At the harness and model prompts the Abort escapes the engine maps entirely and the operator sees click's generic 'Aborted!' instead of the designed 'was cancelled; no project files were written.' wording. No state is corrupted (all aborts precede project writes), but the corrective's cancellation contract does not hold on the reachable CLI surface.
- Evidence: Isolated probes, not repository-suite results. probe_terminal_eof.py: with stdin closed, typer.prompt, typer.confirm, _choose_harness, and TerminalDevSetupInteraction.choose_agents each raised typer.exceptions.Abort, which isinstance-matched none of EOFError, StopIteration, KeyboardInterrupt, ValueError. probe_abort_mapping.py: configure_undecided_system_one mapped that Abort to HarnessSelectionError('System One setup failed; no project files were written.') both when raised from confirm_system_one and when raised from set_system_one.
- References:
  - src/harpia/engine/use_cases/harness_selection.py:133
  - src/harpia/engine/use_cases/harness_selection.py:137
  - src/harpia/engine/use_cases/harness_selection.py:168
  - src/harpia/engine/use_cases/harness_selection.py:172
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:31
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:49
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:66
  - src/harpia/engine/use_cases/set_system_one.py:185
- Violated criterion: Acceptance criterion: 'Unexpected System One errors do not expose raw exception text and cancellation is reported distinctly.' The cancellation leg fails: a deliberate cancellation is reported as 'System One setup failed'. The corrective scope item 'use deliberate cancellation wording' is likewise only reachable for exception types the production adapters never raise.
- Detail: Every cancellation handler added by this delivery enumerates EOFError, StopIteration, and sometimes KeyboardInterrupt. The terminal adapters it wraps raise typer.exceptions.Abort instead: click's prompt converts EOFError and KeyboardInterrupt into Abort before they escape typer.prompt/typer.confirm. In configure_undecided_system_one the confirm() call is wrapped by except (EOFError, StopIteration, KeyboardInterrupt) then except Exception; Abort lands in the latter and becomes 'System One setup failed'. Around set_system_one, set_system_one's own _guarded catches only (EOFError, StopIteration, KeyboardInterrupt) and OSError, so Abort propagates out and again lands in except Exception as failure. For the harness menu and project-model prompts the Abort matches neither except tuple in select_registered_harness or the model-selection blocks and unwinds to click's top-level 'Aborted!', so the carefully worded 'Harness selection was cancelled; no project files were written.' and 'Project-local model selection was cancelled.' messages never render in the CLI flows the wording was written for. Engine-level callers raising true EOFError do get the intended messages (verified by probe_error_mapping.py, 9/9), so the semantics exist only off the production path. The behavior is demonstrated, not hypothetical: closed stdin or Ctrl-C at these prompts is the ordinary cancellation gesture.
- Potential solution: Classify click/typer Abort as cancellation alongside EOFError and KeyboardInterrupt in configure_undecided_system_one, select_registered_harness, initialize_project._agents, and dev_setup (or normalize Abort to EOFError inside the terminal interaction boundary before it reaches the engine). Add focused tests that drive the terminal prompts with closed stdin and assert the distinct cancellation wording, which would have caught this.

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

## Finding Medium — REVIEWER2-CORR001-002

- Level: Medium
- Position: 1
- Summary: No repository test exercises the cancellation-versus-invalid-input mapping or the System One cancellation wording, so the second halves of two acceptance criteria rest on no oracle.
- Cause: Focused tests were added for prompt-level retry and for unexpected-error sanitization, but none drive select_registered_harness's except (EOFError, StopIteration) versus except (ValueError, TypeError) branches, its off-list answer check, configure_undecided_system_one's SystemOneError 'cancelled' heuristic, or the model-selection cancellation/invalid mappings in initialize_project and dev_setup.
- Impact: Acceptance criteria 4 and 5 are only half evidenced: 'cancellation remains distinct from invalid input' and 'cancellation is reported distinctly' can be wrong while the recorded 356/50 perimeter and 1803/71 suite stay green. This is precisely how finding REVIEWER2-CORR001-001 (terminal Abort mislabeled as failure) survived the corrective: the mapping code has no oracle. The correct behavior I observed is proven only by my supplemental probe and disappears silently if the mappings regress.
- Evidence: Grep over tests/: the only 'Invalid harness selection' assertion is the terminal echo check at tests/test_init.py:1499; no test file contains 'Harness selection was cancelled', 'System One setup was cancelled', or any stub raising EOFError, ValueError, or SystemOneError through choose_harness, confirm_system_one, or set_system_one. test_terminal_interactions_retry_invalid_harness_and_model (tests/test_init.py:1482) loops to valid answers and never reaches an engine except clause. Supplemental probe_error_mapping.py confirmed the mappings behave as intended (9/9), but that is not suite evidence.
- References:
  - src/harpia/engine/use_cases/harness_selection.py:88
  - src/harpia/engine/use_cases/harness_selection.py:94
  - src/harpia/engine/use_cases/harness_selection.py:160
  - src/harpia/engine/use_cases/dev_setup.py:586
  - src/harpia/engine/use_cases/initialize_project.py:271
  - tests/test_init.py:1482
- Violated criterion: Acceptance criterion: 'Invalid harness answers retry without discarding the flow; cancellation remains distinct from invalid input.' The retry half is tested; the distinction half has no test. The parallel clause 'cancellation is reported distinctly' in the System One criterion is equally unevidenced.
- Detail: The criteria ask for two observable behaviors per prompt family: invalid answers retry without discarding the flow, and cancellation is distinguishable from invalid input and from failure. The delivery tests the retry loop inside the terminal helpers, but every engine-side classification branch sits behind exception types no test raises: EOFError and StopIteration map to cancellation, ValueError and TypeError to invalid selection, and SystemOneError messages containing 'cancelled' to cancellation wording. A passing suite therefore cannot distinguish correct classification from, say, the pre-correction conflation of cancellation with invalid input, or from the misclassification in REVIEWER2-CORR001-001. Per the review contract this is an evidence gap on criteria whose only proof would be assertions that never run. The substring heuristic 'cancelled' in str(exc).casefold() is also untested and will silently misroute if a future SystemOneError category ever contains that word.
- Potential solution: Add focused tests that call select_registered_harness with stubs raising EOFError, ValueError, TypeError, and returning an off-list harness, asserting the distinct 'was cancelled' versus 'Invalid harness selection' messages; and tests that stub set_system_one to raise SystemOneError(_CANCELLED), a non-cancel SystemOneError, and an unexpected exception, asserting the three distinct outcomes and the absence of raw text.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 211.48006099974737
- Token usage: input: 2296; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, inconsistent=0.01, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=evidence_missing; dominant_probability=0.95; margin=0.91; probabilities: evidence_missing=0.95, reachable=0.04, unclear=0.0, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Medium — REVIEWER2-CORR001-003

- Level: Medium
- Position: 2
- Summary: Model-input coverage is incomplete for the criterion that names both entrypoints: dev-setup invalid model input has no oracle, and the init empty-preferences assertion cannot distinguish 'asked and answered empty' from 'never asked'.
- Cause: The bounded retry helper and the engine-level ValueError/EOF mappings were only exercised through TerminalInitInteraction; no test drives invalid model input through the dev-setup entrypoint or asserts the init prompt fires when global model preferences are empty.
- Impact: Two promised behaviors can regress without any test failing: init's 'always ask for project-local models even when global model preferences are empty' (reverting to an 'elif configured:' style guard keeps every current test green) and dev-setup's actionable bounded error for invalid model input (its message at dev_setup.py:594 is asserted nowhere). This is the same regression-detection failure mode accepted finding REVIEWER2-005-001 raised about the original delivery.
- Evidence: Grep: 'Invalid project-local model' is asserted only at tests/test_init.py:1500 (TerminalInitInteraction). tests/test_init.py:767-794 (empty model_preferences) asserts result.project.agents == [] and model-less reviewer files; the Interaction double's choose_agents returns [] for empty configured_models, so identical assertions pass if choose_agents is never called. The dev-setup side does distinguish its ask (the CLI test at tests/test_dev_setup.py:1711 feeds 'project-local' and asserts the materialized model), but its invalid-input path is untested.
- References:
  - tests/test_init.py:767
  - tests/test_init.py:1482
  - tests/test_dev_setup.py:1711
  - src/harpia/engine/use_cases/initialize_project.py:268
  - src/harpia/engine/use_cases/dev_setup.py:592
- Violated criterion: Acceptance criterion: 'Focused tests cover project-local model collection with empty global preferences and invalid model input with bounded retry/actionable output for init and dev setup.' Coverage exists for dev-setup empty preferences and init invalid input; the other two named combinations are missing or non-distinguishing.
- Detail: Criterion 3 names four combinations: empty-preference collection and invalid-input retry, each for init and dev setup. Dev-setup empty preferences is proven by the CLI test whose input would be unconsumed if the prompt did not fire. Init invalid input is proven at the adapter level by the retry test. The init empty-preference test, however, is an assertion that would pass even if the behavior were wrong: its oracle (agents == [], reviewers without model) is identical whether choose_agents was called or skipped, so the 'always ask' promise of the origin contract is unprotected at init. Dev-setup invalid input has no test at all: neither the shared retry helper through TerminalDevSetupInteraction.choose_agents nor the engine mapping that converts a raising choose_agents ValueError into the actionable 'Invalid project-local model; enter a non-empty identifier without whitespace.' message is asserted anywhere.
- Potential solution: Assert on the init Interaction double's recorded events that choose_agents fired with an empty configured_models list (or use a double that fails loudly if not asked), and add a dev-setup test that feeds an invalid then a valid model through the terminal prompt (and one where a custom interaction raises ValueError, asserting the bounded actionable error and the no-write guarantee).

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 191.3636610006506
- Token usage: input: 2137; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.54; margin=0.15; probabilities: evidence_missing=0.39, reachable=0.54, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0

## Finding Low — REVIEWER2-CORR001-004

- Level: Low
- Position: 3
- Summary: Legacy-shaped harness settings doubles keyed on the removed global name field remain in the suite, including inside the delivery's own new project-harness precedence tests.
- Cause: The production fallbacks were deleted and most doubles migrated, but several injected load_global_config doubles still use the shape SimpleNamespace(harness=SimpleNamespace(name=..., model_preferences=...)), and HarnessSettings has no name field.
- Impact: No behavior keys off the dead field anymore, so there is no live misbehavior; but the criterion's double-fidelity clause is unmet, and the precedence tests represent 'global state' with an attribute production can never carry, weakening their oracle: they prove a dead field is ignored rather than that any valid global harness state loses to the project's selection.
- Evidence: tests/test_agent_materialization.py:1343-1347 and 1399-1403 pass name= shaped doubles inside test_implement_stack_uses_persisted_project_harness_over_global_state and test_implement_stack_project_snapshot_models_take_precedence_for_each_harness; the same shape survives at tests/test_flexible_stack_phase2.py:127 and tests/test_mcp_search_past_tasks.py:46. HarnessSettings at src/harpia/config/global_config.py:91-97 declares only detected, compatible, registered, and model_preferences. Sibling doubles in the same delivery were migrated (for example tests/test_mcp_implement_stack.py:155 and tests/test_agent_routing_phase3.py now use detected/compatible/registered).
- References:
  - tests/test_agent_materialization.py:1344
  - tests/test_agent_materialization.py:1400
  - tests/test_flexible_stack_phase2.py:127
  - tests/test_mcp_search_past_tasks.py:46
  - src/harpia/config/global_config.py:91
- Violated criterion: Acceptance criterion: 'Legacy test-double fallbacks are removed; all affected doubles use the explicit detected/compatible/registered and decider state.' The fallback removal holds; the second clause does not hold for the listed doubles.
- Detail: The first clause of the criterion is satisfied: _status_values and selected_project_harness no longer read global harness.name and dev_setup no longer computes a legacy_test_config carve-out; grep over src finds zero harness.name reads. The second clause says all affected doubles use the explicit state, yet four remaining doubles — two of them authored or rewritten by this very delivery to assert precedence — still model the global harness as a bare name. Because production ignores the field, the tests pass, but they would also pass against a reintroduced name-based fallback only if that fallback read the attribute these doubles happen to carry; the current oracle cannot distinguish strict precedence from legacy fallback behavior for these cases as cleanly as a detected/compatible/registered double would.
- Potential solution: Migrate the four doubles to the explicit detected/compatible/registered shape (a mismatching registered entry, for example registered=['OpenCode'] with project harness 'Codex', gives the precedence assertion a stronger and production-faithful meaning).

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 232.06462900270708
- Token usage: input: 2049; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.67; margin=0.46; probabilities: evidence_missing=0.21, reachable=0.67, unclear=0.05, unreachable=0.07
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — REVIEWER2-CORR001-005

- Level: Low
- Position: 4
- Summary: The System One sanitizing wrapper leaves the interaction factory call and the cancel-hint inform outside its try/except, so unexpected exceptions from those two sites reach the CLI as raw text.
- Cause: configure_undecided_system_one wraps confirm() and set_system_one() in sanitizing except clauses, but interaction.system_one_interaction() is invoked at harness_selection.py:142-144 and interaction.inform(UNDECIDED_HINT) at 176-179 outside any handler; the CLI adapters catch only InitializationError and DeveloperSetupError.
- Impact: An unexpected exception at either site (a defective custom interaction factory, or a BrokenPipeError from typer.echo when output is piped to a closing reader) surfaces as an unhandled traceback containing raw exception text, violating the sanitized-diagnostic norm the corrective adopted. Reachability from the stock terminal adapters is limited to the broken-pipe case; the factory case requires a non-terminal or third-party interaction.
- Evidence: Supplemental probe_factory_leak.py: an interaction whose system_one_interaction() raised OSError('/secret/path') and an interaction whose inform() raised OSError('/secret/path') both propagated the OSError out of configure_undecided_system_one uncaught, unlike the confirm() and set_system_one() sites which produced the sanitized 'System One setup failed' string.
- References:
  - src/harpia/engine/use_cases/harness_selection.py:142
  - src/harpia/engine/use_cases/harness_selection.py:176
  - src/harpia/adapters/cli/commands/project_lifecycle/init.py:27
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:55
- Violated criterion: Acceptance criterion: 'Unexpected System One errors do not expose raw exception text and cancellation is reported distinctly.' The first clause fails for exceptions raised by the factory and the final inform call.
- Detail: The corrective's sanitization boundary covers the two calls where errors were previously interpolated (confirm and set_system_one) but not the other two calls in the same flow. The factory call builds the SystemOneInteraction that set_system_one consumes, so an exception from it is by definition an unexpected System One error on this path; the final inform delivers the approved 'harpia systemone set' hint and runs on the same undecided-provider flow. Both escape to the adapters, whose except clauses are typed to InitializationError and DeveloperSetupError only, producing a raw traceback. The same unwrapped-inform pattern exists at select_registered_harness's informational report (harness_selection.py:62-66), outside System One but on the same new boundary. The probe establishes the leak mechanically; I did not reproduce it end-to-end through the CLI, and the stock terminal factory constructor is trivial, so this is a bounded exposure rather than a current-user incident.
- Potential solution: Wrap the factory call and the trailing inform (and the selector's informational inform) in the same sanitized except handling used for confirm and set_system_one, mapping abort-family exceptions to cancellation and everything else to fixed-category messages; add a focused test with a raising factory asserting no raw text escapes.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 196.33784699908574
- Token usage: input: 2132; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.64; probabilities: evidence_missing=0.16, reachable=0.8, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.9; margin=0.81; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.9, scope_expansion=0.09, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — REVIEWER2-CORR001-006

- Level: Low
- Position: 5
- Summary: The corrected project-harness precedence wiring in bind_skills is executed by no active test, and resolve_reviewer_models' corrected path has no active precedence assertion.
- Cause: The three consumers switched from global harness.name to selected_project_harness received direct precedence tests only at implement_stack; the sole test call of bind_skills sits inside a skip-marked lifecycle test, and the resolver's active use-case test asserts unrelated validation.
- Impact: The strict-precedence correction can regress silently in two of the three consumers named by accepted finding REVIEWER2-005-002 without any test failing, repeating the original finding's 'precedence contract is unverified' exposure at a narrower width.
- Evidence: Grep over tests/: binding.bind_skills appears only at tests/test_agent_routing_phase3.py:276, inside test_actual_init_stack_and_binding, which is skip-marked at line 220 ('No global harness; reconciliation restores safety checks'); tests/test_skill_binding_mcp.py keeps 15 of 18 tests skip-marked. The only active invocation of the resolve_reviewer_models use case is tests/test_reviewer_model_resolution.py:314, asserting whitespace validation, while its precedence-adjacent tests (test_live_resolver_filters_project_declarations_by_global_harness and peers) remain skip-marked. implement_stack precedence is directly covered by tests/test_agent_materialization.py:1321 and :1380 and by the harness-parametrized tests in tests/test_agent_routing_phase3.py.
- References:
  - src/harpia/engine/use_cases/bind_skills.py:196
  - src/harpia/engine/use_cases/resolve_reviewer_models.py:111
  - tests/test_agent_routing_phase3.py:220
  - tests/test_skill_binding_mcp.py:90
  - tests/test_reviewer_model_resolution.py:245
- Violated criterion: Acceptance criterion: 'Focused tests directly cover registered-harness auto-selection, multi-selection, zero-registered failure, informational non-registered reporting, and project-harness precedence.' Precedence is directly covered at the shared boundary and at implement_stack; the corrected consumer wiring for bind_skills and resolve_reviewer_models is not directly covered.
- Detail: The shared boundary is well covered and implement_stack has an explicit precedence oracle. However, REVIEWER2-005-002 named three consumers whose precedence was unverifiable: implement_stack, bind_skills, and resolve_reviewer_models. After this corrective, bind_skills' selected_project_harness line executes in zero active tests, so even a total revert to global-name behavior would leave the suite green (production HarnessSettings lacks name, but the untested path would then simply crash at runtime while tests stay silent). The resolver's corrected line runs in one active test but its project-versus-global semantics are asserted nowhere. The skip-marked lifecycle tests that would cover this are attributed to a future 'reconciliation' card, so the corrective record offers no evidence these consumers' precedence is exercised.
- Potential solution: Add one focused active test per consumer asserting the project's persisted harness drives materialization while a differing global registered state is ignored, or restore the skip-marked lifecycle tests whose subject is exactly this wiring if they fall within the reconciliation card's promise.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 174.1034420010692
- Token usage: input: 2113; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.88; probabilities: aligned=0.93, inconsistent=0.05, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.91; probabilities: conflict=0.01, outside=0.04, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.52; margin=0.16; probabilities: evidence_missing=0.36, reachable=0.52, unclear=0.04, unreachable=0.08
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, mismatch=0.02, missing=0.02, unclear=0.0

## Finding Informational — REVIEWER2-CORR001-007

- Level: Informational
- Position: 6
- Summary: The main init test double silently inherits no-op protocol stubs for the new prompt surface, leaving a latent false-pass trap in the exact area the accepted findings concerned.
- Cause: InitInteraction gained choose_harness, confirm_system_one, and system_one_interaction; the tests/test_init.py Interaction subclass does not implement them and therefore inherits the Protocol's Ellipsis-bodied methods, which return None at runtime.
- Impact: Any current or future test driving this double with a multi-registered or undecided configuration silently takes wrong branches instead of failing loudly: confirm_system_one returns None (falsy, silently answering 'no'), choose_harness returns None (surfacing as a spurious invalid-selection error), and system_one_interaction returns None (delegating without an interaction). Today's tests avoid the trap only because the GLOBAL fixture registers one harness with a decided provider.
- Evidence: Supplemental probe_double_inheritance.py: a subclass of InitInteraction omitting the three methods returned None from all of them, with bool(confirm_system_one(...)) == False. tests/test_init.py:55-132 defines none of the three methods while tests/test_init.py:36-52 keeps the single-registered decided-provider fixture.
- References:
  - tests/test_init.py:55
  - tests/test_init.py:36
  - src/harpia/engine/requests.py:56
- Violated criterion: Corrective criterion: 'Legacy test-double fallbacks are removed; all affected doubles use the explicit detected/compatible/registered and decider state', read with accepted finding REVIEWER2-005-001's remedy requiring doubles that exercise production paths instead of compatibility behavior.
- Detail: The settings doubles were migrated, but the interaction double was not: the original finding explicitly cited 'the InitInteraction test stub lacks choose_harness/confirm_system_one/system_one_interaction' as part of the evidence gap, and the stub still lacks them. Unlike a missing attribute, which the production getattr guards would surface as a bounded error, silent Ellipsis inheritance converts a misconfigured test into a plausible pass — the double answers the System One question 'no' without any prompt. The dedicated new tests use a purpose-built _SystemOneBoundaryInteraction and are unaffected; the hazard is confined to the shared Interaction double used by the 28 restored tests and future additions.
- Potential solution: Give Interaction explicit implementations of the three methods that record events and raise or return deterministic values (for example, assert.fail on unexpected use or record choose_harness/confirm_system_one calls), so a test that accidentally exercises the new surface fails loudly instead of silently no-oping.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 172.76204399968265
- Token usage: input: 1928; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.03, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.51; margin=0.09; probabilities: evidence_missing=0.51, reachable=0.42, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.9; probabilities: defensive_only=0.04, overengineering=0.01, proportionate=0.94, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Informational — REVIEWER2-CORR001-008

- Level: Informational
- Position: 7
- Summary: One skip marker explicitly naming card 005 remains unrestored and unaddressed in the corrective record.
- Cause: The corrective restored the 28 skip markers reading 'No global harness; card 005 restores safety checks' in tests/test_init.py but left the identically worded marker at tests/test_cli.py:601 in place, and the task record does not mention or disposition it.
- Impact: If the criterion's 'relevant' set includes init-CLI-level assertions, restoration is incomplete; if it does not, the stale reason text remains misleading to future maintainers. No behavioral gap is established: the test's oracle is coordination output, not one of the accepted harness/System One/model criteria.
- Evidence: Grep: tests/test_cli.py:601 carries reason='No global harness; card 005 restores safety checks' over test_init_cli_success_output_reflects_unavailable_coordination; the diff removes 28 identical markers from tests/test_init.py and none from tests/test_cli.py. Its GLOBAL_CONFIG fixture (tests/test_cli.py:309-322) already uses the modern detected/compatible/registered shape, so the stated blocker for restoration appears stale.
- References:
  - tests/test_cli.py:601
  - tests/test_init.py:163
  - .harpia/tasks/current.md:163
- Violated criterion: Acceptance criterion: 'Relevant previously skipped card-005 tests are restored or replaced by equivalent assertions for the accepted criteria.' Applicability depends on whether this test counts as relevant; the delivery's record does not resolve the question either way.
- Detail: Accepted finding REVIEWER2-005-001 named exactly the 28 markers in tests/test_init.py and those are all restored and passing. This 29th identically worded marker lives in tests/test_cli.py, which is outside the declared perimeter but inside the permitted 'other directly affected focused tests' clause. Its subject is init CLI success output reflecting an unavailable coordination index, which is adjacent to, but not one of, the accepted criteria; a strict reading of 'relevant ... for the accepted criteria' excuses it, while the marker's own reason text claims card 005 restores it. I flag it as informational because the relevance judgment is genuinely two-sided and the record contains no evidence the implementer considered it. Its fixture being already modern suggests restoration may now be cheap.
- Potential solution: Either restore the test (the modern fixture suggests it may pass, and it would incidentally exercise the new init selection path at CLI level) or, if it is deferred deliberately, retitle its skip reason to the owning card and record the deferral in the task.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 196.5249560016673
- Token usage: input: 1956; output: 271
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.8; probabilities: aligned=0.88, inconsistent=0.03, insufficient=0.08, unclear=0.01
  - scope_relation: choice=unclear; dominant_probability=0.64; margin=0.46; probabilities: conflict=0.01, outside=0.17, unclear=0.64, within=0.18
  - reachability: choice=reachable; dominant_probability=0.37; margin=0.02; probabilities: evidence_missing=0.35, reachable=0.37, unclear=0.24, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.5; margin=0.08; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.5, scope_expansion=0.42, unclear=0.06
  - criterion_relation: choice=unclear; dominant_probability=0.63; margin=0.41; probabilities: aligned=0.22, mismatch=0.13, missing=0.02, unclear=0.63

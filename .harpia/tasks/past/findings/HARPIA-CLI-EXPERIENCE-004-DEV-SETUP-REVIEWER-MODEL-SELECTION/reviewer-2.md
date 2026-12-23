---
participant_id: reviewer-2
task_id: HARPIA-CLI-EXPERIENCE-004-DEV-SETUP-REVIEWER-MODEL-SELECTION
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 6ac3cc1d57381f149a3599abd9469d6a1582a90aa9147c30b0f766320abdde81
findings:
- id: R2-01-unsanitized-model-echo
  level: Medium
  position: 0
  summary: New dev-setup echo paths print raw model identifiers, exposing sensitive URL components that the established display contract strips elsewhere.
  cause: The new _echo_reviewer_assignment summary and the shared-semantics decline warning interpolate resolved model identifiers directly into typer.echo output, while the diagnostics display path renders the same value class through _identifier, which strips URL userinfo, path, and query components.
  impact: A model identifier that is a URL with userinfo (accepted by both model validators) prints its credentials verbatim to terminal output, transcripts, and CI or harness logs; control characters accepted by the project-model validator can also reach a real TTY unescaped.
  potential_solution: Render the echoed model identifiers in _echo_reviewer_assignment and in the decline warning through the same sanitization diagnostics uses, extracting _identifier into a shared display helper so the rule has one owner; optionally tighten AgentModelDeclaration.validate_identifier to reject control characters like the global-config validator already does.
  references:
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:28
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:105
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:101
  - src/harpia/engine/use_cases/diagnostics.py:40
  - src/harpia/engine/use_cases/diagnostics.py:194
  - src/harpia/engine/use_cases/diagnostics.py:298
  - src/harpia/config/global_config.py:114
  - src/harpia/config/project_config.py:109
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
- id: R2-02-EOF-cancellation-mapping-bypass
  level: Low
  position: 1
  summary: Closed stdin at the new prompts aborts through typer's generic Abort handler instead of the engine EOF/cancellation mapping the acceptance criterion relies on, and the new test cannot tell the difference.
  cause: typer.prompt and typer.confirm convert EOFError into typer.exceptions.Abort inside choose_agents (vendored click termui raises Abort from None), while the engine maps only (EOFError, StopIteration) around the choose_agents call to DeveloperSetupError; the Abort therefore bypasses the engine mapping and is consumed by the CLI runtime's generic handler ('Aborted.', exit 1).
  impact: The documented cancellation classification ('Project-local model selection was cancelled.') never fires at the terminal boundary; automation observes a generic abort instead, which the deferred card-003 exit-code contract cannot build on. The closed-stdin acceptance test asserts only exit_code != 0 plus no project writes and passes whether the engine mapping, the generic Abort handler, or any other failure path is responsible.
  potential_solution: Catch typer.exceptions.Abort (and KeyboardInterrupt) around the choose_agents call and map it to the existing cancellation DeveloperSetupError the way system_one.py handles Abort, then strengthen the closed-stdin test to assert that specific failure classification; alternatively, correct the criterion's premise and record that the terminal boundary relies on the generic abort until card-003 defines the exit-code contract.
  references:
  - src/harpia/engine/use_cases/dev_setup.py:593
  - tests/test_dev_setup.py:2087
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:94
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:120
  - src/harpia/adapters/cli/commands/system_one.py:147
  system_one_review:
    status: alert_detected
    disposition: flagged
    triage:
    - needs_attention
    alerts:
    - REACHABILITY_CONFLICT
    diagnostics: []
- id: R2-03-fresh-decline-warning-asymmetry
  level: Informational
  position: 2
  summary: Declining the second model surfaces the shared-semantics warning only in the one-configured flow; the fresh-setup decline path carries no warning.
  cause: The shared-semantics warning is emitted solely in the len(configured_models) == 1 decline branch of choose_agents; the fresh-setup decline branch returns the single model immediately after the pre-question explanation with no decline-time warning.
  impact: Two decline paths producing the identical shared-reviewer outcome disclose it differently; scope A lists a 'shared-semantics warning when the second model is declined' among the prompt-restructure elements, and only the one-configured path implements it.
  potential_solution: Echo the same shared-semantics warning in the fresh-setup decline branch for symmetry with the one-configured path, or record an explicit scope interpretation that the pre-question explanation substitutes for the decline warning in the fresh flow.
  references:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:100
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:127
  - tests/test_dev_setup.py:1909
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-EXPERIENCE-004-DEV-SETUP-REVIEWER-MODEL-SELECTION
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 6ac3cc1d57381f149a3599abd9469d6a1582a90aa9147c30b0f766320abdde81

## Finding Medium — R2-01-unsanitized-model-echo

- Level: Medium
- Position: 0
- Summary: New dev-setup echo paths print raw model identifiers, exposing sensitive URL components that the established display contract strips elsewhere.
- Cause: The new _echo_reviewer_assignment summary and the shared-semantics decline warning interpolate resolved model identifiers directly into typer.echo output, while the diagnostics display path renders the same value class through _identifier, which strips URL userinfo, path, and query components.
- Impact: A model identifier that is a URL with userinfo (accepted by both model validators) prints its credentials verbatim to terminal output, transcripts, and CI or harness logs; control characters accepted by the project-model validator can also reach a real TTY unescaped.
- Evidence: Isolated probe of the dev setup CLI with installation preference https://user:secret@example.invalid/m (/tmp/opencode/HARPIA-CLI-EXPERIENCE-004-DEV-SETUP-REVIEWER-MODEL-SELECTION/probe_reviewer2.py, case url-model-echo): stdout contains 'Warning: both reviewers will share the single model https://user:secret@example.invalid/m' and 'reviewer: https://user:secret@example.invalid/m (source: project)', while diagnostics renders the identical value as https://example.invalid/[redacted] via _identifier.
- References:
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:28
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:105
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:101
  - src/harpia/engine/use_cases/diagnostics.py:40
  - src/harpia/engine/use_cases/diagnostics.py:194
  - src/harpia/engine/use_cases/diagnostics.py:298
  - src/harpia/config/global_config.py:114
  - src/harpia/config/project_config.py:109
- Violated criterion: Established sanitized-display contract for model identifiers (_identifier: retain opaque IDs while stripping sensitive URL components) and the security boundary against echoing caller-supplied, possibly credential-bearing data; the post-setup report required by acceptance criterion 4 gained new display sites for the same value class without that treatment.
- Detail: Confirmed deviation, not a hypothetical: the value class is demonstrably trusted as potentially sensitive by the codebase itself, since diagnostics routes installation model_preferences and both reviewer slot models through _identifier before display, and that helper's documented purpose is stripping sensitive URL components. The validators do not close the path: GlobalConfig.validate_model_preferences rejects empty, whitespace, and control characters but accepts URL userinfo such as https://user:secret@host/m, and AgentModelDeclaration.validate_identifier rejects only empty and whitespace values, so control characters pass for project models. Reachable inputs for the new echo sites include the operator's own typed input, installation preferences, and existing project.yml models used as suggestions in the suggestion flows, so a cloned repository's project.yml feeds the summary and warning as well. The leak is plain text (no ANSI needed) and was demonstrated live. The ANSI/control-character sub-aspect is weaker: diagnostics' _identifier also passes control characters through, so that exposure class predates this change, and typer's echo strips style codes when output is not a TTY (a second isolated probe showed the escape bytes removed from the summary under CliRunner), meaning escape injection manifests only on a real terminal. The crisp contract breach is therefore the URL-credential inconsistency: the same model value is redacted in status/doctor output but printed with credentials by the new dev-setup summary and warning. Tests assert the echoed text verbatim (tests/test_dev_setup.py:1884, 1909) and would not detect sanitization either way. No acceptance criterion demands unsanitized echo; criterion 4 is satisfied with sanitized values, so this is a security-boundary deviation rather than an acceptance-criteria failure.
- Potential solution: Render the echoed model identifiers in _echo_reviewer_assignment and in the decline warning through the same sanitization diagnostics uses, extracting _identifier into a shared display helper so the rule has one owner; optionally tighten AgentModelDeclaration.validate_identifier to reject control characters like the global-config validator already does.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_budget_exceeded
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

## Finding Low — R2-02-EOF-cancellation-mapping-bypass

- Level: Low
- Position: 1
- Summary: Closed stdin at the new prompts aborts through typer's generic Abort handler instead of the engine EOF/cancellation mapping the acceptance criterion relies on, and the new test cannot tell the difference.
- Cause: typer.prompt and typer.confirm convert EOFError into typer.exceptions.Abort inside choose_agents (vendored click termui raises Abort from None), while the engine maps only (EOFError, StopIteration) around the choose_agents call to DeveloperSetupError; the Abort therefore bypasses the engine mapping and is consumed by the CLI runtime's generic handler ('Aborted.', exit 1).
- Impact: The documented cancellation classification ('Project-local model selection was cancelled.') never fires at the terminal boundary; automation observes a generic abort instead, which the deferred card-003 exit-code contract cannot build on. The closed-stdin acceptance test asserts only exit_code != 0 plus no project writes and passes whether the engine mapping, the generic Abort handler, or any other failure path is responsible.
- Evidence: Isolated probe (probe_reviewer2.py, case eof-at-new-confirm): with input 'model-a\n' the run reaches 'Choose a second distinct model for the reviewer pair? [y/N]:', then stderr shows 'Aborted.', exit code 1, no .harpia writes, and no 'Developer setup failed:' line — proving the engine's except (EOFError, StopIteration) did not fire. Case eof-at-first-prompt shows identical handling at the pre-existing first prompt, confirming no regression versus the pre-change flow.
- References:
  - src/harpia/engine/use_cases/dev_setup.py:593
  - tests/test_dev_setup.py:2087
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:94
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:120
  - src/harpia/adapters/cli/commands/system_one.py:147
- Violated criterion: Acceptance criterion 'Without a terminal, new prompts fail explicitly (no hang): all new prompts stay inside the existing choose_agents call whose EOF/cancellation mapping the engine already handles' — the prompts do stay inside choose_agents and the run fails explicitly without hanging or writing, but the clause that the engine's EOF/cancellation mapping handles them is false for the terminal adapter.
- Detail: Confirmed deviation of the criterion's mechanism clause plus an evidence gap, explicitly not a behavioral regression and not the deferred card-003 contract itself. The observable parts of the criterion hold: no hang, explicit non-zero failure, no partial writes, prompts inside choose_agents. The premise does not: for TerminalDevSetupInteraction, EOF never reaches the engine as EOFError because typer converts it to Abort (typer/_click/termui.py raises Abort from None on EOFError; typer/core.py prints 'Aborted.' and exits 1), so the engine's cancellation mapping at dev_setup.py:593 is only reachable by interaction implementations that surface raw EOFError or StopIteration. The pre-change prompts behaved the same way (probe case eof-at-first-prompt), so current non-TTY behavior is preserved as the task required. The weakness is in the proof: the new test's oracle cannot distinguish the claimed mapping from the generic abort path, so the criterion's justification rests on an assertion contradicted by the runtime path. The codebase already demonstrates the achievable fix: system_one.py:147 catches (click.Abort, typer.Abort, EOFError, KeyboardInterrupt) explicitly. Downstream, the pending card-003 automation/exit-code contract will need this distinction, since 'cancelled at model selection' is currently indistinguishable from any other abort.
- Potential solution: Catch typer.exceptions.Abort (and KeyboardInterrupt) around the choose_agents call and map it to the existing cancellation DeveloperSetupError the way system_one.py handles Abort, then strengthen the closed-stdin test to assert that specific failure classification; alternatively, correct the criterion's premise and record that the terminal boundary relies on the generic abort until card-003 defines the exit-code contract.

### System One evidence

- Status: alert_detected
- Disposition: flagged
- Triage: needs_attention
- Alerts:
  - REACHABILITY_CONFLICT (reachability): The claimed path may be unreachable under the supplied context.
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 314.60209999931976
- Token usage: input: 2574; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.79; margin=0.67; probabilities: aligned=0.79, inconsistent=0.12, insufficient=0.07, unclear=0.02
  - scope_relation: choice=within; dominant_probability=0.78; margin=0.6; probabilities: conflict=0.03, outside=0.18, unclear=0.01, within=0.78
  - reachability: choice=unreachable; dominant_probability=0.98; margin=0.97; probabilities: evidence_missing=0.01, reachable=0.01, unclear=0.0, unreachable=0.98
  - solution_proportionality: choice=proportionate; dominant_probability=0.55; margin=0.18; probabilities: defensive_only=0.03, overengineering=0.04, proportionate=0.55, scope_expansion=0.37, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.49; margin=0.0; probabilities: aligned=0.49, mismatch=0.49, missing=0.01, unclear=0.01

## Finding Informational — R2-03-fresh-decline-warning-asymmetry

- Level: Informational
- Position: 2
- Summary: Declining the second model surfaces the shared-semantics warning only in the one-configured flow; the fresh-setup decline path carries no warning.
- Cause: The shared-semantics warning is emitted solely in the len(configured_models) == 1 decline branch of choose_agents; the fresh-setup decline branch returns the single model immediately after the pre-question explanation with no decline-time warning.
- Impact: Two decline paths producing the identical shared-reviewer outcome disclose it differently; scope A lists a 'shared-semantics warning when the second model is declined' among the prompt-restructure elements, and only the one-configured path implements it.
- Evidence: Isolated probe (probe_reviewer2.py, case fresh-decline, input 'model-a\nn\n'): output shows the intro, the first-model prompt, the shared-versus-independent explanation, and the second-model question, then proceeds directly to the success report with 'Semantics: shared' and no warning line, while tests/test_dev_setup.py:1966 asserts the warning text for the one-configured decline path.
- References:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:100
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:127
  - tests/test_dev_setup.py:1909
- Violated criterion: Scope A prompt-restructure element 'shared-semantics warning when the second model is declined', applied asymmetrically across the fresh and one-configured decline paths; the literal acceptance criteria are nonetheless met.
- Detail: Honest framing: this is a consistency observation against the signed scope text, not an acceptance-criteria failure. Criterion 1 (fresh setup) requires the second-model question to explain that one model is shared and two distinct models are independent; the implementation echoes that explanation immediately before the confirm, satisfying the criterion as written. Criterion 2 requires the decline warning specifically in the one-configured case, which is implemented and tested. The asymmetry remains user-visible: the one-configured decline prints a warning naming the shared model while the fresh decline — same outcome, shared pair — goes straight to the report, where 'Semantics: shared' restates the consequence. Relatedly, the fresh accept path does not validate that the second model is distinct (the question says 'second distinct model' but scope mandates validation only with existing identifier rules), so entering the same identifier twice silently yields shared semantics disclosed only by the summary; this is consistent with the scope's validation rule and is not filed separately. Severity is Informational because the shared consequence is disclosed in the fresh path twice (pre-question explanation and post-setup summary) and no correctness or security property is broken.
- Potential solution: Echo the same shared-semantics warning in the fresh-setup decline branch for symmetry with the one-configured path, or record an explicit scope interpretation that the pre-question explanation substitutes for the decline warning in the fresh flow.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 260.21698599652154
- Token usage: input: 2252; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.81; probabilities: aligned=0.88, inconsistent=0.07, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.83; margin=0.73; probabilities: conflict=0.1, outside=0.06, unclear=0.01, within=0.83
  - reachability: choice=reachable; dominant_probability=0.74; margin=0.55; probabilities: evidence_missing=0.19, reachable=0.74, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.9; margin=0.82; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.9, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=mismatch; dominant_probability=0.49; margin=0.04; probabilities: aligned=0.45, mismatch=0.49, missing=0.02, unclear=0.04

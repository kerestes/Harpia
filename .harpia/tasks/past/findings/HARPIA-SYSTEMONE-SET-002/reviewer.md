---
participant_id: reviewer
task_id: HARPIA-SYSTEMONE-SET-002
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: f7d44f5ec90a4ca16f6579cee84d53d40ab23bd3f0da785050a04674ab2fdffb
findings:
- id: R1-ollaya-explicit-model-substituted-empty-tags
  level: Medium
  position: 0
  summary: '`--provider ollaya --model <id>` silently substitutes a different model when the chosen endpoint reports zero discovered models'
  cause: The shared onboarding coordinator only consults InstallRequest.decider_model in the non-empty discovery branch; its empty-tags branch (src/harpia/install/onboarding.py:280-293) falls through to choose_recommended_model()/bootstrap_model() and never references the requested model. The new use case passes the requested model only through that request (src/harpia/engine/use_cases/set_system_one.py:883-892), so with zero discovered models the explicit-model mode degrades into the interactive recommended-model flow.
  impact: 'On a local Ollaya with no pulled models (a typical fresh-install onboarding state) `harpia systemone set --provider ollaya --model X` neither validates X nor configures X: it prompts for a recommended or manually entered model and can persist a different model after an authorized download. The declared mode behavior (''validate discovery and typed verification before saving'' the requested model) does not hold on this path.'
  potential_solution: 'Honor InstallRequest.decider_model in onboarding.py:280-293: when a requested model exists, either bootstrap that exact model under the existing explicit download authorization or fail with the same ''Selected Ollaya model is not available'' error used elsewhere, instead of entering the recommended-model picker. onboarding.py is inside this task''s permitted extraction whitelist; verify installer callers pass decider_model=None (currently true) so installer behavior stays unchanged, and add a focused test with a zero-model endpoint plus --model asserting the requested model is validated or the call fails without writes.'
  references:
  - src/harpia/install/onboarding.py:280-293
  - src/harpia/engine/use_cases/set_system_one.py:883-892
  - src/harpia/engine/use_cases/set_system_one.py:982-1020
  - /tmp/opencode/HARPIA-SYSTEMONE-SET-002/repro_model_substitution.py
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: R2-credential-compensation-recovery-untested
  level: Medium
  position: 1
  summary: Recovery and incomplete-rollback handling of the non-atomic credential publication and config write are untested despite the task's explicit instruction to test them
  cause: The focused suite exercises credential failures only before any publication (cancellation during secret entry); no test injects a failing secret commit or a failing global-config save, so the compensation branches of _publish_and_save (src/harpia/engine/use_cases/set_system_one.py:724-745) and SystemOneRollbackIncompleteError (lines 70-71) are driven by no test, and the CLI's incomplete-recovery handler (src/harpia/adapters/cli/commands/system_one.py:113-119) is likewise untested.
  impact: The task's top named risk - partial state because credential publication and the config write are not one atomic transaction - has no regression protection. A defect in secret rollback, in config restoration, or in the explicit incomplete-recovery report would pass the architect's green suite undetected, and the acceptance criterion 'failure preserves or explicitly reports incomplete recovery' is supported only by code reading, not by test evidence.
  potential_solution: 'Add focused tests with the existing fakes: (a) make FakeSecretStore''s Commit.commit raise and assert the old secret is restored, the original config bytes are unchanged, and SystemOneError is raised; (b) make commit and rollback both fail and assert SystemOneRollbackIncompleteError carries the incomplete-recovery message (and that the CLI prints the recovery advisory and exits 1); (c) force the config save to fail after deferred publication (e.g., a diverged expected_bytes) and assert the secret was never published.'
  references:
  - src/harpia/engine/use_cases/set_system_one.py:724-745
  - src/harpia/engine/use_cases/set_system_one.py:70-71
  - tests/test_system_one_set.py:155-169
  - src/harpia/adapters/cli/commands/system_one.py:113-119
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R3-stale-undecided-hint-claims-command-unavailable
  level: Low
  position: 2
  summary: Undecided-state guidance still says `harpia systemone set` 'is not yet available' while this task ships that command
  cause: UNDECIDED_HINT (src/harpia/config/global_config.py:25-28) was written by the previous task before the command existed; global_config.py is outside this task's whitelist, so the implementer deliberately left it unchanged and the architect recorded it as a known pre-review limitation (.harpia/tasks/current.md:87,90) that must be surfaced as an explicit finding. tests/test_cli_models.py:91-93 asserts the stale text, so the green full suite actively locks the contradiction in.
  impact: models show, status, and doctor instruct undecided users that 'the planned harpia systemone set command is not yet available' although the command exists as of this change, misdirecting exactly the audience the new command targets.
  potential_solution: 'Approve a narrow whitelist addition covering src/harpia/config/global_config.py and tests/test_cli_models.py:91-93: reword UNDECIDED_HINT to present `harpia systemone set` as the available remedy for the undecided state, update the assertions accordingly, and re-run the focused models/status/doctor tests. Until that approval exists, record the limitation in the task result and do not treat the green suite as evidence the guidance is correct.'
  references:
  - src/harpia/config/global_config.py:25-28
  - src/harpia/engine/use_cases/diagnostics.py:195-196
  - tests/test_cli_models.py:91-93
  - src/harpia/adapters/cli/app.py:55
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R4-credential-flag-accepted-beyond-enumerated-combinations
  level: Informational
  position: 3
  summary: '`--credential` is accepted in combinations the task does not enumerate (`--model X --credential` and `--provider jev --model X --credential`)'
  cause: The use case implements 'Model-only mode (optionally with a Jev credential update)' (src/harpia/engine/use_cases/set_system_one.py:963-981) and threads force_new through the provider=jev branch (lines 1056-1064), while the task text permits `--credential` only 'alone ... for active Jev, optionally combined with `--provider jev`'.
  impact: The accepted input surface is wider than the approved combination matrix. Behavior on the extra combinations appears safe (Jev-only, replacement confirmed, new credential validated before publication, old secret preserved on failure), so this is a scope-clarification matter rather than a safety defect.
  potential_solution: 'Ask the operator to ratify or reject the two extra combinations: if ratified, record them in the task result and add positive tests pinning their safe behavior; if rejected, make `--credential` valid only alone (active Jev) or with `--provider jev`, raising the existing invalid-combination error otherwise, with negative tests asserting no config or secret writes.'
  references:
  - src/harpia/engine/use_cases/set_system_one.py:963-981
  - src/harpia/engine/use_cases/set_system_one.py:1056-1064
  - src/harpia/engine/requests.py:357-368
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-SYSTEMONE-SET-002
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: f7d44f5ec90a4ca16f6579cee84d53d40ab23bd3f0da785050a04674ab2fdffb

## Finding Medium — R1-ollaya-explicit-model-substituted-empty-tags

- Level: Medium
- Position: 0
- Summary: `--provider ollaya --model <id>` silently substitutes a different model when the chosen endpoint reports zero discovered models
- Cause: The shared onboarding coordinator only consults InstallRequest.decider_model in the non-empty discovery branch; its empty-tags branch (src/harpia/install/onboarding.py:280-293) falls through to choose_recommended_model()/bootstrap_model() and never references the requested model. The new use case passes the requested model only through that request (src/harpia/engine/use_cases/set_system_one.py:883-892), so with zero discovered models the explicit-model mode degrades into the interactive recommended-model flow.
- Impact: On a local Ollaya with no pulled models (a typical fresh-install onboarding state) `harpia systemone set --provider ollaya --model X` neither validates X nor configures X: it prompts for a recommended or manually entered model and can persist a different model after an authorized download. The declared mode behavior ('validate discovery and typed verification before saving' the requested model) does not hold on this path.
- Evidence: Supplemental synthetic repro in the isolated workspace (not part of the repository suite): /tmp/opencode/HARPIA-SYSTEMONE-SET-002/repro_model_substitution.py. Case A (endpoint reports models=[]): request model 'winnow:e4b' returned OK with result.model='substitute:model', config decider.model='substitute:model', and the extra prompt 'Select the Ollaya decider model'; the requested model was never checked against discovery. Case B (endpoint reports ['other:model']): the same request correctly raised SystemOneError 'Selected Ollaya model is not available: winnow:e4b' with no config write, showing the criterion holds only in the non-empty branch.
- References:
  - src/harpia/install/onboarding.py:280-293
  - src/harpia/engine/use_cases/set_system_one.py:883-892
  - src/harpia/engine/use_cases/set_system_one.py:982-1020
  - /tmp/opencode/HARPIA-SYSTEMONE-SET-002/repro_model_substitution.py
- Violated criterion: Acceptance criteria 'Both providers discover and verify selected models before configuration writes' and '`systemone set` supports full flow and the explicit provider, model, and credential modes and combinations above', with the mode contract '--provider <ollaya|jev> --model <id>: validate discovery and typed verification before saving'.
- Detail: Tracing the named mode end to end: set_system_one with provider='ollaya' and model=X enters finish_ollaya_provider_flow (set_system_one.py:877-925), which builds InstallRequest(decider_model=X, endpoint_url=None) and calls coordinate_onboarding. Because endpoint_url is None, the flow probes localhost and prompts for a source; after 'Use local Ollaya', discovery is returned and line 268 of onboarding.py branches on tags.models. When tags.models is non-empty, X is validated against discovery and typed-verified via collaborators.verify (criterion satisfied; confirmed in Case B of the repro). When tags.models is empty and the endpoint is local, control reaches the else branch (onboarding.py:280-293), which never reads request.decider_model: it prompts choose_recommended_model(), runs confirm_model/authorize_download/bootstrap_model for the chosen substitute, and returns that substitute as the configured model. The user does confirm each step and the substituted model itself is verified before the config write, so no unverified state persists and no unsafe secret is involved; the defect is that an explicit `--model X` request is dropped without notice and replaced by a different selection flow. The installer is unaffected because its only production caller builds InstallRequest without decider_model (src/harpia/install/installer.py:1392-1397), so honoring decider_model in the empty-tags branch would not change installer behavior. No repository test covers the zero-model + --model combination (tests/test_system_one_set.py only exercises the model-only path and the populated-tags provider flow), so the green suite does not detect this.
- Potential solution: Honor InstallRequest.decider_model in onboarding.py:280-293: when a requested model exists, either bootstrap that exact model under the existing explicit download authorization or fail with the same 'Selected Ollaya model is not available' error used elsewhere, instead of entering the recommended-model picker. onboarding.py is inside this task's permitted extraction whitelist; verify installer callers pass decider_model=None (currently true) so installer behavior stays unchanged, and add a focused test with a zero-model endpoint plus --model asserting the requested model is validated or the call fails without writes.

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

## Finding Medium — R2-credential-compensation-recovery-untested

- Level: Medium
- Position: 1
- Summary: Recovery and incomplete-rollback handling of the non-atomic credential publication and config write are untested despite the task's explicit instruction to test them
- Cause: The focused suite exercises credential failures only before any publication (cancellation during secret entry); no test injects a failing secret commit or a failing global-config save, so the compensation branches of _publish_and_save (src/harpia/engine/use_cases/set_system_one.py:724-745) and SystemOneRollbackIncompleteError (lines 70-71) are driven by no test, and the CLI's incomplete-recovery handler (src/harpia/adapters/cli/commands/system_one.py:113-119) is likewise untested.
- Impact: The task's top named risk - partial state because credential publication and the config write are not one atomic transaction - has no regression protection. A defect in secret rollback, in config restoration, or in the explicit incomplete-recovery report would pass the architect's green suite undetected, and the acceptance criterion 'failure preserves or explicitly reports incomplete recovery' is supported only by code reading, not by test evidence.
- Evidence: Repository grep: tests/ contains no reference to SystemOneRollbackIncompleteError and no failing-commit or failing-save scenario for this use case. tests/test_system_one_set.py:155-169 defines FakeSecretStore.Commit.commit/rollback, but only the success path is exercised (e.g., test_credential_alone_updates_jev_secret_only, line 469); test_credential_alone_failure_preserves_old_secret (lines 489-521) raises EOFError during secret entry, before store.store is ever called, so neither commit failure, rollback, nor SystemOneRollbackIncompleteError is reached.
- References:
  - src/harpia/engine/use_cases/set_system_one.py:724-745
  - src/harpia/engine/use_cases/set_system_one.py:70-71
  - tests/test_system_one_set.py:155-169
  - src/harpia/adapters/cli/commands/system_one.py:113-119
- Violated criterion: Task 'Risk and review': 'Credential publication and config write are not one atomic transaction; test recovery and incomplete rollback.' Related acceptance criterion: 'Credential replacement is confirmed and validated before publication; failure preserves or explicitly reports incomplete recovery.'
- Detail: _publish_and_save (set_system_one.py:682-745) implements three distinct recovery behaviors that the task explicitly asked to have tested: (1) config save fails before deferred publication commits - the secret must remain unpublished and the plain error surfaces; (2) commit.commit() fails and rollback plus config restoration succeed - prior secret and prior config bytes restored, SystemOneError('Jev credential could not be saved'); (3) rollback or config restoration fails - SystemOneRollbackIncompleteError with an explicit incomplete-recovery message. None of these branches is asserted anywhere in the focused suite (tests/test_system_one_set.py) or in the wider tests/ tree for this use case; the only related tests are the pre-existing SecretCommit primitive tests in tests/test_secret_store.py:198-226, which do not cover the use case's compensation logic or its error mapping. The task's verification section asks for focused tests over the perimeter and its risk section singles out this exact scenario, so the missing tests are a confirmed gap in the required evidence rather than a general 'add more tests' preference. I verified by code reading that the compensation logic itself is plausible and fail-closed (a failed commit attempts secret rollback and config restoration and reports incomplete recovery when either fails); the finding is the absent oracle, not a demonstrated behavioral defect.
- Potential solution: Add focused tests with the existing fakes: (a) make FakeSecretStore's Commit.commit raise and assert the old secret is restored, the original config bytes are unchanged, and SystemOneError is raised; (b) make commit and rollback both fail and assert SystemOneRollbackIncompleteError carries the incomplete-recovery message (and that the CLI prints the recovery advisory and exits 1); (c) force the config save to fail after deferred publication (e.g., a diverged expected_bytes) and assert the secret was never published.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 213.60003200061328
- Token usage: input: 2420; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.57; margin=0.18; probabilities: evidence_missing=0.39, reachable=0.57, unclear=0.01, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Low — R3-stale-undecided-hint-claims-command-unavailable

- Level: Low
- Position: 2
- Summary: Undecided-state guidance still says `harpia systemone set` 'is not yet available' while this task ships that command
- Cause: UNDECIDED_HINT (src/harpia/config/global_config.py:25-28) was written by the previous task before the command existed; global_config.py is outside this task's whitelist, so the implementer deliberately left it unchanged and the architect recorded it as a known pre-review limitation (.harpia/tasks/current.md:87,90) that must be surfaced as an explicit finding. tests/test_cli_models.py:91-93 asserts the stale text, so the green full suite actively locks the contradiction in.
- Impact: models show, status, and doctor instruct undecided users that 'the planned harpia systemone set command is not yet available' although the command exists as of this change, misdirecting exactly the audience the new command targets.
- Evidence: src/harpia/config/global_config.py:25-28 defines UNDECIDED_HINT containing 'is not yet available'; it is surfaced by src/harpia/engine/use_cases/model_configuration.py:112 (models show) and src/harpia/engine/use_cases/diagnostics.py:195-196 (status/doctor). The command is registered in src/harpia/adapters/cli/app.py:55 and src/harpia/adapters/cli/commands/system_one.py:50-61. tests/test_cli_models.py:91-93 asserts 'harpia systemone set' and 'not yet available' appear in all three outputs, so the recorded passing suite proves the stale text is produced.
- References:
  - src/harpia/config/global_config.py:25-28
  - src/harpia/engine/use_cases/diagnostics.py:195-196
  - tests/test_cli_models.py:91-93
  - src/harpia/adapters/cli/app.py:55
- Violated criterion: Task objective 'Implement ... the systemone set CLI' delivered together with user-facing guidance contradicting the delivery; the architect hard-gate record (.harpia/tasks/current.md:87,90) requires this known stale hint to be 'treated as an explicit limitation/finding, not silently corrected'.
- Detail: This is the limitation the architect explicitly recorded rather than an unexpected defect: editing global_config.py was outside the permitted files, so leaving the hint stale was the only in-scope action, but shipping `harpia systemone set` makes the hint factually wrong the moment this change lands. The contradiction is not merely cosmetic: the same green suite that validates this delivery asserts the outdated claim (tests/test_cli_models.py:91-93), so 'tests pass' here includes proof of the stale guidance. Severity is Low because the state is acknowledged, no functional behavior breaks, and the remedy is a narrow text/whitelist change; it must nevertheless remain visible in the task result so the guidance is corrected under an approved whitelist instead of being inherited silently.
- Potential solution: Approve a narrow whitelist addition covering src/harpia/config/global_config.py and tests/test_cli_models.py:91-93: reword UNDECIDED_HINT to present `harpia systemone set` as the available remedy for the undecided state, update the assertions accordingly, and re-run the focused models/status/doctor tests. Until that approval exists, record the limitation in the task result and do not treat the green suite as evidence the guidance is correct.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 180.8329360010248
- Token usage: input: 2095; output: 270
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.61; margin=0.42; probabilities: aligned=0.61, inconsistent=0.19, insufficient=0.17, unclear=0.03
  - scope_relation: choice=conflict; dominant_probability=0.43; margin=0.11; probabilities: conflict=0.43, outside=0.32, unclear=0.01, within=0.24
  - reachability: choice=reachable; dominant_probability=0.58; margin=0.36; probabilities: evidence_missing=0.22, reachable=0.58, unclear=0.08, unreachable=0.12
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.63; margin=0.27; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.36, scope_expansion=0.63, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.42; margin=0.04; probabilities: aligned=0.42, mismatch=0.38, missing=0.16, unclear=0.04

## Finding Informational — R4-credential-flag-accepted-beyond-enumerated-combinations

- Level: Informational
- Position: 3
- Summary: `--credential` is accepted in combinations the task does not enumerate (`--model X --credential` and `--provider jev --model X --credential`)
- Cause: The use case implements 'Model-only mode (optionally with a Jev credential update)' (src/harpia/engine/use_cases/set_system_one.py:963-981) and threads force_new through the provider=jev branch (lines 1056-1064), while the task text permits `--credential` only 'alone ... for active Jev, optionally combined with `--provider jev`'.
- Impact: The accepted input surface is wider than the approved combination matrix. Behavior on the extra combinations appears safe (Jev-only, replacement confirmed, new credential validated before publication, old secret preserved on failure), so this is a scope-clarification matter rather than a safety defect.
- Evidence: set_system_one.py:969-981 handles provider=None with model set and credential=True by forcing a Jev re-enrollment bound to the requested model; set_system_one.py:1056-1064 handles provider='jev' with model and credential via force_new=request.credential. The task's command matrix (current.md 'Commands and behavior') enumerates `--credential` alone and `--credential --provider jev` but not these two combinations, and no test pins them as required or forbidden.
- References:
  - src/harpia/engine/use_cases/set_system_one.py:963-981
  - src/harpia/engine/use_cases/set_system_one.py:1056-1064
  - src/harpia/engine/requests.py:357-368
- Violated criterion: Acceptance criterion 'supports full flow and the explicit provider, model, and credential modes and combinations above' read strictly: combinations beyond 'above' are implemented and accepted.
- Detail: The task enumerates the accepted modes as: full interactive flow; --provider P; --model M alone; --provider P --model M; --credential alone (active Jev only); and --credential --provider jev. The implementation additionally accepts --model M --credential and --provider jev --model M --credential, deliberately (the code comment at set_system_one.py:963 names the mode) and with the same safety properties as the enumerated credential paths: credential is a boolean flag never carrying a secret, the stored credential is not implicitly deleted, replacement is confirmed, and the new credential is validated by discovery plus typed liveness before publication. If the operator's matrix was intended as exhaustive, this is an unapproved broadening of the accepted input surface that should be either rejected (with negative tests) or explicitly ratified; if it was intended as illustrative, the implementation is consistent with the objective 'support provider, model and credential updates with safe verification' and no code change is required.
- Potential solution: Ask the operator to ratify or reject the two extra combinations: if ratified, record them in the task result and add positive tests pinning their safe behavior; if rejected, make `--credential` valid only alone (active Jev) or with `--provider jev`, raising the existing invalid-combination error otherwise, with negative tests asserting no config or secret writes.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 204.51184200101125
- Token usage: input: 2109; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.86; margin=0.79; probabilities: aligned=0.86, inconsistent=0.06, insufficient=0.07, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.56; margin=0.17; probabilities: conflict=0.39, outside=0.02, unclear=0.03, within=0.56
  - reachability: choice=reachable; dominant_probability=0.6; margin=0.29; probabilities: evidence_missing=0.31, reachable=0.6, unclear=0.06, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.61; margin=0.27; probabilities: defensive_only=0.03, overengineering=0.0, proportionate=0.61, scope_expansion=0.34, unclear=0.02
  - criterion_relation: choice=mismatch; dominant_probability=0.52; margin=0.08; probabilities: aligned=0.44, mismatch=0.52, missing=0.01, unclear=0.03

---
participant_id: qa-regression-reviewer
task_id: HARPIA-SYSTEMONE-SET-002
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 7eec2cc087863c0a57d82bc9b4e86d46d194ae9107ade7dcfcfd8b54409b5c76
findings:
- id: QA-01
  level: High
  position: 0
  summary: Explicit --provider ollaya --model is ignored when the endpoint reports no models; a recommended model is bootstrapped, verified and saved instead
  cause: set_system_one passes the requested model as InstallRequest.decider_model (src/harpia/engine/use_cases/set_system_one.py:883-892), but the reused coordinator only honors decider_model when tags.models is non-empty; the empty-tags branch (src/harpia/install/onboarding.py:280-293) and the post-install setup branch (onboarding.py:240-256) unconditionally call choose_recommended_model(), so the explicit model never reaches discovery checking, download authorization for that model, bootstrap, or verification in those branches.
  impact: A user running `harpia systemone set --provider ollaya --model <id>` against a reachable local endpoint with an empty catalog (or after a fresh authorized install) gets a successful exit that persists a different, recommended model than requested, after being prompted for a model they already specified. The saved model was discovered/bootstrapped/verified, but it is not the selected model the acceptance criteria require to be validated before saving.
  potential_solution: 'In the Ollaya provider flow, when request_model is not None, thread it into the empty-tags and post-install branches so that exact model is the bootstrap/download/verify target (with the existing download authorization prompt), or fail with a sanitized error and no config write if it is unavailable. Add focused tests: provider=ollaya with explicit model + empty tags asserts the requested model is bootstrapped/verified/persisted; explicit model unavailable after bootstrap asserts no write. Re-run the installer onboarding tests to confirm no installer regression.'
  references:
  - src/harpia/engine/use_cases/set_system_one.py:883
  - src/harpia/engine/use_cases/set_system_one.py:890
  - src/harpia/install/onboarding.py:240
  - src/harpia/install/onboarding.py:280
  - src/harpia/install/onboarding.py:268
  - .harpia/tasks/current.md:33
  - .harpia/tasks/current.md:35
  - .harpia/tasks/current.md:52
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-02
  level: Medium
  position: 1
  summary: Undecided-state guidance still says `harpia systemone set` is 'not yet available' after this task makes it available, and an existing test enshrines the stale text
  cause: UNDECIDED_HINT in src/harpia/config/global_config.py:25-28 was written by task 001 before the command existed and global_config.py is outside the task-002 whitelist, so it was not updated; tests/test_cli_models.py:92-93 still asserts 'not yet available' in models show/status/doctor output, so the architect's green full suite (1767 passed, .harpia/tasks/current.md:90) actively locks in the contradiction.
  impact: Users in the undecided state — the exact population the hint addresses — are told the remedy command does not exist, while `harpia systemone set` now works. models show/status/doctor output remains read-only and the provider value is still correctly reported, so this is misleading guidance rather than a functional break, but it undermines the discoverability purpose of the hint and will confuse operators following diagnostics.
  potential_solution: 'Approve a narrow whitelist addition for src/harpia/config/global_config.py (and tests/test_cli_models.py): reword UNDECIDED_HINT to present `harpia systemone set` as the available remedy, update the ''not yet available'' assertion, and re-run the models-show/status/doctor tests. Until then, record this as a known limitation in the task result rather than treating the green suite as proof the guidance is correct.'
  references:
  - src/harpia/config/global_config.py:25
  - tests/test_cli_models.py:92
  - src/harpia/adapters/cli/app.py:55
  - src/harpia/adapters/cli/commands/system_one.py:50
  - .harpia/tasks/current.md:87
  - .harpia/tasks/current.md:90
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA-03
  level: Medium
  position: 2
  summary: FakeInteraction silently defaults extra choices to the first option and extra confirms to True, so authorization/cancellation tests cannot distinguish prompted consent from exhausted scripts
  cause: 'tests/test_system_one_set.py:93-107: choose() returns options[0] on StopIteration and confirm() returns True on StopIteration. Several tests therefore pass even if production asks additional/different prompts than the scripted sequences, or consumes fewer prompts than intended, because exhaustion is converted into approval/first-choice instead of a test failure.'
  impact: The Ollaya install-authorization evidence (test_ollaya_unavailable_local_requires_install_authorization, tests/test_system_one_set.py:566-596) asserts only that the installer shell ran and provider was written; with confirm() defaulting to True on exhaustion, the test would still pass if the flow asked for more confirmations than scripted or skipped the intended ones, and there is no declined-authorization counterpart proving the negative (no shell, no write). The same masking applies to confirm_model/authorize_download prompts in the full-flow test (test_system_one_set.py:541-563). Authorization is an explicit acceptance criterion, so evidence that cannot fail when consent is bypassed overstates the quality claim.
  potential_solution: Make FakeInteraction fail loudly on exhaustion (raise AssertionError) for choose/confirm/text unless a test explicitly opts into a default, and assert exact prompt consumption where authorizations matter. Add declined-authorization tests for install and download asserting no shell/pull calls and unchanged config bytes. Keep any intentional fallback scoped to non-authorization prompts.
  references:
  - tests/test_system_one_set.py:93
  - tests/test_system_one_set.py:102
  - tests/test_system_one_set.py:541
  - tests/test_system_one_set.py:566
  - src/harpia/install/onboarding.py:227
  - src/harpia/install/onboarding.py:243
  - .harpia/tasks/current.md:38
  - .harpia/tasks/current.md:54
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA-04
  level: Medium
  position: 3
  summary: No repository test exercises credential-commit failure, config-write failure after deferred store, or rollback-incomplete compensation in _publish_and_save
  cause: src/harpia/engine/use_cases/set_system_one.py:682-745 contains multi-branch compensation (published_immediately -> RollbackIncomplete; commit.commit() failure -> rollback secret + restore config; rollback/config-restore failure -> RollbackIncomplete), but tests/test_system_one_set.py only implements never-failing deferred commit/rollback in FakeSecretStore (lines 150-172) and never drives a failure through set_system_one. The task's risk section explicitly requires testing this recovery (current.md:65).
  impact: Credential publication + config write is the task's stated non-atomic transaction risk. If compensation regresses (e.g. config restored but secret left replaced, or vice versa, or the incomplete-recovery error lost), the focused suite stays green and the CLI's incomplete-recovery messaging (system_one.py:113-119) is unproven. A custom probe suggests the happy compensation path currently works, but that evidence is supplemental and not part of the recorded suite.
  potential_solution: Add focused tests with a failing-commit secret store (assert config bytes unchanged, old secret intact, sanitized error, no secret in message), a config-save failure after deferral (e.g. concurrent modification / changed-bytes CAS failure asserting secret not published or RollbackIncomplete as designed), and a rollback-failure case asserting SystemOneRollbackIncompleteError surfaces. Reuse the FakeSecretStore deferred machinery already present.
  references:
  - src/harpia/engine/use_cases/set_system_one.py:682
  - src/harpia/engine/use_cases/set_system_one.py:724
  - src/harpia/engine/use_cases/set_system_one.py:740
  - tests/test_system_one_set.py:150
  - .harpia/tasks/current.md:53
  - .harpia/tasks/current.md:65
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA-05
  level: Low
  position: 4
  summary: 'Focused suite omits several contract negative paths and repeat-run checks: explicit provider+missing model, model-only endpoint unavailable, Jev model-only invalid stored credential, declined Ollaya install/download, and second-run idempotency'
  cause: 'tests/test_system_one_set.py covers model-only unknown Ollaya model (351-362), none/undecided model-only (365-379) and Jev transport-vs-auth for provider selection (447-466), but has no cases for: --provider ollaya/jev --model <missing>; model-only Ollaya when probe() is False (set_system_one.py:987-990); model-only Jev when the stored credential is explicitly rejected (set_system_one.py:1027-1030, interaction=None path); declined install/download authorization in the provider flow; and running the same successful operation twice.'
  impact: Each omitted path is a promised failure/no-write behavior that could regress (e.g. model-only Ollaya falling through to an install prompt, or Jev model-only prompting for a secret despite no interaction) without turning the suite red. Repeat-run behavior is currently correct by inspection/probe (none and model-only second runs report changed=False with no corruption), but nothing in the recorded suite locks it in.
  potential_solution: 'Add small focused tests: provider+missing model for both providers; model-only Ollaya with probe False; model-only Jev with auth-rejected stored credential (assert no secret prompt attempted, no write); declined install and declined download in provider flow; and a repeat-run idempotency test for none and model-only asserting second run changed=False and identical config.'
  references:
  - tests/test_system_one_set.py:351
  - tests/test_system_one_set.py:365
  - src/harpia/engine/use_cases/set_system_one.py:987
  - src/harpia/engine/use_cases/set_system_one.py:1021
  - src/harpia/engine/use_cases/set_system_one.py:1066
  - .harpia/tasks/current.md:34
  - .harpia/tasks/current.md:51
  - .harpia/tasks/current.md:52
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-SYSTEMONE-SET-002
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 7eec2cc087863c0a57d82bc9b4e86d46d194ae9107ade7dcfcfd8b54409b5c76

## Finding High — QA-01

- Level: High
- Position: 0
- Summary: Explicit --provider ollaya --model is ignored when the endpoint reports no models; a recommended model is bootstrapped, verified and saved instead
- Cause: set_system_one passes the requested model as InstallRequest.decider_model (src/harpia/engine/use_cases/set_system_one.py:883-892), but the reused coordinator only honors decider_model when tags.models is non-empty; the empty-tags branch (src/harpia/install/onboarding.py:280-293) and the post-install setup branch (onboarding.py:240-256) unconditionally call choose_recommended_model(), so the explicit model never reaches discovery checking, download authorization for that model, bootstrap, or verification in those branches.
- Impact: A user running `harpia systemone set --provider ollaya --model <id>` against a reachable local endpoint with an empty catalog (or after a fresh authorized install) gets a successful exit that persists a different, recommended model than requested, after being prompted for a model they already specified. The saved model was discovered/bootstrapped/verified, but it is not the selected model the acceptance criteria require to be validated before saving.
- Evidence: Custom isolated probe (not a repository test; /tmp/opencode/HARPIA-SYSTEMONE-SET-002/probe.py, run with uv run python): synthetic config provider=none, FakeGateway(models=()), request provider=ollaya model='ollaya:requested'. Result: result.model='decima:small', persisted config model='decima:small', gateway.verified=['decima:small'], gateway.bootstrapped=['decima:small']; choose_calls show the second prompt was the recommended-model list ('small -> decima:small ...', 'recommended -> winnow:e4b ...'), i.e. 'ollaya:requested' was never10 checked against discovery. The same coordinator branches are reachable in the setup-after-install path (onboarding.py:240-256).
- References:
  - src/harpia/engine/use_cases/set_system_one.py:883
  - src/harpia/engine/use_cases/set_system_one.py:890
  - src/harpia/install/onboarding.py:240
  - src/harpia/install/onboarding.py:280
  - src/harpia/install/onboarding.py:268
  - .harpia/tasks/current.md:33
  - .harpia/tasks/current.md:35
  - .harpia/tasks/current.md:52
- Violated criterion: --provider <ollaya|jev> --model <id>: validate discovery and typed verification before saving; Both providers discover and verify selected models before configuration writes (.harpia/tasks/current.md:35,52)
- Detail: In the non-empty-tags branch the coordinator does honor request.decider_model (it validates membership in tags.models and verifies that model), which is the branch the focused tests exercise. The defect is branch-specific: when tags.models is empty, or when setup was selected and a fresh install is bootstrapped, decider_model is dropped and choose_recommended_model() drives selection, confirm_model and authorize_download for the recommended choice. For the pre-existing installer this may be legacy semantics (decider_model there typically originates from configuration/recommendations), but task 002 exposes decider_model through a new explicit CLI flag whose contract is to configure the named model. Preserving installer behavior does not require the new CLI to silently substitute a model; the use case can treat an explicit request_model as authoritative in these branches (bootstrap/verify exactly that model after download authorization, or fail explicitly if it cannot be made available) while leaving installer callers that pass no explicit model on the recommended path. The probe also shows the failure is not a silent-write-after-error: the command succeeds and writes config, so a user scripting --model gets a wrong-but-plausible global config.
- Potential solution: In the Ollaya provider flow, when request_model is not None, thread it into the empty-tags and post-install branches so that exact model is the bootstrap/download/verify target (with the existing download authorization prompt), or fail with a sanitized error and no config write if it is unavailable. Add focused tests: provider=ollaya with explicit model + empty tags asserts the requested model is bootstrapped/verified/persisted; explicit model unavailable after bootstrap asserts no write. Re-run the installer onboarding tests to confirm no installer regression.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 189.64984199919854
- Token usage: input: 2378; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.87; margin=0.78; probabilities: evidence_missing=0.09, reachable=0.87, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Medium — QA-02

- Level: Medium
- Position: 1
- Summary: Undecided-state guidance still says `harpia systemone set` is 'not yet available' after this task makes it available, and an existing test enshrines the stale text
- Cause: UNDECIDED_HINT in src/harpia/config/global_config.py:25-28 was written by task 001 before the command existed and global_config.py is outside the task-002 whitelist, so it was not updated; tests/test_cli_models.py:92-93 still asserts 'not yet available' in models show/status/doctor output, so the architect's green full suite (1767 passed, .harpia/tasks/current.md:90) actively locks in the contradiction.
- Impact: Users in the undecided state — the exact population the hint addresses — are told the remedy command does not exist, while `harpia systemone set` now works. models show/status/doctor output remains read-only and the provider value is still correctly reported, so this is misleading guidance rather than a functional break, but it undermines the discoverability purpose of the hint and will confuse operators following diagnostics.
- Evidence: grep shows UNDECIDED_HINT='...the planned harpia systemone set command is not yet available.' (global_config.py:25-28) consumed by models show/status/doctor; tests/test_cli_models.py:91-93 asserts 'harpia systemone set' and 'not yet available' in output for all three commands. The new command is registered in src/harpia/adapters/cli/app.py (register_systemone) and documented in src/harpia/adapters/cli/commands/system_one.py:50-61. Architect record already flags this as a known pre-review limitation (.harpia/tasks/current.md:87,90) requiring treatment as an explicit finding rather than silent correction.
- References:
  - src/harpia/config/global_config.py:25
  - tests/test_cli_models.py:92
  - src/harpia/adapters/cli/app.py:55
  - src/harpia/adapters/cli/commands/system_one.py:50
  - .harpia/tasks/current.md:87
  - .harpia/tasks/current.md:90
- Violated criterion: Global config retains schema v1...; existing installer behavior and model show read-only semantics remain intact, with the new set command as the remedy for undecided state (.harpia/tasks/current.md:56 and task-001 hint intent)
- Detail: Severity is Medium rather than High because the state (undecided) and the command name are still printed, no config is written by these read-only surfaces, and the command itself works when invoked directly. It is above Low because the sentence is affirmatively false in shipped user-facing diagnostics and the regression test asserts the falsehood, so a future fix that only edits the hint will turn the suite red until the test is updated — the stale claim is self-perpetuating. Resolution needs a whitelist extension (global_config.py was excluded) or a follow-up card; updating the hint text and the assertions in test_cli_models.py to say the command is available is the expected change.
- Potential solution: Approve a narrow whitelist addition for src/harpia/config/global_config.py (and tests/test_cli_models.py): reword UNDECIDED_HINT to present `harpia systemone set` as the available remedy, update the 'not yet available' assertion, and re-run the models-show/status/doctor tests. Until then, record this as a known limitation in the task result rather than treating the green suite as proof the guidance is correct.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 212.23313699920254
- Token usage: input: 2069; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.77; margin=0.6; probabilities: conflict=0.06, outside=0.17, unclear=0.0, within=0.77
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.72; probabilities: evidence_missing=0.09, reachable=0.81, unclear=0.05, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.51; margin=0.02; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.51, scope_expansion=0.49, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.63; margin=0.39; probabilities: aligned=0.63, mismatch=0.24, missing=0.1, unclear=0.03

## Finding Medium — QA-03

- Level: Medium
- Position: 2
- Summary: FakeInteraction silently defaults extra choices to the first option and extra confirms to True, so authorization/cancellation tests cannot distinguish prompted consent from exhausted scripts
- Cause: tests/test_system_one_set.py:93-107: choose() returns options[0] on StopIteration and confirm() returns True on StopIteration. Several tests therefore pass even if production asks additional/different prompts than the scripted sequences, or consumes fewer prompts than intended, because exhaustion is converted into approval/first-choice instead of a test failure.
- Impact: The Ollaya install-authorization evidence (test_ollaya_unavailable_local_requires_install_authorization, tests/test_system_one_set.py:566-596) asserts only that the installer shell ran and provider was written; with confirm() defaulting to True on exhaustion, the test would still pass if the flow asked for more confirmations than scripted or skipped the intended ones, and there is no declined-authorization counterpart proving the negative (no shell, no write). The same masking applies to confirm_model/authorize_download prompts in the full-flow test (test_system_one_set.py:541-563). Authorization is an explicit acceptance criterion, so evidence that cannot fail when consent is bypassed overstates the quality claim.
- Evidence: tests/test_system_one_set.py:93-99 choose falls back to options[0]; 102-107 confirm falls back to True. test_ollaya_unavailable... (566-596) supplies confirms=(True,True,True) and choices of length 2, then asserts only runner.shell non-empty and decider.provider=='ollaya' — no assertion on model, confirm count, or a declined variant. test_ollaya_full_flow... (541-563) relies on the same fake. Custom probe P1 additionally showed the flow issuing a recommended-model choose that the script never supplied, absorbed by the options[0] fallback.
- References:
  - tests/test_system_one_set.py:93
  - tests/test_system_one_set.py:102
  - tests/test_system_one_set.py:541
  - tests/test_system_one_set.py:566
  - src/harpia/install/onboarding.py:227
  - src/harpia/install/onboarding.py:243
  - .harpia/tasks/current.md:38
  - .harpia/tasks/current.md:54
- Violated criterion: Ollaya...otherwise ask authorize local install or use another endpoint. Preserve explicit install/download authorizations; explicit authorization remains required for install and downloads (.harpia/tasks/current.md:38,54)
- Detail: This is a claim-calibration/evidence-integrity defect, not a proven production bypass: reading production code, install authorization is confirmed via collaborators.confirm (onboarding.py:227-235) and download via authorize_download (onboarding.py:243, 287-288) before any shell/pull. The problem is that the test double structurally cannot distinguish 'user explicitly approved' from 'script ran out and the fake approved anyway', and the positive-only installer test cannot distinguish 'authorization required' from 'authorization ignored'. A regression that dropped a confirmation prompt, reordered prompts, or approved by default would keep these tests green. Negative counterparts (declined install -> no shell/no write; declined download -> no pull/no write; declined model confirm -> no write) are absent for the Ollaya provider flow.
- Potential solution: Make FakeInteraction fail loudly on exhaustion (raise AssertionError) for choose/confirm/text unless a test explicitly opts into a default, and assert exact prompt consumption where authorizations matter. Add declined-authorization tests for install and download asserting no shell/pull calls and unchanged config bytes. Keep any intentional fallback scoped to non-authorization prompts.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 173.30589800076268
- Token usage: input: 2183; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.9; probabilities: conflict=0.0, outside=0.05, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.58; margin=0.34; probabilities: evidence_missing=0.24, reachable=0.58, unclear=0.09, unreachable=0.09
  - solution_proportionality: choice=proportionate; dominant_probability=0.92; margin=0.88; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.92, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Medium — QA-04

- Level: Medium
- Position: 3
- Summary: No repository test exercises credential-commit failure, config-write failure after deferred store, or rollback-incomplete compensation in _publish_and_save
- Cause: src/harpia/engine/use_cases/set_system_one.py:682-745 contains multi-branch compensation (published_immediately -> RollbackIncomplete; commit.commit() failure -> rollback secret + restore config; rollback/config-restore failure -> RollbackIncomplete), but tests/test_system_one_set.py only implements never-failing deferred commit/rollback in FakeSecretStore (lines 150-172) and never drives a failure through set_system_one. The task's risk section explicitly requires testing this recovery (current.md:65).
- Impact: Credential publication + config write is the task's stated non-atomic transaction risk. If compensation regresses (e.g. config restored but secret left replaced, or vice versa, or the incomplete-recovery error lost), the focused suite stays green and the CLI's incomplete-recovery messaging (system_one.py:113-119) is unproven. A custom probe suggests the happy compensation path currently works, but that evidence is supplemental and not part of the recorded suite.
- Evidence: grep of tests/test_system_one_set.py for rollback/commit/RollbackIncomplete finds only the FakeSecretStore Commit class (lines 156-168), which always succeeds; no test injects commit failure, config-save failure, or rollback failure. Production branches at set_system_one.py:713-745 are therefore uncovered by the 19 new focused tests. Supplemental custom probe (/tmp/opencode/HARPIA-SYSTEMONE-SET-002/probe2.py, not a repo test): commit raising after partial publish produced SystemOneError('Jev credential could not be saved'), config bytes unchanged, store restored to OLD_SECRET, events=['commit-fail','rollback'] — demonstrating the path works today but also that the repo suite does not lock it in. Config-save-failure-after-defer and double-failure (RollbackIncomplete) branches were not probed to completion.
- References:
  - src/harpia/engine/use_cases/set_system_one.py:682
  - src/harpia/engine/use_cases/set_system_one.py:724
  - src/harpia/engine/use_cases/set_system_one.py:740
  - tests/test_system_one_set.py:150
  - .harpia/tasks/current.md:53
  - .harpia/tasks/current.md:65
- Violated criterion: Credential replacement is confirmed and validated before publication; failure preserves or explicitly reports incomplete recovery; Credential publication and config write are not one atomic transaction; test recovery and incomplete rollback (.harpia/tasks/current.md:53,65)
- Detail: The existing credential failure test (test_credential_alone_failure_preserves_old_secret, tests/test_system_one_set.py:489-521) covers validation-time failure (bad secret, then EOF on replacement prompt) where nothing was ever deferred for publication — a different, earlier failure point than commit/config compensation. Because both writes are deferred until after validation, the riskiest window is precisely after validation succeeds: config save (expected-bytes CAS in save_global_config) or commitNow failure mid-publish. Until tests inject those failures, acceptance text about preserved/incompletely-recovered state rests on code reading plus the architect's 1767-test pass, neither of which executes these branches with a failing collaborator.
- Potential solution: Add focused tests with a failing-commit secret store (assert config bytes unchanged, old secret intact, sanitized error, no secret in message), a config-save failure after deferral (e.g. concurrent modification / changed-bytes CAS failure asserting secret not published or RollbackIncomplete as designed), and a rollback-failure case asserting SystemOneRollbackIncompleteError surfaces. Reuse the FakeSecretStore deferred machinery already present.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 172.77485900012834
- Token usage: input: 2195; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.61; margin=0.3; probabilities: evidence_missing=0.61, reachable=0.31, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.94; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.96, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Low — QA-05

- Level: Low
- Position: 4
- Summary: Focused suite omits several contract negative paths and repeat-run checks: explicit provider+missing model, model-only endpoint unavailable, Jev model-only invalid stored credential, declined Ollaya install/download, and second-run idempotency
- Cause: tests/test_system_one_set.py covers model-only unknown Ollaya model (351-362), none/undecided model-only (365-379) and Jev transport-vs-auth for provider selection (447-466), but has no cases for: --provider ollaya/jev --model <missing>; model-only Ollaya when probe() is False (set_system_one.py:987-990); model-only Jev when the stored credential is explicitly rejected (set_system_one.py:1027-1030, interaction=None path); declined install/download authorization in the provider flow; and running the same successful operation twice.
- Impact: Each omitted path is a promised failure/no-write behavior that could regress (e.g. model-only Ollaya falling through to an install prompt, or Jev model-only prompting for a secret despite no interaction) without turning the suite red. Repeat-run behavior is currently correct by inspection/probe (none and model-only second runs report changed=False with no corruption), but nothing in the recorded suite locks it in.
- Evidence: No matching tests in tests/test_system_one_set.py for provider+model missing-model, probe-False model-only, or Jev model-only auth rejection; the only negative Ollaya authorization-adjacent test supplies confirms=(True,...) (lines 578-584). Supplemental custom probe P2 (/tmp/opencode/HARPIA-SYSTEMONE-SET-002/probe.py): provider=none run1 changed=True, run2 changed=False; model-only ollaya:new run1 changed=True, run2 changed=False — idempotent today, but unrecorded in the repo suite. Architect full-suite pass (1767 passed, current.md:90) includes these 19 tests; it cannot evidence paths that have no test.
- References:
  - tests/test_system_one_set.py:351
  - tests/test_system_one_set.py:365
  - src/harpia/engine/use_cases/set_system_one.py:987
  - src/harpia/engine/use_cases/set_system_one.py:1021
  - src/harpia/engine/use_cases/set_system_one.py:1066
  - .harpia/tasks/current.md:34
  - .harpia/tasks/current.md:51
  - .harpia/tasks/current.md:52
- Violated criterion: systemone set supports full flow and explicit provider, model, credential modes/combinations; validate discovered model before saving; failed/cancelled flow has no config/secret writes (.harpia/tasks/current.md:51-55)
- Detail: Severity is Low because the production code for these paths reads correctly (explicit membership checks before writes, probe gate before discover/verify, no-interaction Jev validation raising a sanitized invalid-credential error) and the architect's full suite would catch collateral breakage in shared helpers. The gap matters for regression durability: these are exactly the behaviors a later refactor of _publish_and_save or the coordinator branches (see QA-01) could silently change. A compact parametrized set of no-write assertions (config bytes + secret store unchanged) would cover most of them.
- Potential solution: Add small focused tests: provider+missing model for both providers; model-only Ollaya with probe False; model-only Jev with auth-rejected stored credential (assert no secret prompt attempted, no write); declined install and declined download in provider flow; and a repeat-run idempotency test for none and model-only asserting second run changed=False and identical config.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 202.09559300019464
- Token usage: input: 2096; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, inconsistent=0.05, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.59; margin=0.23; probabilities: evidence_missing=0.36, reachable=0.59, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.92; margin=0.86; probabilities: defensive_only=0.06, overengineering=0.0, proportionate=0.92, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

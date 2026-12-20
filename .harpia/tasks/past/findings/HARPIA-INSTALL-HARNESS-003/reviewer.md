---
participant_id: reviewer
task_id: HARPIA-INSTALL-HARNESS-003
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 0f9ba250a944f6c15fb2afa208755614a198597ef8e788525b38a8ea8de96e91
findings:
- id: HAR-REV-001
  level: High
  position: 0
  summary: Downstream workflows broken by removal of HarnessSettings.name are masked by old-contract test fakes and left out of the required affected-workflow disclosure
  cause: HarnessSettings.name was replaced by detected/compatible/registered lists, but dev_setup, implement_stack and bind_skills still read global_config.harness.name from a real GlobalConfig while their tests monkeypatch load_global_config to return SimpleNamespace objects that still provide the removed .name attribute.
  impact: The production 'harpia dev setup', 'harpia implement-stack' and skill-binding flows crash with AttributeError ('HarnessSettings' object has no attribute 'name') on any machine running the new config schema, yet the suite reports those workflows as passing with no skip and no failure, so the authorized intermediate breakage stays hidden from the reconciliation inventory the operator demanded.
  potential_solution: Add these workflows to the affected-workflow inventory with reason (HarnessSettings.name removal) and future owner (card 005 / reconciliation task). Either mark the affected dev_setup/implement_stack/bind_skills tests as skipped with explicit reasons like the other 116, or retarget their fakes to the new HarnessSettings shape while asserting the transitional limitation explicitly, so the suite cannot report green against a removed contract.
  references:
  - src/harpia/engine/use_cases/dev_setup.py:559
  - src/harpia/engine/use_cases/implement_stack.py:110
  - src/harpia/engine/use_cases/bind_skills.py:202
  - src/harpia/config/global_config.py:85
  - tests/test_dev_setup.py:20
  - tests/test_mcp_implement_stack.py:147
  - tests/test_flexible_stack_phase2.py:123
  - .harpia/tasks/current.md:65
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: HAR-REV-002
  level: Medium
  position: 1
  summary: Skip justifications are uniform boilerplate that state no per-test cause, no affected workflow, and name the future owner inconsistently
  cause: All 116 skipped cases carry one of only two identical reason strings ('No global harness; card 005 restores safety checks' or 'No global harness; reconciliation restores safety checks'), which do not record why each specific test requires skipping, what workflow it covers, or a single consistent future owner.
  impact: The operator's requirement to document every skipped test with an explicit reason, affected workflow, and proposed future owner is not met at test granularity; security- and safety-relevant skips (secret redaction, symlink protection, diagnostics privacy) are indistinguishable from routine ones, and 'card 005' versus 'reconciliation' leaves the removal owner ambiguous.
  potential_solution: 'Replace the boilerplate with per-test reasons naming the broken contract (e.g. ''exercises resolve_reviewer_models which reads removed HarnessSettings.name; owner: card 005'') and a single, defined future owner, or attach a durable skip inventory (test id, affected workflow, cause, owner) to the task record; fill result_summary/verification_summary at promotion.'
  references:
  - tests/test_cli_models.py:201
  - tests/test_diagnostics.py:259
  - tests/test_init.py:163
  - tests/test_reviewer_model_resolution.py:424
  - .harpia/tasks/current.md:22
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HAR-REV-003
  level: Low
  position: 2
  summary: HarnessSettings validator accepts duplicate entries in 'compatible' while rejecting duplicates in 'detected' and 'registered'
  cause: validate_harness_outcomes checks len(set(x)) != len(x) only for self.detected and self.registered (global_config.py:95-98); the subset checks do not catch duplicates inside self.compatible, and unlike ContinuationState (continuation_state.py:63-68) no duplicate check exists for that list.
  impact: 'A global config with compatible: [Codex, Codex] passes load_global_config/save_global_config validation, weakening the invariant of the durable machine record; the same state is rejected when carried through ContinuationState, so the two boundaries disagree.'
  potential_solution: Extend validate_harness_outcomes to reject duplicates in self.compatible the same way as detected/registered (or derive the three checks from one helper shared with ContinuationState), and add one negative test asserting compatible duplicates are rejected.
  references:
  - src/harpia/config/global_config.py:94
  - src/harpia/install/continuation_state.py:63
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: HAR-REV-004
  level: Low
  position: 3
  summary: InstallRequest.harness is now silently ignored while the dry-run prototype still validates and records a manually selected harness
  cause: Both installer paths replaced harness selection with require_compatible_harnesses and never read request.harness, but the InstallRequest field remains (contracts.py:134) with no deprecation or rejection, and the dry-run prototype (flow.py:136,177,195; cli.py:32,78-84,105-106) still validates request.harness and plans 'Record the selected harness'.
  impact: A programmatic caller passing InstallRequest(harness='Codex') gets registration across all compatible harnesses with no error or diagnostic, a misleading contract in a task that states no backwards compatibility is required; and the dry-run CLI keeps a manual harness-selection surface ('--harness' / DryRunRequest.harness) inconsistent with the objective of installation without manual harness selection.
  potential_solution: Remove the harness field from InstallRequest (and DryRunRequest/--harness from the prototype, or make the prototype report detection instead of a recorded selection). If any caller still needs the field, reject it explicitly instead of ignoring it, and cover the chosen behavior with a test.
  references:
  - src/harpia/install/contracts.py:134
  - src/harpia/install/installer.py:1055
  - src/harpia/install/flow.py:136
  - src/harpia/install/cli.py:32
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HAR-REV-005
  level: Informational
  position: 4
  summary: Non-success registration dispositions are uniformly labeled 'MCP registration failed', including deliberate skips and preservations
  cause: 'register_installation now warns ''{harness} MCP registration failed: ...'' for every result whose status is not completed/owned (registration.py:151-156), which includes adapter statuses ''skipped'' (e.g. ''Codex executable is unavailable'', codex.py:126-133) and ''preserved'' (conflict preservation); and the zero-success check (registration.py:157-159) treats an all-skipped outcome as total failure.'
  impact: Warnings can misreport a deliberate non-attempt (executable unavailable at registration time) or a conflict preservation as a registration failure; an installation where every harness is 'skipped' fails with 'No harness registration succeeded' even though nothing failed. Also register_harnesses restores per-harness snapshots for 'skipped' results (registration.py:74-75) although the adapter wrote nothing.
  potential_solution: Map dispositions to warnings by status (report 'skipped'/'preserved' with their adapter messages rather than the word 'failed'), decide explicitly whether all-skipped should fail installation, and only restore snapshots for dispositions that may have written (failed/conflicting).
  references:
  - src/harpia/install/registration.py:151
  - src/harpia/install/registration.py:157
  - src/harpia/adapters/harness/codex.py:126
  - src/harpia/adapters/harness/base.py:12
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HAR-REV-006
  level: Informational
  position: 5
  summary: Updated test_jev_enrollment assertion is vacuously true if the OpenCode version probe disappears
  cause: The assertion was tightened from 'assert not runner.calls' to 'assert all(call == ("opencode", "--version") for call, _ in runner.calls)' (tests/test_install_real.py:538); all() over an empty sequence is True, so the assertion cannot detect absence of the version probe, only presence of unexpected calls.
  impact: If a regression removed the OpenCode compatibility probe from this flow, the assertion would still pass; the probe's behavior is covered elsewhere (tests/test_harness_detection_install.py), so the gap is in this test's discriminating power only.
  potential_solution: Assert the expected call sequence explicitly, e.g. assert [call for call, _ in runner.calls] == [('opencode', '--version')], or assert at least one version call plus the exclusion of other calls.
  references:
  - tests/test_install_real.py:538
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
- Task: HARPIA-INSTALL-HARNESS-003
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 0f9ba250a944f6c15fb2afa208755614a198597ef8e788525b38a8ea8de96e91

## Finding High — HAR-REV-001

- Level: High
- Position: 0
- Summary: Downstream workflows broken by removal of HarnessSettings.name are masked by old-contract test fakes and left out of the required affected-workflow disclosure
- Cause: HarnessSettings.name was replaced by detected/compatible/registered lists, but dev_setup, implement_stack and bind_skills still read global_config.harness.name from a real GlobalConfig while their tests monkeypatch load_global_config to return SimpleNamespace objects that still provide the removed .name attribute.
- Impact: The production 'harpia dev setup', 'harpia implement-stack' and skill-binding flows crash with AttributeError ('HarnessSettings' object has no attribute 'name') on any machine running the new config schema, yet the suite reports those workflows as passing with no skip and no failure, so the authorized intermediate breakage stays hidden from the reconciliation inventory the operator demanded.
- Evidence: Synthetic check (uv run python, isolated reproduction) confirms HarnessSettings(detected=[...], ...) raises AttributeError on .name. Runtime call sites: dev_setup.py loads the real config at line 472 (load_global_config(request.global_config_path)) and reads .harness.name at lines 559, 575, 582, 595, 628, 695; implement_stack.py:109-110 does global_config = load_global_config(); harness = global_config.harness.name; bind_skills.py:201-202 does the same. Tests fake the removed contract instead of skipping: tests/test_dev_setup.py:20-22 defines GLOBAL_CONFIG = SimpleNamespace(harness=SimpleNamespace(name="OpenCode", ...)) and monkeypatches module load_global_config at 15+ sites (e.g. line 231); tests/test_mcp_implement_stack.py:147-158 and tests/test_flexible_stack_phase2.py:123-128 monkeypatch load_global_config to SimpleNamespace(harness=SimpleNamespace(name=...)); tests/test_agent_materialization.py:325-331 does the same. None of these files carry skip markers, and none of these workflows (dev setup, implement-stack) appear in the recorded skip breakdown or coverage-gap list in .harpia/tasks/current.md (lines 62-65), which names only init, CLI models, diagnostics, reviewer resolution, skill binding MCP, agent routing, and stack integration tests.
- References:
  - src/harpia/engine/use_cases/dev_setup.py:559
  - src/harpia/engine/use_cases/implement_stack.py:110
  - src/harpia/engine/use_cases/bind_skills.py:202
  - src/harpia/config/global_config.py:85
  - tests/test_dev_setup.py:20
  - tests/test_mcp_implement_stack.py:147
  - tests/test_flexible_stack_phase2.py:123
  - .harpia/tasks/current.md:65
- Violated criterion: Task scope: 'Existing downstream consumers may require follow-up in card 005 and this limitation must be disclosed, not hidden'; operator decision (trail-wide intermediate breakage): 'The implementer must document every affected workflow, skipped test, reason and proposed future owner.'
- Detail: The redesign is authorized to break downstream consumers, so the AttributeError itself is not the defect; the defect is that the breakage is invisible where the process requires it to be visible. Three production use cases (dev_setup, implement_stack, bind_skills) resolve the harness via global_config.harness.name from a genuine load_global_config() result and will raise AttributeError at runtime under the new schema (confirmed with a synthetic run: 'AttributeError: HarnessSettings object has no attribute no attribute name'). Their test files keep the suite green by substituting SimpleNamespace fakes that implement precisely the contract this task removed (tests/test_dev_setup.py:20-22 and 231 ff.; tests/test_mcp_implement_stack.py:147-158; tests/test_flexible_stack_phase2.py:123-128; tests/test_agent_materialization.py:325-331). Because these tests neither fail nor skip, the 116-skip disclosure and the coverage-gap list in .harpia/tasks/current.md do not mention the dev-setup or implement-stack workflows at all, and skill binding appears only via its skipped MCP tests. The operator explicitly required an enumeration of every affected workflow with reason and proposed future owner; a reader of the recorded evidence cannot discover that 'harpia dev setup' and 'harpia implement-stack' are broken, and the green fakes actively assert a contract that no longer exists. Limitation: the implementer's completion report to the architect was not visible to this review; if it named these workflows, the disclosure gap narrows to the repository-visible records, but the test masking remains regardless.
- Potential solution: Add these workflows to the affected-workflow inventory with reason (HarnessSettings.name removal) and future owner (card 005 / reconciliation task). Either mark the affected dev_setup/implement_stack/bind_skills tests as skipped with explicit reasons like the other 116, or retarget their fakes to the new HarnessSettings shape while asserting the transitional limitation explicitly, so the suite cannot report green against a removed contract.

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

## Finding Medium — HAR-REV-002

- Level: Medium
- Position: 1
- Summary: Skip justifications are uniform boilerplate that state no per-test cause, no affected workflow, and name the future owner inconsistently
- Cause: All 116 skipped cases carry one of only two identical reason strings ('No global harness; card 005 restores safety checks' or 'No global harness; reconciliation restores safety checks'), which do not record why each specific test requires skipping, what workflow it covers, or a single consistent future owner.
- Impact: The operator's requirement to document every skipped test with an explicit reason, affected workflow, and proposed future owner is not met at test granularity; security- and safety-relevant skips (secret redaction, symlink protection, diagnostics privacy) are indistinguishable from routine ones, and 'card 005' versus 'reconciliation' leaves the removal owner ambiguous.
- Evidence: Every skip decorator in the changed test files uses one of two identical strings: tests/test_init.py (e.g. line 163) and tests/test_cli.py:601 use 'No global harness; card 005 restores safety checks'; tests/test_cli_models.py (55, 78, 166, 181, 201, 280, 314, 331, ...), tests/test_diagnostics.py (54, 84, 106, ...), tests/test_reviewer_model_resolution.py, tests/test_skill_binding_mcp.py, tests/test_agent_routing_phase3.py:203, and tests/test_stack_integration_phase4.py:178 use 'No global harness; reconciliation restores safety checks'. Examples of safety-relevant tests carrying only that boilerplate: tests/test_cli_models.py:201-202 (test_url_shaped_model_secrets_are_redacted_in_preview), tests/test_diagnostics.py:212 (test_global_config_final_symlink_is_valid_and_used), tests/test_diagnostics.py:259 (test_url_identifiers_redact_credentials), tests/test_reviewer_model_resolution.py:424 (test_symlinked_materialization_reported_unparseable). The task front matter still records result_summary: null and verification_summary: null (.harpia/tasks/current.md:22-23).
- References:
  - tests/test_cli_models.py:201
  - tests/test_diagnostics.py:259
  - tests/test_init.py:163
  - tests/test_reviewer_model_resolution.py:424
  - .harpia/tasks/current.md:22
- Violated criterion: Operator decision (intermediate init breakage and trail-wide intermediate breakage): 'the implementer may mark only init tests that actually require it as skipped, with explicit reasons' and 'must document every affected workflow, skipped test, reason and proposed future owner'; 'Do not silently skip unrelated failures or security and safety checks.'
- Detail: The skips themselves are legitimate in kind (the operator authorized skips for tests genuinely affected by the redesign), they are enumerated at file/level in the task record (33/1/13/26/20/17/3/3 = 116, matching the recorded suite run), and the coverage gaps are summarized by theme. What is missing is the per-test explicit reason the operator demanded: a boilerplate string that names neither the failure cause (AttributeError/ValidationError from the HarnessSettings reshape in the corresponding use case) nor the affected workflow, and that names two different future owners ('card 005' versus 'reconciliation') without defining them. For the security- and safety-relevant skips (redaction, symlink rejection, diagnostics privacy), 'Do not silently skip ... security and safety checks' raises the documentation bar: at present a reader cannot tell from the decorator which safety property is uncovered or who restores it. The two uniform strings are also the only in-repo documentation of the skips, so any richer disclosure in the implementer's completion report is not durable in the repository.
- Potential solution: Replace the boilerplate with per-test reasons naming the broken contract (e.g. 'exercises resolve_reviewer_models which reads removed HarnessSettings.name; owner: card 005') and a single, defined future owner, or attach a durable skip inventory (test id, affected workflow, cause, owner) to the task record; fill result_summary/verification_summary at promotion.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 210.33515199997055
- Token usage: input: 2316; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.89; margin=0.82; probabilities: aligned=0.89, inconsistent=0.07, insufficient=0.03, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.54; margin=0.15; probabilities: conflict=0.05, outside=0.39, unclear=0.02, within=0.54
  - reachability: choice=evidence_missing; dominant_probability=0.33; margin=0.04; probabilities: evidence_missing=0.33, reachable=0.29, unclear=0.22, unreachable=0.16
  - solution_proportionality: choice=proportionate; dominant_probability=0.81; margin=0.66; probabilities: defensive_only=0.01, overengineering=0.03, proportionate=0.81, scope_expansion=0.15, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.51; margin=0.19; probabilities: aligned=0.51, mismatch=0.32, missing=0.14, unclear=0.03

## Finding Low — HAR-REV-003

- Level: Low
- Position: 2
- Summary: HarnessSettings validator accepts duplicate entries in 'compatible' while rejecting duplicates in 'detected' and 'registered'
- Cause: validate_harness_outcomes checks len(set(x)) != len(x) only for self.detected and self.registered (global_config.py:95-98); the subset checks do not catch duplicates inside self.compatible, and unlike ContinuationState (continuation_state.py:63-68) no duplicate check exists for that list.
- Impact: A global config with compatible: [Codex, Codex] passes load_global_config/save_global_config validation, weakening the invariant of the durable machine record; the same state is rejected when carried through ContinuationState, so the two boundaries disagree.
- Evidence: Synthetic check: HarnessSettings(detected=['Codex'], compatible=['Codex','Codex'], registered=['Codex'], model_preferences=[]) is accepted ('duplicate compatible ACCEPTED'), while detected=['Codex','Codex'] raises 'duplicate harnesses'. ContinuationState.__post_init__ explicitly rejects duplicates in both detected_harnesses and compatible_harnesses (src/harpia/install/continuation_state.py:63-68).
- References:
  - src/harpia/config/global_config.py:94
  - src/harpia/install/continuation_state.py:63
- Violated criterion: Acceptance: 'durable machine record that distinguishes availability and registration success' (record invariants must be consistent across the config and continuation boundaries).
- Detail: The new HarnessSettings model is the schema of the machine record the task introduces. Its validator deliberately rejects duplicates in detected and registered and enforces compatible ⊆ detected and registered ⊆ compatible, but omits the duplicate check for compatible. ContinuationState, which feeds the same three lists into the config during installation, validates duplicates for both detected_harnesses and compatible_harnesses. The divergence is reachable through save_global_config, which validates via load_global_config on the temporary file and would accept a hand-edited or corrupted compatible list with repeats. Low severity: the installer itself always writes unique tuples, so exploitation requires an out-of-band config edit, and the harm is a malformed record rather than unsafe behavior.
- Potential solution: Extend validate_harness_outcomes to reject duplicates in self.compatible the same way as detected/registered (or derive the three checks from one helper shared with ContinuationState), and add one negative test asserting compatible duplicates are rejected.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 184.10538300031476
- Token usage: input: 1783; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.04, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.89; probabilities: conflict=0.01, outside=0.05, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.91; margin=0.86; probabilities: evidence_missing=0.05, reachable=0.91, unclear=0.01, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.9; margin=0.85; probabilities: defensive_only=0.05, overengineering=0.01, proportionate=0.9, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.86; margin=0.79; probabilities: aligned=0.86, mismatch=0.07, missing=0.06, unclear=0.01

## Finding Low — HAR-REV-004

- Level: Low
- Position: 3
- Summary: InstallRequest.harness is now silently ignored while the dry-run prototype still validates and records a manually selected harness
- Cause: Both installer paths replaced harness selection with require_compatible_harnesses and never read request.harness, but the InstallRequest field remains (contracts.py:134) with no deprecation or rejection, and the dry-run prototype (flow.py:136,177,195; cli.py:32,78-84,105-106) still validates request.harness and plans 'Record the selected harness'.
- Impact: A programmatic caller passing InstallRequest(harness='Codex') gets registration across all compatible harnesses with no error or diagnostic, a misleading contract in a task that states no backwards compatibility is required; and the dry-run CLI keeps a manual harness-selection surface ('--harness' / DryRunRequest.harness) inconsistent with the objective of installation without manual harness selection.
- Evidence: grep over src shows request.harness consumed only in src/harpia/install/flow.py:136; installer.py's two former uses were removed (installer.py around lines 1055 and 1218 now call require_compatible_harnesses(self._runner) unconditionally). managed_session._request_mapping (managed_session.py:72-84) deliberately excludes harness from the onboarding payload, confirming the field is dead in the real install path. The prototype CLI still exposes --harness ('harness identifier to preview', cli.py:32) and prints 'Preview harness:' (cli.py:105-106); flow.py:177 plans 'Record the selected harness: {harness}'.
- References:
  - src/harpia/install/contracts.py:134
  - src/harpia/install/installer.py:1055
  - src/harpia/install/flow.py:136
  - src/harpia/install/cli.py:32
- Violated criterion: Objective: 'Detect and register all compatible harnesses during installation without manual harness selection'; scope: 'No backwards compatibility is required.'
- Detail: The primary acceptance criterion 'No selection prompt' is satisfied: no harness prompt remains in the installer, the managed onboarding session, or the continuation (verified by grep for prompt.choose call sites and by tests that fail on any choose()). The deviation is narrower: (1) the InstallRequest.harness input is accepted and silently dropped, when the task explicitly says no backwards compatibility is required and the field could have been removed or rejected with a clear error; (2) the non-destructive dry-run prototype (install/cli.py and flow.py) still centers a validated, recorded manual harness selection ('Record the selected harness'), so one installation-facing surface still models selection rather than detection. Note also that tests/test_install_flow.py, named in the implementer perimeter, was not touched, consistent with the prototype being left as-is rather than overlooked.
- Potential solution: Remove the harness field from InstallRequest (and DryRunRequest/--harness from the prototype, or make the prototype report detection instead of a recorded selection). If any caller still needs the field, reject it explicitly instead of ignoring it, and cover the chosen behavior with a test.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 210.82598900011362
- Token usage: input: 1988; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.04, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.75; margin=0.61; probabilities: conflict=0.1, outside=0.14, unclear=0.01, within=0.75
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.67; probabilities: evidence_missing=0.12, reachable=0.79, unclear=0.04, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.74; margin=0.53; probabilities: defensive_only=0.02, overengineering=0.03, proportionate=0.74, scope_expansion=0.21, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.73; margin=0.51; probabilities: aligned=0.73, mismatch=0.22, missing=0.04, unclear=0.01

## Finding Informational — HAR-REV-005

- Level: Informational
- Position: 4
- Summary: Non-success registration dispositions are uniformly labeled 'MCP registration failed', including deliberate skips and preservations
- Cause: register_installation now warns '{harness} MCP registration failed: ...' for every result whose status is not completed/owned (registration.py:151-156), which includes adapter statuses 'skipped' (e.g. 'Codex executable is unavailable', codex.py:126-133) and 'preserved' (conflict preservation); and the zero-success check (registration.py:157-159) treats an all-skipped outcome as total failure.
- Impact: Warnings can misreport a deliberate non-attempt (executable unavailable at registration time) or a conflict preservation as a registration failure; an installation where every harness is 'skipped' fails with 'No harness registration succeeded' even though nothing failed. Also register_harnesses restores per-harness snapshots for 'skipped' results (registration.py:74-75) although the adapter wrote nothing.
- Evidence: registration.py:151-156 builds one warning string for any status != completed or not owned; RegistrationStatus includes 'skipped', 'conflicting', 'preserved' (adapters/harness/registration.py:12-14); codex.py:126-133 and claude_code.py:113-119 return status 'skipped' with message 'executable is unavailable'. Old behavior silently continued on 'skipped' (removed line 'if registration.status == "skipped": continue' visible in the diff of registration.py).
- References:
  - src/harpia/install/registration.py:151
  - src/harpia/install/registration.py:157
  - src/harpia/adapters/harness/codex.py:126
  - src/harpia/adapters/harness/base.py:12
- Violated criterion: Acceptance: 'durable machine record that distinguishes availability and registration success ... do not silently claim failed registration succeeded' (accuracy of the reported dispositions in the other direction).
- Detail: The acceptance criterion about not claiming failures as successes is met (registered lists only completed+owned results, failures surface as warnings). This note records the mirror-image accuracy issue: dispositions the adapters define as non-failures ('skipped' when the harness executable is unavailable at registration, 'preserved' when a user configuration is deliberately left untouched) are reported to the operator as 'MCP registration failed', and a hypothetical all-skipped outcome aborts an otherwise valid installation. Because detection filters on adapter availability moments earlier, 'skipped' should be rare in practice, so this is diagnostic-quality drift rather than behavioral risk; the snapshot restore on 'skipped' is harmless (the adapter wrote nothing) but conceptually wrong. No criterion is violated in a way that changes safe behavior; recorded for the reconciliation pass.
- Potential solution: Map dispositions to warnings by status (report 'skipped'/'preserved' with their adapter messages rather than the word 'failed'), decide explicitly whether all-skipped should fail installation, and only restore snapshots for dispositions that may have written (failed/conflicting).

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 181.15193599987833
- Token usage: input: 1957; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.79; probabilities: aligned=0.88, inconsistent=0.09, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.9; probabilities: conflict=0.02, outside=0.04, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.64; probabilities: evidence_missing=0.11, reachable=0.75, unclear=0.07, unreachable=0.07
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.79; probabilities: defensive_only=0.01, overengineering=0.02, proportionate=0.88, scope_expansion=0.09, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.54; margin=0.13; probabilities: aligned=0.54, mismatch=0.41, missing=0.03, unclear=0.02

## Finding Informational — HAR-REV-006

- Level: Informational
- Position: 5
- Summary: Updated test_jev_enrollment assertion is vacuously true if the OpenCode version probe disappears
- Cause: The assertion was tightened from 'assert not runner.calls' to 'assert all(call == ("opencode", "--version") for call, _ in runner.calls)' (tests/test_install_real.py:538); all() over an empty sequence is True, so the assertion cannot detect absence of the version probe, only presence of unexpected calls.
- Impact: If a regression removed the OpenCode compatibility probe from this flow, the assertion would still pass; the probe's behavior is covered elsewhere (tests/test_harness_detection_install.py), so the gap is in this test's discriminating power only.
- Evidence: tests/test_install_real.py:538 replaces the previous zero-calls assertion; FakeRunner.run records every call (tests/test_install_real.py:44-46), so an empty calls list satisfies all(...) vacuously.
- References:
  - tests/test_install_real.py:538
- Violated criterion: Test honesty: 'assertions that would actually fail if the behavior broke'.
- Detail: The change is a necessary consequence of the new behavior (detection legitimately runs 'opencode --version' through the injected runner) and correctly forbids any non-version call. The residual weakness is that the assertion would also pass if the flow performed no runner calls at all, so it does not prove the version probe happens in this path. Confirmed deviation in assertion strength, not in product behavior.
- Potential solution: Assert the expected call sequence explicitly, e.g. assert [call for call, _ in runner.calls] == [('opencode', '--version')], or assert at least one version call plus the exclusion of other calls.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 181.71945400081313
- Token usage: input: 1553; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, inconsistent=0.03, insufficient=0.05, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.89; margin=0.79; probabilities: conflict=0.01, outside=0.1, unclear=0.0, within=0.89
  - reachability: choice=reachable; dominant_probability=0.68; margin=0.44; probabilities: evidence_missing=0.24, reachable=0.68, unclear=0.05, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.93; margin=0.87; probabilities: defensive_only=0.06, overengineering=0.0, proportionate=0.93, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.69; margin=0.55; probabilities: aligned=0.69, mismatch=0.14, missing=0.14, unclear=0.03

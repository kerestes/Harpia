---
participant_id: reviewer-2
task_id: HARPIA-INSTALL-SIMPLIFIED-004
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 7eb5fa50f14f05101f4dde8a07928575c77ac15d2b8dbe352b762046c437309b
findings:
- id: REV2-01
  level: Medium
  position: 0
  summary: Documented replacement for installer model-preference collection, the harpia models command, raises AttributeError at this tree, so the task outcome 'global model preferences are configured through the models command' is unmet and the changed documentation misdirects users.
  cause: model_configuration.py still references the removed HarnessSettings.name at lines 103, 127-128, and 144 while HarnessSettings now has only detected, compatible, registered, and model_preferences fields. The breakage originates in committed trail work (HarnessSettings.name removal, commit 613b51f) that this diff builds on; model_configuration.py was outside the task whitelist, so the diff neither fixed it nor qualified its documentation claim.
  impact: 'After this change removes installer preference prompts by design, no working path remains to set global model preferences: harpia models show and harpia models set crash on any valid config. Users following docs/installation.md reach an AttributeError, and the Authorization outcome of the task is not delivered by the tree.'
  potential_solution: 'Escalate to the architect, since model_configuration.py is outside this task''s whitelist: either fix the models command in a follow-up card (drop all HarnessSettings.name usage; validate model preferences with the current HarnessSettings fields or a dedicated validator) and keep the docs claim, or in this change qualify docs/installation.md to state that global model preferences are currently not configurable until the models command is repaired. Record the blocker and the chosen owner in the task so the Authorization outcome is not silently unmet.'
  references:
  - docs/installation.md:34
  - src/harpia/engine/use_cases/model_configuration.py:103
  - src/harpia/engine/use_cases/model_configuration.py:127
  - src/harpia/engine/use_cases/model_configuration.py:144
  - .harpia/tasks/current.md:29
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: REV2-02
  level: Low
  position: 1
  summary: Installer-only provider-onboarding code that install no longer uses was kept, including a runnable managed-session CLI that performs provider onboarding and Jev credential enrollment, despite the acceptance criterion to remove installer-only obsolete code after verifying consumers.
  cause: 'The diff removed the managed-session and provider-onboarding paths from Installer.install but stopped short of deleting the now-unreachable machinery: Installer._onboard and its collaborator adapter, the managed_session module entrypoints, and the legacy InstallerFlow planner were retained on the grounds of test consumers and package exports.'
  impact: 'The simplification mandate is only partially delivered: roughly the installer onboarding adapter plus the whole managed onboarding subsystem remain shipped, with a module CLI (python -m harpia.install.managed_session) that still performs provider service calls and Jev secret enrollment, and the Installer constructor still requires ollaya_detector, gpu_detector, gateway, and managed_session_factory collaborators that install never touches. No runtime breakage during install apply.'
  potential_solution: With architect approval beyond this task's whitelist, delete the managed onboarding subsystem (ManagedOnboardingSession, _managed_onboard, the module CLI) and Installer._onboard with _OnboardingCollaborators and the unused installer helpers and constructor seams, keeping onboarding.py's shared functions used by set_system_one.py; separately decide whether InstallerFlow is a retained package API (then document its consumer contract) or obsolete (then remove it and its lazy export). Alternatively record an explicit operator decision to retain these surfaces and amend the criterion.
  references:
  - src/harpia/install/installer.py:543
  - src/harpia/install/installer.py:620
  - src/harpia/install/installer.py:809
  - src/harpia/install/managed_session.py:292
  - src/harpia/install/managed_session.py:750
  - src/harpia/install/flow.py:117
  - src/harpia/install/__init__.py:10
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage:
    - possibly_excessive
    alerts:
    - SOLUTION_SCOPE_EXPANSION
    diagnostics:
    - review_context_unavailable
- id: REV2-03
  level: Informational
  position: 2
  summary: The verification record shows mypy failing at the hard gate with 22 errors and no recorded baseline equivalence, while the task states failures block review and known mypy failures are not passing evidence; review proceeded without a recorded waiver.
  cause: The architect recorded the fresh mypy run (exit 1, 22 errors, attributed to removed HarnessSettings.name/constructor) and explicitly stated no claim of fresh baseline equivalence and 'not waived or reported passing', yet reviews were launched per operator direction without a recorded operator waiver of the 'failures block review' clause.
  impact: It is not established that the 22 fresh mypy errors are the pre-existing set rather than a set that includes errors introduced by this diff, and the gate clause 'failures block review' is in tension with the current process state. This is a transparency/evidence gap, not a demonstrated implementation defect.
  potential_solution: Record in the task either an explicit operator waiver of the 'failures block review' clause for the known migration errors or a mypy comparison showing the fresh 22 errors equal the historical set with none in this diff's files; then the gate limitation is properly evidenced before promotion.
  references:
  - .harpia/tasks/current.md:45
  - .harpia/tasks/current.md:63
  - .harpia/tasks/current.md:64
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
- Task: HARPIA-INSTALL-SIMPLIFIED-004
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 7eb5fa50f14f05101f4dde8a07928575c77ac15d2b8dbe352b762046c437309b

## Finding Medium — REV2-01

- Level: Medium
- Position: 0
- Summary: Documented replacement for installer model-preference collection, the harpia models command, raises AttributeError at this tree, so the task outcome 'global model preferences are configured through the models command' is unmet and the changed documentation misdirects users.
- Cause: model_configuration.py still references the removed HarnessSettings.name at lines 103, 127-128, and 144 while HarnessSettings now has only detected, compatible, registered, and model_preferences fields. The breakage originates in committed trail work (HarnessSettings.name removal, commit 613b51f) that this diff builds on; model_configuration.py was outside the task whitelist, so the diff neither fixed it nor qualified its documentation claim.
- Impact: After this change removes installer preference prompts by design, no working path remains to set global model preferences: harpia models show and harpia models set crash on any valid config. Users following docs/installation.md reach an AttributeError, and the Authorization outcome of the task is not delivered by the tree.
- Evidence: Read-only probe against a valid current-schema config in an isolated /tmp fixture using the repo venv interpreter: show_models and change_models both raise AttributeError 'HarnessSettings' object has no attribute 'name'; HarnessSettings(name=..., model_preferences=...) raises ValidationError (missing detected/compatible/registered, unknown name). No test file references show_models or change_models, so the recorded suite pass cannot contradict this.
- References:
  - docs/installation.md:34
  - src/harpia/engine/use_cases/model_configuration.py:103
  - src/harpia/engine/use_cases/model_configuration.py:127
  - src/harpia/engine/use_cases/model_configuration.py:144
  - .harpia/tasks/current.md:29
- Violated criterion: Authorization and objective: 'Global model preferences are configured through the models command, not installer'; Acceptance criteria: 'Necessary behavior-facing documentation only.'
- Detail: Acceptance criterion 2 of HARPIA-INSTALL-SIMPLIFIED-004 preserves model_preferences on reinstall and the Authorization section explicitly delegates preference configuration to the models command after the installer prompt was removed (install/cli.py and installer.py no longer collect preferences; finalization.py:123-127 preserves them). The delivered tree contains no functioning models command: show_models builds output with config.harness.name (model_configuration.py:103) and change_models constructs HarnessSettings(name=config.harness.name, model_preferences=...) (model_configuration.py:127-128) plus AgentModelDeclaration(agent=config.harness.name, ...) (model_configuration.py:144); every one of these raises AttributeError because HarnessSettings.name no longer exists, and the constructor call itself is also invalid against the new required fields. The AttributeError is not caught (change_models catches only ValidationError), so the CLI surfaces a crash rather than a validation message. The diff's own documentation change asserts the capability: docs/installation.md now tells users to 'use harpia systemone set to configure it later and harpia models to manage model preferences'. I verified the mechanism directly: on a freshly written valid config, both handlers raise AttributeError. The root cause is outside this diff and outside the permitted whitelist (src/harpia/engine/...), and the architect's record notes 22 mypy errors 'related to removed HarnessSettings.name/constructor', so the static fallout is known; however, the record does not state that the runtime command is broken, no follow-up owner is recorded, and the diff nonetheless documents the command as the working replacement. Even if a later card owns the models command repair, the documentation claim added here is false at this tree and should be qualified or the blocker recorded in the task before promotion.
- Potential solution: Escalate to the architect, since model_configuration.py is outside this task's whitelist: either fix the models command in a follow-up card (drop all HarnessSettings.name usage; validate model preferences with the current HarnessSettings fields or a dedicated validator) and keep the docs claim, or in this change qualify docs/installation.md to state that global model preferences are currently not configurable until the models command is repaired. Record the blocker and the chosen owner in the task so the Authorization outcome is not silently unmet.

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

## Finding Low — REV2-02

- Level: Low
- Position: 1
- Summary: Installer-only provider-onboarding code that install no longer uses was kept, including a runnable managed-session CLI that performs provider onboarding and Jev credential enrollment, despite the acceptance criterion to remove installer-only obsolete code after verifying consumers.
- Cause: The diff removed the managed-session and provider-onboarding paths from Installer.install but stopped short of deleting the now-unreachable machinery: Installer._onboard and its collaborator adapter, the managed_session module entrypoints, and the legacy InstallerFlow planner were retained on the grounds of test consumers and package exports.
- Impact: The simplification mandate is only partially delivered: roughly the installer onboarding adapter plus the whole managed onboarding subsystem remain shipped, with a module CLI (python -m harpia.install.managed_session) that still performs provider service calls and Jev secret enrollment, and the Installer constructor still requires ollaya_detector, gpu_detector, gateway, and managed_session_factory collaborators that install never touches. No runtime breakage during install apply.
- Evidence: Call-graph inspection: installer.py:809 _onboard has no caller in install() or anywhere in src except managed_session.py:292 (_managed_onboard); ManagedOnboardingSession.start is invoked only from tests/test_install_onboarding.py lines 670-908; the only spawner of the managed-session module CLI is managed_session.py itself (line 415). InstallerFlow (flow.py:117) has zero production callers (exported at install/__init__.py:10,41-42, consumed only by tests/test_install_simplified.py:45-52), and its own rewritten docstring concedes it is 'not an installation preview'.
- References:
  - src/harpia/install/installer.py:543
  - src/harpia/install/installer.py:620
  - src/harpia/install/installer.py:809
  - src/harpia/install/managed_session.py:292
  - src/harpia/install/managed_session.py:750
  - src/harpia/install/flow.py:117
  - src/harpia/install/__init__.py:10
- Violated criterion: Acceptance criteria: 'Remove installer-only obsolete code/options after verifying consumers; keep shared System One configuration functionality.'
- Detail: Criterion 1 pairs the no-onboarding-in-install-apply requirement (which the diff satisfies: tests/test_install_real.py test_install_never_invokes_provider_collaborators proves the injected-collaborator paths are inert) with a removal mandate for installer-only obsolete code. Verified consumers of the retained surface are test-only or the code's own module entrypoint: onboarding.py's shared functions are legitimately kept because set_system_one.py imports select_provider and coordinate_onboarding and managed_session.py imports enroll_jev_deferred, but the Installer-side adapter (_OnboardingCollaborators plus _probe/_discover/_verify/_recommendations/_choose_model/_confirm_model/_authorize_download/_bootstrap_model, installer.py:543-830) is reachable only through _onboard, whose only caller is the managed onboarding subsystem, which in turn is started only by tests and by its own undocumented module CLI. That CLI remains a live provider-onboarding and Jev credential-enrollment path in the shipped package, exactly the surface the criterion exists to retire. The legacy InstallerFlow planner is a secondary instance of the same cause. A counter-reading exists: the installer collaborators were once described as a compatibility seam for deterministic tests, and package exports could be treated as a retained consumer contract; if the operator deliberately keeps these surfaces, the criterion text should be adjusted rather than left silently unmet. No behavior breaks, hence Low.
- Potential solution: With architect approval beyond this task's whitelist, delete the managed onboarding subsystem (ManagedOnboardingSession, _managed_onboard, the module CLI) and Installer._onboard with _OnboardingCollaborators and the unused installer helpers and constructor seams, keeping onboarding.py's shared functions used by set_system_one.py; separately decide whether InstallerFlow is a retained package API (then document its consumer contract) or obsolete (then remove it and its lazy export). Alternatively record an explicit operator decision to retain these surfaces and amend the criterion.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: possibly_excessive
- Alerts:
  - SOLUTION_SCOPE_EXPANSION (solution_proportionality): The proposed solution may expand the task scope.
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 180.6730569951469
- Token usage: input: 2465; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.8; margin=0.68; probabilities: conflict=0.08, outside=0.12, unclear=0.0, within=0.8
  - reachability: choice=reachable; dominant_probability=0.7; margin=0.5; probabilities: evidence_missing=0.06, reachable=0.7, unclear=0.04, unreachable=0.2
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.86; margin=0.75; probabilities: defensive_only=0.0, overengineering=0.03, proportionate=0.11, scope_expansion=0.86, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.92; probabilities: aligned=0.96, mismatch=0.04, missing=0.0, unclear=0.0

## Finding Informational — REV2-03

- Level: Informational
- Position: 2
- Summary: The verification record shows mypy failing at the hard gate with 22 errors and no recorded baseline equivalence, while the task states failures block review and known mypy failures are not passing evidence; review proceeded without a recorded waiver.
- Cause: The architect recorded the fresh mypy run (exit 1, 22 errors, attributed to removed HarnessSettings.name/constructor) and explicitly stated no claim of fresh baseline equivalence and 'not waived or reported passing', yet reviews were launched per operator direction without a recorded operator waiver of the 'failures block review' clause.
- Impact: It is not established that the 22 fresh mypy errors are the pre-existing set rather than a set that includes errors introduced by this diff, and the gate clause 'failures block review' is in tension with the current process state. This is a transparency/evidence gap, not a demonstrated implementation defect.
- Evidence: Task record lines 63-64: 'uv run mypy: exit 1 ... 22 errors in seven files, all related to removed HarnessSettings.name/constructor; context records 22 historical migration errors, no claim of fresh baseline equivalence' and 'Mypy remains failing; not waived or reported passing', against the hard-gate clause 'Record exit codes ... failures block review'. Static inspection of the diff's own files (finalization.py:123-127, staging.py:531-545, continuation_state.py:37-52) shows only references to existing attributes, so a new-error introduction appears unlikely but is unproven.
- References:
  - .harpia/tasks/current.md:45
  - .harpia/tasks/current.md:63
  - .harpia/tasks/current.md:64
- Violated criterion: Verification ownership: 'Architect hard gate: ... uv run mypy ... Record exit codes, warnings, skips and limitations; failures block review.'
- Detail: The task text simultaneously anticipates known mypy failures ('Existing known trail skips and mypy failures are not passing evidence') and declares that gate failures block review. The recorded run is genuine and transparently reported, but two gaps remain: the fresh error set was never compared against the historical 22 (the architect explicitly disclaims baseline equivalence), and no operator waiver of the blocking clause is recorded even though review launch continued on operator direction. Since the seven error files are not named in the record, a reviewer cannot confirm from the record alone that the diff's files are clean; my static inspection suggests they are, but that is not recorded verification. Resolution is process-level: either record the operator waiver and the error-file list, or re-run mypy with the error set diffed against the historical baseline before promotion.
- Potential solution: Record in the task either an explicit operator waiver of the 'failures block review' clause for the known migration errors or a mypy comparison showing the fresh 22 errors equal the historical set with none in this diff's files; then the gate limitation is properly evidenced before promotion.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 206.78403599595185
- Token usage: input: 2028; output: 275
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.7; margin=0.48; probabilities: aligned=0.7, inconsistent=0.07, insufficient=0.22, unclear=0.01
  - scope_relation: choice=outside; dominant_probability=0.66; margin=0.37; probabilities: conflict=0.04, outside=0.66, unclear=0.01, within=0.29
  - reachability: choice=evidence_missing; dominant_probability=0.76; margin=0.63; probabilities: evidence_missing=0.76, reachable=0.13, unclear=0.07, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.86; margin=0.78; probabilities: defensive_only=0.08, overengineering=0.01, proportionate=0.86, scope_expansion=0.04, unclear=0.01
  - criterion_relation: choice=mismatch; dominant_probability=0.44; margin=0.08; probabilities: aligned=0.16, mismatch=0.44, missing=0.36, unclear=0.04

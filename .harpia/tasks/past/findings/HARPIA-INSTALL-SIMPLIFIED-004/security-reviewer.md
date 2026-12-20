---
participant_id: security-reviewer
task_id: HARPIA-INSTALL-SIMPLIFIED-004
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 652fa3bc62426e7a61c92f69ec2e383cc3e643b6c697f24d0257cf3fc995b6aa
findings:
- id: SEC-INSTALL-SIMPLIFIED-004-001
  level: Low
  position: 0
  summary: Obsolete managed onboarding with Jev secret enrollment and curl-to-shell Ollaya installation remains executable outside install apply
  cause: Installer.install() was simplified to always use provider undecided and no longer invokes onboarding, but the installer-only managed-session module and Installer onboarding collaborators were retained. ManagedOnboardingSession/_managed_onboard still select providers, enroll Jev credentials with deferred secret commit, run Ollaya onboarding including GPU probing and model bootstrap, and expose a module main entrypoint; Installer._OnboardingCollaborators.install_ollaya still executes a curl piped to sh constant via run_shell.
  impact: The shipped code retains a privileged local execution and credential-handling path that the task required removing as installer-only obsolete code. It is not reachable from Installer.install() or install.sh --apply in the inspected diff, and invoking it requires local code execution as the user, so no remote exploit path is established. Residual risk is accidental or future re-wiring of this dead path, maintainer confusion treating it as supported, and continued exposure of a curl|sh installer and secret-enrollment flow in the managed runtime contrary to the no-onboarding/no-secrets-access-in-installer criterion.
  potential_solution: 'Remove the installer-only managed onboarding surface after re-verifying consumers: delete or retire ManagedOnboardingSession/_managed_onboard and its module main, the Installer managed_session_factory seam, and Installer onboarding-only collaborators/methods not used by shared System One configuration (set_system_one uses onboarding.py/coordinate_onboarding and installer gateway/runner classes, which should be kept). Update tests/test_install_onboarding.py retained managed-session cases to assert the entrypoint is gone rather than exercising enrollment/curl|sh. If the operator/architect intentionally retains managed_session for a downstream card, record that disposition explicitly in the task and narrow its entrypoint so it cannot enroll secrets or shell-install Ollaya.'
  references:
  - src/harpia/install/installer.py:58
  - src/harpia/install/installer.py:568
  - src/harpia/install/installer.py:630
  - src/harpia/install/installer.py:809
  - src/harpia/install/installer.py:957
  - src/harpia/install/managed_session.py:244
  - src/harpia/install/managed_session.py:292
  - src/harpia/install/managed_session.py:749
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-INSTALL-SIMPLIFIED-004
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 652fa3bc62426e7a61c92f69ec2e383cc3e643b6c697f24d0257cf3fc995b6aa

## Finding Low — SEC-INSTALL-SIMPLIFIED-004-001

- Level: Low
- Position: 0
- Summary: Obsolete managed onboarding with Jev secret enrollment and curl-to-shell Ollaya installation remains executable outside install apply
- Cause: Installer.install() was simplified to always use provider undecided and no longer invokes onboarding, but the installer-only managed-session module and Installer onboarding collaborators were retained. ManagedOnboardingSession/_managed_onboard still select providers, enroll Jev credentials with deferred secret commit, run Ollaya onboarding including GPU probing and model bootstrap, and expose a module main entrypoint; Installer._OnboardingCollaborators.install_ollaya still executes a curl piped to sh constant via run_shell.
- Impact: The shipped code retains a privileged local execution and credential-handling path that the task required removing as installer-only obsolete code. It is not reachable from Installer.install() or install.sh --apply in the inspected diff, and invoking it requires local code execution as the user, so no remote exploit path is established. Residual risk is accidental or future re-wiring of this dead path, maintainer confusion treating it as supported, and continued exposure of a curl|sh installer and secret-enrollment flow in the managed runtime contrary to the no-onboarding/no-secrets-access-in-installer criterion.
- Evidence: Installer.install at src/harpia/install/installer.py:957-1025 constructs ContinuationState(provider='undecided', endpoint_url=None, model=None) and never calls _onboard, managed session, enroll_jev, or select_provider; tests/test_install_real.py test_install_never_invokes_provider_collaborators confirms injected Ollaya/GPU/gateway collaborators are not accessed during install. However src/harpia/install/managed_session.py:244-265 _managed_onboard still calls select_provider and enroll_jev_deferred, :291-296 calls installer._onboard, and :749-764 provides a python -m harpia.install.managed_session main entrypoint. src/harpia/install/installer.py:58 defines OFFICIAL_OLLAYA_INSTALLER_COMMAND as 'curl -fsSL https://ollaya.dev/install.sh | sh', :568-577 install_ollaya executes it via run_shell, :630/:639 retain an unused managed_session_factory seam, and :809-816 _onboard delegates to coordinate_onboarding. A src-wide grep found no production consumer of ManagedOnboardingSession/_managed_onboard besides managed_session.py itself and the retained factory field; shared onboarding used by harpia systemone set lives in onboarding.py/set_system_one and does not need the managed-session installer wrapper.
- References:
  - src/harpia/install/installer.py:58
  - src/harpia/install/installer.py:568
  - src/harpia/install/installer.py:630
  - src/harpia/install/installer.py:809
  - src/harpia/install/installer.py:957
  - src/harpia/install/managed_session.py:244
  - src/harpia/install/managed_session.py:292
  - src/harpia/install/managed_session.py:749
- Violated criterion: Task acceptance: no provider onboarding, secrets access, provider service calls, model selection/download, GPU probes, or global model questions in install apply including injected-collaborator paths, and remove installer-only obsolete code/options after verifying consumers while keeping shared System One configuration functionality.
- Detail: Positive verification: the production install apply path itself is clean. Installer.install() at installer.py:999-1025 only detects harnesses, asks the single config-write authorization, and stages an undecided ContinuationState with null endpoint/model and unknown compute; staging copies a prior config safely (O_NOFOLLOW|O_NONBLOCK, regular-file check at staging.py:532-545) and finalization preserves a validated decider (finalization.py:82-88,123-128). The finding is only that removal is incomplete: the managed-session subprocess protocol remains importable and executable as a module main, Installer retains _onboard/_bootstrap_model/_choose_model/_confirm_model/_authorize_download and _OnboardingCollaborators (including the curl|sh install_ollaya implementation at installer.py:568-577), and the managed_session_factory constructor seam at installer.py:630-639 is retained but unused by install(). Tests in tests/test_install_onboarding.py still exercise these paths, which preserves the obsolete surface. Because invocation requires already having local code execution as the invoking user and install.sh --apply does not reach it, severity is Low rather than higher; there is no evidence of a network- or peer-controlled trigger in the changed scope.
- Potential solution: Remove the installer-only managed onboarding surface after re-verifying consumers: delete or retire ManagedOnboardingSession/_managed_onboard and its module main, the Installer managed_session_factory seam, and Installer onboarding-only collaborators/methods not used by shared System One configuration (set_system_one uses onboarding.py/coordinate_onboarding and installer gateway/runner classes, which should be kept). Update tests/test_install_onboarding.py retained managed-session cases to assert the entrypoint is gone rather than exercising enrollment/curl|sh. If the operator/architect intentionally retains managed_session for a downstream card, record that disposition explicitly in the task and narrow its entrypoint so it cannot enroll secrets or shell-install Ollaya.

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

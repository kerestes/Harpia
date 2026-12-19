---
participant_id: security-reviewer
task_id: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 2bc842ae03d0f7d516d15cb6b5460d6246fab6c10bf29353c1fe9f2c674251f8
findings:
- id: SEC-CORR-INIT-005-001
  level: Low
  position: 0
  summary: Unexpected System One failures can still disclose raw exception text
  cause: 'The corrective sanitization boundary is incomplete: set_system_one forwards the text of RealInstallError and InstallError directly, and configure_undecided_system_one invokes the supplied system_one_interaction factory outside its broad sanitizing try block.'
  impact: A provider/collaborator or interaction boundary failure can expose arbitrary diagnostic content, such as a sensitive model, endpoint detail, local path, or other adapter-provided text, instead of the bounded System One failure message required by the task. The factory path can also escape as an uncaught raw exception.
  potential_solution: Map RealInstallError and InstallError to fixed, provider-neutral diagnostics (while retaining only deliberate safe categories such as the existing cancellation and credential/storage messages), and move interaction-factory construction inside the sanitizing try block. Catch unexpected factory/interaction errors as the fixed setup-failed diagnostic, while preserving EOF/StopIteration/KeyboardInterrupt as cancellation. Add focused tests for a raw provider exception and a factory exception containing a synthetic sensitive marker, asserting the marker is absent.
  references:
  - src/harpia/engine/use_cases/set_system_one.py:1109-1118
  - src/harpia/engine/use_cases/harness_selection.py:141-175
  - .harpia/tasks/current.md:159-160
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 2bc842ae03d0f7d516d15cb6b5460d6246fab6c10bf29353c1fe9f2c674251f8

## Finding Low — SEC-CORR-INIT-005-001

- Level: Low
- Position: 0
- Summary: Unexpected System One failures can still disclose raw exception text
- Cause: The corrective sanitization boundary is incomplete: set_system_one forwards the text of RealInstallError and InstallError directly, and configure_undecided_system_one invokes the supplied system_one_interaction factory outside its broad sanitizing try block.
- Impact: A provider/collaborator or interaction boundary failure can expose arbitrary diagnostic content, such as a sensitive model, endpoint detail, local path, or other adapter-provided text, instead of the bounded System One failure message required by the task. The factory path can also escape as an uncaught raw exception.
- Evidence: I ran a supplemental isolated probe in /tmp/opencode/HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001/security_probe.py using a temporary synthetic global config. Monkeypatching coordinate_onboarding to raise RealInstallError('SYNTHETIC-SENSITIVE-DIAGNOSTIC') produced SystemOneError with exactly that text. A synthetic interaction whose system_one_interaction() raised RuntimeError('SYNTHETIC-SENSITIVE-FACTORY-DIAGNOSTIC') escaped configure_undecided_system_one as a RuntimeError with the exact raw text. This was not a repository-suite rerun and did not modify repository files.
- References:
  - src/harpia/engine/use_cases/set_system_one.py:1109-1118
  - src/harpia/engine/use_cases/harness_selection.py:141-175
  - .harpia/tasks/current.md:159-160
- Violated criterion: Unexpected System One errors do not expose raw exception text and cancellation is reported distinctly.
- Detail: The outer harness-selection wrapper sanitizes exceptions raised during the set_system_one call, but that does not make the shared System One use case safe for its direct CLI/engine callers: lines 1109-1118 construct a public SystemOneError from str(exc) for RealInstallError and InstallError. The provider onboarding code has messages that interpolate selected/provider-reported model identifiers, and an injected or future collaborator can carry arbitrary diagnostic text. Separately, the factory call at harness_selection.py:144 occurs before the try beginning at line 152, so an unexpected exception while constructing the interaction bypasses the intended 'System One setup failed; no project files were written.' message entirely. These are reachable error paths in the changed System One interaction boundary and are directly demonstrated by the isolated probe.
- Potential solution: Map RealInstallError and InstallError to fixed, provider-neutral diagnostics (while retaining only deliberate safe categories such as the existing cancellation and credential/storage messages), and move interaction-factory construction inside the sanitizing try block. Catch unexpected factory/interaction errors as the fixed setup-failed diagnostic, while preserving EOF/StopIteration/KeyboardInterrupt as cancellation. Add focused tests for a raw provider exception and a factory exception containing a synthetic sensitive marker, asserting the marker is absent.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 197.14939900222817
- Token usage: input: 2077; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.63; probabilities: evidence_missing=0.17, reachable=0.8, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0

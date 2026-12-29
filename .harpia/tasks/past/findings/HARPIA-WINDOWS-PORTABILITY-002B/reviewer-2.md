---
participant_id: reviewer-2
task_id: HARPIA-WINDOWS-PORTABILITY-002B
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_13811393e0c642e9a1f1fd8b7a3120b3
submission_sha256: 9feac9b15b4d2cebc303a21e0d691b728b06ff61900a8dcc208ef8eaadd85f21
findings:
- id: R2-001
  level: Low
  position: 0
  summary: Secret-path fail-closed check narrows the public substitution seam to the concrete LinuxPaths class
  cause: src/harpia/config/paths.py:29-32 gates secret_directory_path on isinstance(linux paths object, LinuxPaths) instead of a capability or platform-identity check, so only objects of that exact class may provide a secrets location even though the selector seam is documented as substitutable.
  impact: Any provider-level substitution through select_platform_paths (the seam pinned by tests/test_platform_paths.py:67-77) makes secret_directory_path raise 'Windows credential storage is not implemented' even on Linux and even when the substitute implements a valid secrets method, while every other public path function in the same module honors the substitute. No recorded test breaks today (existing substitutions patch LinuxPaths.secrets or the module-level name), so this is a seam-compatibility regression with latent impact on future platform providers and test doubles, not a demonstrated production failure.
  potential_solution: Gate the Windows refusal on the selected platform identity (for example by having the selector or provider expose platform identity) or on capability (getattr of a secrets method) rather than on the concrete LinuxPaths class; alternatively, explicitly document that provider-level substitution is unsupported for secret_directory_path and pin that contract with a test so the narrowed seam is deliberate and visible.
  references:
  - src/harpia/config/paths.py:29
  - src/harpia/config/paths.py:31
  - src/harpia/config/platform_paths.py:72
  - tests/test_platform_paths.py:67
  - tests/test_platform_paths.py:127
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: R2-002
  level: Low
  position: 1
  summary: Native Windows evidence has no external oracle pinning the resolved base to Local AppData; a wrong known folder would pass every native assertion
  cause: tests/test_windows_platform_paths.py:126-141 validates the known-folder result only by shape and self-consistency (absolute-ness, data.name == 'Harpia', managed == data.parent / 'Programs' / 'Harpia', and agreement between the parent process and the -S subprocess), and both sides of every comparison use the same _local_app_data query.
  impact: The acceptance claim that the managed root is Windows Local AppData/Programs/Harpia and the durable root is Local AppData/Harpia rests on code inspection only. If a regression swapped the FOLDERID constant, the SHGetKnownFolderPath flags, or the query semantics to return a different known folder (for example Roaming AppData), the complete native battery would still report 8 passed, so the recorded native gate cannot detect wrong-location behavior.
  potential_solution: In test_native_known_folder_and_dependency_light_bootstrap, assert the resolved base equals or is consistent with the process's real %LOCALAPPDATA% as a test-only oracle, and/or add a unit assertion that the FOLDERID constant used by _local_app_data equals the documented FOLDERID_LocalAppData value, so a wrong-folder regression fails the gate.
  references:
  - tests/test_windows_platform_paths.py:126
  - tests/test_windows_platform_paths.py:133
  - tests/test_windows_platform_paths.py:134
  - src/harpia/config/windows_paths.py:13
  - src/harpia/config/windows_paths.py:28
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: R2-003
  level: Informational
  position: 2
  summary: Known-folder query normalizes only some failures to its documented RuntimeError; ctypes-level errors surface raw
  cause: src/harpia/config/windows_paths.py:38 catches only (AttributeError, OSError, ValueError) around the SHGetKnownFolderPath call; failures such as ctypes.ArgumentError or TypeError raised from the ctypes call boundary propagate unwrapped, and a RuntimeError raised by the call path propagates without the module's 'Local AppData location is unavailable/invalid' text.
  impact: For an invalid or unavailable location the caller does not always receive the documented explicit error type and message, which weakens the error half of the fail-closed contract and complicates callers distinguishing deferred-feature NotImplementedError from location failures. Behavior remains fail-closed (no fallback occurs), so the impact is diagnostic quality only.
  potential_solution: Wrap the entire query body (including the ctypes call) and normalize all failures into the documented RuntimeError, or extend the caught exception set to include TypeError and ctypes.ArgumentError, preserving the current fail-closed behavior and the existing messages.
  references:
  - src/harpia/config/windows_paths.py:10
  - src/harpia/config/windows_paths.py:28
  - src/harpia/config/windows_paths.py:31
  - src/harpia/config/windows_paths.py:38
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-WINDOWS-PORTABILITY-002B
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_13811393e0c642e9a1f1fd8b7a3120b3
- Submission SHA-256: 9feac9b15b4d2cebc303a21e0d691b728b06ff61900a8dcc208ef8eaadd85f21

## Finding Low — R2-001

- Level: Low
- Position: 0
- Summary: Secret-path fail-closed check narrows the public substitution seam to the concrete LinuxPaths class
- Cause: src/harpia/config/paths.py:29-32 gates secret_directory_path on isinstance(linux paths object, LinuxPaths) instead of a capability or platform-identity check, so only objects of that exact class may provide a secrets location even though the selector seam is documented as substitutable.
- Impact: Any provider-level substitution through select_platform_paths (the seam pinned by tests/test_platform_paths.py:67-77) makes secret_directory_path raise 'Windows credential storage is not implemented' even on Linux and even when the substitute implements a valid secrets method, while every other public path function in the same module honors the substitute. No recorded test breaks today (existing substitutions patch LinuxPaths.secrets or the module-level name), so this is a seam-compatibility regression with latent impact on future platform providers and test doubles, not a demonstrated production failure.
- Evidence: Isolated probe in /tmp/opencode/HARPIA-WINDOWS-PORTABILITY-002B/reviewer-2/probe1.py over the frozen tree: a Protocol-complete provider substituted via platform_paths.select_platform_paths yielded managed_installation_path() == /custom/managed but secret_directory_path() raising NotImplementedError('Windows credential storage is not implemented') on the Linux host. Class-level substitutions in tests/test_platform_paths.py:127-141 still work, confirming the narrowing is specific to provider-level substitution.
- References:
  - src/harpia/config/paths.py:29
  - src/harpia/config/paths.py:31
  - src/harpia/config/platform_paths.py:72
  - tests/test_platform_paths.py:67
  - tests/test_platform_paths.py:127
- Violated criterion: Acceptance criterion 4: shared contract does not require file-based secrets; Linux secret path and public substitution behavior remain compatible.
- Detail: The change correctly removed secrets from the PlatformPaths protocol and made Windows secret access fail explicitly, but expressed the Windows guard as a concrete-class isinstance check rather than as a platform or capability decision. Because paths.py routes every other public function through the same selected provider object, the seam now behaves inconsistently: substituting a custom provider is honored for managed root, data root, coordination index, venv and config, but silently converts secret_directory_path into a Windows-specific NotImplementedError regardless of the running platform. The currently pinned substitution contract (patching LinuxPaths.secrets and paths.user_data_path, tests/test_platform_paths.py:127-141) remains compatible, so the recorded suite cannot expose this; the divergence appears only for the provider-object form of substitution that test_legacy_resolution_uses_selector_on_linux_and_retains_non_linux_behavior establishes as a supported seam. The message is also misleading in the non-Windows failure case, since it blames Windows credential storage when a non-LinuxPaths provider was simply substituted or selected.
- Potential solution: Gate the Windows refusal on the selected platform identity (for example by having the selector or provider expose platform identity) or on capability (getattr of a secrets method) rather than on the concrete LinuxPaths class; alternatively, explicitly document that provider-level substitution is unsupported for secret_directory_path and pin that contract with a test so the narrowed seam is deliberate and visible.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 543.9173509948887
- Token usage: input: 2107; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.89; probabilities: conflict=0.01, outside=0.05, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.59; probabilities: evidence_missing=0.17, reachable=0.76, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.93; margin=0.89; probabilities: defensive_only=0.02, overengineering=0.01, proportionate=0.93, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.92; margin=0.85; probabilities: aligned=0.92, mismatch=0.07, missing=0.01, unclear=0.0

## Finding Low — R2-002

- Level: Low
- Position: 1
- Summary: Native Windows evidence has no external oracle pinning the resolved base to Local AppData; a wrong known folder would pass every native assertion
- Cause: tests/test_windows_platform_paths.py:126-141 validates the known-folder result only by shape and self-consistency (absolute-ness, data.name == 'Harpia', managed == data.parent / 'Programs' / 'Harpia', and agreement between the parent process and the -S subprocess), and both sides of every comparison use the same _local_app_data query.
- Impact: The acceptance claim that the managed root is Windows Local AppData/Programs/Harpia and the durable root is Local AppData/Harpia rests on code inspection only. If a regression swapped the FOLDERID constant, the SHGetKnownFolderPath flags, or the query semantics to return a different known folder (for example Roaming AppData), the complete native battery would still report 8 passed, so the recorded native gate cannot detect wrong-location behavior.
- Evidence: Reading of tests/test_windows_platform_paths.py:130-141 shows all native assertions derive expected values from the same selected provider they exercise; no comparison against the process's real LOCALAPPDATA value or a pinned GUID expectation exists anywhere in the file. Independent verification during this review (Microsoft KNOWNFOLDERID documentation) confirms GUID F1B32785-6FBA-4FCF-9D55-7B8E7F157091 is FOLDERID_LocalAppData and that uuid.UUID(...).bytes_le matches the native GUID memory layout, so the implementation constant is currently correct; the gap is in the evidence, not the constant.
- References:
  - tests/test_windows_platform_paths.py:126
  - tests/test_windows_platform_paths.py:133
  - tests/test_windows_platform_paths.py:134
  - src/harpia/config/windows_paths.py:13
  - src/harpia/config/windows_paths.py:28
- Violated criterion: Acceptance criterion 2 (managed root is Windows Local AppData/Programs/Harpia; durable root is Local AppData/Harpia) as required to be verified by acceptance criterion 5 (native focused tests verify actual supported path behavior).
- Detail: The task requires the native focused tests to verify actual supported path behavior for the approved layout. The implemented native test establishes internal consistency (known-folder query, dependency-light -S agreement, non-overlap, no creation) but every oracle is self-referential: expected paths are recomputed from the same code path under test. A test that would pass even when the behavior is wrong is exactly the evidence weakness this criterion guards against. The implementation itself appears correct because the GUID and the bytes_le struct layout match Microsoft's documented FOLDERID_LocalAppData, but that correctness is established only by this review's external reading, not by the repository evidence or the recorded native run. A minimal cross-check (comparing the resolved base to the real LOCALAPPDATA value strictly as a test oracle, never as a resolution source) or a platform-independent unit test pinning the GUID constant to the documented value would close the gap without violating the decision that environment variables are not a resolution source.
- Potential solution: In test_native_known_folder_and_dependency_light_bootstrap, assert the resolved base equals or is consistent with the process's real %LOCALAPPDATA% as a test-only oracle, and/or add a unit assertion that the FOLDERID constant used by _local_app_data equals the documented FOLDERID_LocalAppData value, so a wrong-folder regression fails the gate.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 516.6192049946403
- Token usage: input: 2142; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.84; margin=0.71; probabilities: aligned=0.84, inconsistent=0.02, insufficient=0.13, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=evidence_missing; dominant_probability=0.76; margin=0.56; probabilities: evidence_missing=0.76, reachable=0.2, unclear=0.01, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.86; margin=0.78; probabilities: defensive_only=0.05, overengineering=0.01, proportionate=0.86, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.92; probabilities: aligned=0.96, mismatch=0.04, missing=0.0, unclear=0.0

## Finding Informational — R2-003

- Level: Informational
- Position: 2
- Summary: Known-folder query normalizes only some failures to its documented RuntimeError; ctypes-level errors surface raw
- Cause: src/harpia/config/windows_paths.py:38 catches only (AttributeError, OSError, ValueError) around the SHGetKnownFolderPath call; failures such as ctypes.ArgumentError or TypeError raised from the ctypes call boundary propagate unwrapped, and a RuntimeError raised by the call path propagates without the module's 'Local AppData location is unavailable/invalid' text.
- Impact: For an invalid or unavailable location the caller does not always receive the documented explicit error type and message, which weakens the error half of the fail-closed contract and complicates callers distinguishing deferred-feature NotImplementedError from location failures. Behavior remains fail-closed (no fallback occurs), so the impact is diagnostic quality only.
- Evidence: Isolated probe in /tmp/opencode/HARPIA-WINDOWS-PORTABILITY-002B/reviewer-2/probe2.py against the real _local_app_data with a fake SHGetKnownFolderPath: raising TypeError surfaced as TypeError('boom') and a raising ctypes callable surfaced as raw ArgumentError through both _local_app_data and WindowsPaths.managed_root, instead of RuntimeError('Windows Local AppData location is unavailable'). OSError from the WinDLL load itself was correctly normalized to RuntimeError.
- References:
  - src/harpia/config/windows_paths.py:10
  - src/harpia/config/windows_paths.py:28
  - src/harpia/config/windows_paths.py:31
  - src/harpia/config/windows_paths.py:38
- Violated criterion: Acceptance criterion 3: invalid/unavailable location raises an explicit error and does not fall back silently (explicit-error identity portion).
- Detail: The wrapper's intent is to normalize every known-folder failure into one explicit error, and it achieves that for the expected failure classes (missing WinDLL on non-Windows via AttributeError, load and OS failures via OSError, bad values via ValueError). The probe shows the normalization boundary is porous for ctypes call-contract errors: a TypeError or ctypes.ArgumentError from the call itself, which is the realistic shape of a future signature or argtypes mismatch on real Windows, escapes as a raw library error. The module's own explicit RuntimeError raised at windows_paths.py:31 also propagates with its own message, which is acceptable. Nothing falls back silently in any of these cases, so this is a consistency gap in the explicit-error contract rather than a behavioral failure.
- Potential solution: Wrap the entire query body (including the ctypes call) and normalize all failures into the documented RuntimeError, or extend the caught exception set to include TypeError and ctypes.ArgumentError, preserving the current fail-closed behavior and the existing messages.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 586.7278470104793
- Token usage: input: 1992; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.68; probabilities: evidence_missing=0.12, reachable=0.8, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.93; margin=0.86; probabilities: defensive_only=0.07, overengineering=0.0, proportionate=0.93, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.9; probabilities: aligned=0.95, mismatch=0.05, missing=0.0, unclear=0.0

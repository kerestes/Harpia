---
participant_id: qa-regression-reviewer
task_id: HARPIA-INSTALL-SIMPLIFIED-004
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 69aba74055c0fd54aabac4bae3554408cd9a1acf9052f0615b49846af7b23fbf
findings:
- id: QA-004-001
  level: Medium
  position: 0
  summary: Invalid existing config is not exercised end-to-end through Installer.install
  cause: The invalid-config test calls finalize_local_installation directly, while the installer-level staging-copy test uses a FakeRunner whose staging continuation never runs finalization, so the copy -> staging finalization -> rollback chain has no test that would fail if staging promoted despite an invalid copied config.
  impact: A regression that swallows the staging finalization error, promotes the staged root, or replaces the previous config on invalid reinstall input could pass the current tests, violating the promise that invalid prior config is not silently replaced.
  potential_solution: 'Add one installer-boundary test: seed managed root with invalid config.yml, use a runner whose staging continuation invokes real finalize_local_installation (or fails exactly as the real continuation does on load), assert Installer.install raises and original root/config bytes are identical afterwards with no promotion. Keep the unit test and label the fake-continuation test as such.'
  references:
  - tests/test_install_simplified.py:110
  - tests/test_install_real.py:267
  - tests/test_install_real.py:307
  - src/harpia/install/staging.py:531
  - src/harpia/install/finalization.py:82
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: QA-004-002
  level: Low
  position: 1
  summary: Secret-store preservation on reinstall has no Installer.install-level evidence after Jev paths were removed from the installer
  cause: Preserving the secret store is required, but the rewritten Jev enrollment test bypasses Installer.install by calling enroll_jev and a stubbed StagingLifecycle.install directly, and no install test seeds a secret-store file and asserts its bytes survive reinstall through the public install boundary.
  impact: A future change that touches, rotates, or deletes the Jev secret store during simplified install would not be caught by a test observing the declared preservation outcome, even though current code inspection shows install() no longer accesses the store.
  potential_solution: 'Add a focused reinstall test: seed an isolated secret store with a synthetic Jev credential, run Installer.install over a valid jev config, and assert credential bytes/mode unchanged and the value appears in neither argv/state, logs, nor config.'
  references:
  - tests/test_install_real.py:614
  - tests/test_install_real.py:632
  - tests/test_install_real.py:359
  - src/harpia/install/installer.py:957
  - .harpia/tasks/current.md:33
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
- Task: HARPIA-INSTALL-SIMPLIFIED-004
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 69aba74055c0fd54aabac4bae3554408cd9a1acf9052f0615b49846af7b23fbf

## Finding Medium — QA-004-001

- Level: Medium
- Position: 0
- Summary: Invalid existing config is not exercised end-to-end through Installer.install
- Cause: The invalid-config test calls finalize_local_installation directly, while the installer-level staging-copy test uses a FakeRunner whose staging continuation never runs finalization, so the copy -> staging finalization -> rollback chain has no test that would fail if staging promoted despite an invalid copied config.
- Impact: A regression that swallows the staging finalization error, promotes the staged root, or replaces the previous config on invalid reinstall input could pass the current tests, violating the promise that invalid prior config is not silently replaced.
- Evidence: tests/test_install_simplified.py:110-127 asserts only direct finalization leaves invalid bytes unchanged. tests/test_install_real.py:267-281 copies synthetic invalid bytes into staging via ObservingRunner/FakeRunner (no finalization) and install succeeds. tests/test_install_real.py:307-325 ConfigRunner manually calls finalize_local_installation and restores saved bytes, substituting a fake for the real continuation boundary. Production chain is src/harpia/install/staging.py:531-547 (copy then run_continuation staging) and src/harpia/install/finalization.py:82-88 (load before replace). Architect full-suite pass does not distinguish correct from defective promotion because no test joins these stages with invalid input.
- References:
  - tests/test_install_simplified.py:110
  - tests/test_install_real.py:267
  - tests/test_install_real.py:307
  - src/harpia/install/staging.py:531
  - src/harpia/install/finalization.py:82
- Violated criterion: Acceptance: Invalid/unsafe prior configs fail without silently replacing them; validate fresh, reinstall, cancellation, failure, partial success (.harpia/tasks/current.md:33-35)
- Detail: This is an evidence gap, not an observed product defect: inspection shows finalization loads existing config before save (finalization.py:85-86,128) and staging copies prior config before the staging continuation and only then swaps roots (staging.py:541-558), with rollback on exception. Valid-config preservation is covered at unit level (test_install_simplified.py:74-107) and at installer level only with a ConfigRunner that itself invokes finalization and rewrites saved bytes (test_install_real.py:314-325), so it cannot detect a real-continuation wiring defect. For invalid input the halves are tested separately with different doubles: finalization alone preserves bytes, and staging copy alone succeeds with invalid bytes because FakeRunner skips finalization. No test drives Installer.install with an invalid existing config.yml through a runner mimicking the real staging continuation failure and asserts the old root/config survive unpromoted. The symlinked-config test (test_install_real.py:284-296) covers only the symlink branch.
- Potential solution: Add one installer-boundary test: seed managed root with invalid config.yml, use a runner whose staging continuation invokes real finalize_local_installation (or fails exactly as the real continuation does on load), assert Installer.install raises and original root/config bytes are identical afterwards with no promotion. Keep the unit test and label the fake-continuation test as such.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 242.1613840124337
- Token usage: input: 2195; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, inconsistent=0.01, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.84; margin=0.7; probabilities: evidence_missing=0.84, reachable=0.14, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.97, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0

## Finding Low — QA-004-002

- Level: Low
- Position: 1
- Summary: Secret-store preservation on reinstall has no Installer.install-level evidence after Jev paths were removed from the installer
- Cause: Preserving the secret store is required, but the rewritten Jev enrollment test bypasses Installer.install by calling enroll_jev and a stubbed StagingLifecycle.install directly, and no install test seeds a secret-store file and asserts its bytes survive reinstall through the public install boundary.
- Impact: A future change that touches, rotates, or deletes the Jev secret store during simplified install would not be caught by a test observing the declared preservation outcome, even though current code inspection shows install() no longer accesses the store.
- Evidence: Acceptance .harpia/tasks/current.md:33 requires preserving the secret store. tests/test_install_real.py:614-640 stubs StagingLifecycle.install and calls enroll_jev plus stage() directly, never Installer.install. tests/test_install_real.py:359-367 forbid_jev_credentials proves some paths do not create/read the store but asserts nothing about a pre-existing secret surviving. src/harpia/install/installer.py:957-1037 install() has no secret-store access and passes no secret callbacks, consistent with preservation by omission but established by inspection, not exercised behavior.
- References:
  - tests/test_install_real.py:614
  - tests/test_install_real.py:632
  - tests/test_install_real.py:359
  - src/harpia/install/installer.py:957
  - .harpia/tasks/current.md:33
- Violated criterion: Acceptance: Preserve secret store; no credentials in process arguments, logs, or config (.harpia/tasks/current.md:33)
- Detail: Severity is Low because current behavior follows from omission: Installer.install (installer.py:957-1060) never constructs a SecretStore and passes no secret callbacks to StagingLifecycle, and the store lives outside the disposable managed root. The forbidden-credential fixture gives indirect evidence non-Jev installs do not touch the boundary. The gap is that preservation of an existing credential file is a declared outcome with no boundary-level assertion: enroll_jev is retained shared functionality, but its rewritten test proves nothing about Installer.install, and the lifecycle secret-commit test exercises a callback Installer no longer supplies. A regression reintroducing secret access would be caught only inconsistently, not by an explicit survival assertion.
- Potential solution: Add a focused reinstall test: seed an isolated secret store with a synthetic Jev credential, run Installer.install over a valid jev config, and assert credential bytes/mode unchanged and the value appears in neither argv/state, logs, nor config.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 177.80068700085394
- Token usage: input: 1930; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.7; margin=0.43; probabilities: evidence_missing=0.7, reachable=0.27, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.8; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.88, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

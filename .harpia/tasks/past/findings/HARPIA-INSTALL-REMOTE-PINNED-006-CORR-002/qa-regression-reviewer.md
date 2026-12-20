---
participant_id: qa-regression-reviewer
task_id: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: c76b6f8ee3c6c51c86b368a485562fc47e4bb09b2c82ff21d0b8b8b230570f42
findings:
- id: QA-REMOTE-ARCHIVE-ORACLE-001
  level: Medium
  position: 0
  summary: Archive-safety regression test does not prove rejection before extraction
  cause: The unsafe archive fixture contains only one unsafe member and no valid installer layout, while the assertion accepts either an unsafe-member error or an unexpected-layout error.
  impact: A regression that extracts unsafe members and only later rejects the archive for missing install.sh could still pass; the required pre-extraction safety and extraction-root containment behavior is therefore not independently demonstrated.
  potential_solution: Construct each archive with a valid root/install.sh and the unsafe member, assert the unsafe-member rejection, and use an extraction-side sentinel or equivalent test-owned observable to distinguish pre-scan rejection from post-extraction layout failure without writing to the repository.
  references:
  - tests/test_remote_installation.py:211-249
  - remote-install.sh:169-187
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA-REMOTE-SIGNAL-COVERAGE-002
  level: Medium
  position: 1
  summary: Signal tests do not cover parse/extraction cancellation or independently prove child reaping
  cause: The pre-installer signal test interrupts only a deliberately slow fake curl, and the installer signal test relies on a shell fixture that performs its own child cleanup; neither test targets parser or extractor phases or observes the bootstrap's reaping guarantee.
  impact: A regression that ignores SIGTERM during metadata parsing or extraction, or exits while an installer descendant remains unreaped, can pass the focused suite despite violating the signal and cleanup acceptance criteria.
  potential_solution: Add deterministic test-owned phase gates for parser and extraction, signal the bootstrap only after each gate is reached, and use a descendant that records termination/reaping independently of the installer shell's own trap. Replace fixed sleeps with synchronization through fixture files or pipes and assert no installer invocation plus cleanup after each phase.
  references:
  - tests/test_remote_installation.py:372-416
  - tests/test_remote_installation.py:419-483
  - remote-install.sh:14-24
  - remote-install.sh:171-191
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA-REMOTE-EVIDENCE-RECORD-003
  level: Medium
  position: 2
  summary: Active task does not record the architect verification evidence
  cause: The task's completion-evidence section remains the initial placeholder even though architect results were reported separately.
  impact: The signed task does not satisfy its own evidence-integrity and full-suite recording requirement, and a later reviewer or promotion step cannot reliably determine the exact recorded suite counts, warnings, skips, duration, and failing mypy status from the active task.
  potential_solution: Have the architect update the active task's completion and verification sections with the exact focused/full-suite commands, counts, skips, warnings, duration, Ruff/diff outcomes, mypy exit and known-error limitation, and unavailable live-release/clean-machine evidence, then preserve the post-suite freeze invariant.
  references:
  - .harpia/tasks/current.md:113-125
  - .harpia/tasks/current.md:167-169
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
- Task: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: c76b6f8ee3c6c51c86b368a485562fc47e4bb09b2c82ff21d0b8b8b230570f42

## Finding Medium — QA-REMOTE-ARCHIVE-ORACLE-001

- Level: Medium
- Position: 0
- Summary: Archive-safety regression test does not prove rejection before extraction
- Cause: The unsafe archive fixture contains only one unsafe member and no valid installer layout, while the assertion accepts either an unsafe-member error or an unexpected-layout error.
- Impact: A regression that extracts unsafe members and only later rejects the archive for missing install.sh could still pass; the required pre-extraction safety and extraction-root containment behavior is therefore not independently demonstrated.
- Evidence: test_remote_install_rejects_unsafe_archive_members builds a single-member archive for each kind at tests/test_remote_installation.py:211-227, then accepts both 'unsafe' and 'unexpected layout' at :230-249. It does not include a valid install.sh alongside the unsafe member or observe extraction before cleanup.
- References:
  - tests/test_remote_installation.py:211-249
  - remote-install.sh:169-187
- Violated criterion: Archive tests prove traversal, absolute, symlink, and hardlink members are rejected before extraction and cannot create paths outside the extraction root.
- Detail: The implementation currently performs a member pre-scan, but the focused test oracle is not capable of distinguishing that behavior from extractall-first behavior. For traversal and absolute members, the outside-path assertions are useful, but they still do not establish that extraction was never attempted. For symlink and hardlink members, the fixture has no regular install.sh and the test explicitly permits 'unexpected layout', so a faulty implementation could create the link during extraction and fail only at the later layout check. Cleanup removes the temporary extraction tree before the test can inspect it. Add a valid release layout plus each unsafe member, assert the unsafe-member failure specifically, and independently assert no installer invocation and no outside-root effect.
- Potential solution: Construct each archive with a valid root/install.sh and the unsafe member, assert the unsafe-member rejection, and use an extraction-side sentinel or equivalent test-owned observable to distinguish pre-scan rejection from post-extraction layout failure without writing to the repository.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 204.34675400611013
- Token usage: input: 1739; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.87; margin=0.76; probabilities: aligned=0.87, inconsistent=0.01, insufficient=0.11, unclear=0.01
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.54; margin=0.2; probabilities: evidence_missing=0.34, reachable=0.54, unclear=0.07, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0

## Finding Medium — QA-REMOTE-SIGNAL-COVERAGE-002

- Level: Medium
- Position: 1
- Summary: Signal tests do not cover parse/extraction cancellation or independently prove child reaping
- Cause: The pre-installer signal test interrupts only a deliberately slow fake curl, and the installer signal test relies on a shell fixture that performs its own child cleanup; neither test targets parser or extractor phases or observes the bootstrap's reaping guarantee.
- Impact: A regression that ignores SIGTERM during metadata parsing or extraction, or exits while an installer descendant remains unreaped, can pass the focused suite despite violating the signal and cleanup acceptance criteria.
- Evidence: tests/test_remote_installation.py:372-416 sends SIGTERM after a fixed time while fake curl sleeps; no parser/extractor delay or synchronization is used. tests/test_remote_installation.py:419-483 sends SIGTERM only after installer marker creation, and the fixture itself traps TERM and waits its child at :425-429. The tests assert parent failure and temporary-directory cleanup, but do not assert parser/extractor interruption or descendant termination/reaping.
- References:
  - tests/test_remote_installation.py:372-416
  - tests/test_remote_installation.py:419-483
  - remote-install.sh:14-24
  - remote-install.sh:171-191
- Violated criterion: Signals during download/parse/extraction abort the bootstrap and clean up without invoking the installer; signals during installer execution are forwarded, the child is reaped, and cleanup does not race a live child.
- Detail: The shell implementation has an active_pid forwarding path, but the declared focused evidence exercises only download and installer phases. The 0.1-second startup delay in the download test is timing-dependent rather than synchronized to a known phase. The installer fixture masks a missing bootstrap wait by handling TERM and waiting for its own child, while the test has no independent process-liveness or completion marker for the descendant. Consequently the tests do not provide the requested phase coverage or a discriminating reaping oracle.
- Potential solution: Add deterministic test-owned phase gates for parser and extraction, signal the bootstrap only after each gate is reached, and use a descendant that records termination/reaping independently of the installer shell's own trap. Replace fixed sleeps with synchronization through fixture files or pipes and assert no installer invocation plus cleanup after each phase.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 255.03997099440312
- Token usage: input: 1761; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.82; probabilities: aligned=0.9, inconsistent=0.01, insufficient=0.08, unclear=0.01
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.59; margin=0.36; probabilities: evidence_missing=0.23, reachable=0.59, unclear=0.08, unreachable=0.1
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Medium — QA-REMOTE-EVIDENCE-RECORD-003

- Level: Medium
- Position: 2
- Summary: Active task does not record the architect verification evidence
- Cause: The task's completion-evidence section remains the initial placeholder even though architect results were reported separately.
- Impact: The signed task does not satisfy its own evidence-integrity and full-suite recording requirement, and a later reviewer or promotion step cannot reliably determine the exact recorded suite counts, warnings, skips, duration, and failing mypy status from the active task.
- Evidence: The architect evidence supplied for this gate states focused 15 passed, full pytest 1777 passed/104 skipped/2 warnings in 453.79s, Ruff and diff checks passed, and mypy failed with 18 known errors. The active task instead says 'No implementation or verification has been performed yet' at .harpia/tasks/current.md:167-169, while the full-suite recording requirement is explicit at :123-125.
- References:
  - .harpia/tasks/current.md:113-125
  - .harpia/tasks/current.md:167-169
- Violated criterion: The architect runs uv run pytest exactly once after focused tests pass and before review launch, recording the result, warnings, skips, and duration.
- Detail: This is an evidence-integrity gap rather than a claim that the reported commands were not run. The separate architect handoff contains the requested numbers, but the active signed task—the authoritative task record—still declares no verification. It also does not record the non-passing mypy result or the live GitHub/clean-machine limitations in the completion evidence section. The recorded state should be updated before relying on the task as the verification source.
- Potential solution: Have the architect update the active task's completion and verification sections with the exact focused/full-suite commands, counts, skips, warnings, duration, Ruff/diff outcomes, mypy exit and known-error limitation, and unavailable live-release/clean-machine evidence, then preserve the post-suite freeze invariant.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 195.91121200210182
- Token usage: input: 1679; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.54; margin=0.3; probabilities: aligned=0.54, inconsistent=0.24, insufficient=0.2, unclear=0.02
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.91; probabilities: conflict=0.01, outside=0.04, unclear=0.0, within=0.95
  - reachability: choice=evidence_missing; dominant_probability=0.69; margin=0.49; probabilities: evidence_missing=0.69, reachable=0.2, unclear=0.06, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.91; probabilities: defensive_only=0.02, overengineering=0.01, proportionate=0.94, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.85; probabilities: aligned=0.91, mismatch=0.06, missing=0.03, unclear=0.0

---
participant_id: qa-regression-reviewer
task_id: HARPIA-INSTALL-REMOTE-PINNED-006
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 5ed596b1fcc041e1f2648b840e37017212645190dad4273b730beafc20b0c371
findings:
- id: QA-006-001
  level: Medium
  position: 0
  summary: Focused remote-install tests leave required failure and cleanup paths unverified
  cause: tests/test_remote_installation.py covers only successful installation, checksum mismatch, installer failure, and an HTTP asset URL. It has no assertions for malformed/draft/prerelease/mismatched release metadata, unsafe archive members, handled interruption, or prompt-dependent no-terminal failure; the checksum-failure case also does not isolate TMPDIR or assert temporary-directory cleanup.
  impact: The reported 22-test perimeter pass cannot substantiate the metadata fail-closed, safe-extraction, all-path cleanup, and partial no-terminal acceptance claims. Regressions in those paths could pass both the focused perimeter and the full suite, and the current evidence cannot demonstrate cleanup after checksum failure or interruption.
  potential_solution: Add hermetic subprocess cases with synthetic release payloads and tarballs for every metadata rejection category, malformed checksum manifests, traversal and link members, checksum-failure cleanup, and INT/TERM cleanup. Add a no-TTY fake installer that attempts a prompt and assert a clear nonzero result and cleanup, while retaining a no-prompt success case. Set TMPDIR to a test-owned directory in every path assertion.
  references:
  - tests/test_remote_installation.py:81-141
  - remote-install.sh:25-75
  - remote-install.sh:104-136
  - .harpia/tasks/current.md:107-114
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: QA-006-002
  level: Low
  position: 1
  summary: Release workflow accepts prerelease-shaped runtime versions that the bootstrap rejects
  cause: The workflow's tag check uses the shell glob v[0-9]*.[0-9]*.[0-9]* rather than a strict stable-semver validation. It then only compares the tag to the runtime version, so a runtime value such as 0.1.2-rc1 and matching tag v0.1.2-rc1 pass the workflow checks.
  impact: A future version-source change to a prerelease-shaped value could publish a tag-triggered artifact that the remote bootstrap rejects as malformed because its parser requires vMAJOR.MINOR.PATCH. The release workflow and documented remote-install contract would then disagree, leaving the published latest release unusable through the bootstrap.
  potential_solution: Validate both RELEASE_TAG and the runtime version with the same strict semver expression used by the bootstrap (or a small Python check), reject any prerelease/build suffix, then perform the exact equality check.
  references:
  - .github/workflows/release.yml:18-27
  - remote-install.sh:35-39
  - .harpia/tasks/current.md:58-61
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-INSTALL-REMOTE-PINNED-006
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 5ed596b1fcc041e1f2648b840e37017212645190dad4273b730beafc20b0c371

## Finding Medium — QA-006-001

- Level: Medium
- Position: 0
- Summary: Focused remote-install tests leave required failure and cleanup paths unverified
- Cause: tests/test_remote_installation.py covers only successful installation, checksum mismatch, installer failure, and an HTTP asset URL. It has no assertions for malformed/draft/prerelease/mismatched release metadata, unsafe archive members, handled interruption, or prompt-dependent no-terminal failure; the checksum-failure case also does not isolate TMPDIR or assert temporary-directory cleanup.
- Impact: The reported 22-test perimeter pass cannot substantiate the metadata fail-closed, safe-extraction, all-path cleanup, and partial no-terminal acceptance claims. Regressions in those paths could pass both the focused perimeter and the full suite, and the current evidence cannot demonstrate cleanup after checksum failure or interruption.
- Evidence: The bootstrap implements distinct metadata parsing, extraction, and terminal branches at remote-install.sh:25-75 and remote-install.sh:104-136, but the repository test file has only five bootstrap tests at tests/test_remote_installation.py:81-141. The success test uses a fake installer that never prompts, so its captured non-TTY subprocess does not exercise a prompt-dependent failure. The architect's 22-pass and 1766-pass results are recorded evidence, not a rerun in this gate; a supplemental isolated check manually confirmed malformed draft metadata and traversal rejection, but it does not replace repository coverage for the remaining required paths.
- References:
  - tests/test_remote_installation.py:81-141
  - remote-install.sh:25-75
  - remote-install.sh:104-136
  - .harpia/tasks/current.md:107-114
- Violated criterion: Acceptance criteria 4, 6, 7, and 8: metadata failure must fail closed, extraction must be bounded and traversal-safe, cleanup must cover all listed paths, no-terminal behavior must be explicit, and focused tests must pass for these behaviors.
- Detail: The acceptance contract explicitly names missing, malformed, draft, prerelease, mismatched, and unverifiable metadata; bounded extraction with path-traversal protection; cleanup after success, installer failure, checksum failure, and handled interruption; and no-terminal behavior. The focused file asserts only the happy path, checksum mismatch without cleanup, installer failure cleanup, and an HTTP URL rejection. It does not assert asset-name/URL mismatches, malformed checksum manifests, symlink/hardlink or traversal rejection through repository tests, signal cleanup, or a real prompt-dependent installer receiving no terminal. These are observable acceptance paths rather than implementation-only details, so the existing pass count is insufficient evidence.
- Potential solution: Add hermetic subprocess cases with synthetic release payloads and tarballs for every metadata rejection category, malformed checksum manifests, traversal and link members, checksum-failure cleanup, and INT/TERM cleanup. Add a no-TTY fake installer that attempts a prompt and assert a clear nonzero result and cleanup, while retaining a no-prompt success case. Set TMPDIR to a test-owned directory in every path assertion.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 263.434086999041
- Token usage: input: 1966; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.78; probabilities: aligned=0.88, inconsistent=0.02, insufficient=0.1, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.86; margin=0.79; probabilities: evidence_missing=0.86, reachable=0.07, unclear=0.01, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.91; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.95, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — QA-006-002

- Level: Low
- Position: 1
- Summary: Release workflow accepts prerelease-shaped runtime versions that the bootstrap rejects
- Cause: The workflow's tag check uses the shell glob v[0-9]*.[0-9]*.[0-9]* rather than a strict stable-semver validation. It then only compares the tag to the runtime version, so a runtime value such as 0.1.2-rc1 and matching tag v0.1.2-rc1 pass the workflow checks.
- Impact: A future version-source change to a prerelease-shaped value could publish a tag-triggered artifact that the remote bootstrap rejects as malformed because its parser requires vMAJOR.MINOR.PATCH. The release workflow and documented remote-install contract would then disagree, leaving the published latest release unusable through the bootstrap.
- Evidence: The workflow uses the permissive shell glob at .github/workflows/release.yml:23-27. An isolated shell check confirmed that RELEASE_TAG=v0.1.2-rc1 with version=0.1.2-rc1 passes that case and exact-equality check. The bootstrap independently requires the strict regex v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*) at remote-install.sh:35-39.
- References:
  - .github/workflows/release.yml:18-27
  - remote-install.sh:35-39
  - .harpia/tasks/current.md:58-61
- Violated criterion: Acceptance criterion 1: the tag-triggered process must use stable vMAJOR.MINOR.PATCH tags and publish a release compatible with the bootstrap.
- Detail: For the current source value 0.1.2 the exact comparison produces the intended v0.1.2 tag, but the validation is not invariant under the task's version-update rule. The workflow can accept a matching prerelease or otherwise non-semver source because shell * is unrestricted after each leading digit; the remote parser will then fail closed on the resulting release. This is a release-process compatibility regression, not a claim that the current v0.1.2 artifact is malformed.
- Potential solution: Validate both RELEASE_TAG and the runtime version with the same strict semver expression used by the bootstrap (or a small Python check), reject any prerelease/build suffix, then perform the exact equality check.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 172.72732199853635
- Token usage: input: 1802; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.81; probabilities: aligned=0.88, inconsistent=0.04, insufficient=0.07, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.82; margin=0.7; probabilities: evidence_missing=0.12, reachable=0.82, unclear=0.02, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.92; margin=0.85; probabilities: aligned=0.92, mismatch=0.07, missing=0.01, unclear=0.0

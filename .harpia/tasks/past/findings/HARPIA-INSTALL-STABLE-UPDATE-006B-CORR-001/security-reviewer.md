---
participant_id: security-reviewer
task_id: HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 6d145e02b9f7908a9798e0f0ce4aec525d6ca1e7dc36dcb054aec4d2830f2c90
findings:
- id: SEC-006B-CORR-001
  level: Medium
  position: 0
  summary: Archive metadata and entry count bypass the extraction resource bounds
  cause: The extractor materializes all tar members before validation and bounds only summed regular-file contents, with no bound on member count, tar metadata, or decompressed archive stream.
  impact: A corrupted or malicious origin-provided, checksum-matching archive can exhaust memory, CPU, filesystem inodes, or temporary storage before candidate creation, disrupting the update and potentially the host.
  potential_solution: Bound decompressed tar input and archive metadata/member count before unbounded materialization, while preserving the approved regular-file and compressed-byte limits, full pre-write validation, Python 3.11 compatibility, and temporary cleanup; add compressed high-entry-count and oversized metadata regression fixtures.
  references:
  - src/harpia/install/updater.py:252
  - src/harpia/install/updater.py:253
  - src/harpia/install/updater.py:274
  - src/harpia/install/updater.py:288
  - tests/test_install_update_stable.py:346
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 6d145e02b9f7908a9798e0f0ce4aec525d6ca1e7dc36dcb054aec4d2830f2c90

## Finding Medium — SEC-006B-CORR-001

- Level: Medium
- Position: 0
- Summary: Archive metadata and entry count bypass the extraction resource bounds
- Cause: The extractor materializes all tar members before validation and bounds only summed regular-file contents, with no bound on member count, tar metadata, or decompressed archive stream.
- Impact: A corrupted or malicious origin-provided, checksum-matching archive can exhaust memory, CPU, filesystem inodes, or temporary storage before candidate creation, disrupting the update and potentially the host.
- Evidence: A supplemental isolated probe passed a 9,547-byte gzip tar containing 2,000 distinct directory members and no regular-file content to the production _extract_release; it successfully created all 2,000 directories. The compressed input was far below 3,567,815 bytes and accounted extracted content was zero. Code inspection shows getmembers parses all entries before the size check and has no cap on expanded tar headers or entry count.
- References:
  - src/harpia/install/updater.py:252
  - src/harpia/install/updater.py:253
  - src/harpia/install/updater.py:274
  - src/harpia/install/updater.py:288
  - tests/test_install_update_stable.py:346
- Violated criterion: Objective and approved technical plan: bounded streaming and safe extraction with approved artifact and extracted-content limits; unsafe archive input must fail closed before candidate creation.
- Detail: The compressed download limit and regular-file byte limit do not bound tar structural expansion. gzip compresses repeated headers, directory entries and extended metadata extremely well; tarfile.getmembers() eagerly parses and retains all entries before the subsequent validation loop. Distinct directory members pass validation without increasing total and are then all created. A much larger archive still within the compressed limit can consume substantial heap during parsing and inode/disk resources during extraction; oversized extended headers can consume memory before any member validation. This requires an invalid or malicious release artifact accompanied by its matching manifest at the trusted origin, not merely an untrusted third party controlling an unrelated URL; the same-origin checksum is not an independent authenticity control. The supplemental probe exercised production extraction only, not the complete update or a destructive exhaustion test.
- Potential solution: Bound decompressed tar input and archive metadata/member count before unbounded materialization, while preserving the approved regular-file and compressed-byte limits, full pre-write validation, Python 3.11 compatibility, and temporary cleanup; add compressed high-entry-count and oversized metadata regression fixtures.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 974.0981720096897
- Token usage: input: 1945; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.8; probabilities: aligned=0.88, inconsistent=0.03, insufficient=0.08, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.64; probabilities: evidence_missing=0.16, reachable=0.8, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.93; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.96, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, mismatch=0.02, missing=0.03, unclear=0.0

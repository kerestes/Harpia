---
participant_id: reviewer
task_id: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: ff59c83a8e05a9a154bd88900dd932527638e21854445d90942daa4b9711e684
findings:
- id: CORR-REMOTE-006-001
  level: Low
  position: 0
  summary: No-terminal fallback still emits a raw /dev/tty error
  cause: The fallback condition tests whether /dev/tty is a character device, then performs an unguarded exec 3</dev/tty; on a process with no controlling terminal, the open fails and Bash prints the raw device error before the intended diagnostic.
  impact: Successful prompt-free remote installations produce confusing low-level stderr noise, and the parser/TTY diagnostic contract remains only partially corrected for no-terminal users.
  potential_solution: Probe the open itself with stderr suppressed and branch on its success, or use a controlling-terminal test that cannot attempt a failing open; retain the explicit no-terminal message and add an assertion that the raw /dev/tty error is absent.
  references:
  - remote-install.sh:149-160
  - .harpia/tasks/current.md:118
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
- Task: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: ff59c83a8e05a9a154bd88900dd932527638e21854445d90942daa4b9711e684

## Finding Low — CORR-REMOTE-006-001

- Level: Low
- Position: 0
- Summary: No-terminal fallback still emits a raw /dev/tty error
- Cause: The fallback condition tests whether /dev/tty is a character device, then performs an unguarded exec 3</dev/tty; on a process with no controlling terminal, the open fails and Bash prints the raw device error before the intended diagnostic.
- Impact: Successful prompt-free remote installations produce confusing low-level stderr noise, and the parser/TTY diagnostic contract remains only partially corrected for no-terminal users.
- Evidence: A supplemental synthetic run using a disposable artifact and fake HTTPS curl under /tmp/opencode/HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001/reviewer/ exited 0, cleaned its temporary directory, and emitted both the intended 'No terminal is available; installer prompts will receive EOF' and 'remote-install.sh: line 149: /dev/tty: No such device or address'. The condition and open are at remote-install.sh:149.
- References:
  - remote-install.sh:149-160
  - .harpia/tasks/current.md:118
- Violated criterion: Acceptance criterion 6: metadata parser failures and no-terminal fallback must produce bounded, clear diagnostics without masking errors.
- Detail: The no-terminal branch does eventually select the intended EOF fallback and does not fail this synthetic prompt-free installation, but its probe is not quiet: [[ -c /dev/tty ]] is true for the device node even when the process has no controlling terminal, so exec 3</dev/tty reports its OS error to stderr. This is the same diagnostic-quality defect covered by accepted origin finding R2-005 and remains observable after the corrective diff. The focused no-terminal test checks only for the intended phrase and success; it does not reject the raw /dev/tty message, so the recorded 10-pass result does not establish clean diagnostics.
- Potential solution: Probe the open itself with stderr suppressed and branch on its success, or use a controlling-terminal test that cannot attempt a failing open; retain the explicit no-terminal message and add an assertion that the raw /dev/tty error is absent.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 265.60157999847434
- Token usage: input: 1663; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.03, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.68; margin=0.44; probabilities: evidence_missing=0.24, reachable=0.68, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0

---
participant_id: reviewer-2
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: b2b3ca7322777fdac68ff06ebab4e1701eed0c52ec396cfed2904ab323d5f2b6
findings:
- id: R2-BANNER-REMOTE-ACTIVITY-EVIDENCE-001
  level: Low
  position: 0
  summary: Remote install activity is not demonstrated end to end
  cause: The remote integration test attaches a TTY only to stdout while leaving stdin as DEVNULL, so remote-install.sh takes its EOF/noninteractive branch and the installer exits at authorization before staging activity can run.
  impact: The recorded evidence proves that a remote invocation can reach the banner, but it does not prove the acceptance contract that remote install apply reaches the same TTY activity behavior, nor that activity is stopped on a remote failure or interruption.
  potential_solution: Add a bounded remote integration fixture with a PTY (or equivalent controlled terminal) for stdin and stdout, make the extracted installer reach a staging stage without live network or host installation, and assert banner/stage output plus no continuing activity after a failure or interrupt. Keep the existing EOF/noninteractive test separately.
  references:
  - tests/test_remote_installation.py:225
  - tests/test_remote_installation.py:227
  - tests/test_remote_installation.py:239
  - remote-install.sh:200
  - remote-install.sh:211
  - .harpia/tasks/current.md:92
  - .harpia/tasks/current.md:98
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: b2b3ca7322777fdac68ff06ebab4e1701eed0c52ec396cfed2904ab323d5f2b6

## Finding Low — R2-BANNER-REMOTE-ACTIVITY-EVIDENCE-001

- Level: Low
- Position: 0
- Summary: Remote install activity is not demonstrated end to end
- Cause: The remote integration test attaches a TTY only to stdout while leaving stdin as DEVNULL, so remote-install.sh takes its EOF/noninteractive branch and the installer exits at authorization before staging activity can run.
- Impact: The recorded evidence proves that a remote invocation can reach the banner, but it does not prove the acceptance contract that remote install apply reaches the same TTY activity behavior, nor that activity is stopped on a remote failure or interruption.
- Evidence: tests/test_remote_installation.py:225-240 opens a PTY for stdout only and run_remote defaults stdin to subprocess.DEVNULL; remote-install.sh:200-213 therefore selects the no-terminal/EOF path. The task record explicitly says the remote integration stops before installation activity (.harpia/tasks/current.md:92) and records remote activity as unverified (.harpia/tasks/current.md:98).
- References:
  - tests/test_remote_installation.py:225
  - tests/test_remote_installation.py:227
  - tests/test_remote_installation.py:239
  - remote-install.sh:200
  - remote-install.sh:211
  - .harpia/tasks/current.md:92
  - .harpia/tasks/current.md:98
- Violated criterion: Acceptance criterion 3 requires remote bootstrap invocation of install apply to reach the same behavior; criterion 5 requires focused behavioral coverage for the remote invocation and TTY activity behavior.
- Detail: The production child wiring appears to preserve a genuine terminal when the remote bootstrap itself has a terminal on stdin and stdout, but the available integration oracle does not exercise that case. Its stdout PTY is sufficient for the extracted install.sh process to render a banner, while stdin remains nonterminal, so the bootstrap deliberately supplies /dev/null and the installer declines the configuration prompt before StagingLifecycle is entered. Consequently neither the stage callback wiring nor TerminalProgress cleanup is observed through remote-install.sh. This is an evidence-bound acceptance gap rather than a claim that the real fully interactive path is broken; the missing test should use a PTY-backed stdin as well and drive authorization, or use a deterministic fixture that reaches the staging callbacks, then assert stage output and cleanup after failure/interruption.
- Potential solution: Add a bounded remote integration fixture with a PTY (or equivalent controlled terminal) for stdin and stdout, make the extracted installer reach a staging stage without live network or host installation, and assert banner/stage output plus no continuing activity after a failure or interrupt. Keep the existing EOF/noninteractive test separately.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 2152.6296980009647
- Token usage: input: 1823; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.83; probabilities: aligned=0.91, inconsistent=0.01, insufficient=0.08, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.93; margin=0.88; probabilities: evidence_missing=0.93, reachable=0.05, unclear=0.0, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.01, missing=0.02, unclear=0.0

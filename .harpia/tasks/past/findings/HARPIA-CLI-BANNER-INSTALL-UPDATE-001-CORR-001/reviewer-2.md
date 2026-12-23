---
participant_id: reviewer-2
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 5dca0a774914cc471ba9c1f9635488e9f0275a2211d6755a58c1ff8751ae6dfb
findings:
- id: r2-corr-banner-installer-diagnostic-encoding-001
  level: High
  position: 0
  summary: Installer diagnostics can still abort on a strict ASCII TTY
  cause: The corrective fallback protects only the banner write in TerminalProgress.__enter__. Installer.install continues to send harness-detection diagnostics through the original Installer._progress implementation, which calls print() directly on stdout; the entrypoint swaps _stage_progress only for staging activity and does not route these diagnostics through the safe presenter.
  impact: When OpenCode is present but incompatible and the compatibility diagnostic contains a non-ASCII character (the diagnostic is derived from executable output), an ASCII strict stdout raises UnicodeEncodeError before staging begins. The installer can therefore fail instead of continuing with another compatible detected harness, violating the terminal-encoding and install-continuation contract. The added ASCII entrypoint tests use only successful detection and never exercise this diagnostic path.
  potential_solution: Route installer diagnostics and progress through one TerminalProgress-safe output callback, or add a shared safe line writer that catches UnicodeEncodeError and emits an ASCII-safe replacement. Preserve the existing callback behavior for direct API callers and add the missing mixed-harness diagnostic regression.
  references:
  - src/harpia/install/installer.py:1001
  - src/harpia/install/installer.py:1003
  - src/harpia/install/installer.py:1028
  - src/harpia/install/installer.py:1129
  - src/harpia/install/installer.py:1134
  - src/harpia/install/installer.py:820
  - src/harpia/install/terminal_progress.py:41
  - src/harpia/install/terminal_progress.py:52
  - src/harpia/install/harness_detection.py:41
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 5dca0a774914cc471ba9c1f9635488e9f0275a2211d6755a58c1ff8751ae6dfb

## Finding High — r2-corr-banner-installer-diagnostic-encoding-001

- Level: High
- Position: 0
- Summary: Installer diagnostics can still abort on a strict ASCII TTY
- Cause: The corrective fallback protects only the banner write in TerminalProgress.__enter__. Installer.install continues to send harness-detection diagnostics through the original Installer._progress implementation, which calls print() directly on stdout; the entrypoint swaps _stage_progress only for staging activity and does not route these diagnostics through the safe presenter.
- Impact: When OpenCode is present but incompatible and the compatibility diagnostic contains a non-ASCII character (the diagnostic is derived from executable output), an ASCII strict stdout raises UnicodeEncodeError before staging begins. The installer can therefore fail instead of continuing with another compatible detected harness, violating the terminal-encoding and install-continuation contract. The added ASCII entrypoint tests use only successful detection and never exercise this diagnostic path.
- Evidence: Installer.main installs the safe callback only into _stage_progress, while Installer.install calls self._progress for detection diagnostics before constructing StagingLifecycle. Installer._progress uses print directly. harness_detection preserves arbitrary non-control Unicode in _safe_diagnostic, so an incompatible OpenCode version/error string can reach that print.
- References:
  - src/harpia/install/installer.py:1001
  - src/harpia/install/installer.py:1003
  - src/harpia/install/installer.py:1028
  - src/harpia/install/installer.py:1129
  - src/harpia/install/installer.py:1134
  - src/harpia/install/installer.py:820
  - src/harpia/install/terminal_progress.py:41
  - src/harpia/install/terminal_progress.py:52
  - src/harpia/install/harness_detection.py:41
- Violated criterion: Acceptance criterion 1: strict ASCII or incompatible TTY streams do not raise an encoding exception or prevent install apply or update; criterion 2 also requires preserving the noninteractive/TTY output contract.
- Detail: The new tests prove that the artwork itself falls back for both widths, but they do not prove all writes performed during the installer entrypoint are encoding-safe. The first diagnostic loop runs after authorization prerequisites and before staging, and it remains bound to the legacy callback. An installed OpenCode that reports an incompatible version is a normal supported detection outcome; Codex or Claude can still leave detection.compatible nonempty, so this diagnostic is not intrinsically fatal. If its output includes a character outside ASCII, the strict stream fails while evaluating the diagnostic. This is a reachable path introduced into the claimed strict-TTY perimeter because the implementation selectively redirects only staging progress. The updater's fixed stage labels are ASCII, but that does not repair the installer path. A robust correction should make every installer-facing stdout diagnostic use the same safe, stream-aware writer (or sanitize/encode with a defined fallback) while retaining the existing non-TTY behavior, and add an entrypoint regression with a strict ASCII stream plus a Unicode incompatible-harness diagnostic and a second compatible harness.
- Potential solution: Route installer diagnostics and progress through one TerminalProgress-safe output callback, or add a shared safe line writer that catches UnicodeEncodeError and emits an ASCII-safe replacement. Preserve the existing callback behavior for direct API callers and add the missing mixed-harness diagnostic regression.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 352.94064600020647
- Token usage: input: 2063; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.93; margin=0.88; probabilities: evidence_missing=0.05, reachable=0.93, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.97, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

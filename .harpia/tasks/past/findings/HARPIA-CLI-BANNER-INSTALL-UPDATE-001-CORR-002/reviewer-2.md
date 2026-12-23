---
participant_id: reviewer-2
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 89dc1def6c5b934b327ec389cb06091027100bcdb658e612ae7be978de9009ea
findings:
- id: r2-corr-encoding-no-compatible-001
  level: High
  position: 0
  summary: Strict-ASCII failure reporting can still abort on an incompatible OpenCode diagnostic
  cause: The production installer wires TerminalProgress only to stdout and only after construction. When detection finds no compatible harness, require_compatible_harnesses raises using the raw Unicode diagnostic, and installer.main catches it then writes the exception directly to sys.stderr with print(). That error path is not encoding-safe.
  impact: On a strict ASCII terminal with only an incompatible OpenCode installation, a Unicode version/compatibility diagnostic can make the exception-reporting print raise UnicodeEncodeError instead of returning the intended installer failure status and meaningful non-encoding message. The install therefore exits through an encoding exception before staging, and automation/user diagnostics lose the promised failure contract.
  potential_solution: Route caught installer diagnostics through an encoding-safe stderr writer (or make the shared safe writer support the chosen output stream), while retaining the existing sanitized error text and return code. Add an isolated strict-ASCII stderr regression with only incompatible OpenCode and a Unicode version output, asserting return code 1 and absence of UnicodeEncodeError.
  references:
  - src/harpia/install/harness_detection.py:41
  - src/harpia/install/harness_detection.py:66
  - src/harpia/install/harness_detection.py:80
  - src/harpia/install/harness_detection.py:83
  - src/harpia/install/installer.py:1147
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 89dc1def6c5b934b327ec389cb06091027100bcdb658e612ae7be978de9009ea

## Finding High — r2-corr-encoding-no-compatible-001

- Level: High
- Position: 0
- Summary: Strict-ASCII failure reporting can still abort on an incompatible OpenCode diagnostic
- Cause: The production installer wires TerminalProgress only to stdout and only after construction. When detection finds no compatible harness, require_compatible_harnesses raises using the raw Unicode diagnostic, and installer.main catches it then writes the exception directly to sys.stderr with print(). That error path is not encoding-safe.
- Impact: On a strict ASCII terminal with only an incompatible OpenCode installation, a Unicode version/compatibility diagnostic can make the exception-reporting print raise UnicodeEncodeError instead of returning the intended installer failure status and meaningful non-encoding message. The install therefore exits through an encoding exception before staging, and automation/user diagnostics lose the promised failure contract.
- Evidence: harness_detection._safe_diagnostic preserves non-ASCII characters, and require_compatible_harnesses embeds that value in RealInstallError when compatible is empty. installer.main catches the error and calls print(f"Harpia installation failed: {exc}", file=sys.stderr) without a safe writer. The new regression uses an incompatible Unicode diagnostic only with a second compatible Codex/Claude harness, so it proceeds to the safe stdout progress path and does not exercise the no-compatible failure branch.
- References:
  - src/harpia/install/harness_detection.py:41
  - src/harpia/install/harness_detection.py:66
  - src/harpia/install/harness_detection.py:80
  - src/harpia/install/harness_detection.py:83
  - src/harpia/install/installer.py:1147
- Violated criterion: Acceptance criterion: On strict ASCII TTY, an incompatible-harness Unicode diagnostic must not abort install apply; the installer must continue toward staging or report a meaningful non-encoding failure.
- Detail: The corrective change protects the compatible-install diagnostic callback, but the detection boundary has two materially different outcomes. With another compatible harness, detection returns diagnostics and Installer.install routes them through TerminalProgress.diagnostic. With no compatible harness, detection raises before Installer.install reaches that loop. The exception includes the sanitized-for-secrets but still Unicode diagnostic (the helper removes controls/redacts credentials, not non-ASCII), and main's catch block writes it directly to stderr. A strict ASCII stderr therefore raises while handling the original RealInstallError, so the caller does not receive the documented return code 1 or a stable failure message. This is directly reachable from the supported detection flow and is distinct from the explicitly out-of-scope post-success stdout caveat. The recorded complete-suite pass does not establish this branch because the added incompatible-diagnostic regression deliberately supplies a second compatible harness and observes successful staging.
- Potential solution: Route caught installer diagnostics through an encoding-safe stderr writer (or make the shared safe writer support the chosen output stream), while retaining the existing sanitized error text and return code. Add an isolated strict-ASCII stderr regression with only incompatible OpenCode and a Unicode version output, asserting return code 1 and absence of UnicodeEncodeError.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 298.75329599599354
- Token usage: input: 1944; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.88; probabilities: aligned=0.93, inconsistent=0.02, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.83; margin=0.7; probabilities: evidence_missing=0.13, reachable=0.83, unclear=0.01, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

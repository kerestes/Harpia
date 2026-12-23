---
participant_id: qa-regression-reviewer
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 0cc85c86ce4ea83ea35df9b43aa15008f51acbeaf3b2655ba515b950cacff013
findings:
- id: QA-CORR003-PUBLIC-NONCOMPATIBLE-COVERAGE-001
  level: Low
  position: 0
  summary: Required no-compatible and non-TTY failure contracts lack public-flow regression assertions
  cause: The new tests exercise safe_print and selected TTY paths directly, but do not invoke installer.main through a strict non-TTY stream with a no-compatible-harness failure or verify that the public flow returns 1 while preserving a safe diagnostic.
  impact: The acceptance contract for the no-compatible-harness negative path and the non-TTY incompatible diagnostic remains unproven by the checked suite. A future regression in entrypoint exception mapping, stream selection, or diagnostic propagation could pass the current tests while aborting with UnicodeEncodeError or changing the required exit code.
  potential_solution: 'Add isolated public-entrypoint tests using synthetic temporary roots and strict ASCII stdout/stderr: (1) make harness detection produce no compatible harness with a Unicode diagnostic, call installer.main in non-TTY mode, assert return code 1, safe failure text, and no UnicodeEncodeError; (2) make an otherwise valid install emit a Unicode incompatible diagnostic through a non-TTY stream and assert successful completion, safe output, and preserved state. Keep the tests independent of the developer home and repository mutable state.'
  references:
  - .harpia/tasks/current.md:62-65
  - tests/test_install_terminal_progress.py:138-150
  - tests/test_install_terminal_progress.py:180-227
  - tests/test_install_lifecycle_stage1_stage2.py:200-238
  - src/harpia/install/harness_detection.py:74-86
  - src/harpia/install/installer.py:1126-1157
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 0cc85c86ce4ea83ea35df9b43aa15008f51acbeaf3b2655ba515b950cacff013

## Finding Low — QA-CORR003-PUBLIC-NONCOMPATIBLE-COVERAGE-001

- Level: Low
- Position: 0
- Summary: Required no-compatible and non-TTY failure contracts lack public-flow regression assertions
- Cause: The new tests exercise safe_print and selected TTY paths directly, but do not invoke installer.main through a strict non-TTY stream with a no-compatible-harness failure or verify that the public flow returns 1 while preserving a safe diagnostic.
- Impact: The acceptance contract for the no-compatible-harness negative path and the non-TTY incompatible diagnostic remains unproven by the checked suite. A future regression in entrypoint exception mapping, stream selection, or diagnostic propagation could pass the current tests while aborting with UnicodeEncodeError or changing the required exit code.
- Evidence: The active task explicitly requires no-compatible-harness failure reporting and non-TTY incompatible diagnostics to preserve the install contract (criterion 63). The added terminal tests cover direct helper behavior and public warning/failure reporting, while the lifecycle public strict-encoding test uses a TTY stream. No test in the repository asserts the no-compatible-harness message or exercises that negative path through installer.main; a repository search for the no-compatible-harness diagnostic in tests returned no matches. The architect's recorded full suite passed, but a green suite cannot establish an absent observable assertion.
- References:
  - .harpia/tasks/current.md:62-65
  - tests/test_install_terminal_progress.py:138-150
  - tests/test_install_terminal_progress.py:180-227
  - tests/test_install_lifecycle_stage1_stage2.py:200-238
  - src/harpia/install/harness_detection.py:74-86
  - src/harpia/install/installer.py:1126-1157
- Violated criterion: Acceptance criterion 63: no-compatible-harness installer returns 1 with safe failure reporting, and a non-TTY incompatible diagnostic does not abort an otherwise valid install.
- Detail: The implementation routes installer.main failures through safe_print and the no-compatible-harness detector raises RealInstallError, so the source appears directionally aligned. However, the acceptance boundary is the installer entrypoint, not the helper alone. The focused tests prove strict-stream formatting for _print_progress, ConsolePrompt, and helper-level safe output, and prove a strict TTY successful install, but they do not distinguish a correct public no-compatible-harness return from a defect in main's catch/report path. They likewise do not prove the specifically required non-TTY incompatible-diagnostic continuation. The architect-recorded 2101-passed full suite is valid evidence that existing tests pass, not evidence that these unasserted negative paths were exercised.
- Potential solution: Add isolated public-entrypoint tests using synthetic temporary roots and strict ASCII stdout/stderr: (1) make harness detection produce no compatible harness with a Unicode diagnostic, call installer.main in non-TTY mode, assert return code 1, safe failure text, and no UnicodeEncodeError; (2) make an otherwise valid install emit a Unicode incompatible diagnostic through a non-TTY stream and assert successful completion, safe output, and preserved state. Keep the tests independent of the developer home and repository mutable state.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 294.44125000736676
- Token usage: input: 1902; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.85; margin=0.72; probabilities: aligned=0.85, inconsistent=0.02, insufficient=0.13, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=evidence_missing; dominant_probability=0.89; margin=0.8; probabilities: evidence_missing=0.89, reachable=0.09, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, mismatch=0.02, missing=0.04, unclear=0.0

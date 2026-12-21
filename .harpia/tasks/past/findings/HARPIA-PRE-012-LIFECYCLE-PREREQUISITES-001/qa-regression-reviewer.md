---
participant_id: qa-regression-reviewer
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: b3c7ee9323b622ff76f25567f40ce2ec9f810de15ed49d6256182e6ff6ce45e5
findings:
- id: QA-LIFECYCLE-STATIC-GATE-001
  level: Low
  position: 0
  summary: The declared static-check gate is not green.
  cause: The final architect evidence records full-repository Ruff and mypy failures, with only the in-scope mypy errors corrected.
  impact: 'Acceptance criterion 9 cannot be claimed as fully satisfied: the complete suite and diff check passed, but the declared repository static checks did not.'
  potential_solution: Either obtain and record an explicit operator waiver that narrows criterion 9 to changed-path static cleanliness, or resolve the remaining repository findings and rerun the declared static checks before claiming the criterion is fully met.
  references:
  - .harpia/tasks/current.md:391-405
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: QA-LIFECYCLE-COVERAGE-002
  level: Low
  position: 1
  summary: Automatic inheritance and generic fallback lack cross-harness regression coverage.
  cause: The new automatic-worktree tests exercise only an OpenCode source and a plain generic source without native harness directories.
  impact: A regression in Codex or Claude Code automatic copying, or accidental inheritance merely because a generic repository contains native-looking directories, could pass the focused and complete suites.
  potential_solution: Parameterize the automatic inheritance and already-materialized preservation tests across OpenCode, Codex, and Claude Code, and add a synthetic non-Harpia Git source containing native-looking directories that asserts no identity, harness, copied content, or coordination registration.
  references:
  - tests/test_worktree_preparation.py:181-234
  - tests/test_worktree_preparation.py:237-255
  - src/harpia/engine/use_cases/create_worktree.py:58-62
  - src/harpia/engine/use_cases/create_worktree.py:654-669
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: b3c7ee9323b622ff76f25567f40ce2ec9f810de15ed49d6256182e6ff6ce45e5

## Finding Low — QA-LIFECYCLE-STATIC-GATE-001

- Level: Low
- Position: 0
- Summary: The declared static-check gate is not green.
- Cause: The final architect evidence records full-repository Ruff and mypy failures, with only the in-scope mypy errors corrected.
- Impact: Acceptance criterion 9 cannot be claimed as fully satisfied: the complete suite and diff check passed, but the declared repository static checks did not.
- Evidence: The active task records `uv run ruff check .` exit 1 with 42 findings and `uv run mypy` exit 1 with 20 remaining findings. It explicitly records that these checks are not successful. The findings are described as pre-existing and outside this task's changed behavior, but no waiver is recorded in the active task.
- References:
  - .harpia/tasks/current.md:391-405
- Violated criterion: Acceptance criterion 9: focused perimeter tests pass, followed by the architect-owned complete suite and approved static checks.
- Detail: The focused perimeter is recorded as 158 passed and the architect-owned `uv run pytest` rerun as 2027 passed with two existing FastMCP deprecation warnings. However, the final static-check evidence is not green: Ruff exits 1 with 42 findings and mypy exits 1 with 20 findings. The task correctly discloses these as pre-existing/out-of-scope and does not mislabel them as passed, but the acceptance wording still requires approved static checks. This is an acceptance/evidence limitation rather than an observed runtime regression in the changed paths.
- Potential solution: Either obtain and record an explicit operator waiver that narrows criterion 9 to changed-path static cleanliness, or resolve the remaining repository findings and rerun the declared static checks before claiming the criterion is fully met.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 435.7430480013136
- Token usage: input: 1676; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.03, insufficient=0.04, unclear=0.01
  - scope_relation: choice=outside; dominant_probability=0.5; margin=0.08; probabilities: conflict=0.07, outside=0.5, unclear=0.01, within=0.42
  - reachability: choice=unreachable; dominant_probability=0.57; margin=0.38; probabilities: evidence_missing=0.19, reachable=0.18, unclear=0.06, unreachable=0.57
  - solution_proportionality: choice=proportionate; dominant_probability=0.84; margin=0.7; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.84, scope_expansion=0.14, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.94; probabilities: aligned=0.97, mismatch=0.03, missing=0.0, unclear=0.0

## Finding Low — QA-LIFECYCLE-COVERAGE-002

- Level: Low
- Position: 1
- Summary: Automatic inheritance and generic fallback lack cross-harness regression coverage.
- Cause: The new automatic-worktree tests exercise only an OpenCode source and a plain generic source without native harness directories.
- Impact: A regression in Codex or Claude Code automatic copying, or accidental inheritance merely because a generic repository contains native-looking directories, could pass the focused and complete suites.
- Evidence: The added default-inheritance tests at `tests/test_worktree_preparation.py:210-234` and `:237-255` use the default OpenCode fixture. The generic fallback test at `:181-207` uses a plain repository with no native harness directory. The implementation branches over all three supported harnesses at `src/harpia/engine/use_cases/create_worktree.py:58-62` and opts into automatic inheritance after local-instance resolution at `:654-669`, but no repository test covers Codex/Claude automatic inheritance or a non-Harpia source that has native-looking directories. An isolated supplemental QA script independently exercised Codex, Claude Code, and generic fallback and passed; that custom check is not repository-suite evidence.
- References:
  - tests/test_worktree_preparation.py:181-234
  - tests/test_worktree_preparation.py:237-255
  - src/harpia/engine/use_cases/create_worktree.py:58-62
  - src/harpia/engine/use_cases/create_worktree.py:654-669
- Violated criterion: Acceptance criteria 4 and 6: preserve/inherit the native harness correctly for supported harnesses, and keep non-Harpia sources generic even when native harness directories exist.
- Detail: The observable OpenCode success and already-materialized preservation cases are useful and distinguish copying from preservation. They do not establish the same contract for Codex and Claude Code, whose native content spans different roots, nor do they protect the explicitly documented fallback that a source without valid `.harpia/project.yml` remains generic even if native-looking directories happen to be present. The production implementation appears to handle these cases, and the supplemental isolated check passed, but the repository regression suite would not detect a future harness-specific or fallback-specific break.
- Potential solution: Parameterize the automatic inheritance and already-materialized preservation tests across OpenCode, Codex, and Claude Code, and add a synthetic non-Harpia Git source containing native-looking directories that asserts no identity, harness, copied content, or coordination registration.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 337.85866599646397
- Token usage: input: 1842; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.92; probabilities: conflict=0.0, outside=0.04, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.6; margin=0.29; probabilities: evidence_missing=0.31, reachable=0.6, unclear=0.05, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.91; margin=0.84; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.91, scope_expansion=0.07, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

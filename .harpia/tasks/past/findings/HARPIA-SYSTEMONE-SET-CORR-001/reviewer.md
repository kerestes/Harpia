---
participant_id: reviewer
task_id: HARPIA-SYSTEMONE-SET-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 3b5a30bb8aa4d60efa15d49b2086a9a37c3ddc694ebf3f14a5e0565b15987244
findings:
- id: corr-recovery-tests-accept-incomplete-class-on-compensated-paths
  level: Low
  position: 0
  summary: Deferred-publication recovery tests accept SystemOneRollbackIncompleteError on the fully compensated config/commit failure paths, so an error-class regression would stay green
  cause: tests/test_system_one_set.py:610-613 builds pytest.raises(SystemOneError) for the 'config' and 'commit' failure cases; SystemOneRollbackIncompleteError subclasses SystemOneError (src/harpia/engine/use_cases/set_system_one.py:70), so the same assertions pass if the use case wrongly raises the incomplete-recovery error after a fully successful compensation, and the 'commit' branch asserts only store events and state (tests/test_system_one_set.py:631-632), never the raised class or message.
  impact: A regression that reports incomplete recovery after secret rollback and config restoration both succeeded would keep the focused suite green while the CLI prints the recovery advisory (src/harpia/adapters/cli/commands/system_one.py:133-139) for an operation that actually preserved prior state; the promised distinction between a preserved failure and an explicitly reported incomplete rollback is pinned in only one direction.
  potential_solution: In the 'config' and 'commit' cases of test_jev_deferred_publication_failure_recovery, assert the exact error class, e.g. `assert type(caught.value) is SystemOneError` or `assert not isinstance(caught.value, SystemOneRollbackIncompleteError)`, and optionally pin the exact messages ('Global configuration could not be saved' / 'Jev credential could not be saved') so a misclassification regression turns the suite red.
  references:
  - tests/test_system_one_set.py:610
  - tests/test_system_one_set.py:613
  - tests/test_system_one_set.py:631
  - src/harpia/engine/use_cases/set_system_one.py:70
  - src/harpia/engine/use_cases/set_system_one.py:757
  - .harpia/tasks/current.md:70
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: corr-perimeter-context-edits-and-combined-tree
  level: Informational
  position: 1
  summary: Working tree edits .harpia/context documents outside the task's permitted-files list, and the frozen diff combines the predecessor delivery with this correction
  cause: The corrective task's permitted-files list names only code and focused test paths and states 'No other files without explicit operator approval' (.harpia/tasks/current.md:55-63), yet the working tree also modifies .harpia/context/current_state.md:34-40, .harpia/context/decisions.md:5-8, and .harpia/context/modules.md:58-63, and the single uncommitted diff necessarily retains predecessor-delivery files not in the corrective list (e.g. the register_systemone wiring in src/harpia/adapters/cli/app.py:21,55 and the SetSystemOneRequest/SystemOneInteraction additions in src/harpia/engine/requests.py, which the predecessor findings already reference as task-002 delivery).
  impact: The correction's file delta cannot be isolated from the predecessor delivery at diff granularity, so the 'nothing outside the authorized perimeter moved' check holds only for the combined tree; the context-document edits rely on AGENTS.md standing context-maintenance authority rather than an authorization recorded in this task's lifecycle events.
  potential_solution: Record explicit operator or architect ratification of the .harpia/context edits in the task lifecycle events (or revert them and defer entirely to the final context-reviewer), and note in the task result that the reviewed tree intentionally includes the retained predecessor delivery so the perimeter accounting is explicit.
  references:
  - .harpia/tasks/current.md:55
  - .harpia/tasks/current.md:63
  - .harpia/tasks/current.md:123
  - .harpia/context/current_state.md:34
  - .harpia/context/decisions.md:5
  - .harpia/context/modules.md:58
  - src/harpia/adapters/cli/app.py:21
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
- Task: HARPIA-SYSTEMONE-SET-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 3b5a30bb8aa4d60efa15d49b2086a9a37c3ddc694ebf3f14a5e0565b15987244

## Finding Low — corr-recovery-tests-accept-incomplete-class-on-compensated-paths

- Level: Low
- Position: 0
- Summary: Deferred-publication recovery tests accept SystemOneRollbackIncompleteError on the fully compensated config/commit failure paths, so an error-class regression would stay green
- Cause: tests/test_system_one_set.py:610-613 builds pytest.raises(SystemOneError) for the 'config' and 'commit' failure cases; SystemOneRollbackIncompleteError subclasses SystemOneError (src/harpia/engine/use_cases/set_system_one.py:70), so the same assertions pass if the use case wrongly raises the incomplete-recovery error after a fully successful compensation, and the 'commit' branch asserts only store events and state (tests/test_system_one_set.py:631-632), never the raised class or message.
- Impact: A regression that reports incomplete recovery after secret rollback and config restoration both succeeded would keep the focused suite green while the CLI prints the recovery advisory (src/harpia/adapters/cli/commands/system_one.py:133-139) for an operation that actually preserved prior state; the promised distinction between a preserved failure and an explicitly reported incomplete rollback is pinned in only one direction.
- Evidence: Code reading: tests/test_system_one_set.py:610-612 sets `error = SystemOneRollbackIncompleteError if failure == 'rollback' else SystemOneError` and calls pytest.raises(error); for failure in {'config','commit'} that accepts any SystemOneError subclass, and the per-case assertions (tests/test_system_one_set.py:629-636) pin state and store events but not the error class. The inverse direction is pinned (test_jev_config_restore_failure_reports_incomplete_recovery, tests/test_system_one_set.py:652-680 asserts SystemOneRollbackIncompleteError explicitly). Current production behavior is correct by inspection: _publish_and_save raises SystemOneRollbackIncompleteError only when secret_ok or config_ok is false (src/harpia/engine/use_cases/set_system_one.py:757-762). This is an oracle-strictness gap in the new corrective evidence, not a demonstrated behavioral defect.
- References:
  - tests/test_system_one_set.py:610
  - tests/test_system_one_set.py:613
  - tests/test_system_one_set.py:631
  - src/harpia/engine/use_cases/set_system_one.py:70
  - src/harpia/engine/use_cases/set_system_one.py:757
  - .harpia/tasks/current.md:70
- Violated criterion: Acceptance criterion 'focused tests cover publication/config failure, successful compensation, and explicitly reported incomplete rollback' (.harpia/tasks/current.md:70): the recoverable-failure versus incomplete-rollback classification must be observable by the tests in both directions.
- Detail: The corrective task asks the focused tests to demonstrate three distinct recovery outcomes: (1) a config-save failure after deferral leaves the secret unpublished and surfaces a plain error; (2) a commit failure followed by successful secret rollback and config restoration preserves prior state and surfaces the plain 'Jev credential could not be saved' error; (3) a failed rollback or config restoration surfaces SystemOneRollbackIncompleteError. The parametrized test test_jev_deferred_publication_failure_recovery (tests/test_system_one_set.py:592-636) drives all three paths and its state assertions (config bytes restored exactly, store values, event ordering) genuinely fail if compensation breaks; the acknowledged cross-storage non-atomicity claim is also respected (the rollback case asserts the residual NEW_SECRET and the incomplete message). The gap is confined to classification: because SystemOneRollbackIncompleteError is a SystemOneError subclass and pytest.raises matches subclasses, the 'config' and 'commit' cases would also pass if the implementation collapsed outcomes (2) and (3) into the incomplete-recovery error. Outcome (3) is pinned in the opposite direction by test_jev_config_restore_failure_reports_incomplete_recovery, so the suite can detect 'incomplete reported as recoverable' but not 'recoverable reported as incomplete'. I ran no repository tests; this conclusion rests on reading the test oracles and the compensation branches.
- Potential solution: In the 'config' and 'commit' cases of test_jev_deferred_publication_failure_recovery, assert the exact error class, e.g. `assert type(caught.value) is SystemOneError` or `assert not isinstance(caught.value, SystemOneRollbackIncompleteError)`, and optionally pin the exact messages ('Global configuration could not be saved' / 'Jev credential could not be saved') so a misclassification regression turns the suite red.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_too_long
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

## Finding Informational — corr-perimeter-context-edits-and-combined-tree

- Level: Informational
- Position: 1
- Summary: Working tree edits .harpia/context documents outside the task's permitted-files list, and the frozen diff combines the predecessor delivery with this correction
- Cause: The corrective task's permitted-files list names only code and focused test paths and states 'No other files without explicit operator approval' (.harpia/tasks/current.md:55-63), yet the working tree also modifies .harpia/context/current_state.md:34-40, .harpia/context/decisions.md:5-8, and .harpia/context/modules.md:58-63, and the single uncommitted diff necessarily retains predecessor-delivery files not in the corrective list (e.g. the register_systemone wiring in src/harpia/adapters/cli/app.py:21,55 and the SetSystemOneRequest/SystemOneInteraction additions in src/harpia/engine/requests.py, which the predecessor findings already reference as task-002 delivery).
- Impact: The correction's file delta cannot be isolated from the predecessor delivery at diff granularity, so the 'nothing outside the authorized perimeter moved' check holds only for the combined tree; the context-document edits rely on AGENTS.md standing context-maintenance authority rather than an authorization recorded in this task's lifecycle events.
- Evidence: git status shows modified .harpia/context/current_state.md, decisions.md, and modules.md alongside the permitted code/test files; the added text is accurate maintenance content marking the implementation 'under corrective review' (.harpia/context/current_state.md:34-40) and recording the operator's corrective-task decision (.harpia/context/decisions.md:5-8). The predecessor findings reference the app.py registration as pre-existing task-002 delivery (.harpia/tasks/past/findings/HARPIA-SYSTEMONE-SET-002/qa-regression-reviewer.md, QA-02 references list), and the architect record states the original task application changes are retained with the hard gate run over the tree (.harpia/tasks/current.md:123-125). No MCP, init, project-schema, provider-inventory, or installer/onboarding files changed (src/harpia/install/onboarding.py and src/harpia/install/installer.py are untouched in git status).
- References:
  - .harpia/tasks/current.md:55
  - .harpia/tasks/current.md:63
  - .harpia/tasks/current.md:123
  - .harpia/context/current_state.md:34
  - .harpia/context/decisions.md:5
  - .harpia/context/modules.md:58
  - src/harpia/adapters/cli/app.py:21
- Violated criterion: Task permitted-files clause 'No other files without explicit operator approval' (.harpia/tasks/current.md:63), evaluated as the review perimeter check.
- Detail: This is a perimeter-accounting gap in the authorization record, not a behavioral defect: the context edits are factually correct, are the kind of update AGENTS.md's context-maintenance section instructs, and were visible to the architect's hard gate (git diff --check exit 0 over the whole tree), and the freeze note scopes freezing to application/test files while the final context-reviewer is still required and must validate context anyway. However, the task's explicit 'No other files without explicit operator approval' rule makes these three context-document edits formally outside the enumerated perimeter unless the operator's approval exists outside the recorded lifecycle events, and the combined uncommitted tree means the correction-only perimeter can only be verified at combined-tree granularity (predecessor wiring in app.py and requests.py is retained deliberately, per the architect's inspection note). Recording the disposition makes the perimeter accounting explicit instead of implicit.
- Potential solution: Record explicit operator or architect ratification of the .harpia/context edits in the task lifecycle events (or revert them and defer entirely to the final context-reviewer), and note in the task result that the reviewed tree intentionally includes the retained predecessor delivery so the perimeter accounting is explicit.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 197.6815660018474
- Token usage: input: 2219; output: 275
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.8; margin=0.68; probabilities: aligned=0.8, inconsistent=0.06, insufficient=0.12, unclear=0.02
  - scope_relation: choice=outside; dominant_probability=0.57; margin=0.29; probabilities: conflict=0.28, outside=0.57, unclear=0.01, within=0.14
  - reachability: choice=evidence_missing; dominant_probability=0.44; margin=0.05; probabilities: evidence_missing=0.44, reachable=0.39, unclear=0.11, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.77; margin=0.64; probabilities: defensive_only=0.13, overengineering=0.01, proportionate=0.77, scope_expansion=0.09, unclear=0.0
  - criterion_relation: choice=mismatch; dominant_probability=0.56; margin=0.25; probabilities: aligned=0.1, mismatch=0.56, missing=0.31, unclear=0.03

---
participant_id: reviewer-2
task_id: HARPIA-SYSTEMONE-SET-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 80ee0487ed73e901cf3a9de7f2b78c89b97f9a63ffb8077e54495fdc5ecd58a6
findings:
- id: reviewer-2-systemone-explicit-model-auth-001
  level: Medium
  position: 0
  summary: Explicit Ollaya model can be accepted without model authorization
  cause: The corrective use case constructs InstallRequest with decider_model but leaves authorize_model unset, while the shared onboarding coordinator only rejects an explicit false value on the existing-model path and does not invoke confirm_model when a requested model is already present.
  impact: When local Ollaya is available and already advertises the requested model, `harpia systemone set --provider ollaya --model ...` changes global configuration without the explicit model confirmation required by the preserved installer authorization contract. This is a reachable path distinct from the tested empty-catalog/download path, so an operator can unintentionally switch the active decider model.
  potential_solution: Make the System One flow supply an explicit authorization decision for a requested model, or adapt the onboarding coordinator/use-case boundary so a requested model is confirmed before persistence even when already available. Add a focused test with a non-empty existing Ollaya catalog that fails on unscripted confirmation and verifies denial leaves configuration unchanged.
  references:
  - src/harpia/engine/use_cases/set_system_one.py:902-910
  - src/harpia/install/onboarding.py:268-277
  - tests/test_system_one_set.py:725-772
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: reviewer-2-systemone-scope-whitelist-001
  level: Low
  position: 1
  summary: Implementation modifies a source file outside the corrective task whitelist
  cause: The correction registers the new command by editing src/harpia/adapters/cli/app.py, but the active task's permitted-files list names system_one.py and selected engine/config/install files and does not authorize app.py.
  impact: The delivery is not bounded to the operator-approved file perimeter. Even though the registration is functionally related, promotion cannot establish that this additional source-file change was approved under the correction-only scope; future review or rollback may treat it as an unapproved change.
  potential_solution: Record an explicit operator-approved whitelist exception for app.py before promotion, or move command registration through an already-permitted boundary without changing app.py. Re-run the required full-suite hard gate after any source change.
  references:
  - .harpia/tasks/current.md:55-63
  - src/harpia/adapters/cli/app.py:11-22
  - src/harpia/adapters/cli/app.py:49-57
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage:
    - needs_attention
    alerts:
    - SCOPE_CLAIM_INCONSISTENCY
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-SYSTEMONE-SET-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 80ee0487ed73e901cf3a9de7f2b78c89b97f9a63ffb8077e54495fdc5ecd58a6

## Finding Medium — reviewer-2-systemone-explicit-model-auth-001

- Level: Medium
- Position: 0
- Summary: Explicit Ollaya model can be accepted without model authorization
- Cause: The corrective use case constructs InstallRequest with decider_model but leaves authorize_model unset, while the shared onboarding coordinator only rejects an explicit false value on the existing-model path and does not invoke confirm_model when a requested model is already present.
- Impact: When local Ollaya is available and already advertises the requested model, `harpia systemone set --provider ollaya --model ...` changes global configuration without the explicit model confirmation required by the preserved installer authorization contract. This is a reachable path distinct from the tested empty-catalog/download path, so an operator can unintentionally switch the active decider model.
- Evidence: set_system_one.py:902-910 creates InstallRequest with decider_model=request_model and no authorize_model. onboarding.py:268-277 accepts request.decider_model after membership validation and only checks `request.authorize_model is False`; it does not call collaborators.confirm_model. The focused test at test_system_one_set.py:725-772 uses an empty catalog and therefore exercises the download authorization branch, not the existing-advertised-model branch.
- References:
  - src/harpia/engine/use_cases/set_system_one.py:902-910
  - src/harpia/install/onboarding.py:268-277
  - tests/test_system_one_set.py:725-772
- Violated criterion: Acceptance criterion 1 requires preserving explicit install/download authorization and existing installer behavior; criterion 7 requires no unintended external/config effects and preserved installer semantics.
- Detail: The failure is conditional but directly reachable: a configured/local Ollaya endpoint responds with tags containing the caller's explicit model. `coordinate_onboarding` skips model selection and confirmation in that branch. The new CLI has no separate authorization flag, so the use case's `authorize_model=None` means the operation silently proceeds. Existing tests only prove explicit confirmation when the catalog is empty and the model must be downloaded; they do not distinguish this branch from the required behavior. The result then persists the selected model at set_system_one.py:921-937. This is not merely a missing assertion: the executable path has no confirmation call.
- Potential solution: Make the System One flow supply an explicit authorization decision for a requested model, or adapt the onboarding coordinator/use-case boundary so a requested model is confirmed before persistence even when already available. Add a focused test with a non-empty existing Ollaya catalog that fails on unscripted confirmation and verifies denial leaves configuration unchanged.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 201.5462400013348
- Token usage: input: 1867; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.54; probabilities: evidence_missing=0.21, reachable=0.75, unclear=0.03, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — reviewer-2-systemone-scope-whitelist-001

- Level: Low
- Position: 1
- Summary: Implementation modifies a source file outside the corrective task whitelist
- Cause: The correction registers the new command by editing src/harpia/adapters/cli/app.py, but the active task's permitted-files list names system_one.py and selected engine/config/install files and does not authorize app.py.
- Impact: The delivery is not bounded to the operator-approved file perimeter. Even though the registration is functionally related, promotion cannot establish that this additional source-file change was approved under the correction-only scope; future review or rollback may treat it as an unapproved change.
- Evidence: The active task explicitly states no other files without operator approval at .harpia/tasks/current.md:55-63. The working tree changes src/harpia/adapters/cli/app.py:11 and :55 to import and register the command. No operator approval or whitelist amendment is recorded in the active task.
- References:
  - .harpia/tasks/current.md:55-63
  - src/harpia/adapters/cli/app.py:11-22
  - src/harpia/adapters/cli/app.py:49-57
- Violated criterion: The active task's permitted-files boundary: no other files without explicit operator approval; the correction must not introduce unrelated CLI-wide changes.
- Detail: The app.py edit is small and plausibly necessary for command reachability, so this is a scope/governance finding rather than a claim that the registration itself is unrelated. However, the task makes the whitelist explicit and requires approval for exceptions. The current task records no exception for app.py. The source change is therefore objectively outside the signed delivery perimeter even if the acceptance behavior depends on it.
- Potential solution: Record an explicit operator-approved whitelist exception for app.py before promotion, or move command registration through an already-permitted boundary without changing app.py. Re-run the required full-suite hard gate after any source change.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: needs_attention
- Alerts:
  - SCOPE_CLAIM_INCONSISTENCY (scope_relation): The claim may be outside the task scope.
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 189.62103000376374
- Token usage: input: 1650; output: 275
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.7; margin=0.48; probabilities: aligned=0.7, inconsistent=0.05, insufficient=0.22, unclear=0.03
  - scope_relation: choice=outside; dominant_probability=0.91; margin=0.87; probabilities: conflict=0.04, outside=0.91, unclear=0.01, within=0.04
  - reachability: choice=evidence_missing; dominant_probability=0.45; margin=0.08; probabilities: evidence_missing=0.45, reachable=0.37, unclear=0.08, unreachable=0.1
  - solution_proportionality: choice=proportionate; dominant_probability=0.82; margin=0.72; probabilities: defensive_only=0.07, overengineering=0.0, proportionate=0.82, scope_expansion=0.1, unclear=0.01
  - criterion_relation: choice=mismatch; dominant_probability=0.41; margin=0.13; probabilities: aligned=0.28, mismatch=0.41, missing=0.28, unclear=0.03

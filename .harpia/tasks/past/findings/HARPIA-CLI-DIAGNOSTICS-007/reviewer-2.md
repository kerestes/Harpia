---
participant_id: reviewer-2
task_id: HARPIA-CLI-DIAGNOSTICS-007
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: bb46bf1c8a94fd8d38c3a64bbcd36ae816bc9543bb286501952b8ba97e4114bd
findings:
- id: R2-007-REVIEWER-ABSENT-001
  level: Low
  position: 0
  summary: Status omits reviewer assignment when no valid local project is present
  cause: The diagnostics use case only invokes live reviewer resolution inside `if local is not None and config is not None`; otherwise the initialized `reviewers` value remains `not_checked`, even when the global configuration is valid and contains installation model preferences.
  impact: Running `harpia status` from a fresh checkout, an absent-project directory, or a directory with an invalid nearest marker does not report the configured reviewer assignment, although that non-project assignment is determinable from global configuration. This leaves a required status field absent rather than distinguishing project-dependent materialization evidence from available installation assignment, and makes diagnostics less useful precisely in the partial states they are required to preserve.
  potential_solution: Reuse the shared reviewer-model assignment resolver for the installation-only case when global config is valid, emitting slots with the assignment and an explicit non-materialized/unavailable evidence status; retain `not_checked` only when the global config itself is unavailable, and keep project/native drift checks gated on a valid local instance.
  references:
  - src/harpia/engine/use_cases/diagnostics.py:80-83
  - src/harpia/engine/use_cases/diagnostics.py:186-218
  - src/harpia/engine/use_cases/model_configuration.py:71-88
  - .harpia/tasks/current.md:34-38
  - .harpia/tasks/current.md:51-55
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-DIAGNOSTICS-007
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: bb46bf1c8a94fd8d38c3a64bbcd36ae816bc9543bb286501952b8ba97e4114bd

## Finding Low — R2-007-REVIEWER-ABSENT-001

- Level: Low
- Position: 0
- Summary: Status omits reviewer assignment when no valid local project is present
- Cause: The diagnostics use case only invokes live reviewer resolution inside `if local is not None and config is not None`; otherwise the initialized `reviewers` value remains `not_checked`, even when the global configuration is valid and contains installation model preferences.
- Impact: Running `harpia status` from a fresh checkout, an absent-project directory, or a directory with an invalid nearest marker does not report the configured reviewer assignment, although that non-project assignment is determinable from global configuration. This leaves a required status field absent rather than distinguishing project-dependent materialization evidence from available installation assignment, and makes diagnostics less useful precisely in the partial states they are required to preserve.
- Evidence: src/harpia/engine/use_cases/diagnostics.py:80-83 initializes reviewers as not_checked and src/harpia/engine/use_cases/diagnostics.py:186-218 populates it only when both `local` and `config` exist. In contrast, src/harpia/engine/use_cases/model_configuration.py:71-88 already resolves installation-only reviewer models when no local instance exists. The task requires status to report reviewer assignment/materialized drift while allowing missing-project checks to remain not performed.
- References:
  - src/harpia/engine/use_cases/diagnostics.py:80-83
  - src/harpia/engine/use_cases/diagnostics.py:186-218
  - src/harpia/engine/use_cases/model_configuration.py:71-88
  - .harpia/tasks/current.md:34-38
  - .harpia/tasks/current.md:51-55
- Violated criterion: Status must report reviewer assignment/materialized drift and preserve partial diagnostic results; a missing project makes project-dependent checks not performed, but does not make the installation-wide assignment unavailable.
- Detail: The implementation correctly avoids claiming native materialization when no exact local instance can be resolved, but it couples that materialization dependency to the assignment itself. With a valid global config and no project marker, `config.harness.model_preferences` is already loaded and the shared resolver can derive the installation source/semantics. The existing models capability demonstrates the intended distinction: it reports the installation assignment and marks native evidence unavailable without a local instance. Diagnostics instead exposes only `{state: "not_checked"}` and no slots, so JSON and text both omit the assignment. The new tests cover missing project/config exit behavior but do not assert reviewer assignment in the missing-project partial state. This is a bounded reporting omission, not a claim that the command mutates state or leaks secrets.
- Potential solution: Reuse the shared reviewer-model assignment resolver for the installation-only case when global config is valid, emitting slots with the assignment and an explicit non-materialized/unavailable evidence status; retain `not_checked` only when the global config itself is unavailable, and keep project/native drift checks gated on a valid local instance.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 269.23732600698713
- Token usage: input: 1889; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.81; margin=0.67; probabilities: aligned=0.81, inconsistent=0.04, insufficient=0.14, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.67; margin=0.41; probabilities: evidence_missing=0.26, reachable=0.67, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.92; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.96, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.85; margin=0.77; probabilities: aligned=0.85, mismatch=0.08, missing=0.06, unclear=0.01

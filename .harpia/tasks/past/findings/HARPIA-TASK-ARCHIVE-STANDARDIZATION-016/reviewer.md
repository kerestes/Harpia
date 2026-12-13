---
participant_id: reviewer
task_id: HARPIA-TASK-ARCHIVE-STANDARDIZATION-016
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 3ecb4a13a9b1b2e26d0a09dfae389ad7bff61d8ae074b92c418e96e06ba7b4d7
findings:
- id: SR1-001
  level: Low
  position: 0
  summary: active->deprecated applied to one record on a successor proof outside the task's enumerated proof set
  cause: The migration script's successor graph (standardize_past_tasks.py:753-763, applied at :863-872) accepts any corrective-kind or -CORR- record whose origin_task matches as sufficient proof, while the task's status-mapping rule enumerates only a replacement_task field, embedded lineage, or a -CORR-001 file whose origin_task is this task. For 2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001.md the only proof is its -CORR-002 successor's origin_task reference.
  impact: One historical record's status changed from active to deprecated with a derived replacement_task although the enumerated proofs do not cover a -CORR-002 successor and the rule says such records are otherwise preserved as-is and reported. The resulting state is internally consistent (CORR-002 supersedes CORR-001) but exceeds the literal authorization of the mapping rule.
  potential_solution: Operator disposition should either ratify the generalized successor-proof reading (record the interpretation in this task's deviation report) or revert this single record's status to active and clear its derived replacement_task; no other record depends on the generalized rule, and the remainder of the migration is unaffected.
  references:
  - .harpia/tasks/current.md:92
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:753
  - .harpia/tasks/past/2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002.md:17
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: SR1-002
  level: Informational
  position: 1
  summary: Keyword fallback and case-folding applied where the task's field rule is unachievable under strict-v2 validity
  cause: sign_task derives fallback keywords from objective+scope whenever the keyword list is empty (src/harpia/tasks/signing.py:175-178) and lowercases/sorts keywords and accepted_findings (src/harpia/tasks/signing.py:67); validate_task_header_metadata rejects any header that differs from that canonical form. The migration therefore passed keywords=null (standardize_past_tasks.py:827) to trigger the deterministic fallback and could preserve findings only in normalized case, while the scope rule states keywords are 'preserved when present, else empty/null'.
  impact: Records without keywords received derived keyword tokens instead of the declared empty/null, and preserved mixed-case accepted_findings appear case-folded in the new headers (notably two prose findings of HARPIA-SKILLS-DATABASE-REFINE-001). No finding, summary, or date was invented and original casing survives in the byte-preserved bodies, but the divergence from the declared field rule is not recorded in the migration reports.
  potential_solution: Record the forced normalizations (fallback keywords, case-folded findings) in this task's deviation report for operator disposition. Satisfying the literal 'empty/null' keyword rule would require changing the signing core's fallback contract, which is outside this migration's authorized perimeter.
  references:
  - src/harpia/tasks/signing.py:67
  - src/harpia/tasks/signing.py:175
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:827
  - .harpia/tasks/past/2026-12-03-HARPIA-SKILLS-DATABASE-REFINE-001.md:18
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
- Task: HARPIA-TASK-ARCHIVE-STANDARDIZATION-016
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 3ecb4a13a9b1b2e26d0a09dfae389ad7bff61d8ae074b92c418e96e06ba7b4d7

## Finding Low — SR1-001

- Level: Low
- Position: 0
- Summary: active->deprecated applied to one record on a successor proof outside the task's enumerated proof set
- Cause: The migration script's successor graph (standardize_past_tasks.py:753-763, applied at :863-872) accepts any corrective-kind or -CORR- record whose origin_task matches as sufficient proof, while the task's status-mapping rule enumerates only a replacement_task field, embedded lineage, or a -CORR-001 file whose origin_task is this task. For 2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001.md the only proof is its -CORR-002 successor's origin_task reference.
- Impact: One historical record's status changed from active to deprecated with a derived replacement_task although the enumerated proofs do not cover a -CORR-002 successor and the rule says such records are otherwise preserved as-is and reported. The resulting state is internally consistent (CORR-002 supersedes CORR-001) but exceeds the literal authorization of the mapping rule.
- Evidence: report-apply.json record for 2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001.md notes 'active -> deprecated via successor record 2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002.md'. The target's own meta replacement_task is null and its body states '- Replacement task: none' (original line 52); the successor header records origin_task pointing at the target (2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002.md:17). The other three active->deprecated cases (2026-12-02-HARPIA-SKILLS-EVOLUTION-001.md, 2026-12-10-HARPIA-LOCAL-MCP-CONTRACTS-006.md, 2026-12-10-HARPIA-REVIEW-FINDINGS-SUBMISSION-007.md) each match the enumerated -CORR-001-file proof form and are compliant.
- References:
  - .harpia/tasks/current.md:92
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:753
  - .harpia/tasks/past/2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002.md:17
- Violated criterion: Status mapping rule (current.md:92-96): 'active' -> 'deprecated' only when the same file/record proves a successor (replacement_task field, embedded lineage, or a -CORR-001 file whose origin_task is this task), otherwise preserved as-is and reported in the completion counts.
- Detail: The mapping rule's parenthetical enumerates three accepted proofs. In this case the target record carries no replacement_task field (meta null) and no embedded successor lineage (body bullet reads '- Replacement task: none'); the only successor evidence is the later correction 2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002.md whose origin_task (meta and body) references the target. That is 'a -CORR-002 file whose origin_task is this task', not literally 'a -CORR-001 file'. The script generalized the third proof to any corrective-kind/-CORR- successor (graph_successors, standardize_past_tasks.py:753-763), and the generalization materialized exactly once among the four active->deprecated transitions. A purposive reading ('a correction record whose origin_task is this task') covers this case and the resulting deprecation matches the recorded lineage, so this is a literal-boundary deviation rather than an invented fact: the status change is backed by recorded evidence and the derived replacement_task points to the superseding record. The same generalized graph also underlies the single 'replacement_task derived from successor' case (2026-11-28-lifecycle-staging-and-rollback-correction.md -> .harpia/tasks/past/2026-11-28-HARPIA-LAUNCHER-HARNESS-REGISTRATION-CORRECTION.md, whose body records '- Origin task: `.harpia/tasks/past/2026-11-28-lifecycle-staging-and-rollback-correction.md`'); that derivation is required to satisfy strict-v2 validity (deprecated requires replacement_task) without inventing lineage and was reported in the migration notes, so it is not a separate defect.
- Potential solution: Operator disposition should either ratify the generalized successor-proof reading (record the interpretation in this task's deviation report) or revert this single record's status to active and clear its derived replacement_task; no other record depends on the generalized rule, and the remainder of the migration is unaffected.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 272.72154499951284
- Token usage: input: 2708; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.86; margin=0.78; probabilities: aligned=0.86, inconsistent=0.08, insufficient=0.05, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.52; margin=0.19; probabilities: conflict=0.14, outside=0.33, unclear=0.01, within=0.52
  - reachability: choice=reachable; dominant_probability=0.62; margin=0.39; probabilities: evidence_missing=0.23, reachable=0.62, unclear=0.08, unreachable=0.07
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.79; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.88, scope_expansion=0.09, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.49; margin=0.15; probabilities: aligned=0.49, mismatch=0.34, missing=0.14, unclear=0.03

## Finding Informational — SR1-002

- Level: Informational
- Position: 1
- Summary: Keyword fallback and case-folding applied where the task's field rule is unachievable under strict-v2 validity
- Cause: sign_task derives fallback keywords from objective+scope whenever the keyword list is empty (src/harpia/tasks/signing.py:175-178) and lowercases/sorts keywords and accepted_findings (src/harpia/tasks/signing.py:67); validate_task_header_metadata rejects any header that differs from that canonical form. The migration therefore passed keywords=null (standardize_past_tasks.py:827) to trigger the deterministic fallback and could preserve findings only in normalized case, while the scope rule states keywords are 'preserved when present, else empty/null'.
- Impact: Records without keywords received derived keyword tokens instead of the declared empty/null, and preserved mixed-case accepted_findings appear case-folded in the new headers (notably two prose findings of HARPIA-SKILLS-DATABASE-REFINE-001). No finding, summary, or date was invented and original casing survives in the byte-preserved bodies, but the divergence from the declared field rule is not recorded in the migration reports.
- Evidence: Independent sweep of all 152 headers: every keyword list equals either a preserved canonicalized set or exactly the signing-core fallback over the file's own objective+scope (0 anomalies); every non-empty accepted_findings list traces to original meta values or original body tokens case-insensitively (0 untraceable). .harpia/tasks/past/2026-12-03-HARPIA-SKILLS-DATABASE-REFINE-001.md:18 shows the lowercased prose findings while the byte-preserved body's embedded Signature metadata block (same file, lines 34-46) retains the original casing. Body preservation verified independently for all 152 files (per-file SHA-256 and multiset equality against git HEAD).
- References:
  - src/harpia/tasks/signing.py:67
  - src/harpia/tasks/signing.py:175
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:827
  - .harpia/tasks/past/2026-12-03-HARPIA-SKILLS-DATABASE-REFINE-001.md:18
- Violated criterion: Scope rule (current.md:99) 'Keywords/lineage/accepted_findings: preserved when present, else empty/null', which conflicts with acceptance criterion 2 requiring strict-v2 validity per the signing core; the migration resolved the conflict in favor of strict-v2 validity without recording the resolution.
- Detail: The task's field-preservation rules and the strict-v2 validity criterion cannot both hold verbatim. (a) Empty keywords are rejected by validate_task_header_metadata because canonical metadata always contains the fallback tuple; 'else empty/null' is therefore unachievable, and the script chose the core's deterministic fallback derived from each file's own preserved objective/scope (script comment at standardize_past_tasks.py:825-826; no report note per record). (b) The core lowercases and sorts findings, so preserved findings such as the two prose sentences in HARPIA-SKILLS-DATABASE-REFINE-001.md lose their original casing in the header; the byte-preserved body retains them. (c) Similar forced resolutions that WERE reported in the migration notes (one-sided summary pair collapsed to both null for the same file, and one replacement_task derived from a proven successor) were verified correct and are not part of this finding. All 152 derived headers pass validate_task_header_metadata and TaskHeader.model_validate with canonical field order; dates, task_ids, objectives, scope, module, origin and source_path all trace to original facts (pre-existing header, embedded Signature metadata, body facts, filename, or git first-commit date) with no invented values.
- Potential solution: Record the forced normalizations (fallback keywords, case-folded findings) in this task's deviation report for operator disposition. Satisfying the literal 'empty/null' keyword rule would require changing the signing core's fallback contract, which is outside this migration's authorized perimeter.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 270.01116699830163
- Token usage: input: 2328; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.87; probabilities: aligned=0.92, inconsistent=0.05, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.58; margin=0.24; probabilities: conflict=0.34, outside=0.07, unclear=0.01, within=0.58
  - reachability: choice=reachable; dominant_probability=0.63; margin=0.43; probabilities: evidence_missing=0.2, reachable=0.63, unclear=0.04, unreachable=0.13
  - solution_proportionality: choice=proportionate; dominant_probability=0.91; margin=0.86; probabilities: defensive_only=0.05, overengineering=0.0, proportionate=0.91, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=mismatch; dominant_probability=0.52; margin=0.1; probabilities: aligned=0.42, mismatch=0.52, missing=0.04, unclear=0.02

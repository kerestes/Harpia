---
participant_id: security-reviewer
task_id: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 92100f37a3e737ba578758eac120a0f43e78620e9f24b5e6eac1535b952142b9
findings:
- id: SEC-001
  level: Medium
  position: 0
  summary: Sign-overwrite predecessor archives permanently block later promotion of the same task_id on the same date
  cause: sign_task overwrite archives the predecessor verbatim to past/<predecessor-date>-<task_id>.md, the identical filename scheme promote_task uses for its finalized destination past/<header-date>-<task_id>.md. A corrected re-signing of the same task_id on the same calendar day (header date is the signing date) therefore occupies the promote destination with divergent bytes, which promote_task correctly refuses to overwrite, and every retry fails identically.
  impact: 'A legitimate producer sequence (sign, overwrite-correct the signing, complete the work, promote) becomes unpromotable with no tool-supported recovery: re-calling promote_task always returns the same divergent-destination refusal, so the operator must manually rename or delete a verbatim archive by hand, the exact manual filesystem surgery the promotion resumability contract says is never needed. Archive integrity is preserved (nothing is overwritten), but promotion liveness for that task_id/date is lost.'
  potential_solution: Disambiguate the two producers' archive destinations (for example a predecessor-specific directory or filename marker for sign-overwrite archives, distinct from promoted archives), or make promote recognise an identical-task_id sign archive and fail with a typed recovery outcome instead of a permanent divergent refusal. Any fix must keep the never-overwrite-an-archive invariant and add a composed sign-overwrite -> re-sign -> promote regression probe.
  references:
  - src/harpia/engine/use_cases/sign_task.py:257
  - src/harpia/engine/use_cases/sign_task.py:261
  - src/harpia/tasks/promotion.py:537
  - src/harpia/tasks/promotion.py:543
  - src/harpia/tasks/promotion.py:633
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: SEC-002
  level: Low
  position: 1
  summary: sign_task accepts task_ids that downstream path derivation rejects, creating a poisoned current.md that blocks the whole chain
  cause: The pure signing core validates task_id only as non-blank collapsed text, with no safe-path-component check, while participant submission/resume (review_report._safe_component) and promotion (_validate_safe_task_id) independently require the same task_id to be a <=128-char ASCII safe component with no '..', separators, whitespace or trailing dot. validate_task_header_metadata reuses the signing core, so the strict-v2 definition accepted by search also lacks the safe-component rule. The MCP translator adds no task_id validation either.
  impact: No path traversal occurs (downstream checks fail closed before any path is derived, verified in probes), but sign_task succeeds and writes a signed current.md that participant submission, resume_findings and promote_task all refuse, so the workflow is blocked until the operator overwrites with a safe task_id. Search additionally treats a hand-placed archive with task_id 'a/b' as eligible and returns it, so the strict-v2 eligibility definition disagrees with the promote/report definitions.
  potential_solution: Enforce the shared safe-component rule once, in the signing core (or validate_task_header_metadata so sign, search eligibility, resume and promote share one definition), rejecting unsafe task_ids at sign time before any file is written. Add composed regression probes signing representative unsafe shapes ('../x', 'a/b', >128 chars, leading dot, non-ASCII) and asserting refusal with zero writes.
  references:
  - src/harpia/tasks/signing.py:145
  - src/harpia/tasks/signing.py:234
  - src/harpia/tasks/review_report.py:205
  - src/harpia/tasks/promotion.py:95
  - src/harpia/adapters/mcp/translator.py:166
  - src/harpia/tasks/past_search.py:125
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: SEC-003
  level: Low
  position: 2
  summary: Deeply nested YAML escapes typed fail-closed handling in project-config and task-header parsers (raw RecursionError)
  cause: load_project_config catches OSError/UnicodeDecodeError/yaml.YAMLError and ValidationError/ValueError but not RecursionError from yaml.safe_load or model validation; load_current_task_header and review_sources._front_matter likewise catch YAMLError/ValidationError/ValueError but not RecursionError. By contrast the coordination-index loader, promotion parser, past-search parser and stored-report parser all catch RecursionError explicitly and fail closed with typed sanitized errors.
  impact: A stored .harpia/project.yml or current.md header containing deeply nested flow collections makes every instance-bound operation fail with a raw RecursionError at the engine layer instead of the typed invalid/unavailable outcome its contract promises; at the MCP boundary the generic handler masks it as a retryable 'temporarily unavailable' error that can never succeed on retry. No content leak was observed (MCP errors stay generic) and no write occurs, so the impact is local availability of the instance's tooling plus misleading failure classification. Exploitation requires local write access to the instance's own metadata/header files (same-user trust boundary).
  potential_solution: Add RecursionError to the caught exception sets in load_project_config, load_current_task_header and review_sources._front_matter (mirroring promotion.py, past_search.py, review_report.py and coordination_index.py), mapping to the existing typed ProjectConfigError/TaskHeaderError/ReviewContextError. Add shared parser-robustness probes feeding deeply nested and oversized-integer payloads through project.yml and current.md across sign/select/resume/submit/promote/search.
  references:
  - src/harpia/config/project_config.py:337
  - src/harpia/tasks/gate_selection.py:94
  - src/harpia/tasks/review_sources.py:101
  - src/harpia/config/coordination_index.py:276
  - src/harpia/tasks/promotion.py:172
  - src/harpia/tasks/past_search.py:127
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: SEC-004
  level: Low
  position: 3
  summary: Search ranks never-finalized sign-overwrite predecessors (status=active) as past-task history alongside promoted tasks
  cause: sign_task overwrite archives the predecessor verbatim (status from its signed header, typically 'active', summaries null) into past/<date>-<task_id>.md. past_search eligibility is only 'strict version-2 parseable', and the TaskHeader status enum includes 'active', so the search use case applies no finalized-status filter and sends these archives' metadata to the decider in the same ranked corpus as promoted/deprecated tasks. Promote's lookup path, by contrast, explicitly rejects the same archive as 'not a finalized promotion'.
  impact: 'Superseded, never-completed work that Harpia itself archived is presented and decider-ranked as prior-task history; its objective/scope/keyword metadata can crowd out or outrank genuinely completed tasks and steer the architect''s relevance judgement toward abandoned work. The hit does disclose status=''active'', which mitigates but does not remove the corpus-integrity problem. This is distinct from the accepted card-010 prompt-injection residual (attacker-crafted archive files): here the misleading corpus entries are produced by Harpia''s own sign_task seam, with fully normalized trusted-looking headers.'
  potential_solution: Either filter search eligibility to finalized statuses (promoted/deprecated) or keep active predecessors searchable but label them distinctly (for example a superseded match tier or a disclosed diagnostic) so ranking and operator presentation do not equate them with completed history. Add a composed sign-overwrite -> search probe pinning whichever semantics the operator chooses.
  references:
  - src/harpia/engine/use_cases/sign_task.py:251
  - src/harpia/tasks/past_search.py:101
  - src/harpia/tasks/promotion.py:447
  - src/harpia/engine/use_cases/search_past_tasks.py:231
  - src/harpia/tasks/signing.py:27
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 92100f37a3e737ba578758eac120a0f43e78620e9f24b5e6eac1535b952142b9

## Finding Medium — SEC-001

- Level: Medium
- Position: 0
- Summary: Sign-overwrite predecessor archives permanently block later promotion of the same task_id on the same date
- Cause: sign_task overwrite archives the predecessor verbatim to past/<predecessor-date>-<task_id>.md, the identical filename scheme promote_task uses for its finalized destination past/<header-date>-<task_id>.md. A corrected re-signing of the same task_id on the same calendar day (header date is the signing date) therefore occupies the promote destination with divergent bytes, which promote_task correctly refuses to overwrite, and every retry fails identically.
- Impact: A legitimate producer sequence (sign, overwrite-correct the signing, complete the work, promote) becomes unpromotable with no tool-supported recovery: re-calling promote_task always returns the same divergent-destination refusal, so the operator must manually rename or delete a verbatim archive by hand, the exact manual filesystem surgery the promotion resumability contract says is never needed. Archive integrity is preserved (nothing is overwritten), but promotion liveness for that task_id/date is lost.
- Evidence: Supplemental isolated probe (/tmp/opencode/HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015/security-reviewer/probe.py, collide scenario, engine calls with fake decider and isolated index): sign COLLIDE-1 OK; overwrite-sign COLLIDE-2 archived 2026-12-12-COLLIDE-1.md; re-sign COLLIDE-1 with overwrite OK; promote COLLIDE-1 raised PromoteTaskError 'Promotion destination already exists with different content: .../past/2026-12-12-COLLIDE-1.md. Nothing was moved.' Normal chain probe (PROBE-1) promoted and searched successfully, so the break is specific to this shared-namespace reuse.
- References:
  - src/harpia/engine/use_cases/sign_task.py:257
  - src/harpia/engine/use_cases/sign_task.py:261
  - src/harpia/tasks/promotion.py:537
  - src/harpia/tasks/promotion.py:543
  - src/harpia/tasks/promotion.py:633
- Violated criterion: Task acceptance: real-output chain sign -> participant submit -> resume -> promote -> search succeeds on one temporary instance/task_id, and archive overwrite/collision safety at card boundaries (exclusions: re-report only where seam evidence shows a materially new path; this compound sign+promote interaction is not covered by the per-card collision decisions).
- Detail: Category: operational-break. Card 006 Q2 decided an existing predecessor archive path aborts the sign transaction, and card 009 decided divergent promote destinations are rejected without overwrite; each is safe in isolation. Composed, they share one namespace with no disambiguation (no superseded/predecessor marker, no destination variant), so a same-day corrected re-signing poisons the only legal promote destination for that task_id. Recovery currently requires hand-moving the sign-produced archive, which also destroys the verbatim predecessor record the overwrite flow exists to keep. A later-date re-signing does not collide because the header date changes, which is why this is conditional on same-date reuse.
- Potential solution: Disambiguate the two producers' archive destinations (for example a predecessor-specific directory or filename marker for sign-overwrite archives, distinct from promoted archives), or make promote recognise an identical-task_id sign archive and fail with a typed recovery outcome instead of a permanent divergent refusal. Any fix must keep the never-overwrite-an-archive invariant and add a composed sign-overwrite -> re-sign -> promote regression probe.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 242.47760299476795
- Token usage: input: 2142; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.04, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.92; margin=0.88; probabilities: conflict=0.04, outside=0.04, unclear=0.0, within=0.92
  - reachability: choice=reachable; dominant_probability=0.57; margin=0.2; probabilities: evidence_missing=0.37, reachable=0.57, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.56; margin=0.17; probabilities: defensive_only=0.03, overengineering=0.02, proportionate=0.39, scope_expansion=0.56, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.8; margin=0.63; probabilities: aligned=0.8, mismatch=0.17, missing=0.02, unclear=0.01

## Finding Low — SEC-002

- Level: Low
- Position: 1
- Summary: sign_task accepts task_ids that downstream path derivation rejects, creating a poisoned current.md that blocks the whole chain
- Cause: The pure signing core validates task_id only as non-blank collapsed text, with no safe-path-component check, while participant submission/resume (review_report._safe_component) and promotion (_validate_safe_task_id) independently require the same task_id to be a <=128-char ASCII safe component with no '..', separators, whitespace or trailing dot. validate_task_header_metadata reuses the signing core, so the strict-v2 definition accepted by search also lacks the safe-component rule. The MCP translator adds no task_id validation either.
- Impact: No path traversal occurs (downstream checks fail closed before any path is derived, verified in probes), but sign_task succeeds and writes a signed current.md that participant submission, resume_findings and promote_task all refuse, so the workflow is blocked until the operator overwrites with a safe task_id. Search additionally treats a hand-placed archive with task_id 'a/b' as eligible and returns it, so the strict-v2 eligibility definition disagrees with the promote/report definitions.
- Evidence: Supplemental isolated probes (probe.py unsafe-id matrix and probe2.py hand-placed archive): engine sign_task returned OK for '../EVIL', 'a/b', '..', 'a..b', a 200-char id, 'DATE-1' with a non-ASCII letter, '.hidden', 'a b' and 'TASK\EVIL'; participant submission then raised 'Participant report target is not a safe writable path', resume raised 'Stored participant reports are unsafe', and promote raised 'Signed current task header is invalid' for every one. A hand-written strict-v2 archive with task_id 'a/b' was scanned and returned by search_past_tasks as a relevant hit. The normal-id chain probe passed end to end, confirming the defect is producer-side validation absence, not downstream traversal.
- References:
  - src/harpia/tasks/signing.py:145
  - src/harpia/tasks/signing.py:234
  - src/harpia/tasks/review_report.py:205
  - src/harpia/tasks/promotion.py:95
  - src/harpia/adapters/mcp/translator.py:166
  - src/harpia/tasks/past_search.py:125
- Violated criterion: Task acceptance: the real-output chain (sign -> submit -> resume -> promote -> search) succeeds for producer-accepted inputs, and path containment/safe derivation is consistent across the new seams (sign_task is the producer every downstream path derivation trusts).
- Detail: Category: seam-fragility. There are now three divergent definitions of an acceptable task_id: signing/strict-v2 validation (any non-blank collapsed text), report/promote safe-component validation (ASCII, <=128, no '..', no trailing dot), and sign-overwrite archive-token validation (same safe shape with an unknown-<hash> fallback for unsafe predecessor ids). The producer is the only one that does not enforce the shape its consumers require, and the failure surfaces late, after a signed file exists, with sanitized but unrecoverable-by-retry errors at three separate tools. This is not a traversal vulnerability: probes confirmed no file was written outside the instance and no unsafe path was derived.
- Potential solution: Enforce the shared safe-component rule once, in the signing core (or validate_task_header_metadata so sign, search eligibility, resume and promote share one definition), rejecting unsafe task_ids at sign time before any file is written. Add composed regression probes signing representative unsafe shapes ('../x', 'a/b', >128 chars, leading dot, non-ASCII) and asserting refusal with zero writes.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 269.43300099810585
- Token usage: input: 2142; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.04, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.57; margin=0.24; probabilities: evidence_missing=0.33, reachable=0.57, unclear=0.05, unreachable=0.05
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.55; margin=0.15; probabilities: defensive_only=0.04, overengineering=0.01, proportionate=0.4, scope_expansion=0.55, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.89; margin=0.8; probabilities: aligned=0.89, mismatch=0.09, missing=0.02, unclear=0.0

## Finding Low — SEC-003

- Level: Low
- Position: 2
- Summary: Deeply nested YAML escapes typed fail-closed handling in project-config and task-header parsers (raw RecursionError)
- Cause: load_project_config catches OSError/UnicodeDecodeError/yaml.YAMLError and ValidationError/ValueError but not RecursionError from yaml.safe_load or model validation; load_current_task_header and review_sources._front_matter likewise catch YAMLError/ValidationError/ValueError but not RecursionError. By contrast the coordination-index loader, promotion parser, past-search parser and stored-report parser all catch RecursionError explicitly and fail closed with typed sanitized errors.
- Impact: A stored .harpia/project.yml or current.md header containing deeply nested flow collections makes every instance-bound operation fail with a raw RecursionError at the engine layer instead of the typed invalid/unavailable outcome its contract promises; at the MCP boundary the generic handler masks it as a retryable 'temporarily unavailable' error that can never succeed on retry. No content leak was observed (MCP errors stay generic) and no write occurs, so the impact is local availability of the instance's tooling plus misleading failure classification. Exploitation requires local write access to the instance's own metadata/header files (same-user trust boundary).
- Evidence: Supplemental isolated probes (probe.py recursion section and probe2.py): a 2000-deep flow sequence in project.yml made load_project_config, resolve_local_instance and sign_task raise RecursionError; the same shape in a current.md header made load_current_task_header, load_review_task_context, resume_findings, participant submission and select_gates raise RecursionError, while promote_task (own parser) returned the sanitized PromotionError 'Signed current task header is invalid' and search skipped the archive (skipped_count=1). Coordination-index loading already documents and tests the opposite behaviour (does not raise on deeply nested input).
- References:
  - src/harpia/config/project_config.py:337
  - src/harpia/tasks/gate_selection.py:94
  - src/harpia/tasks/review_sources.py:101
  - src/harpia/config/coordination_index.py:276
  - src/harpia/tasks/promotion.py:172
  - src/harpia/tasks/past_search.py:127
- Violated criterion: Task scope: parser robustness of stored reports/index/project files at the migration seams, and the recorded index-loader precedent that exotic corrupt YAML (including deeply nested input) yields typed unavailable results rather than raising.
- Detail: Category: seam-fragility. The migration added several independent YAML parsers for the same stored-file family (project.yml via project_config, current.md via gate_selection/review_sources/promotion, past archives via past_search, reports via review_report, index via coordination_index) with inconsistent exception envelopes. Consumers composed across cards inherit the weakest envelope: resume and participant submission depend on load_current_task_header, and every instance-bound tool depends on resolve_local_instance -> load_project_config, so one malformed stored file degrades unrelated operations with a non-contractual exception type and a misleading retryable MCP message.
- Potential solution: Add RecursionError to the caught exception sets in load_project_config, load_current_task_header and review_sources._front_matter (mirroring promotion.py, past_search.py, review_report.py and coordination_index.py), mapping to the existing typed ProjectConfigError/TaskHeaderError/ReviewContextError. Add shared parser-robustness probes feeding deeply nested and oversized-integer payloads through project.yml and current.md across sign/select/resume/submit/promote/search.
- position: 2

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 257.3823559941957
- Token usage: input: 2116; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.03, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.56; probabilities: evidence_missing=0.19, reachable=0.75, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.45; margin=0.01; probabilities: defensive_only=0.08, overengineering=0.03, proportionate=0.45, scope_expansion=0.44, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.67; margin=0.5; probabilities: aligned=0.67, mismatch=0.13, missing=0.17, unclear=0.03

## Finding Low — SEC-004

- Level: Low
- Position: 3
- Summary: Search ranks never-finalized sign-overwrite predecessors (status=active) as past-task history alongside promoted tasks
- Cause: sign_task overwrite archives the predecessor verbatim (status from its signed header, typically 'active', summaries null) into past/<date>-<task_id>.md. past_search eligibility is only 'strict version-2 parseable', and the TaskHeader status enum includes 'active', so the search use case applies no finalized-status filter and sends these archives' metadata to the decider in the same ranked corpus as promoted/deprecated tasks. Promote's lookup path, by contrast, explicitly rejects the same archive as 'not a finalized promotion'.
- Impact: Superseded, never-completed work that Harpia itself archived is presented and decider-ranked as prior-task history; its objective/scope/keyword metadata can crowd out or outrank genuinely completed tasks and steer the architect's relevance judgement toward abandoned work. The hit does disclose status='active', which mitigates but does not remove the corpus-integrity problem. This is distinct from the accepted card-010 prompt-injection residual (attacker-crafted archive files): here the misleading corpus entries are produced by Harpia's own sign_task seam, with fully normalized trusted-looking headers.
- Evidence: Supplemental isolated probes (probe.py collide scenario and probe2.py lookup scenario): after overwrite-signing LOOKUP-2, search_past_tasks returned LOOKUP-1 as a relevant decider hit with status='active' (matched_count=1, relevant_count=1), while promote_task lookup for LOOKUP-1 raised PromoteTaskError 'Archived task header is not a finalized promotion'. The normal promoted PROBE-1 archive returned status='promoted' in the same corpus, confirming both populations are ranked together.
- References:
  - src/harpia/engine/use_cases/sign_task.py:251
  - src/harpia/tasks/past_search.py:101
  - src/harpia/tasks/promotion.py:447
  - src/harpia/engine/use_cases/search_past_tasks.py:231
  - src/harpia/tasks/signing.py:27
- Violated criterion: Task scope: injection/prompt-steering surfaces where archived metadata flows into decider rankings at the seams, re-reportable because the seam evidence shows a materially new producer path for misleading corpus entries beyond the accepted crafted-archive residual.
- Detail: Category: seam-fragility. Card 006's verbatim predecessor archive and card 010's strict-v2-only eligibility compose into a corpus that mixes finalized history with abandoned drafts, and the two consumers disagree: promote lookup demands finalized status, search demands only parseability. Because predecessor headers are produced by the signing core (normalized, capped, keyword-bearing), they are indistinguishable in shape from real completions except for the status field, and decider ranking receives result/verification summaries of null for exactly the entries that never produced results.
- Potential solution: Either filter search eligibility to finalized statuses (promoted/deprecated) or keep active predecessors searchable but label them distinctly (for example a superseded match tier or a disclosed diagnostic) so ranking and operator presentation do not equate them with completed history. Add a composed sign-overwrite -> search probe pinning whichever semantics the operator chooses.
- position: 3

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 233.60946800676174
- Token usage: input: 2031; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.91; probabilities: aligned=0.94, inconsistent=0.03, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.9; probabilities: conflict=0.02, outside=0.04, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.61; margin=0.29; probabilities: evidence_missing=0.32, reachable=0.61, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.48; margin=0.02; probabilities: defensive_only=0.02, overengineering=0.03, proportionate=0.46, scope_expansion=0.48, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.84; margin=0.75; probabilities: aligned=0.84, mismatch=0.09, missing=0.06, unclear=0.01

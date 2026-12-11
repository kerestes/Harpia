---
participant_id: reviewer
task_id: HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_31a1b67613a24b6189b97a27b7a169eb
submission_sha256: 560db59481b5967c826b691d25b063816c66e939e151c053957ade4aaf9dcfad
findings:
- id: taxonomy-decision-record-missing
  level: Medium
  position: 0
  summary: The required recorded per-gate taxonomy decision (all five gates, IDs kept, label/wording per gate) and its inventory plus card-007/009 evidence basis are absent from the task record at freeze.
  cause: 'Included C''s record deliverable was never written into .harpia/tasks/current.md: operator decision 6 records only the strategy and the visual/MCP labels, while the per-gate labels and scopes exist solely in select_gates code and test expectations; no inventory artifact or card-007/009 selection-evidence trace exists anywhere in the record.'
  impact: Acceptance criterion 4's clause 'Recorded taxonomy decision covers all five gates ... based on inventory + 007/009 evidence' cannot be signed off from the delivered evidence, and the rationale for the sharpened scopes (notably the visual gate's rendered-evidence rule that fixes card 007's over-selection) has no durable trace for future maintainers.
  potential_solution: 'During architect consolidation (or a documentation-only follow-up), add the per-gate taxonomy decision record to the task body: keep ID plus the decided label and wording for each of qa-engineer, security-reviewer, mcp-specialist, database-reviewer, and design-reviewer, together with the inventory summary across the required surfaces and the card 007/card 009 selection evidence that motivated the sharpened scopes (especially the design gate''s rendered-visual-evidence requirement). No code change is required; if the implementer is deemed the record''s owner, the item remains open at freeze.'
  references:
  - .harpia/tasks/current.md:114
  - .harpia/tasks/current.md:176
  - src/harpia/engine/use_cases/select_gates.py:44
  - tests/test_agent_registry.py:275
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: worktree-reviewer-model-parity
  level: Low
  position: 2
  summary: create_worktree's reviewer re-planning omits installation model preferences, so the new resolver reports both reviewer slots as drifted for projects that rely on global models.
  cause: create_worktree._plan_for_root calls plan_reviewer_materialization(root, harness, project_models, project_policy=policy) with installation_models left at its empty default, unlike initialize_project, dev_setup, and implement_stack which pass the sliced global preferences; create_worktree.py was outside this task's permitted perimeter and is unchanged by the diff, so the input gap is pre-existing but newly visible.
  impact: For any project with zero declared project models and non-empty harness.model_preferences, recreate/copy worktree preparation writes reviewer files without model fields; the live resolver then reports materialized_status 'drifted' for both slots although nothing went stale, and trusting the worktree files would launch default models. The acceptance goal 'materialization and the resolver agree' holds for the shared resolution logic but not for this caller's inputs.
  potential_solution: In a follow-up task (after confirming with the operator whether create_worktree was intentionally excluded from the perimeter), pass the same sliced installation preferences into create_worktree's reviewer planning, mirroring implement_stack.py:121; alternatively teach the drift assessment to distinguish an input-gap absence from staleness. No correction is obvious within the current frozen perimeter.
  references:
  - src/harpia/engine/use_cases/create_worktree.py:302
  - src/harpia/agents/reviewer_models.py:188
  - src/harpia/engine/use_cases/initialize_project.py:321
  system_one_review:
    status: alert_detected
    disposition: flagged
    triage:
    - needs_attention
    - possibly_excessive
    alerts:
    - SCOPE_CLAIM_INCONSISTENCY
    - SOLUTION_SCOPE_EXPANSION
    diagnostics: []
- id: perimeter-evidence-unrecorded
  level: Informational
  position: 1
  summary: The implementer perimeter evidence cited at review launch (231 passed plus ruff/mypy clean) is not recorded in the task record.
  cause: current.md records only the partial-diff inspection, the post-correction focused evidence (test_context_review_bootstrap.py 5 passed; git diff --check clean), and the two architect full-suite runs; the declared perimeter command outcomes (the eight-file pytest list, ruff, mypy) appear only outside the task record.
  impact: 'The record''s verification chain is incomplete on its face: a reader cannot confirm from the task which perimeter commands ran before the hard gate. The architect''s full-suite run 2 subsumes the pytest perimeter, but lint and type evidence is unrecorded in the task.'
  potential_solution: Record the implementer perimeter results verbatim (per-command outcomes and counts) in the task body, or cite the exact implementer report line as the evidence source; no code change is needed.
  references:
  - .harpia/tasks/current.md:185
  - .harpia/tasks/current.md:225
  - .harpia/tasks/current.md:255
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
- Task: HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_31a1b67613a24b6189b97a27b7a169eb
- Submission SHA-256: 560db59481b5967c826b691d25b063816c66e939e151c053957ade4aaf9dcfad

## Finding taxonomy-decision-record-missing

- Level: Medium
- Position: 0
- Summary: The required recorded per-gate taxonomy decision (all five gates, IDs kept, label/wording per gate) and its inventory plus card-007/009 evidence basis are absent from the task record at freeze.
- Cause: Included C's record deliverable was never written into .harpia/tasks/current.md: operator decision 6 records only the strategy and the visual/MCP labels, while the per-gate labels and scopes exist solely in select_gates code and test expectations; no inventory artifact or card-007/009 selection-evidence trace exists anywhere in the record.
- Impact: Acceptance criterion 4's clause 'Recorded taxonomy decision covers all five gates ... based on inventory + 007/009 evidence' cannot be signed off from the delivered evidence, and the rationale for the sharpened scopes (notably the visual gate's rendered-evidence rule that fixes card 007's over-selection) has no durable trace for future maintainers.
- Evidence: current.md contains no taxonomy record section: operator decision 6 (lines 79-83) covers strategy plus visual/MCP labels only; Included C (lines 114-129) demands the inventory and the per-gate record 'in this task'; acceptance criteria (lines 176-179) require the recorded decision. The only per-gate label/wording record is _GATE_LABELS/_GATE_QUESTION_SCOPES in src/harpia/engine/use_cases/select_gates.py, pinned by tests/test_agent_registry.py and tests/test_gate_selection.py. Verified by full read of current.md and grep of .harpia/context for taxonomy terms (no other record).
- References:
  - .harpia/tasks/current.md:114
  - .harpia/tasks/current.md:176
  - src/harpia/engine/use_cases/select_gates.py:44
  - tests/test_agent_registry.py:275
- Violated criterion: Acceptance criterion 4, first clause ('Recorded taxonomy decision covers all five gates (IDs kept, labels/wording per gate) based on inventory + 007/009 evidence'), and Included C bullets 1-2 (inventory all five exposure: gate entries across the listed surfaces; record the per-gate decision in this task).
- Detail: Phase C's implemented half is delivered: canonical IDs and role==id are kept (registry.yml untouched; tests/test_agent_registry.py pins entry.role == entry.id and frontmatter role == gate id), descriptive labels live only in wording surfaces (_GATE_LABELS used solely in the select_gates question prefix, gate agent description/title text, architect.md parenthetical labels), and deterministic fake-decider tests assert the exact question payloads for the five representative scopes (tests/test_gate_selection.py EXPECTED_QUESTIONS plus test_representative_scopes_send_exact_descriptive_gate_questions). What is missing is the record itself: the task's Included C explicitly requires an inventory of the five gate entries across registry IDs/roles, agent focus text, select_gates scopes, materialization, permission labels, findings participant IDs, context, and tests, and a per-gate decision (keep ID + new label/wording) recorded in this task and based on that inventory plus the card 007 (design-reviewer selected for non-visual MCP work) and card 009 (qa/security/mcp yes; database/design no) selection evidence. Neither the inventory nor the per-gate record with its 007/009 basis appears in current.md or any context document; the record only carries operator decision 6's strategy with labels for two of the five gates. The labels themselves are recoverable from code, so this is a documentation/record gap rather than a behavioral defect, and the task body names architect-owned sections, so the architect can still close it during consolidation; but at the frozen state the acceptance clause is unmet.
- Potential solution: During architect consolidation (or a documentation-only follow-up), add the per-gate taxonomy decision record to the task body: keep ID plus the decided label and wording for each of qa-engineer, security-reviewer, mcp-specialist, database-reviewer, and design-reviewer, together with the inventory summary across the required surfaces and the card 007/card 009 selection evidence that motivated the sharpened scopes (especially the design gate's rendered-visual-evidence requirement). No code change is required; if the implementer is deemed the record's owner, the item remains open at freeze.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 284.1281179935322
- Token usage: {"input": 2527, "output": 272}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.75, "margin": 0.56, "probabilities": {"aligned": 0.75, "inconsistent": 0.03, "insufficient": 0.19, "unclear": 0.03}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.93, "margin": 0.88, "probabilities": {"conflict": 0.02, "outside": 0.05, "unclear": 0.0, "within": 0.93}}
  - reachability: {"choice": "evidence_missing", "dominant_probability": 0.55, "margin": 0.18, "probabilities": {"evidence_missing": 0.55, "reachable": 0.37, "unclear": 0.02, "unreachable": 0.06}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.97, "margin": 0.94, "probabilities": {"defensive_only": 0.0, "overengineering": 0.0, "proportionate": 0.97, "scope_expansion": 0.03, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.95, "margin": 0.92, "probabilities": {"aligned": 0.95, "mismatch": 0.02, "missing": 0.03, "unclear": 0.0}}

## Finding worktree-reviewer-model-parity

- Level: Low
- Position: 2
- Summary: create_worktree's reviewer re-planning omits installation model preferences, so the new resolver reports both reviewer slots as drifted for projects that rely on global models.
- Cause: create_worktree._plan_for_root calls plan_reviewer_materialization(root, harness, project_models, project_policy=policy) with installation_models left at its empty default, unlike initialize_project, dev_setup, and implement_stack which pass the sliced global preferences; create_worktree.py was outside this task's permitted perimeter and is unchanged by the diff, so the input gap is pre-existing but newly visible.
- Impact: For any project with zero declared project models and non-empty harness.model_preferences, recreate/copy worktree preparation writes reviewer files without model fields; the live resolver then reports materialized_status 'drifted' for both slots although nothing went stale, and trusting the worktree files would launch default models. The acceptance goal 'materialization and the resolver agree' holds for the shared resolution logic but not for this caller's inputs.
- Evidence: src/harpia/engine/use_cases/create_worktree.py:302-307 (positional call without installation_models); src/harpia/agents/reviewer_models.py:188-191 (parseable file whose model is None against a live model yields 'drifted'). Supplemental probe /tmp/opencode/HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012/test_worktree_input_gap.py reproduces the exact call shape and prints [('reviewer', None, 'drifted'), ('reviewer-2', None, 'drifted')] when assessed against installation models ('g-a','g-b'). Contrast src/harpia/engine/use_cases/implement_stack.py:116-127 and initialize_project.py:321-325, which pass the preferences.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:302
  - src/harpia/agents/reviewer_models.py:188
  - src/harpia/engine/use_cases/initialize_project.py:321
- Violated criterion: Included A / acceptance criterion 2 ('Materialized-file drift is detectable/reported; materialization and the resolver agree (single shared resolution logic, no divergent copies)') - the shared logic requirement holds; the create_worktree caller input path diverges from the resolver's inputs.
- Detail: The diff itself is correct: materialization delegates to the single shared resolver (src/harpia/agents/materialization.py delegates to agents.reviewer_models.resolve_reviewer_model_assignment) and the live use case reuses the same function, so there are no divergent resolution copies. However, agreement of outputs also depends on caller inputs, and create_worktree's reviewer re-planning (used by worktree recreate/copy preparation) supplies only project declarations and no installation preferences. In the common configuration where a project declares no agent models and the global config carries harness.model_preferences, worktree-recreated reviewer files carry no model field while the live resolver resolves installation models; the new drift assessment correctly but misleadingly reports both slots as 'drifted' for every such worktree. The behavior predates this task (create_worktree.py is byte-identical to HEAD 125b6ca) and the file was not in the permitted perimeter, so this is a residual parity gap surfaced by the new reporting, not a regression introduced by the change; it should be dispositioned rather than silently ignored because the drift report is a launch-decision input for the architect contract.
- Potential solution: In a follow-up task (after confirming with the operator whether create_worktree was intentionally excluded from the perimeter), pass the same sliced installation preferences into create_worktree's reviewer planning, mirroring implement_stack.py:121; alternatively teach the drift assessment to distinguish an input-gap absence from staleness. No correction is obvious within the current frozen perimeter.
- System One status: alert_detected
- System One disposition: flagged
- System One triage: needs_attention, possibly_excessive
- System One alerts:
  - SCOPE_CLAIM_INCONSISTENCY (scope_relation): The claim may be outside the task scope.
  - SOLUTION_SCOPE_EXPANSION (solution_proportionality): The proposed solution may expand the task scope.
- System One diagnostics: none
- Model: jev-1.14.0
- Latency ms: 263.0080779999844
- Token usage: {"input": 2334, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.91, "margin": 0.86, "probabilities": {"aligned": 0.91, "inconsistent": 0.03, "insufficient": 0.05, "unclear": 0.01}}
  - scope_relation: {"choice": "outside", "dominant_probability": 0.79, "margin": 0.65, "probabilities": {"conflict": 0.06, "outside": 0.79, "unclear": 0.01, "within": 0.14}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.87, "margin": 0.8, "probabilities": {"evidence_missing": 0.07, "reachable": 0.87, "unclear": 0.02, "unreachable": 0.04}}
  - solution_proportionality: {"choice": "scope_expansion", "dominant_probability": 0.94, "margin": 0.89, "probabilities": {"defensive_only": 0.01, "overengineering": 0.0, "proportionate": 0.05, "scope_expansion": 0.94, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.83, "margin": 0.67, "probabilities": {"aligned": 0.83, "mismatch": 0.16, "missing": 0.01, "unclear": 0.0}}

## Finding perimeter-evidence-unrecorded

- Level: Informational
- Position: 1
- Summary: The implementer perimeter evidence cited at review launch (231 passed plus ruff/mypy clean) is not recorded in the task record.
- Cause: current.md records only the partial-diff inspection, the post-correction focused evidence (test_context_review_bootstrap.py 5 passed; git diff --check clean), and the two architect full-suite runs; the declared perimeter command outcomes (the eight-file pytest list, ruff, mypy) appear only outside the task record.
- Impact: The record's verification chain is incomplete on its face: a reader cannot confirm from the task which perimeter commands ran before the hard gate. The architect's full-suite run 2 subsumes the pytest perimeter, but lint and type evidence is unrecorded in the task.
- Evidence: current.md lines 225-266 contain no perimeter counts or ruff/mypy outcomes even though the Verification section lists those commands at lines 185-192. As supplemental corroboration the reviewer independently ran the same lint/type scopes read-only on 2026-12-11 with caches redirected outside the repository: '.venv/bin/python -m ruff check --no-cache src/harpia/agents src/harpia/config src/harpia/engine src/harpia/adapters/mcp' exited 0 (All checks passed!) and '.venv/bin/python -m mypy --cache-dir=/tmp/opencode/HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012/.mypy_cache <same scopes>' exited 0 (Success: no issues found in 39 source files). No repository test suite was rerun by the reviewer.
- References:
  - .harpia/tasks/current.md:185
  - .harpia/tasks/current.md:225
  - .harpia/tasks/current.md:255
- Violated criterion: Verification section evidence chain (task Verification, implementer perimeter commands) and the project rule that validation claims must be recorded rather than asserted ('Never claim an unrun test or review passed').
- Detail: The architect's review-launch brief states the implementer perimeter evidence (231 passed, ruff/mypy clean) is recorded in current.md, but the file's implementation log and hard-gate sections contain no such results. This does not weaken the substantive evidence: run 2 (1335 passed, exit 0, recorded) covers the pytest side and the reviewer's fresh read-only lint/type runs corroborate cleanliness, and file mtimes (application/test files last touched 19:01 with the architect.md wording correction; current.md 19:11) are consistent with the recorded freeze. The finding is limited to the missing bookkeeping entry so the record matches the verification actually performed.
- Potential solution: Record the implementer perimeter results verbatim (per-command outcomes and counts) in the task body, or cite the exact implementer report line as the evidence source; no code change is needed.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 279.79745299671777
- Token usage: {"input": 1982, "output": 275}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.81, "margin": 0.7, "probabilities": {"aligned": 0.81, "inconsistent": 0.07, "insufficient": 0.11, "unclear": 0.01}}
  - scope_relation: {"choice": "outside", "dominant_probability": 0.53, "margin": 0.08, "probabilities": {"conflict": 0.01, "outside": 0.53, "unclear": 0.01, "within": 0.45}}
  - reachability: {"choice": "evidence_missing", "dominant_probability": 0.61, "margin": 0.29, "probabilities": {"evidence_missing": 0.61, "reachable": 0.32, "unclear": 0.04, "unreachable": 0.03}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.97, "margin": 0.95, "probabilities": {"defensive_only": 0.02, "overengineering": 0.0, "proportionate": 0.97, "scope_expansion": 0.01, "unclear": 0.0}}
  - criterion_relation: {"choice": "mismatch", "dominant_probability": 0.38, "margin": 0.03, "probabilities": {"aligned": 0.35, "mismatch": 0.38, "missing": 0.24, "unclear": 0.03}}

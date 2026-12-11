---
participant_id: qa-engineer
task_id: HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_31a1b67613a24b6189b97a27b7a169eb
submission_sha256: 65420e6f81e703b28323ef87467978fe4619aa338d6403b6168147d326d02acc
findings:
- id: HARPIA-012-QA-001
  level: Low
  position: 0
  summary: Architect launch-contract test guards only two of the required clauses
  cause: The bootstrap contract test asserts only the pass-explicitly and disclose-limitation phrases, so the MCP-first, session-reuse, none-default, requested-vs-attested, and session-failure clauses have no regression assertion.
  impact: A future wording edit could silently delete or weaken those contract clauses while the full suite stays green, exactly the drift class that run 1 of the architect suite caught for the single guarded phrase.
  potential_solution: 'Extend the bootstrap contract test (or a reviewer-resolution test) with normalized-whitespace phrase assertions for each decision-1/4/5 clause: MCP-first source of truth, recorded per-slot source/semantics, requested-but-unattested recording, session reuse, new-session re-resolution, default call on none, and the session-failure relaunch-or-record-missing procedure. No production text change is required.'
  references:
  - tests/test_context_review_bootstrap.py:109
  - libraries/agents/architect.md:343
  - .harpia/tasks/current.md:171
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-012-QA-002
  level: Low
  position: 1
  summary: Symlink-parent and malformed-native drift branches are implemented but untested
  cause: Shipped drift tests cover a symlinked reviewer file, invalid UTF-8, and parseable mismatches, but no test exercises a symlinked native parent directory, a directory in place of the reviewer file, or malformed/non-string Codex TOML, which are separate branches in assess_materialized_models.
  impact: If the symlink-parent guard (_has_symlink_parent) or the Codex parse-error handling regressed, the suite would stay green while the resolver trusted matching content reached through a symlinked directory or misreported malformed TOML instead of unparseable.
  potential_solution: 'Add shipped tests mirroring probes P4-P6: (1) symlinked .opencode/.codex/.claude parent directory containing parseable matching files -> unparseable; (2) directory in place of a reviewer file -> unparseable with sibling matched; (3) malformed Codex TOML and non-string model value -> unparseable. Keep the synthetic-fixture isolation already used in the module.'
  references:
  - src/harpia/agents/reviewer_models.py:132
  - src/harpia/agents/reviewer_models.py:173
  - tests/test_reviewer_model_resolution.py:403
  - /tmp/opencode/HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012/probe.py
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-012-QA-003
  level: Low
  position: 2
  summary: Representative-scope taxonomy test proves wording and plumbing, not per-scope selection
  cause: Gate questions are scope-invariant by design and the CapturingClient fake answers yes to every question, so the five parametrized representative scopes produce identical question payloads and an all-gates selection regardless of scope.
  impact: The test can be cited as five-scope evidence while it actually proves only exact wording plus header-state plumbing; it would pass unchanged if selection were always-yes, so it cannot show the sharpened design wording excludes non-visual MCP work (the card-007 failure mode) at the decider boundary.
  potential_solution: No production change needed. Either narrow the test name/comment to claim only exact-payload and state-plumbing evidence, or add one deterministic case where the fake decider keys on the captured design question text (rendered/non-visual exclusion) to show the payload the decider must judge per scope; record in the task that real selection outcomes remain decider-dependent and are not proven by fakes.
  references:
  - tests/test_gate_selection.py:368
  - tests/test_gate_selection.py:691
  - src/harpia/engine/use_cases/select_gates.py:156
  - /tmp/opencode/HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012/probe.py
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-012-QA-004
  level: Informational
  position: 3
  summary: Per-gate taxonomy decision for QA, security, and database gates is implicit in the task record
  cause: Operator decision 6 in the task records keep-ID plus the visual and MCP label changes explicitly, but for qa-engineer, security-reviewer, and database-reviewer it says only 'confirmed descriptive or sharpened' without naming the chosen labels or enumerating inventory conclusions per surface.
  impact: 'Traceability only: a future reader must recover the qa/security/database label decisions from code constants and tests instead of the task record the Included-C section asked for; no behavior is affected.'
  potential_solution: Optionally append a compact per-gate decision table to the task review disposition (gate, kept ID, chosen label/wording, evidence pointer), or explicitly carry these facts into the context-reviewer handoff and decisions context. No code or wording change is required.
  references:
  - .harpia/tasks/current.md:79
  - .harpia/tasks/current.md:116
  - src/harpia/engine/use_cases/select_gates.py:44
  - tests/test_agent_registry.py:275
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-engineer
- Task: HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_31a1b67613a24b6189b97a27b7a169eb
- Submission SHA-256: 65420e6f81e703b28323ef87467978fe4619aa338d6403b6168147d326d02acc

## Finding HARPIA-012-QA-001

- Level: Low
- Position: 0
- Summary: Architect launch-contract test guards only two of the required clauses
- Cause: The bootstrap contract test asserts only the pass-explicitly and disclose-limitation phrases, so the MCP-first, session-reuse, none-default, requested-vs-attested, and session-failure clauses have no regression assertion.
- Impact: A future wording edit could silently delete or weaken those contract clauses while the full suite stays green, exactly the drift class that run 1 of the architect suite caught for the single guarded phrase.
- Evidence: tests/test_context_review_bootstrap.py:109-119 asserts only two phrases. Grep of tests/ for 'reused within the same session', 'resolves again', 'harness default call', and 'cannot complete its MCP' returns no test assertions. The clauses are currently present in libraries/agents/architect.md:343-376 (verified by inspection and a custom probe listing all hand-checked phrases present).
- References:
  - tests/test_context_review_bootstrap.py:109
  - libraries/agents/architect.md:343
  - .harpia/tasks/current.md:171
- Violated criterion: Acceptance criterion: architect.md requires resolving via MCP before launching, passing models explicitly, recording requested vs attested, session reuse without re-calling, default call on none, and the session-failure procedure (evidence strength for the textual contract).
- Detail: Current behavior is correct: libraries/agents/architect.md:343-376 states the live MCP resolve_reviewer_models function is the single launch-time source of truth, requires passing the resolved model explicitly (the exact phrase restored after architect run 1), recording requested vs attested/unattested, no cross-family claim from launch parameters alone, harness-default launch on none semantics, reuse within the same session with re-resolution in a new session, and the disclose/relaunch-or-record-missing failure procedure. The gap is purely evidentiary: only two phrases are locked by tests/test_context_review_bootstrap.py:109-119, so deletion of the other clauses would not fail any test. My custom probe A1 confirmed all clause phrases are present today, so this is a coverage gap, not a current contract defect.
- Potential solution: Extend the bootstrap contract test (or a reviewer-resolution test) with normalized-whitespace phrase assertions for each decision-1/4/5 clause: MCP-first source of truth, recorded per-slot source/semantics, requested-but-unattested recording, session reuse, new-session re-resolution, default call on none, and the session-failure relaunch-or-record-missing procedure. No production text change is required.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 293.54183599934913
- Token usage: {"input": 1960, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.67, "margin": 0.45, "probabilities": {"aligned": 0.67, "inconsistent": 0.08, "insufficient": 0.22, "unclear": 0.03}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.9, "margin": 0.82, "probabilities": {"conflict": 0.02, "outside": 0.08, "unclear": 0.0, "within": 0.9}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.63, "margin": 0.33, "probabilities": {"evidence_missing": 0.3, "reachable": 0.63, "unclear": 0.02, "unreachable": 0.05}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.75, "margin": 0.59, "probabilities": {"defensive_only": 0.16, "overengineering": 0.01, "proportionate": 0.75, "scope_expansion": 0.08, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.9, "margin": 0.83, "probabilities": {"aligned": 0.9, "mismatch": 0.07, "missing": 0.03, "unclear": 0.0}}

## Finding HARPIA-012-QA-002

- Level: Low
- Position: 1
- Summary: Symlink-parent and malformed-native drift branches are implemented but untested
- Cause: Shipped drift tests cover a symlinked reviewer file, invalid UTF-8, and parseable mismatches, but no test exercises a symlinked native parent directory, a directory in place of the reviewer file, or malformed/non-string Codex TOML, which are separate branches in assess_materialized_models.
- Impact: If the symlink-parent guard (_has_symlink_parent) or the Codex parse-error handling regressed, the suite would stay green while the resolver trusted matching content reached through a symlinked directory or misreported malformed TOML instead of unparseable.
- Evidence: src/harpia/agents/reviewer_models.py:132-143 implements _has_symlink_parent and lines 170-187 map non-regular/symlinked-parent/malformed files to unparseable. Shipped tests cover only the symlinked file (tests/test_reviewer_model_resolution.py:403-426) and invalid UTF-8 (lines 378-400). Custom probes in /tmp/opencode/HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012/probe.py confirmed current behavior: symlinked .opencode parent -> unparseable/unparseable (P5), directory-as-file -> unparseable (P4), malformed Codex TOML and integer model -> unparseable (P6).
- References:
  - src/harpia/agents/reviewer_models.py:132
  - src/harpia/agents/reviewer_models.py:173
  - tests/test_reviewer_model_resolution.py:403
  - /tmp/opencode/HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012/probe.py
- Violated criterion: Acceptance criterion: materialized-file drift is detectable/reported, with unparseable or absent materialization reported as such and never assumed (test evidence strength for the unparseable branch).
- Detail: Behavior today is correct on every probed edge (symlink parent, directory-as-file, malformed Codex TOML, non-string Codex model, case-differing model drift, none-live versus materialized model drift). The finding is that three of the four unparseable sub-branches in assess_materialized_models have no shipped regression test; the symlinked-file test would still pass if _has_symlink_parent were deleted, because the file-level S_ISLNK check at line 170 is a different branch. This is a test-distinguishing-power gap, not an observed behavior defect.
- Potential solution: Add shipped tests mirroring probes P4-P6: (1) symlinked .opencode/.codex/.claude parent directory containing parseable matching files -> unparseable; (2) directory in place of a reviewer file -> unparseable with sibling matched; (3) malformed Codex TOML and non-string model value -> unparseable. Keep the synthetic-fixture isolation already used in the module.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 279.5076460024575
- Token usage: {"input": 2029, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.84, "margin": 0.75, "probabilities": {"aligned": 0.84, "inconsistent": 0.05, "insufficient": 0.09, "unclear": 0.02}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.91, "margin": 0.83, "probabilities": {"conflict": 0.01, "outside": 0.08, "unclear": 0.0, "within": 0.91}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.65, "margin": 0.38, "probabilities": {"evidence_missing": 0.27, "reachable": 0.65, "unclear": 0.03, "unreachable": 0.05}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.89, "margin": 0.83, "probabilities": {"defensive_only": 0.06, "overengineering": 0.0, "proportionate": 0.89, "scope_expansion": 0.05, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.92, "margin": 0.86, "probabilities": {"aligned": 0.92, "mismatch": 0.06, "missing": 0.02, "unclear": 0.0}}

## Finding HARPIA-012-QA-003

- Level: Low
- Position: 2
- Summary: Representative-scope taxonomy test proves wording and plumbing, not per-scope selection
- Cause: Gate questions are scope-invariant by design and the CapturingClient fake answers yes to every question, so the five parametrized representative scopes produce identical question payloads and an all-gates selection regardless of scope.
- Impact: The test can be cited as five-scope evidence while it actually proves only exact wording plus header-state plumbing; it would pass unchanged if selection were always-yes, so it cannot show the sharpened design wording excludes non-visual MCP work (the card-007 failure mode) at the decider boundary.
- Evidence: tests/test_gate_selection.py:368-384 CapturingClient answers yes to every question; lines 688-720 parametrize five scopes but assert the same EXPECTED_QUESTIONS dict for each, with the comment at lines 694-696 acknowledging scope-invariance. Custom probe L1 in /tmp/opencode/HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012/probe.py showed questions identical across a non-visual MCP scope and a visual UI scope, state differing, and suggested_gates containing all five gates in both runs under the yes-fake.
- References:
  - tests/test_gate_selection.py:368
  - tests/test_gate_selection.py:691
  - src/harpia/engine/use_cases/select_gates.py:156
  - /tmp/opencode/HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012/probe.py
- Violated criterion: Acceptance criterion: recorded taxonomy decision with selector wording matching decided scopes in deterministic fake-decider tests for the five representative scopes (evidence limit: the fake-decider boundary proves wording, not scope-driven selection).
- Detail: The wording itself is genuinely verified: EXPECTED_QUESTIONS at tests/test_gate_selection.py:389-448 are independent hand-written literals (not derived from production constants), and the custom probe L1b confirmed the design question requires rendered evidence and excludes non-visual MCP work, the MCP question says MCP protocol with no HTTP substring, and state carries each representative objective/scope without the task body. The limit is that a fake answering yes to everything cannot demonstrate that the real decider will select design only for visual work; the five-way parametrization adds only header-plumbing repetitions, since questions do not vary by scope. This should be stated as an evidence limit rather than treated as selection-behavior proof for the 007/009 cases.
- Potential solution: No production change needed. Either narrow the test name/comment to claim only exact-payload and state-plumbing evidence, or add one deterministic case where the fake decider keys on the captured design question text (rendered/non-visual exclusion) to show the payload the decider must judge per scope; record in the task that real selection outcomes remain decider-dependent and are not proven by fakes.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 286.53769299853593
- Token usage: {"input": 2018, "output": 272}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.83, "margin": 0.71, "probabilities": {"aligned": 0.83, "inconsistent": 0.04, "insufficient": 0.12, "unclear": 0.01}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.95, "margin": 0.91, "probabilities": {"conflict": 0.01, "outside": 0.04, "unclear": 0.0, "within": 0.95}}
  - reachability: {"choice": "evidence_missing", "dominant_probability": 0.37, "margin": 0.08, "probabilities": {"evidence_missing": 0.37, "reachable": 0.26, "unclear": 0.08, "unreachable": 0.29}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.95, "margin": 0.92, "probabilities": {"defensive_only": 0.03, "overengineering": 0.0, "proportionate": 0.95, "scope_expansion": 0.02, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.91, "margin": 0.83, "probabilities": {"aligned": 0.91, "mismatch": 0.08, "missing": 0.01, "unclear": 0.0}}

## Finding HARPIA-012-QA-004

- Level: Informational
- Position: 3
- Summary: Per-gate taxonomy decision for QA, security, and database gates is implicit in the task record
- Cause: Operator decision 6 in the task records keep-ID plus the visual and MCP label changes explicitly, but for qa-engineer, security-reviewer, and database-reviewer it says only 'confirmed descriptive or sharpened' without naming the chosen labels or enumerating inventory conclusions per surface.
- Impact: Traceability only: a future reader must recover the qa/security/database label decisions from code constants and tests instead of the task record the Included-C section asked for; no behavior is affected.
- Evidence: .harpia/tasks/current.md:79-83 decision 6 names only visual/screen and MCP protocol labelling; Included C at lines 116-129 asks to record the per-gate decision in this task based on inventory plus card 007/009 evidence. The chosen labels exist in src/harpia/engine/use_cases/select_gates.py:44-50, agent descriptions (libraries/agents/qa-engineer.md:3, security-reviewer.md:3, database-reviewer.md:3), and tests/test_agent_registry.py test_gate_roles_remain_ids_and_descriptions_are_descriptive, but no per-gate table or inventory conclusion appears in the task body implementation log (lines 225-235).
- References:
  - .harpia/tasks/current.md:79
  - .harpia/tasks/current.md:116
  - src/harpia/engine/use_cases/select_gates.py:44
  - tests/test_agent_registry.py:275
- Violated criterion: Included-C requirement to record the per-gate taxonomy decision (keep ID + new label/wording per gate) in the task, based on the inventory and 007/009 selection evidence.
- Detail: All five gates keep canonical IDs and registry roles equal to IDs, verified by inspection (libraries/agents/registry.yml unchanged in the diff) and by test_gate_roles_remain_ids_and_descriptions_are_descriptive. Visual is labelled visual/screen design and MCP is labelled MCP protocol, never HTTP-on-stdio, as decided. For the remaining three gates the sharpened labels are real but only implicit in the record: QA acceptance and regression, security threat and unsafe side effect, and the database description extension. This is a documentation-traceability gap with no observable behavior impact; the final context-reviewer handoff may also absorb the durable facts.
- Potential solution: Optionally append a compact per-gate decision table to the task review disposition (gate, kept ID, chosen label/wording, evidence pointer), or explicitly carry these facts into the context-reviewer handoff and decisions context. No code or wording change is required.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 245.97085700224852
- Token usage: {"input": 1941, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.64, "margin": 0.36, "probabilities": {"aligned": 0.64, "inconsistent": 0.04, "insufficient": 0.28, "unclear": 0.04}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.92, "margin": 0.85, "probabilities": {"conflict": 0.01, "outside": 0.07, "unclear": 0.0, "within": 0.92}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.62, "margin": 0.33, "probabilities": {"evidence_missing": 0.29, "reachable": 0.62, "unclear": 0.05, "unreachable": 0.04}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.96, "margin": 0.93, "probabilities": {"defensive_only": 0.01, "overengineering": 0.0, "proportionate": 0.96, "scope_expansion": 0.03, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.75, "margin": 0.58, "probabilities": {"aligned": 0.75, "mismatch": 0.17, "missing": 0.07, "unclear": 0.01}}

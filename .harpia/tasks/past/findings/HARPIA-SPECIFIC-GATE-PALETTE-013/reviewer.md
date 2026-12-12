---
participant_id: reviewer
task_id: HARPIA-SPECIFIC-GATE-PALETTE-013
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_31a1b67613a24b6189b97a27b7a169eb
submission_sha256: 02e80aaa354c65ea90e3ca09da97fc28eed5092a44cab5538ebcb79474f1e905
findings:
- id: F-01
  level: Critical
  position: 0
  summary: Retired agent IDs remain in persisted project inventories; .harpia/project.yml stops validating and every instance-bound coordination flow fails closed for pre-migration instances.
  cause: The palette migration removed concept-tester, qa-engineer, mcp-specialist, database-reviewer and design-reviewer from libraries/agents/registry.yml, but live agent_inventory entries referencing those IDs were not migrated; load_project_config validates every inventory agent_id against the current registry with no legacy tolerance (the only allowance, planner, was removed in this diff) and resolve_local_instance fails closed on the nearest invalid marker.
  impact: For this repository and any pre-migration project, resolve_local_instance raises before contracts run, breaking harpia_review_findings participant submission, resume_findings, sign_task, promote_task, select_gates, resolve_reviewer_models, create_worktree and implement_stack; the acceptance criteria on legacy resume and new-submission ID validation cannot hold on affected instances.
  potential_solution: Migrate or regenerate active instances' agent_inventory to the new canonical IDs (for example via the dev_setup inventory alignment) and/or add a recorded, justified legacy-inventory tolerance in load_project_config analogous to the legacy findings-resume tolerance, plus a regression test that loads a pre-migration inventory fixture. The architect/operator must decide where the tolerance lives because .harpia/project.yml sits outside the recorded whitelist.
  references:
  - .harpia/project.yml:52
  - .harpia/project.yml:78
  - .harpia/project.yml:87
  - .harpia/project.yml:91
  - .harpia/project.yml:95
  - src/harpia/config/project_config.py:364
  - src/harpia/config/project_origin.py:107
  - src/harpia/engine/use_cases/review_findings.py:623
  - libraries/agents/registry.yml:117
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: F-02
  level: Low
  position: 1
  summary: Un-migrated old-ID references remain in tracked documentation and backlog task records outside past/**.
  cause: The migration grep scope named in the task body (src, libraries, tests, templates, and context-facing code) is narrower than the acceptance criterion wording (all old-ID references migrated except historical past/**), leaving docs/ollaya-gate-selection.md and two .harpia/tasks/backlog records untouched.
  impact: Tracked documentation and future-task acceptance wording keep naming retired gate IDs (mcp-specialist, design-reviewer); no runtime behavior is affected because no code consumes these files.
  potential_solution: Either update the four referenced lines to the current gate IDs, or record an explicit disposition that historical analysis docs and backlog prose are excluded from ID migration, and reconcile the acceptance-criterion wording with the Included-section scope in the task record.
  references:
  - docs/ollaya-gate-selection.md:105
  - docs/ollaya-gate-selection.md:108
  - .harpia/tasks/backlog/mcp-decision-resource-budget-P2.md:35
  - .harpia/tasks/backlog/mcp-post-return-serialization-P1.md:36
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
- Task: HARPIA-SPECIFIC-GATE-PALETTE-013
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_31a1b67613a24b6189b97a27b7a169eb
- Submission SHA-256: 02e80aaa354c65ea90e3ca09da97fc28eed5092a44cab5538ebcb79474f1e905

## Finding F-01

- Level: Critical
- Position: 0
- Summary: Retired agent IDs remain in persisted project inventories; .harpia/project.yml stops validating and every instance-bound coordination flow fails closed for pre-migration instances.
- Cause: The palette migration removed concept-tester, qa-engineer, mcp-specialist, database-reviewer and design-reviewer from libraries/agents/registry.yml, but live agent_inventory entries referencing those IDs were not migrated; load_project_config validates every inventory agent_id against the current registry with no legacy tolerance (the only allowance, planner, was removed in this diff) and resolve_local_instance fails closed on the nearest invalid marker.
- Impact: For this repository and any pre-migration project, resolve_local_instance raises before contracts run, breaking harpia_review_findings participant submission, resume_findings, sign_task, promote_task, select_gates, resolve_reviewer_models, create_worktree and implement_stack; the acceptance criteria on legacy resume and new-submission ID validation cannot hold on affected instances.
- Evidence: Supplemental read-only run with the repository venv: resolve_local_instance(<repo>) raises LocalInstanceInvalidError 'Invalid Harpia project config: /home/kerestes/Documentos/Emporio_Mkt/git/Harpia/.harpia/project.yml'; traceback root is project_config.py:365 ValueError('unknown canonical agent in inventory'). Programmatic comparison: the five inventory IDs at .harpia/project.yml lines 52/78/87/91/95 all exist in the eb44aa6 registry (the config loaded at HEAD) and none exists in the current registry; resource_root() resolves to the repository root in the venv, so live runs use the migrated registry. The 1344-passed suite does not cover this: test fixtures build inventories from current IDs and never load a pre-migration inventory.
- References:
  - .harpia/project.yml:52
  - .harpia/project.yml:78
  - .harpia/project.yml:87
  - .harpia/project.yml:91
  - .harpia/project.yml:95
  - src/harpia/config/project_config.py:364
  - src/harpia/config/project_origin.py:107
  - src/harpia/engine/use_cases/review_findings.py:623
  - libraries/agents/registry.yml:117
- Violated criterion: Legacy participant reports still resume; new submissions validate only new canonical IDs. (and the migration clause: all old-ID references migrated except historical past/**)
- Detail: Criterion chain: the criteria require that after the ID migration legacy participant reports keep resuming and only new canonical IDs are accepted for new submissions, and that every non-historical old-ID reference be migrated. Code path: _submit_participant (review_findings.py:621-633) and resume_findings.py:112 both call resolve_local_instance before any report handling; project_origin.py:106-109 loads the nearest .harpia/project.yml via load_project_config and converts ProjectConfigError into LocalInstanceInvalidError, failing closed. load_project_config (project_config.py:353-367) validates each agent_inventory.agent_id against the live registry and this diff removed the sole legacy allowance while the registry simultaneously retired five IDs that live inventories reference. The chain therefore breaks before the fixture-tested legacy-resume and ID-validation behavior is ever reached on this instance: participant submission raises ParticipantSubmissionError ('Participant submission requires a valid signed current task for the exact local instance') and resume_findings fails the same way, so the tested legacy-resume contract holds only for synthetic fixtures whose inventories use current IDs. Blast radius is every pre-migration Harpia project, not only this repository: implement_stack merges companion gate IDs into persisted inventories, so materialized projects carry the retired IDs. Reproduction is deterministic and was observed twice in this environment (direct resolve_local_instance call and load_project_config call with full traceback). The whitelist did not list .harpia/project.yml (a git-ignored local file), which is plausibly why the implementer left it untouched; but the delivered state still violates the acceptance criteria and blocks coordination for the active instance, including the review submission path used for this very cycle.
- Potential solution: Migrate or regenerate active instances' agent_inventory to the new canonical IDs (for example via the dev_setup inventory alignment) and/or add a recorded, justified legacy-inventory tolerance in load_project_config analogous to the legacy findings-resume tolerance, plus a regression test that loads a pre-migration inventory fixture. The architect/operator must decide where the tolerance lives because .harpia/project.yml sits outside the recorded whitelist.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: finding_too_long
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

## Finding F-02

- Level: Low
- Position: 1
- Summary: Un-migrated old-ID references remain in tracked documentation and backlog task records outside past/**.
- Cause: The migration grep scope named in the task body (src, libraries, tests, templates, and context-facing code) is narrower than the acceptance criterion wording (all old-ID references migrated except historical past/**), leaving docs/ollaya-gate-selection.md and two .harpia/tasks/backlog records untouched.
- Impact: Tracked documentation and future-task acceptance wording keep naming retired gate IDs (mcp-specialist, design-reviewer); no runtime behavior is affected because no code consumes these files.
- Evidence: docs/ollaya-gate-selection.md:105 maps MCP scope to `mcp-specialist` and line 108 maps frontend visual scope to `design-reviewer`; .harpia/tasks/backlog/mcp-decision-resource-budget-P2.md:35 and .harpia/tasks/backlog/mcp-post-return-serialization-P1.md:36 name `mcp-specialist` in acceptance wording. The docs file self-describes as an analysis-only experiment report and its mapping table also lists never-registered names (mcp-reviewer, catalog, pentester), so it reads as historical analysis rather than a live contract; grep found no other standalone old-ID references outside past/**, fixtures asserting retirement (tests/test_agent_registry.py:306-309), the legacy-resume fixture (tests/test_resume_findings.py:390-411), and git-ignored build artifacts.
- References:
  - docs/ollaya-gate-selection.md:105
  - docs/ollaya-gate-selection.md:108
  - .harpia/tasks/backlog/mcp-decision-resource-budget-P2.md:35
  - .harpia/tasks/backlog/mcp-post-return-serialization-P1.md:36
- Violated criterion: Registry contains exactly the 13 specific gates (security retained); old four files deleted; select_gates wording matches stage 5-7 tested texts; all old-ID references migrated except historical past/**.
- Detail: The acceptance criterion says every old-ID reference except historical past/** is migrated, while the Included section scopes migration to src, libraries, tests, templates and context-facing code; the four named lines fall in the gap between the two wordings and were also outside the recorded permitted-files whitelist (no docs/** or .harpia/tasks/backlog/** entry). The residue is prose in analysis/backlog records rather than executable configuration, so the severity is Low, but as delivered the criterion sentence is not literally satisfied and the backlog acceptance wording would name a nonexistent gate when those future tasks are executed. This is a disposition/documentation gap, not a behavioral defect; it shares no cause or remedy with F-01 (which concerns live instance metadata).
- Potential solution: Either update the four referenced lines to the current gate IDs, or record an explicit disposition that historical analysis docs and backlog prose are excluded from ID migration, and reconcile the acceptance-criterion wording with the Included-section scope in the task record.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 318.4526219993131
- Token usage: {"input": 1973, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.9, "margin": 0.84, "probabilities": {"aligned": 0.9, "inconsistent": 0.03, "insufficient": 0.06, "unclear": 0.01}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.68, "margin": 0.47, "probabilities": {"conflict": 0.1, "outside": 0.21, "unclear": 0.01, "within": 0.68}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.76, "margin": 0.65, "probabilities": {"evidence_missing": 0.11, "reachable": 0.76, "unclear": 0.06, "unreachable": 0.07}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.82, "margin": 0.65, "probabilities": {"defensive_only": 0.01, "overengineering": 0.0, "proportionate": 0.82, "scope_expansion": 0.17, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.67, "margin": 0.35, "probabilities": {"aligned": 0.67, "mismatch": 0.32, "missing": 0.01, "unclear": 0.0}}

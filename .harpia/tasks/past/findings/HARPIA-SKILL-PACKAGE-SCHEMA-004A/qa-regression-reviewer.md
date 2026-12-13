---
participant_id: qa-regression-reviewer
task_id: HARPIA-SKILL-PACKAGE-SCHEMA-004A
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: cb0f02f5a582da035d1d3f1cdf353a69cc23de56d7dd50e66f7b07af8929d232
findings:
- id: QA001-NESTED-REFERENCES-WHEEL-GLOB
  level: Low
  position: 0
  summary: Nested references files unsupported by wheel packaging glob
  cause: pyproject declares references/* per package while loader/materialization recursively support references subdirectories; no production references files exist so repo packaging test's references branch is vacuous today
  impact: First nested references file (a loader-supported package shape) breaks uv build --wheel instead of shipping; no current production file affected and failure is loud
  potential_solution: Either make each references glob recursive (verify setuptools pattern covers both top-level and nested regular files) and pin it with a build-copy-injected nested+top-level reference case in the packaging test, or explicitly declare nested references unsupported and align loader/materialization/tests. Any fix after freeze needs a new architect full-suite run per task freeze rule.
  references:
  - pyproject.toml:142
  - tests/test_skill_packaging.py:35
  - tests/test_skill_packaging.py:103
  - tests/test_skill_loader.py:460
  - tests/test_skill_materialization.py:257
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA002-SELECTOR-CLASSIFICATION-BRANCH-UNPINNED
  level: Low
  position: 1
  summary: Applies_to classification/activation cross-validation branches have no test
  cause: New _validate_applies_to_against_catalog rejects non-definition and non-approved-plan skills with applies_to, but tests only pin unknown entity/category/tag and runtime selectors
  impact: Deleting planning.py:70-77 would keep the whole suite green; a misclassified stack-derived skill whose entity is not selected by the current plan would pass registry-wide fail-closed validation
  potential_solution: 'Add two cases to test_unknown_applies_to_selectors_fail_closed_against_the_catalog: (a) identity/contextual skill with applies_to entity python expecting ''is not a definition skill''; (b) definition role-only skill with applies_to expecting ''is not approved-plan activatable''. Use message matches distinct from the selected-skill backstop so the pre-validation branch is the oracle.'
  references:
  - src/harpia/skills/planning.py:70
  - src/harpia/skills/planning.py:76
  - tests/test_approved_stack_planning.py:75
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA003-NONREGULAR-REFERENCE-CLAIM-UNPINNED
  level: Low
  position: 2
  summary: Non-regular references test exercises only symlinks despite its name
  cause: test_package_rejects_symlink_escapes_and_non_regular_references creates only symlink fixtures; loader non-regular else-branch and materialization per-file revalidation for references are never exercised
  impact: A regression admitting FIFO/device/socket reference entries (or materialization tamper of a references file after load) would pass the suite; test name overclaims coverage
  potential_solution: Add a FIFO fixture (os.mkfifo under references/) expecting SkillResourceError matching 'not a regular file' without opening it, ideally in a separately named test; optionally add one post-load references-symlink tamper case for plan_skill_materialization. Rename/split the existing test so its name claims only symlink coverage it actually proves.
  references:
  - tests/test_skill_loader.py:494
  - src/harpia/skills/loader.py:234
  - src/harpia/skills/materialization.py:148
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA004-FRONTEND-ANCHOR-ORDER-UNPINNED
  level: Low
  position: 3
  summary: Frontend anchor position in declared order has no combined-plan test
  cause: Parity tests exercise frontend_technology only in javascript+react plans without framework or primary database, while the full-order plan omits frontend_technology
  impact: Moving frontend selection after framework-data-modeling/primary-entity anchors in planning.py would keep all current tests green, silently changing declared anchor order language, framework, frontend_technology, primary category, primary entity, auxiliary
  potential_solution: Add one combined parity case, e.g. javascript + express + client-rendered/react + postgresql + redis expecting exactly (javascript, express, react, relational-data-modeling, postgresql, redis), pinning frontend_technology between framework and primary-database category anchors in a single tuple assertion.
  references:
  - src/harpia/skills/planning.py:256
  - src/harpia/skills/planning.py:264
  - tests/test_approved_stack_planning.py:19
  - tests/test_approved_stack_planning.py:347
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-SKILL-PACKAGE-SCHEMA-004A
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: cb0f02f5a582da035d1d3f1cdf353a69cc23de56d7dd50e66f7b07af8929d232

## Finding Low — QA001-NESTED-REFERENCES-WHEEL-GLOB

- Level: Low
- Position: 0
- Summary: Nested references files unsupported by wheel packaging glob
- Cause: pyproject declares references/* per package while loader/materialization recursively support references subdirectories; no production references files exist so repo packaging test's references branch is vacuous today
- Impact: First nested references file (a loader-supported package shape) breaks uv build --wheel instead of shipping; no current production file affected and failure is loud
- Evidence: Supplemental QA probe in /tmp/opencode/HARPIA-SKILL-PACKAGE-SCHEMA-004A/qa-regression-reviewer/build-copy: adding references/sub/deep.md made uv build --wheel fail with can't copy libraries/skills/python/references/sub: doesn't exist or not a regular file; removing subdir, top-level references/top.md shipped in wheel. Repo has 0 files under any */references/.
- References:
  - pyproject.toml:142
  - tests/test_skill_packaging.py:35
  - tests/test_skill_packaging.py:103
  - tests/test_skill_loader.py:460
  - tests/test_skill_materialization.py:257
- Violated criterion: repository and installed/wheel roots load the same schema-v2 registry and every package file; pyproject data-files so the wheel contains every package file
- Detail: Loader recursively enumerates references/sub/c.md (test_skill_loader.py:460-472) and materialization copies references/sub/deep.md (test_skill_materialization.py:257-287), so nested references are a supported shape. All 75 pyproject entries use only references/* (e.g. pyproject.toml:142 for python), which matches the sub directory itself and setuptools fails copying it as a file. The dynamic packaging oracle uses rglob (test_skill_packaging.py:35-39) and exact equality (line 103), so it would fail loudly rather than silently ship an incomplete wheel - that guard works - but today with zero reference files neither top-level nor nested shipping is exercised by the repo test (my supplemental probe proves top-level ships and nested breaks the build). The shipped packaging therefore does not satisfy 'every package file' for the nested shape the loader accepts.
- Potential solution: Either make each references glob recursive (verify setuptools pattern covers both top-level and nested regular files) and pin it with a build-copy-injected nested+top-level reference case in the packaging test, or explicitly declare nested references unsupported and align loader/materialization/tests. Any fix after freeze needs a new architect full-suite run per task freeze rule.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 274.5890720107127
- Token usage: input: 1965; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.81; margin=0.69; probabilities: aligned=0.81, inconsistent=0.12, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.78; margin=0.66; probabilities: evidence_missing=0.12, reachable=0.78, unclear=0.02, unreachable=0.08
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.79; probabilities: defensive_only=0.02, overengineering=0.01, proportionate=0.88, scope_expansion=0.09, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0

## Finding Low — QA002-SELECTOR-CLASSIFICATION-BRANCH-UNPINNED

- Level: Low
- Position: 1
- Summary: Applies_to classification/activation cross-validation branches have no test
- Cause: New _validate_applies_to_against_catalog rejects non-definition and non-approved-plan skills with applies_to, but tests only pin unknown entity/category/tag and runtime selectors
- Impact: Deleting planning.py:70-77 would keep the whole suite green; a misclassified stack-derived skill whose entity is not selected by the current plan would pass registry-wide fail-closed validation
- Evidence: grep of tests/ for 'not a definition skill' and 'approved-plan activatable' (planning.py:72,76 messages) returns no test matches; test_unknown_applies_to_selectors_fail_closed_against_the_catalog (test_approved_stack_planning.py:75-144) covers unknown entity (85), unknown category (96), unknown data_category (108), runtime entity (124) and runtime category (135) only
- References:
  - src/harpia/skills/planning.py:70
  - src/harpia/skills/planning.py:76
  - tests/test_approved_stack_planning.py:75
- Violated criterion: Selector cross-validation against the catalog at approved-plan resolution, fail-closed (operator decision 3 in Included)
- Detail: Planning validation at src/harpia/skills/planning.py:70-77 raises for a skill with non-empty applies_to that is not classification=definition or lacks approved-plan activation. No test mutates a production-copy registry entry to identity/contextual or role-only classification with a known-entity applies_to and asserts ApprovedStackPlanError with those messages. The selected-skill backstop at planning.py:286-294 would catch such a skill only when its entity is actually selected, with a different message, so it does not pin the registry-wide pre-validation branch. Production registry data is correct (all 21 non-empty applies_to entries are definition+approved-plan per content-contract test), so this is an evidence gap, not observed wrong production behavior.
- Potential solution: Add two cases to test_unknown_applies_to_selectors_fail_closed_against_the_catalog: (a) identity/contextual skill with applies_to entity python expecting 'is not a definition skill'; (b) definition role-only skill with applies_to expecting 'is not approved-plan activatable'. Use message matches distinct from the selected-skill backstop so the pre-validation branch is the oracle.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 238.2751620025374
- Token usage: input: 1911; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, inconsistent=0.01, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.67; margin=0.37; probabilities: conflict=0.02, outside=0.3, unclear=0.01, within=0.67
  - reachability: choice=evidence_missing; dominant_probability=0.75; margin=0.53; probabilities: evidence_missing=0.75, reachable=0.22, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.8; probabilities: defensive_only=0.08, overengineering=0.0, proportionate=0.88, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.8; margin=0.66; probabilities: aligned=0.8, mismatch=0.14, missing=0.05, unclear=0.01

## Finding Low — QA003-NONREGULAR-REFERENCE-CLAIM-UNPINNED

- Level: Low
- Position: 2
- Summary: Non-regular references test exercises only symlinks despite its name
- Cause: test_package_rejects_symlink_escapes_and_non_regular_references creates only symlink fixtures; loader non-regular else-branch and materialization per-file revalidation for references are never exercised
- Impact: A regression admitting FIFO/device/socket reference entries (or materialization tamper of a references file after load) would pass the suite; test name overclaims coverage
- Evidence: tests/test_skill_loader.py:494-516 contains only escape.md symlink to outside file and alias.md symlink to inside file; repo-wide grep for mkfifo in tests/test_skill_loader.py returns none. Loader rejection branch is at src/harpia/skills/loader.py:234 and materialization per-file symlink/regular revalidation at src/harpia/skills/materialization.py:144-155 is exercised only for SKILL.md source provenance in pre-existing tests
- References:
  - tests/test_skill_loader.py:494
  - src/harpia/skills/loader.py:234
  - src/harpia/skills/materialization.py:148
- Violated criterion: Package containment: files escaping the package root (including via symlinks) are rejected; references enumerated as regular files only
- Detail: The symlink core of containment is well pinned: file symlink to outside, internal alias symlink, and symlinked references directory (test_skill_loader.py:519-534) all raise SkillResourceError. But the test at line 494 is named to include non_regular yet creates no FIFO or other non-regular entry, so the else branch at loader.py:232-236 (not a regular file) can be broken or removed without a failing test. Similarly no materialization test tampers with a references file after SkillLoader.load (e.g. replaces it with a symlink) to pin the new per-file revalidation loop; existing materialization provenance tests target the SKILL.md source only. Production has no references files, so impact is evidence calibration plus a future-shape regression risk.
- Potential solution: Add a FIFO fixture (os.mkfifo under references/) expecting SkillResourceError matching 'not a regular file' without opening it, ideally in a separately named test; optionally add one post-load references-symlink tamper case for plan_skill_materialization. Rename/split the existing test so its name claims only symlink coverage it actually proves.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 240.71146198548377
- Token usage: input: 1968; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.87; probabilities: aligned=0.92, inconsistent=0.05, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.92; probabilities: conflict=0.0, outside=0.04, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.73; margin=0.53; probabilities: evidence_missing=0.2, reachable=0.73, unclear=0.02, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.81; probabilities: defensive_only=0.07, overengineering=0.01, proportionate=0.88, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.88; probabilities: aligned=0.93, mismatch=0.05, missing=0.02, unclear=0.0

## Finding Low — QA004-FRONTEND-ANCHOR-ORDER-UNPINNED

- Level: Low
- Position: 3
- Summary: Frontend anchor position in declared order has no combined-plan test
- Cause: Parity tests exercise frontend_technology only in javascript+react plans without framework or primary database, while the full-order plan omits frontend_technology
- Impact: Moving frontend selection after framework-data-modeling/primary-entity anchors in planning.py would keep all current tests green, silently changing declared anchor order language, framework, frontend_technology, primary category, primary entity, auxiliary
- Evidence: test_valid_explicit_plan_resolves_only_selected_definition_skills (tests/test_approved_stack_planning.py:19-38) pins java,spring-boot,relational-data-modeling,postgresql,redis with frontend_technology None; parity frontend case (lines 347-354) is javascript+react only. Grep/python scan found no ApprovedStackPlan in tests combining frontend_technology with framework or primary_database
- References:
  - src/harpia/skills/planning.py:256
  - src/harpia/skills/planning.py:264
  - tests/test_approved_stack_planning.py:19
  - tests/test_approved_stack_planning.py:347
- Violated criterion: Parity tested with order anchors language, framework, frontend_technology, primary-database category (data-modeling), primary-database entity, auxiliary store
- Detail: The declared anchor order (task Included, planning.py:246-283 code order) is only partially pinned as a single observable tuple: the full plan at lines 19-38 proves language<framework<category<entity<auxiliary, and javascript+react proves language<frontend_technology, but no plan containing both frontend_technology and framework/primary_database proves frontend sits between framework and the primary-database category anchor. A reordering regression of the frontend block (planning.py:256-262) relative to database selection (264-275) would therefore go undetected by the parity matrix, even though every individual anchor case passes. Current code order is correct by inspection; this is a parity-evidence completeness gap.
- Potential solution: Add one combined parity case, e.g. javascript + express + client-rendered/react + postgresql + redis expecting exactly (javascript, express, react, relational-data-modeling, postgresql, redis), pinning frontend_technology between framework and primary-database category anchors in a single tuple assertion.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 252.44676499278285
- Token usage: input: 1928; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.8; probabilities: aligned=0.88, inconsistent=0.03, insufficient=0.08, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.49; margin=0.01; probabilities: conflict=0.02, outside=0.48, unclear=0.01, within=0.49
  - reachability: choice=reachable; dominant_probability=0.6; margin=0.25; probabilities: evidence_missing=0.35, reachable=0.6, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.81; margin=0.71; probabilities: defensive_only=0.09, overengineering=0.0, proportionate=0.81, scope_expansion=0.1, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.65; margin=0.44; probabilities: aligned=0.65, mismatch=0.21, missing=0.13, unclear=0.01

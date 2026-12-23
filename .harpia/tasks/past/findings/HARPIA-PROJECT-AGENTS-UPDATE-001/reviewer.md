---
participant_id: reviewer
task_id: HARPIA-PROJECT-AGENTS-UPDATE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 79662e8ba9a6e8bcbdbf162a47a553cf7fdbf2e3dd8d7cb648f13f8e0e85bf6f
findings:
- id: F-001
  level: Medium
  position: 0
  summary: Update workflow has no focused coverage for Codex and Claude Code projects; acceptance criterion names all supported harnesses.
  cause: Both new test modules fixture OpenCode projects only, so the CLI inspect/diff/confirm/apply flow and fresh-init parity were never exercised against .toml (Codex) or Claude Code targets of the new command.
  impact: Harness-specific defects in the new workflow (target path/suffix selection, byte comparison, diff rendering, apply writes for Codex/Claude Code projects) would not be caught by the focused evidence, leaving the AC-7 harness-coverage element only partially satisfied.
  potential_solution: 'Parametrize an init-then-update-check test (or equivalent isolated-project fixture) over Codex and Claude Code so the update command runs end to end on those harnesses, assert ''Eligible differing agents: 0'' after init for each, and add one apply-then-recheck round-trip asserting all items report equal.'
  references:
  - tests/test_cli_project_agents_update.py:33-52
  - tests/test_project_agents_update.py:15-38
  - tests/test_init.py:408-453
  - tests/test_materialize_agent.py:66-83
  - src/harpia/adapters/cli/commands/project_agents.py:49-64
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: F-002
  level: Low
  position: 1
  summary: Undisclosed and untested open-flag change in project_config._read_project_config_bytes outside the whitelist entry's stated purpose.
  cause: The diff adds os.O_NONBLOCK to the project.yml metadata read open() flags in a file permitted 'only for this narrowly scoped schema/producer work'; no amendment, lifecycle entry, or test mentions or covers this change.
  impact: Metadata read behavior changes for special-file project.yml (a FIFO no longer hangs the open; behavior for devices also shifts). The change is plausibly a fail-closed hardening for the new command's metadata reads but is an unrequested behavior change outside the declared scope of the file's authorization and without regression coverage.
  potential_solution: Either record the hardening explicitly in the task as an accepted narrow change and add a focused test showing a special-file (e.g., FIFO) project.yml is rejected without hanging, or revert the flag change and address metadata read safety in a separately authorized amendment.
  references:
  - src/harpia/config/project_config.py:381-392
  - .harpia/tasks/current.md:105
  - .harpia/tasks/current.md:117
  - src/harpia/scaffolding/writer.py:302-305
  - src/harpia/config/project_origin.py:125
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: F-003
  level: Informational
  position: 2
  summary: Complete-suite evidence covers the pre-formatting tree; the final formatted tree is covered only by the recorded operator bypass, not by a suite run.
  cause: The architect-owned `uv run pytest -q` (2176 passed, exit 0) ran before the six verified line-wrap corrections; the operator then waived the rerun conditional on formatting-only equivalence, recorded as an operator-bypass block in the task.
  impact: Strictly, no full suite has run on the tree under review; the AC-8 letter ('architect-owned complete suite pass before independent review') is satisfied only through the recorded operator override. All evidence used for this review is therefore pre-formatting suite results plus post-formatting focused/static results.
  potential_solution: No correction required given the recorded operator bypass; optionally record a tree checksum or frozen-diff note at suite-pass time in future cycles so reviewers can verify the reviewed tree matches the verified tree.
  references:
  - .harpia/tasks/current.md:157-163
  - .harpia/tasks/current.md:165-167
  - .harpia/tasks/current.md:169-181
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:345-352
  - tests/test_cli_models.py:80-86
  - tests/test_init_optional_models.py:9-18
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: F-004
  level: Informational
  position: 3
  summary: Init-to-check test does not assert zero differing agents, and the honesty and non-atomicity disclaimers in CLI output are untested.
  cause: 'test_update_check_accepts_reviewers_from_init asserts only per-reviewer equality and ''Blocked agents: 0''; the disclaimer strings emitted by the command carry no assertions.'
  impact: The test would pass even if freshly initialized planner/adopter/context-reviewer files were misreported as 'different/indeterminate', which is exactly the false-positive risk the operator's clarification targets; likewise the 'differences do not establish origin' and 'writes are independent' honesty guarantees could regress silently.
  potential_solution: 'Assert ''Eligible differing agents: 0'' in the init-to-check test (covering every inventoried agent) and add assertions for the origin disclaimer and the independent-writes/rollback-limitation notice in the check and apply tests.'
  references:
  - tests/test_cli_project_agents_update.py:59-82
  - src/harpia/adapters/cli/commands/project_agents.py:95-109
  - tests/test_init.py:432-453
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-PROJECT-AGENTS-UPDATE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 79662e8ba9a6e8bcbdbf162a47a553cf7fdbf2e3dd8d7cb648f13f8e0e85bf6f

## Finding Medium — F-001

- Level: Medium
- Position: 0
- Summary: Update workflow has no focused coverage for Codex and Claude Code projects; acceptance criterion names all supported harnesses.
- Cause: Both new test modules fixture OpenCode projects only, so the CLI inspect/diff/confirm/apply flow and fresh-init parity were never exercised against .toml (Codex) or Claude Code targets of the new command.
- Impact: Harness-specific defects in the new workflow (target path/suffix selection, byte comparison, diff rendering, apply writes for Codex/Claude Code projects) would not be caught by the focused evidence, leaving the AC-7 harness-coverage element only partially satisfied.
- Evidence: tests/test_cli_project_agents_update.py and tests/test_project_agents_update.py create only OpenCode projects (metadata 'harnesses: [OpenCode]', assertions on .opencode paths). Engine-level parity for Codex/Claude Code exists only via the adoption-mode parity loop in tests/test_init.py and the Codex engine seam in tests/test_materialize_agent.py; no test runs `project agents update` against a Codex or Claude Code instance, and no apply-then-recheck repeat-run assertion exists for the update command.
- References:
  - tests/test_cli_project_agents_update.py:33-52
  - tests/test_project_agents_update.py:15-38
  - tests/test_init.py:408-453
  - tests/test_materialize_agent.py:66-83
  - src/harpia/adapters/cli/commands/project_agents.py:49-64
- Violated criterion: Acceptance criterion 7: 'Repeat runs, renderer parity, all supported harnesses and onboarding/developer paths, diff and confirmation, no-write checks, symlinks, interference, and bounded failure/recovery have focused deterministic coverage using isolated projects.'
- Detail: Tracing AC-7 item by item: repeat runs (producer reruns covered in test_dev_setup.py and test_materialize_agent.py; update apply-then-recheck not covered), renderer parity (covered for all three harnesses at engine level: Codex and Claude Code adoption via the plan_inventory_agent parity loop added to test_init.py:432-453, OpenCode via test_update_check_accepts_reviewers_from_init), onboarding/developer paths (covered), diff and confirmation (covered, OpenCode only), no-write checks (covered), symlinks (covered), interference (covered via test_approval_is_conditional_on_fresh_project_state), bounded failure/recovery (covered via test_write_failure_reports_bounded_recovery and init rollback tests). The remaining gap is precise: the new command's end-to-end behavior (classification, unified diff of Codex .toml content, per-agent confirmation, bounded apply write against Codex/Claude Code targets) runs only on OpenCode projects, and fresh (non-adoption) init parity is asserted only for OpenCode. Mitigating context: the harness-dependent surface is thin (target selection via _native_agent_relative_path and the shared renderers are exercised for all three harnesses at the engine seam), so this is a coverage-evidence gap against an explicitly named criterion element rather than an observed behavioral defect.
- Potential solution: Parametrize an init-then-update-check test (or equivalent isolated-project fixture) over Codex and Claude Code so the update command runs end to end on those harnesses, assert 'Eligible differing agents: 0' after init for each, and add one apply-then-recheck round-trip asserting all items report equal.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 2573.0360449961154
- Token usage: input: 2268; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.87; margin=0.79; probabilities: aligned=0.87, inconsistent=0.04, insufficient=0.08, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.88; margin=0.79; probabilities: conflict=0.02, outside=0.09, unclear=0.01, within=0.88
  - reachability: choice=evidence_missing; dominant_probability=0.56; margin=0.24; probabilities: evidence_missing=0.56, reachable=0.32, unclear=0.04, unreachable=0.08
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.92; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.96, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0

## Finding Low — F-002

- Level: Low
- Position: 1
- Summary: Undisclosed and untested open-flag change in project_config._read_project_config_bytes outside the whitelist entry's stated purpose.
- Cause: The diff adds os.O_NONBLOCK to the project.yml metadata read open() flags in a file permitted 'only for this narrowly scoped schema/producer work'; no amendment, lifecycle entry, or test mentions or covers this change.
- Impact: Metadata read behavior changes for special-file project.yml (a FIFO no longer hangs the open; behavior for devices also shifts). The change is plausibly a fail-closed hardening for the new command's metadata reads but is an unrequested behavior change outside the declared scope of the file's authorization and without regression coverage.
- Evidence: git diff shows a single-flag change in _read_project_config_bytes (os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC -> adds os.O_NONBLOCK). The function is on the update command's metadata path (resolve_local_instance -> load_project_config, project_origin.py:125). No test in tests/test_project_config.py or elsewhere exercises special-file metadata; the task's Stage 1 text requires 'Keep unrelated schema and configuration behavior unchanged'.
- References:
  - src/harpia/config/project_config.py:381-392
  - .harpia/tasks/current.md:105
  - .harpia/tasks/current.md:117
  - src/harpia/scaffolding/writer.py:302-305
  - src/harpia/config/project_origin.py:125
- Violated criterion: Scope and non-goals / Stage 1: 'Keep unrelated schema and configuration behavior unchanged.' Additional permitted perimeter allows project_config.py only 'for this narrowly scoped schema/producer work'.
- Detail: The added flag makes metadata reads consistent with the existing read_regular_file_bytes leaf open (writer.py uses O_NONBLOCK already) and prevents an indefinite blocking open when .harpia/project.yml is a FIFO, after which the existing non-regular-file check fails closed. That behavior supports the update command's fail-closed requirement, so the change is defensible in spirit; however, it is a behavior change to shared metadata loading affecting every flow that reads project.yml, it is named in no approved amendment or lifecycle record, and no test covers the special-file case. The strict reading of the perimeter text ('schema/producer work') does not cover read-path hardening, and the review contract requires silent scope broadening to be reported even when benign. I could not establish any consumer harm from the change itself (regular-file reads are unaffected).
- Potential solution: Either record the hardening explicitly in the task as an accepted narrow change and add a focused test showing a special-file (e.g., FIFO) project.yml is rejected without hanging, or revert the flag change and address metadata read safety in a separately authorized amendment.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 3473.169193996
- Token usage: input: 1975; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=outside; dominant_probability=0.52; margin=0.14; probabilities: conflict=0.38, outside=0.52, unclear=0.01, within=0.09
  - reachability: choice=reachable; dominant_probability=0.73; margin=0.54; probabilities: evidence_missing=0.19, reachable=0.73, unclear=0.05, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.83; margin=0.68; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.83, scope_expansion=0.15, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.44; margin=0.08; probabilities: aligned=0.44, mismatch=0.36, missing=0.15, unclear=0.05

## Finding Informational — F-003

- Level: Informational
- Position: 2
- Summary: Complete-suite evidence covers the pre-formatting tree; the final formatted tree is covered only by the recorded operator bypass, not by a suite run.
- Cause: The architect-owned `uv run pytest -q` (2176 passed, exit 0) ran before the six verified line-wrap corrections; the operator then waived the rerun conditional on formatting-only equivalence, recorded as an operator-bypass block in the task.
- Impact: Strictly, no full suite has run on the tree under review; the AC-8 letter ('architect-owned complete suite pass before independent review') is satisfied only through the recorded operator override. All evidence used for this review is therefore pre-formatting suite results plus post-formatting focused/static results.
- Evidence: Task entries record the suite receipt (2176 passed, exit 0, two FastMCP deprecation warnings, pre-formatting tree), the formatting verification (AST equivalence, ruff/diff-check pass, 39 focused tests passed on the two wrapped test files), and the YAML operator-bypass block with scope 'Complete-suite rerun after the six verified formatting-only corrections in three named Python files'. As a supplemental check I independently compared Python ASTs (source locations omitted) of all three files against HEAD in memory: all identical, confirming the formatting-only condition the waiver depends on.
- References:
  - .harpia/tasks/current.md:157-163
  - .harpia/tasks/current.md:165-167
  - .harpia/tasks/current.md:169-181
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:345-352
  - tests/test_cli_models.py:80-86
  - tests/test_init_optional_models.py:9-18
- Violated criterion: Acceptance criterion 8: 'Task-perimeter tests and architect-owned complete suite pass before independent review; failures and warnings are recorded truthfully.' (met only via the recorded operator bypass, not by a suite run on the final tree).
- Detail: The evidence chain is internally honest: pre-formatting full suite passed and is labeled as such; the focused command covering the two wrapped test files was rerun after wrapping (39 passed, exit 0); ruff, mypy and diff check were rerun on the formatted tree; the skipped rerun is disclosed with an explicit operator-bypass record rather than presented as a pass. I state plainly for the record: the recorded full-suite result does not cover the current (formatted) diff, and I did not rerun any repository test command (none was authorized for review). My AST comparison is supplemental verification of the waiver's precondition, not a substitute for the suite. A secondary limitation: the freeze ('Freeze application and test files') has no recorded checksum, so freeze integrity rests on the working tree matching the described final formatted shape, which I confirmed (23 modified and 4 new files, all inside the union of authorized perimeters).
- Potential solution: No correction required given the recorded operator bypass; optionally record a tree checksum or frozen-diff note at suite-pass time in future cycles so reviewers can verify the reviewed tree matches the verified tree.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 5903.339881995635
- Token usage: input: 2099; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.73; margin=0.6; probabilities: aligned=0.73, inconsistent=0.13, insufficient=0.13, unclear=0.01
  - scope_relation: choice=outside; dominant_probability=0.44; margin=0.0; probabilities: conflict=0.07, outside=0.44, unclear=0.05, within=0.44
  - reachability: choice=evidence_missing; dominant_probability=0.38; margin=0.06; probabilities: evidence_missing=0.38, reachable=0.32, unclear=0.17, unreachable=0.13
  - solution_proportionality: choice=proportionate; dominant_probability=0.71; margin=0.5; probabilities: defensive_only=0.21, overengineering=0.02, proportionate=0.71, scope_expansion=0.04, unclear=0.02
  - criterion_relation: choice=aligned; dominant_probability=0.65; margin=0.35; probabilities: aligned=0.65, mismatch=0.3, missing=0.04, unclear=0.01

## Finding Informational — F-004

- Level: Informational
- Position: 3
- Summary: Init-to-check test does not assert zero differing agents, and the honesty and non-atomicity disclaimers in CLI output are untested.
- Cause: test_update_check_accepts_reviewers_from_init asserts only per-reviewer equality and 'Blocked agents: 0'; the disclaimer strings emitted by the command carry no assertions.
- Impact: The test would pass even if freshly initialized planner/adopter/context-reviewer files were misreported as 'different/indeterminate', which is exactly the false-positive risk the operator's clarification targets; likewise the 'differences do not establish origin' and 'writes are independent' honesty guarantees could regress silently.
- Evidence: tests/test_cli_project_agents_update.py:59-82 asserts '- reviewer: equal', '- reviewer-2: equal', 'Blocked agents: 0', exit 0 and snapshot equality, but not 'Eligible differing agents: 0'. src/harpia/adapters/cli/commands/project_agents.py:103 prints the origin disclaimer and lines 104-109 the non-atomicity notice; no test references either string. Engine-level parity evidence (tests/test_init.py:432-453 plan_inventory_agent byte-equality loop) mitigates but does not observe the CLI's reported classification.
- References:
  - tests/test_cli_project_agents_update.py:59-82
  - src/harpia/adapters/cli/commands/project_agents.py:95-109
  - tests/test_init.py:432-453
- Violated criterion: Acceptance criterion 3 ('classified honestly ... without claiming origin or pristine status') and acceptance criterion 4 ('do not overstate all-or-nothing behavior'): the behaviors exist but their evidence does not pin the promised output.
- Detail: Per the review contract, a test proves only the path it observes. The check-mode test observes two equality classifications but not the aggregate count, so a rendering-parity regression affecting planner, adopter or context-reviewer in the fresh-init OpenCode path would go unnoticed by this test (check mode exits 0 regardless of differing counts). The two output guarantees mandated by the operator and scope (no origin/pristine claims; no transaction-wide atomicity claims) are implemented in the command but asserted nowhere. This is a test-strength limitation, not an observed behavioral defect: the code emits the disclaimers unconditionally and apply output states independent writes.
- Potential solution: Assert 'Eligible differing agents: 0' in the init-to-check test (covering every inventoried agent) and add assertions for the origin disclaimer and the independent-writes/rollback-limitation notice in the check and apply tests.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 3134.037340001669
- Token usage: input: 1925; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.89; margin=0.81; probabilities: aligned=0.89, inconsistent=0.02, insufficient=0.08, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.93; margin=0.87; probabilities: conflict=0.01, outside=0.06, unclear=0.0, within=0.93
  - reachability: choice=reachable; dominant_probability=0.52; margin=0.12; probabilities: evidence_missing=0.4, reachable=0.52, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, mismatch=0.05, missing=0.01, unclear=0.0

---
participant_id: qa-regression-reviewer
task_id: HARPIA-PROJECT-AGENTS-UPDATE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 3bcd005b0055c15c4f170f4d9a7a97427e59c34704504991c048ba072d36dd15
findings:
- id: QA-AGENTS-UPDATE-001
  level: Medium
  position: 0
  summary: Real CLI startup can write the managed log inside a project during --check or invalid mode use.
  cause: The executable configures file logging before command parsing or exact-instance resolution. The configurable XDG-managed logging root is not checked for overlap with the project.
  impact: A read-only check, or a request rejected for invalid mode use, can create or modify a file in the project while check reports no project files written.
  potential_solution: Defer file logging or use stderr-only startup for this workflow until it is known that the log destination is outside the exact instance. Test the actual entrypoint with an isolated nested XDG configuration root for both check and ambiguous mode use.
  references:
  - src/harpia/adapters/cli/app.py:64
  - src/harpia/adapters/cli/commands/root.py:46
  - src/harpia/logging.py:77
  - src/harpia/logging.py:175
  - src/harpia/config/paths.py:23
  - src/harpia/adapters/cli/commands/project_agents.py:151
  - tests/test_cli_project_agents_update.py:19
  - tests/test_cli_project_agents_update.py:85
  - tests/test_cli_project_agents_update.py:96
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-AGENTS-UPDATE-002
  level: Medium
  position: 1
  summary: Focused update tests do not exercise repeat runs or the command's developer and cross-harness paths.
  cause: The two dedicated update fixtures fix the project harness to OpenCode, and each successful CLI update scenario stops after its first apply. Nearby producer tests verify selected renderer parity in isolation rather than consuming those profiles through the new command.
  impact: The reported focused suite cannot detect an update-specific regression that uses the wrong profile, excludes another harness's native target, or re-prompts and rewrites on the second apply.
  potential_solution: Add a small isolated public CLI matrix spanning all supported persisted harnesses and at least one developer recipe with observably distinct native permissions. Check equal on fresh projects, modify/recreate a target, confirm expected resulting bytes, then re-run apply and assert no prompt, no restart message, and unchanged project state.
  references:
  - tests/test_cli_project_agents_update.py:33
  - tests/test_cli_project_agents_update.py:59
  - tests/test_cli_project_agents_update.py:114
  - tests/test_project_agents_update.py:15
  - tests/test_dev_setup.py:116
  - tests/test_init.py:413
  - tests/test_init.py:457
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-AGENTS-UPDATE-003
  level: Medium
  position: 2
  summary: The displayed diff can make different old and new content look identical before consent.
  cause: The terminal sanitizer escapes non-printing characters but emits literal backslashes unchanged, so the rendering is not injective.
  impact: An operator can be asked to replace a different definition after seeing removal and addition lines that appear identical, with no way to tell from the preview which whitespace or escape sequence will change.
  potential_solution: Use a consistent escaped representation for literal backslashes and non-printing characters in diff lines, and assert at the CLI output boundary that literal escape sequences are visibly distinct from the characters they denote.
  references:
  - src/harpia/adapters/cli/commands/project_agents.py:27
  - src/harpia/adapters/cli/commands/project_agents.py:56
  - src/harpia/adapters/cli/commands/project_agents.py:115
  - src/harpia/adapters/cli/commands/project_agents.py:126
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-AGENTS-UPDATE-004
  level: Low
  position: 3
  summary: The update's rollback test checks an unchanged destination, not restoration of changed state.
  cause: The fault rejects the first os.replace before the destination is changed, and the final bytes assertion compares that untouched destination with its initial bytes.
  impact: The successful-rollback case can pass even if the update fails to clean a temporary artifact or no actual target restoration occurred; the test cannot establish bounded recovery through the CLI.
  potential_solution: Exercise a deterministic writer fault after an observable create-side effect, assert the whole temporary tree before and after the rollback, and verify the CLI fails with the right recovery paths and can retry from the resulting state. Retain the current test as pre-replacement failure and engine receipt coverage.
  references:
  - tests/test_project_agents_update.py:109
  - tests/test_project_agents_update.py:123
  - tests/test_project_agents_update.py:132
  - src/harpia/scaffolding/writer.py:380
  - src/harpia/scaffolding/writer.py:395
  - src/harpia/scaffolding/writer.py:429
  - tests/test_project_writer.py:100
  - src/harpia/adapters/cli/commands/project_agents.py:137
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-PROJECT-AGENTS-UPDATE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 3bcd005b0055c15c4f170f4d9a7a97427e59c34704504991c048ba072d36dd15

## Finding Medium — QA-AGENTS-UPDATE-001

- Level: Medium
- Position: 0
- Summary: Real CLI startup can write the managed log inside a project during --check or invalid mode use.
- Cause: The executable configures file logging before command parsing or exact-instance resolution. The configurable XDG-managed logging root is not checked for overlap with the project.
- Impact: A read-only check, or a request rejected for invalid mode use, can create or modify a file in the project while check reports no project files written.
- Evidence: app.main calls configure_logging before invoking Typer. configure_logging opens or creates the managed log for its XDG-config-derived location. With XDG_CONFIG_HOME under a valid project root, e.g. <project>/local-config, the normal destination is <project>/local-config/harpia/runtime/logs/harpia.log. The tests invoke the Typer app directly and keep the configured root outside the project, so they bypass this startup side effect.
- References:
  - src/harpia/adapters/cli/app.py:64
  - src/harpia/adapters/cli/commands/root.py:46
  - src/harpia/logging.py:77
  - src/harpia/logging.py:175
  - src/harpia/config/paths.py:23
  - src/harpia/adapters/cli/commands/project_agents.py:151
  - tests/test_cli_project_agents_update.py:19
  - tests/test_cli_project_agents_update.py:85
  - tests/test_cli_project_agents_update.py:96
- Violated criterion: Invalid or ambiguous mode use fails without project writes; --check leaves project files and metadata unchanged. Only startup logging outside the project is disclosed.
- Detail: The update engine does not write during inspection. The gap is at the executable boundary: on a writable nested managed root, opening the active log creates it even before the subcommand gets to validate mode. The normal root callback can also append a startup record. Startup may still report successfully read-only because the command does not observe this separate effect. This is established by source tracing; no real project or managed installation was used to reproduce it.
- Potential solution: Defer file logging or use stderr-only startup for this workflow until it is known that the log destination is outside the exact instance. Test the actual entrypoint with an isolated nested XDG configuration root for both check and ambiguous mode use.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 311.43747299938696
- Token usage: input: 1778; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.62; margin=0.28; probabilities: aligned=0.62, inconsistent=0.02, insufficient=0.34, unclear=0.02
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.91; probabilities: conflict=0.01, outside=0.04, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.73; margin=0.51; probabilities: evidence_missing=0.22, reachable=0.73, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.86; margin=0.76; probabilities: defensive_only=0.1, overengineering=0.01, proportionate=0.86, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.92; probabilities: aligned=0.96, mismatch=0.04, missing=0.0, unclear=0.0

## Finding Medium — QA-AGENTS-UPDATE-002

- Level: Medium
- Position: 1
- Summary: Focused update tests do not exercise repeat runs or the command's developer and cross-harness paths.
- Cause: The two dedicated update fixtures fix the project harness to OpenCode, and each successful CLI update scenario stops after its first apply. Nearby producer tests verify selected renderer parity in isolation rather than consuming those profiles through the new command.
- Impact: The reported focused suite cannot detect an update-specific regression that uses the wrong profile, excludes another harness's native target, or re-prompts and rewrites on the second apply.
- Evidence: Both dedicated update modules configure OpenCode in project metadata; Codex in local_project is only the installation harness, useful for proving persisted-harness selection but not a Codex target. The successful apply test snapshots after one invocation. The dev-setup test compares its generated OpenCode backend definition to plan_inventory_agent directly, and the init tests for Codex/Claude Code check producer/renderer parity and installed artifacts, not the public update/apply behavior.
- References:
  - tests/test_cli_project_agents_update.py:33
  - tests/test_cli_project_agents_update.py:59
  - tests/test_cli_project_agents_update.py:114
  - tests/test_project_agents_update.py:15
  - tests/test_dev_setup.py:116
  - tests/test_init.py:413
  - tests/test_init.py:457
- Violated criterion: Repeat runs, renderer parity, all supported harnesses and onboarding/developer paths have focused deterministic coverage; Stage 2 demonstrates correct recipe selection including permission-scope variants.
- Detail: The focused evidence is meaningful for OpenCode startup/adoption, explicit per-agent approval, missing restoration, EOF after prior approval, and interference. Producer parity tests are useful but would not fail if update alone routed supported non-OpenCode projects or a developer-profile target incorrectly. Likewise, the existing repeat checks for dev setup and additive materialization cannot prove a second update apply reports equality without asking or writing.
- Potential solution: Add a small isolated public CLI matrix spanning all supported persisted harnesses and at least one developer recipe with observably distinct native permissions. Check equal on fresh projects, modify/recreate a target, confirm expected resulting bytes, then re-run apply and assert no prompt, no restart message, and unchanged project state.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 236.548364002374
- Token usage: input: 1765; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.92; probabilities: conflict=0.01, outside=0.03, unclear=0.01, within=0.95
  - reachability: choice=evidence_missing; dominant_probability=0.54; margin=0.23; probabilities: evidence_missing=0.54, reachable=0.31, unclear=0.07, unreachable=0.08
  - solution_proportionality: choice=proportionate; dominant_probability=0.89; margin=0.78; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.89, scope_expansion=0.11, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.01, missing=0.03, unclear=0.0

## Finding Medium — QA-AGENTS-UPDATE-003

- Level: Medium
- Position: 2
- Summary: The displayed diff can make different old and new content look identical before consent.
- Cause: The terminal sanitizer escapes non-printing characters but emits literal backslashes unchanged, so the rendering is not injective.
- Impact: An operator can be asked to replace a different definition after seeing removal and addition lines that appear identical, with no way to tell from the preview which whitespace or escape sequence will change.
- Evidence: A read-only in-memory check of the actual _diff_lines and _literal source with distinct synthetic strings (literal backslash followed by t versus an actual tab) emitted visually identical removed and added line bodies: -old\ttext and +old\ttext. No repository suite or filesystem fixture was involved.
- References:
  - src/harpia/adapters/cli/commands/project_agents.py:27
  - src/harpia/adapters/cli/commands/project_agents.py:56
  - src/harpia/adapters/cli/commands/project_agents.py:115
  - src/harpia/adapters/cli/commands/project_agents.py:126
- Violated criterion: Display a meaningful per-agent proposed diff before requesting individual confirmation.
- Detail: The raw unified diff detects the byte difference; the terminal output loses it in the final display step. In native definition formats, tabs vs. literal escapes or control characters vs. their textual escape sequences can matter. Raw control output is not required: the distinction can be retained using an unambiguous readable escape representation.
- Potential solution: Use a consistent escaped representation for literal backslashes and non-printing characters in diff lines, and assert at the CLI output boundary that literal escape sequences are visibly distinct from the characters they denote.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 246.1241130004055
- Token usage: input: 1631; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.8; probabilities: aligned=0.88, inconsistent=0.03, insufficient=0.08, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.6; probabilities: evidence_missing=0.16, reachable=0.76, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.99, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Low — QA-AGENTS-UPDATE-004

- Level: Low
- Position: 3
- Summary: The update's rollback test checks an unchanged destination, not restoration of changed state.
- Cause: The fault rejects the first os.replace before the destination is changed, and the final bytes assertion compares that untouched destination with its initial bytes.
- Impact: The successful-rollback case can pass even if the update fails to clean a temporary artifact or no actual target restoration occurred; the test cannot establish bounded recovery through the CLI.
- Evidence: The fault raises on the first replacement without calling actual_replace. Both variants therefore expect original target bytes that were never displaced. The assertions cover failure text and the recovery_paths tuple but do not inspect leftover paths, CLI exit status and recovery output, or retry behavior. Shared writer tests separately exercise actual replacement followed by explicit rollback; that is not the update branch under test.
- References:
  - tests/test_project_agents_update.py:109
  - tests/test_project_agents_update.py:123
  - tests/test_project_agents_update.py:132
  - src/harpia/scaffolding/writer.py:380
  - src/harpia/scaffolding/writer.py:395
  - src/harpia/scaffolding/writer.py:429
  - tests/test_project_writer.py:100
  - src/harpia/adapters/cli/commands/project_agents.py:137
- Violated criterion: Focused bounded failure/recovery coverage must prove actual outcomes and recovery paths, not only exercise the failure code.
- Detail: The incomplete case does usefully establish that engine recovery paths propagate when restoration raises. The complete case does not prove restoration by comparing original destination bytes, because its failure hook prevents the first modification. The command can still be tested without inventing transaction-wide atomicity: creation's successful link followed by a deterministic temporary unlink failure reaches a real partial-write state in the one-item writer.
- Potential solution: Exercise a deterministic writer fault after an observable create-side effect, assert the whole temporary tree before and after the rollback, and verify the CLI fails with the right recovery paths and can retry from the resulting state. Retain the current test as pre-replacement failure and engine receipt coverage.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 291.0544789992855
- Token usage: input: 1722; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.84; probabilities: aligned=0.9, inconsistent=0.03, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.45; margin=0.23; probabilities: evidence_missing=0.22, reachable=0.45, unclear=0.11, unreachable=0.22
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

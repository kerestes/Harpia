---
participant_id: cli-reviewer
task_id: HARPIA-PROJECT-AGENTS-UPDATE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 4a353abcdcaaeaa6987605b03aa9e80fd50c6d55a86fc39998f2bbdf75255fc7
findings:
- id: CLI-AGUP-001
  level: Medium
  position: 0
  summary: Startup logging can write inside the project even on --check or invalid mode use.
  cause: CLI main opens the platform-managed log before Typer parses modes or the exact instance is resolved, without excluding a managed log directory inside that instance.
  impact: An ordinary project-local configuration home (or a project containing the user's managed installation directory) can acquire log directories and log writes despite the CLI's explicit no-project-write claim.
  potential_solution: Choose stderr-only startup logging for this command path or defer file logging until the exact project boundary and mode have been resolved and the log destination is known to be outside the project. Verify through the real entrypoint with a project-local synthetic config home and valid and invalid modes.
  references:
  - src/harpia/adapters/cli/app.py:64
  - src/harpia/logging.py:175
  - src/harpia/logging.py:196
  - src/harpia/logging.py:47
  - src/harpia/logging.py:77
  - src/harpia/config/paths.py:23
  - src/harpia/adapters/cli/commands/root.py:46
  - src/harpia/adapters/cli/commands/project_agents.py:75
  - src/harpia/adapters/cli/commands/project_agents.py:151
  - tests/test_cli_project_agents_update.py:85
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-AGUP-002
  level: Medium
  position: 1
  summary: Terminal escaping can make genuinely different content look identical in the approval diff.
  cause: The presenter replaces control characters with backslash escapes while leaving literal backslashes unchanged.
  impact: The operator can be asked to approve a replacement without being able to tell from the diff what bytes are changing.
  potential_solution: Use a reversible terminal-safe representation for diff text, such as escaping literal backslashes as well as control characters and documenting that convention. Test that the two sides of a whitespace-versus-literal-escape change are visibly distinct before the prompt.
  references:
  - src/harpia/adapters/cli/commands/project_agents.py:27
  - src/harpia/adapters/cli/commands/project_agents.py:56
  - src/harpia/adapters/cli/commands/project_agents.py:114
  - src/harpia/adapters/cli/commands/project_agents.py:126
  - tests/test_cli_project_agents_update.py:96
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-AGUP-003
  level: Medium
  position: 2
  summary: Ctrl-C during an approved write bypasses bounded rollback and item/restart reporting.
  cause: Interrupt handling is limited to the confirmation call, and the writer does not handle KeyboardInterrupt as a recoverable write interruption.
  impact: After Ctrl-C outside the prompt, an approved target can have an unreported outcome or a leftover temporary file, and earlier completed items receive no restart guidance.
  potential_solution: Make the single approved write handle Ctrl-C at a deliberate safe boundary (e.g. defer it over the short publication/cleanup stage or record and clean up accurately), stop later items, and report confirmed or unverifiable outcomes with target/recovery paths and restart guidance for completed writes. Add a deterministic interruption regression without promising SIGKILL or crash recovery.
  references:
  - src/harpia/adapters/cli/commands/project_agents.py:126
  - src/harpia/adapters/cli/commands/project_agents.py:137
  - src/harpia/adapters/cli/commands/project_agents.py:149
  - src/harpia/engine/use_cases/project_agents_update.py:199
  - src/harpia/scaffolding/writer.py:380
  - src/harpia/scaffolding/writer.py:401
  - src/harpia/scaffolding/writer.py:409
  - tests/test_cli_project_agents_update.py:136
  - tests/test_project_agents_update.py:109
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-AGUP-004
  level: Low
  position: 3
  summary: Invalid inventory values fail closed but the terminal strips the information needed to identify the offending entry.
  cause: The config loader wraps semantic and Pydantic errors as a path-only message, and the update adapter appends one generic checklist.
  impact: In a larger inventory, an operator cannot tell whether to inspect a profile, an agent ID, a skill ID, or unrelated config syntax, nor which entry was rejected.
  potential_solution: Expose a narrowly scoped, safe validation diagnostic (field/category and inventory entry index or validated identifier, with a correction hint), without dumping raw YAML or exposing unrelated config values. Assert the relevant diagnostic differs for bad-profile, unknown-agent, and unknown-skill cases.
  references:
  - src/harpia/config/project_config.py:424
  - src/harpia/config/project_config.py:435
  - src/harpia/config/project_config.py:453
  - src/harpia/config/project_origin.py:94
  - src/harpia/engine/use_cases/project_agents_update.py:131
  - src/harpia/adapters/cli/commands/project_agents.py:87
  - tests/test_cli_project_agents_update.py:153
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-AGUP-005
  level: Low
  position: 4
  summary: Malformed stdin confirmation escapes the controlled CLI failure path.
  cause: The prompt handler handles abort, EOF, and KeyboardInterrupt, but not stdin decoding failures.
  impact: With invalid bytes on piped stdin the command refuses to write the item, but exits abruptly without a user-facing input diagnosis or the normal preservation/restart reporting.
  potential_solution: Map confirmation decoding failures to a deterministic cancellation/failure path with a short stderr diagnostic asking for valid text input; authorize no further items and retain outcome and restart reporting for previously completed writes.
  references:
  - src/harpia/adapters/cli/commands/project_agents.py:126
  - src/harpia/adapters/cli/commands/project_agents.py:130
  - src/harpia/adapters/cli/commands/project_agents.py:149
  - tests/test_cli_project_agents_update.py:136
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-PROJECT-AGENTS-UPDATE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 4a353abcdcaaeaa6987605b03aa9e80fd50c6d55a86fc39998f2bbdf75255fc7

## Finding Medium — CLI-AGUP-001

- Level: Medium
- Position: 0
- Summary: Startup logging can write inside the project even on --check or invalid mode use.
- Cause: CLI main opens the platform-managed log before Typer parses modes or the exact instance is resolved, without excluding a managed log directory inside that instance.
- Impact: An ordinary project-local configuration home (or a project containing the user's managed installation directory) can acquire log directories and log writes despite the CLI's explicit no-project-write claim.
- Evidence: Read-only path calculation with XDG_CONFIG_HOME under a synthetic project produced <project>/.local-config/harpia/runtime/logs/harpia.log. main calls configure_logging before app(); the configured file handler creates missing directories and the active logfile, and the root callback appends a startup record. Existing tests invoke app directly, bypassing logging initialization.
- References:
  - src/harpia/adapters/cli/app.py:64
  - src/harpia/logging.py:175
  - src/harpia/logging.py:196
  - src/harpia/logging.py:47
  - src/harpia/logging.py:77
  - src/harpia/config/paths.py:23
  - src/harpia/adapters/cli/commands/root.py:46
  - src/harpia/adapters/cli/commands/project_agents.py:75
  - src/harpia/adapters/cli/commands/project_agents.py:151
  - tests/test_cli_project_agents_update.py:85
- Violated criterion: Invalid or ambiguous modes fail without project writes; --check leaves project files and metadata unchanged. Only startup logging outside the project is described.
- Detail: The overlap does not require symlinks, malicious inputs, or agent writes. app.main configures file logging before command routing, with a path selected independently of the project root. With XDG_CONFIG_HOME an ordinary directory below the nearest project root, even a check that reaches no writer can create or modify files within the project, then report that no project files were written. Mode validation is after the same startup. This is a startup/CLI contract defect, not a claim that the engine's check writes.
- Potential solution: Choose stderr-only startup logging for this command path or defer file logging until the exact project boundary and mode have been resolved and the log destination is known to be outside the project. Verify through the real entrypoint with a project-local synthetic config home and valid and invalid modes.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 271.5861250035232
- Token usage: input: 1813; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.89; margin=0.81; probabilities: aligned=0.89, inconsistent=0.02, insufficient=0.08, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.92; probabilities: conflict=0.02, outside=0.03, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.89; margin=0.84; probabilities: evidence_missing=0.05, reachable=0.89, unclear=0.02, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.92; probabilities: defensive_only=0.03, overengineering=0.0, proportionate=0.95, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0

## Finding Medium — CLI-AGUP-002

- Level: Medium
- Position: 1
- Summary: Terminal escaping can make genuinely different content look identical in the approval diff.
- Cause: The presenter replaces control characters with backslash escapes while leaving literal backslashes unchanged.
- Impact: The operator can be asked to approve a replacement without being able to tell from the diff what bytes are changing.
- Evidence: A no-write CliRunner probe supplied a synthetic planned line containing a real TAB and a proposed line containing a literal backslash followed by t. Both --check and --apply displayed identical visible removed/added text (`-hello\tworld` and `+hello\tworld`); apply then asked for consent.
- References:
  - src/harpia/adapters/cli/commands/project_agents.py:27
  - src/harpia/adapters/cli/commands/project_agents.py:56
  - src/harpia/adapters/cli/commands/project_agents.py:114
  - src/harpia/adapters/cli/commands/project_agents.py:126
  - tests/test_cli_project_agents_update.py:96
- Violated criterion: Show a meaningful per-agent difference, including the concrete proposed change before consent.
- Detail: The byte comparison and the unified diff operate on the correct underlying content. The presentation step alone loses the distinction, because both a TAB and the two literal characters backslash and t can render as the same visible characters. This also applies to other generated control escapes, e.g. a carriage return versus a literal backslash-r. Passing terminal controls through would not be a suitable fix.
- Potential solution: Use a reversible terminal-safe representation for diff text, such as escaping literal backslashes as well as control characters and documenting that convention. Test that the two sides of a whitespace-versus-literal-escape change are visibly distinct before the prompt.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 272.1517300014966
- Token usage: input: 1663; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.9; probabilities: aligned=0.93, inconsistent=0.03, insufficient=0.03, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.88; margin=0.81; probabilities: evidence_missing=0.07, reachable=0.88, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Medium — CLI-AGUP-003

- Level: Medium
- Position: 2
- Summary: Ctrl-C during an approved write bypasses bounded rollback and item/restart reporting.
- Cause: Interrupt handling is limited to the confirmation call, and the writer does not handle KeyboardInterrupt as a recoverable write interruption.
- Impact: After Ctrl-C outside the prompt, an approved target can have an unreported outcome or a leftover temporary file, and earlier completed items receive no restart guidance.
- Evidence: A no-write adapter probe approved two synthetic items, returned success on the first, and injected KeyboardInterrupt from the second apply. It exited 130 with the first Applied line but no cancellation, second-item outcome, recovery diagnostic, or restart message. Statically, the writer creates and tracks a temporary file before publication; its cleanup block catches Exception, and its transaction only rolls back OSError or ValueError, neither catching KeyboardInterrupt.
- References:
  - src/harpia/adapters/cli/commands/project_agents.py:126
  - src/harpia/adapters/cli/commands/project_agents.py:137
  - src/harpia/adapters/cli/commands/project_agents.py:149
  - src/harpia/engine/use_cases/project_agents_update.py:199
  - src/harpia/scaffolding/writer.py:380
  - src/harpia/scaffolding/writer.py:401
  - src/harpia/scaffolding/writer.py:409
  - tests/test_cli_project_agents_update.py:136
  - tests/test_project_agents_update.py:109
- Violated criterion: Report actual outcomes and recovery limitations; cover cancellation and bounded failure/recovery honestly without claiming transaction-wide atomicity.
- Detail: The existing confirmation handler correctly stops later items on EOF or prompt-time Ctrl-C. It does not cover the interval after affirmative consent through revalidation and the bounded write. The writer has file-level atomic publication, so this is not a claim of partially written target contents. However, an interrupt between creation and cleanup can strand a staged .tmp, and an interrupt around publication can leave the current item's result unknown to the operator. This is recoverable signal handling, distinct from unsupported durable crash recovery.
- Potential solution: Make the single approved write handle Ctrl-C at a deliberate safe boundary (e.g. defer it over the short publication/cleanup stage or record and clean up accurately), stop later items, and report confirmed or unverifiable outcomes with target/recovery paths and restart guidance for completed writes. Add a deterministic interruption regression without promising SIGKILL or crash recovery.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 253.86714600608684
- Token usage: input: 1863; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.9; margin=0.85; probabilities: evidence_missing=0.05, reachable=0.9, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Low — CLI-AGUP-004

- Level: Low
- Position: 3
- Summary: Invalid inventory values fail closed but the terminal strips the information needed to identify the offending entry.
- Cause: The config loader wraps semantic and Pydantic errors as a path-only message, and the update adapter appends one generic checklist.
- Impact: In a larger inventory, an operator cannot tell whether to inspect a profile, an agent ID, a skill ID, or unrelated config syntax, nor which entry was rejected.
- Evidence: No-write synthetic checks using the real config validator plus the CLI error path produced identical stderr and exit 1 for an unknown agent ID and an unsupported generation_profile. The focused CLI test groups several invalid cases and only requires a generic mention of profile/no migration.
- References:
  - src/harpia/config/project_config.py:424
  - src/harpia/config/project_config.py:435
  - src/harpia/config/project_config.py:453
  - src/harpia/config/project_origin.py:94
  - src/harpia/engine/use_cases/project_agents_update.py:131
  - src/harpia/adapters/cli/commands/project_agents.py:87
  - tests/test_cli_project_agents_update.py:153
- Violated criterion: Existing strict project validation failure must be actionable and cause no project writes; CLI errors should name the offending input and correction.
- Detail: The resolved marker path, generic verification hint, and no-migration message are helpful, and rejection correctly prevents any apply. What is lost is the safe field/category and entry identifier or index that discriminates the rejection. A missing profile already has an agent-specific message; unsupported values and unknown canonical IDs do not.
- Potential solution: Expose a narrowly scoped, safe validation diagnostic (field/category and inventory entry index or validated identifier, with a correction hint), without dumping raw YAML or exposing unrelated config values. Assert the relevant diagnostic differs for bad-profile, unknown-agent, and unknown-skill cases.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 249.28784200164955
- Token usage: input: 1661; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.01, outside=0.03, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.77; margin=0.61; probabilities: evidence_missing=0.16, reachable=0.77, unclear=0.05, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.97, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.79; margin=0.69; probabilities: aligned=0.79, mismatch=0.1, missing=0.1, unclear=0.01

## Finding Low — CLI-AGUP-005

- Level: Low
- Position: 4
- Summary: Malformed stdin confirmation escapes the controlled CLI failure path.
- Cause: The prompt handler handles abort, EOF, and KeyboardInterrupt, but not stdin decoding failures.
- Impact: With invalid bytes on piped stdin the command refuses to write the item, but exits abruptly without a user-facing input diagnosis or the normal preservation/restart reporting.
- Evidence: No-write CliRunner invocation of --apply with b'\xff\n' under UTF-8 exited 1, applied zero mocked items, exposed an uncaught UnicodeDecodeError in result.exception, and ended output at the confirmation prompt with no controlled stderr diagnostic.
- References:
  - src/harpia/adapters/cli/commands/project_agents.py:126
  - src/harpia/adapters/cli/commands/project_agents.py:130
  - src/harpia/adapters/cli/commands/project_agents.py:149
  - tests/test_cli_project_agents_update.py:136
- Violated criterion: CLI input and cancellation/failure handling should fail closed and report actual outcomes; encoding failures should surface as a clear terminal diagnostic.
- Detail: This is not false consent: the decoding error occurs before authorization. It is an uncontrolled terminal failure, distinct from the tested stdin exhaustion path. If an earlier item was approved and written, the same abrupt exit bypasses the final restart message.
- Potential solution: Map confirmation decoding failures to a deterministic cancellation/failure path with a short stderr diagnostic asking for valid text input; authorize no further items and retain outcome and restart reporting for previously completed writes.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 259.20954500179505
- Token usage: input: 1596; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.04, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.74; probabilities: evidence_missing=0.1, reachable=0.84, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.89; probabilities: defensive_only=0.05, overengineering=0.0, proportionate=0.94, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

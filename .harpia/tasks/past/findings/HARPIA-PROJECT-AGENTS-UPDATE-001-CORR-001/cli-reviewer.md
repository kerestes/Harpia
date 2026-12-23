---
participant_id: cli-reviewer
task_id: HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: c517eaa03d8e36ab78ed021ad65e01673fce668caf8d3d91e7d69a6f604ee7c5
findings:
- id: CLI-CORR-001
  level: Medium
  position: 0
  summary: An interrupted recreation can leave a newly created agent directory without reporting it as a recovery path.
  cause: The writer calls os.mkdir before registering the new directory in its rollback transaction; the interrupt handler reconciles pending links, but not pending directory creation.
  impact: The individually approved recreation stops with exit 1 and leaves a project filesystem change that is missing from the CLI's manual recovery output.
  potential_solution: For the opt-in interrupted-update path, track the directory-creation boundary so rollback can remove a newly created empty directory when ownership is established, or conservatively report the potentially surviving path without deleting it when ownership is uncertain. Add a CLI regression injecting after an actual mkdir that checks the final tree and the matching recovery diagnostic. Preserve the existing concurrency and crash limitations.
  references:
  - src/harpia/scaffolding/writer.py:289
  - src/harpia/scaffolding/writer.py:305
  - src/harpia/scaffolding/writer.py:458
  - src/harpia/engine/use_cases/project_agents_update.py:218
  - src/harpia/adapters/cli/commands/project_agents.py:166
  - src/harpia/adapters/cli/commands/project_agents.py:180
  - tests/test_cli_project_agents_update.py:405
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-CORR-002
  level: Low
  position: 1
  summary: The confirmation prompt and EOF cancellation diagnostic go to stdout rather than stderr.
  cause: The prompt uses Typer's default output stream, and the cancellation branch emits its diagnostic without err=True.
  impact: Redirecting or capturing the apply preview hides the question and cancellation explanation from the terminal; an EOF-driven exit 1 has no stderr diagnostic.
  potential_solution: Route the complete confirmation prompt and cancellation diagnostic to stderr while leaving preview and ordinary results on stdout. Verify actual split streams with redirected stdout and EOF, including that the prompt helper does not leave any suffix on stdout.
  references:
  - src/harpia/adapters/cli/commands/project_agents.py:72
  - src/harpia/adapters/cli/commands/project_agents.py:149
  - src/harpia/adapters/cli/commands/project_agents.py:156
  - tests/test_cli_project_agents_update.py:356
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: c517eaa03d8e36ab78ed021ad65e01673fce668caf8d3d91e7d69a6f604ee7c5

## Finding Medium — CLI-CORR-001

- Level: Medium
- Position: 0
- Summary: An interrupted recreation can leave a newly created agent directory without reporting it as a recovery path.
- Cause: The writer calls os.mkdir before registering the new directory in its rollback transaction; the interrupt handler reconciles pending links, but not pending directory creation.
- Impact: The individually approved recreation stops with exit 1 and leaves a project filesystem change that is missing from the CLI's manual recovery output.
- Evidence: Supplemental isolated CLI check with a synthetic inventoried OpenCode planner and intact required skill: removed planner.md and its now-empty .opencode/agents directory, confirmed the missing item, and injected KeyboardInterrupt immediately after the real mkdir created that directory. The command returned 1; the agent file was still absent, the new directory survived, and stderr contained the generic uncertain-result message but no Manual recovery entry. The existing deterministic interruption regression instead injects after os.link with the parent already present.
- References:
  - src/harpia/scaffolding/writer.py:289
  - src/harpia/scaffolding/writer.py:305
  - src/harpia/scaffolding/writer.py:458
  - src/harpia/engine/use_cases/project_agents_update.py:218
  - src/harpia/adapters/cli/commands/project_agents.py:166
  - src/harpia/adapters/cli/commands/project_agents.py:180
  - tests/test_cli_project_agents_update.py:405
- Violated criterion: Corrective task DEV-03/DEV-07/DEV-08 and acceptance criterion at .harpia/tasks/current.md:60: handle a catchable interruption around an approved write and give truthful bounded recovery output, including surviving recovery paths.
- Detail: Missing native definitions remain eligible when the harness's agents directory is absent but required skill artifacts still verify. After affirmative consent, _ensure_parent performs a real directory creation before adding the path to _created_directories. If the interrupt is delivered at that boundary, rollback has no record of the directory, and ProjectWriteInterrupted carries no path for it. The CLI correctly stops and conveys uncertainty about the file, but 'inspect the target and its directory' does not identify that the attempt created a directory requiring disposition. The expected-byte and durability disclaimers are appropriate and do not resolve this recoverable bookkeeping gap.
- Potential solution: For the opt-in interrupted-update path, track the directory-creation boundary so rollback can remove a newly created empty directory when ownership is established, or conservatively report the potentially surviving path without deleting it when ownership is uncertain. Add a CLI regression injecting after an actual mkdir that checks the final tree and the matching recovery diagnostic. Preserve the existing concurrency and crash limitations.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 288.56422600802034
- Token usage: input: 1918; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.83; margin=0.69; probabilities: evidence_missing=0.14, reachable=0.83, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — CLI-CORR-002

- Level: Low
- Position: 1
- Summary: The confirmation prompt and EOF cancellation diagnostic go to stdout rather than stderr.
- Cause: The prompt uses Typer's default output stream, and the cancellation branch emits its diagnostic without err=True.
- Impact: Redirecting or capturing the apply preview hides the question and cancellation explanation from the terminal; an EOF-driven exit 1 has no stderr diagnostic.
- Evidence: The real installed entrypoint in a disposable OpenCode project with a single eligible missing planner, with stdin at EOF and stdout and stderr separately captured, returned 1 with empty stderr. Stdout contained both 'Recreate missing agent planner ... [y/N]:' and 'Confirmation cancelled; no further agents will be written.' The existing EOF test checks combined output and final state, not the stream of the diagnostic.
- References:
  - src/harpia/adapters/cli/commands/project_agents.py:72
  - src/harpia/adapters/cli/commands/project_agents.py:149
  - src/harpia/adapters/cli/commands/project_agents.py:156
  - tests/test_cli_project_agents_update.py:356
- Violated criterion: CLI gate output-stream and non-interactive behavior contract: prompts and diagnostics must be distinguishable from ordinary output; the corrective task includes accurate confirmation/outcome reporting at .harpia/tasks/current.md:47 and :60.
- Detail: Apply previews and per-agent outcomes are human-readable, not a promised machine format. Even so, an operator redirecting the preview receives no terminal question on stderr while input is awaited. In the closed-input case, stdout contains the operational failure explanation but stderr has none. This is inconsistent with invalid confirmation and interrupted-write diagnostics, which are already sent to stderr, and does not change the observed default-No behavior or exit status.
- Potential solution: Route the complete confirmation prompt and cancellation diagnostic to stderr while leaving preview and ordinary results on stdout. Verify actual split streams with redirected stdout and EOF, including that the prompt helper does not leave any suffix on stdout.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 284.5934189972468
- Token usage: input: 1711; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.94; probabilities: conflict=0.0, outside=0.03, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.92; margin=0.86; probabilities: evidence_missing=0.06, reachable=0.92, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.84; margin=0.76; probabilities: aligned=0.84, mismatch=0.07, missing=0.08, unclear=0.01

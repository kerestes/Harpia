---
participant_id: reviewer-2
task_id: HARPIA-PROJECT-AGENTS-UPDATE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 95079b50e70d34c0029c23ad3a6ea1b648a7ea91c1ccdea59ffed9806fe58041
findings:
- id: R2-001
  level: Medium
  position: 0
  summary: New project agents update command echoes the metadata-derived harness name without the control-sequence sanitizer used at every other local-text sink.
  cause: update_agents_cli interpolates plan.harness into a raw f-string at project_agents.py:93 while all other project-derived text passes through _literal, whose stated purpose is to keep local text and filenames from injecting terminal control sequences. ProjectConfig.harnesses is an unvalidated list of free strings, so project.yml can supply arbitrary characters.
  impact: A hostile or corrupted .harpia/project.yml (for example in a cloned repository) can inject terminal escape sequences into the output of harpia project agents update --check and --apply, spoofing or hiding the displayed counts, diff, and confirmation text in the operator's terminal; the change's own delivered defense is bypassed at this one sink.
  potential_solution: Pass plan.harness through _literal at the display sink (and audit the remaining raw interpolations), and additionally validate harnesses entries against the supported harness vocabulary in ProjectConfig so unknown values are rejected at strict validation. Add a regression test asserting that a metadata harness string containing control characters is escaped or rejected rather than echoed.
  references:
  - src/harpia/adapters/cli/commands/project_agents.py:93
  - src/harpia/adapters/cli/commands/project_agents.py:27
  - src/harpia/config/project_config.py:330
  - src/harpia/engine/use_cases/harness_selection.py:107
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: R2-002
  level: Low
  position: 1
  summary: An unsupported harness value in project metadata crashes the update command with an uncaught KeyError instead of an actionable fail-closed diagnostic.
  cause: _native_agent_relative_path indexes a fixed three-key directory map with the metadata harness and raises KeyError for anything else; it is called at project_agents_update.py:86 outside any guard, and the CLI catch-all (OSError, ValueError, RuntimeError) at project_agents.py:89 does not include KeyError. ProjectConfig.harnesses performs no vocabulary validation, so the invalid value passes strict metadata validation first.
  impact: 'For a project whose nearest valid metadata declares an unregistered harness, harpia project agents update aborts with a raw Python traceback instead of the documented ''Cannot inspect project agents: ...'' actionable failure, bypassing the command''s error surface and declared exit semantics. No project writes occur and nothing is overwritten, so the failure is loud rather than silent, but the task''s requirement that invalid metadata states be diagnosed actionably without project writes is not met.'
  potential_solution: Reject unknown harness values in ProjectConfig strict validation (no schema relaxation for unknown IDs or names), or translate an unrecognized harness at inspect_project_agents into ProjectAgentsUpdateError with the existing actionable wording; alternatively normalize _native_agent_relative_path to raise ValueError so the existing catch-all reports it. Cover both empty- and non-empty-inventory metadata with unknown harness values in tests/test_cli_project_agents_update.py.
  references:
  - src/harpia/agents/materialization.py:669
  - src/harpia/engine/use_cases/project_agents_update.py:86
  - src/harpia/adapters/cli/commands/project_agents.py:89
  - src/harpia/config/project_config.py:330
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: R2-003
  level: Low
  position: 2
  summary: Update-workflow tests exercise only OpenCode and do not pin the differing-agent count in the init-to-update parity test, leaving stated coverage partially unevidenced.
  cause: 'tests/test_cli_project_agents_update.py and tests/test_project_agents_update.py run exclusively against an OpenCode project (the only Codex string is the unrelated global-installation fixture); test_update_check_accepts_reviewers_from_init asserts only the reviewer and reviewer-2 equality lines and ''Blocked agents: 0'', while eligible-but-unblocked items do not affect the check exit code, so a planner or adopter item falsely classified different/indeterminate would still pass; no test drives project agents update against the Codex .toml or Claude Code renderings.'
  impact: A renderer-parity or display regression specific to the planner/adopter items at CLI level, or specific to Codex/Claude Code update output (target paths, TOML rendering, diff labels, missing-file handling), could pass the recorded suite. The criterion demanding renderer parity and all supported harnesses is therefore evidenced only indirectly for those harnesses, through the engine-level seam, not through the delivered command.
  potential_solution: 'Extend test_update_check_accepts_reviewers_from_init with ''Eligible differing agents: 0'' and equality lines for the onboarding entry, and parametrize at least one check/apply round trip of the CLI update tests over Codex and Claude Code projects (covering .toml targets and the missing-file diff label).'
  references:
  - tests/test_cli_project_agents_update.py:59
  - tests/test_cli_project_agents_update.py:78
  - tests/test_project_agents_update.py:15
  - tests/test_init.py:413
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-PROJECT-AGENTS-UPDATE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 95079b50e70d34c0029c23ad3a6ea1b648a7ea91c1ccdea59ffed9806fe58041

## Finding Medium — R2-001

- Level: Medium
- Position: 0
- Summary: New project agents update command echoes the metadata-derived harness name without the control-sequence sanitizer used at every other local-text sink.
- Cause: update_agents_cli interpolates plan.harness into a raw f-string at project_agents.py:93 while all other project-derived text passes through _literal, whose stated purpose is to keep local text and filenames from injecting terminal control sequences. ProjectConfig.harnesses is an unvalidated list of free strings, so project.yml can supply arbitrary characters.
- Impact: A hostile or corrupted .harpia/project.yml (for example in a cloned repository) can inject terminal escape sequences into the output of harpia project agents update --check and --apply, spoofing or hiding the displayed counts, diff, and confirmation text in the operator's terminal; the change's own delivered defense is bypassed at this one sink.
- Evidence: Read-only in-memory probe: ProjectConfig.model_validate accepted harnesses ['Bogus\x1b[31m'], selected_project_harness returned it verbatim, and code inspection shows only plan.root is passed through _literal at the Project line. No probe of terminal rendering behavior was performed.
- References:
  - src/harpia/adapters/cli/commands/project_agents.py:93
  - src/harpia/adapters/cli/commands/project_agents.py:27
  - src/harpia/config/project_config.py:330
  - src/harpia/engine/use_cases/harness_selection.py:107
- Violated criterion: Acceptance criterion 3 (human-readable presentation of project information, target and diff) together with the change's own _literal sanitization contract for local text and filenames.
- Detail: The new terminal adapter introduces _literal specifically to stop local text and filenames from injecting terminal control sequences, and applies it to paths, blocked messages, failures, recovery paths, and diff lines. The Project header line prints plan.root through _literal but plan.harness raw. plan.harness comes from selected_project_harness(instance.metadata.harnesses), i.e. straight from the project's .harpia/project.yml, and ProjectConfig validates harnesses only as list[str] with no vocabulary or charset check. The probe confirmed the value survives strict config validation and the harness selector unchanged. Reachability is trivial: any repository carrying such a project.yml produces the injection on plain --check, even with an empty agent inventory where the command otherwise exits 0. Impact is display spoofing and escape-driven terminal manipulation, not code execution; no project writes occur. The agent_id sinks are safe because the inventory validator restricts them to lowercase kebab-case, which shows the sanitization intent was applied selectively rather than systematically.
- Potential solution: Pass plan.harness through _literal at the display sink (and audit the remaining raw interpolations), and additionally validate harnesses entries against the supported harness vocabulary in ProjectConfig so unknown values are rejected at strict validation. Add a regression test asserting that a metadata harness string containing control characters is escaped or rejected rather than echoed.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 2434.658414997102
- Token usage: input: 2068; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.81; margin=0.65; probabilities: aligned=0.81, inconsistent=0.02, insufficient=0.16, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.9; margin=0.82; probabilities: conflict=0.01, outside=0.08, unclear=0.01, within=0.9
  - reachability: choice=reachable; dominant_probability=0.92; margin=0.87; probabilities: evidence_missing=0.05, reachable=0.92, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.81; margin=0.66; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.81, scope_expansion=0.15, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.78; margin=0.62; probabilities: aligned=0.78, mismatch=0.16, missing=0.05, unclear=0.01

## Finding Low — R2-002

- Level: Low
- Position: 1
- Summary: An unsupported harness value in project metadata crashes the update command with an uncaught KeyError instead of an actionable fail-closed diagnostic.
- Cause: _native_agent_relative_path indexes a fixed three-key directory map with the metadata harness and raises KeyError for anything else; it is called at project_agents_update.py:86 outside any guard, and the CLI catch-all (OSError, ValueError, RuntimeError) at project_agents.py:89 does not include KeyError. ProjectConfig.harnesses performs no vocabulary validation, so the invalid value passes strict metadata validation first.
- Impact: For a project whose nearest valid metadata declares an unregistered harness, harpia project agents update aborts with a raw Python traceback instead of the documented 'Cannot inspect project agents: ...' actionable failure, bypassing the command's error surface and declared exit semantics. No project writes occur and nothing is overwritten, so the failure is loud rather than silent, but the task's requirement that invalid metadata states be diagnosed actionably without project writes is not met.
- Evidence: Read-only in-memory probe: after ProjectConfig and selected_project_harness accepted 'Bogus\x1b[31m', _native_agent_relative_path raised KeyError('Bogus\x1b[31m'); code inspection confirms the call site is unguarded and the CLI except tuple excludes KeyError. The traceback path was not executed end to end.
- References:
  - src/harpia/agents/materialization.py:669
  - src/harpia/engine/use_cases/project_agents_update.py:86
  - src/harpia/adapters/cli/commands/project_agents.py:89
  - src/harpia/config/project_config.py:330
- Violated criterion: Acceptance criterion 2 (exact instance and harness resolution failing closed with actionable diagnosis) and the scope requirement that strict metadata validation failures be actionable and cause no project writes.
- Detail: The update command's contract promises actionable diagnostics for invalid instance metadata (the ProjectAgentsUpdateError wrapper used for invalid markers and unsupported generation profiles) and a stable exit contract documented in its help. An unsupported harness is a malformed metadata state of the same class as an unsupported generation profile: the strict validator currently lets it through because harnesses is list[str], and the first renderer seam then raises KeyError. The CLI's except tuple was written for OSError/ValueError/RuntimeError and misses it, so the user sees a stack trace rather than the diagnosis. The underlying schema gap is pre-existing (other commands share the dict lookup), but this change adds a new consumer whose acceptance criteria bind it to fail closed and actionably, so the gap is load-bearing here. With an empty inventory the same metadata instead silently proceeds and exits 0, which further shows the state is not diagnosed at all.
- Potential solution: Reject unknown harness values in ProjectConfig strict validation (no schema relaxation for unknown IDs or names), or translate an unrecognized harness at inspect_project_agents into ProjectAgentsUpdateError with the existing actionable wording; alternatively normalize _native_agent_relative_path to raise ValueError so the existing catch-all reports it. Cover both empty- and non-empty-inventory metadata with unknown harness values in tests/test_cli_project_agents_update.py.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 3231.582562002586
- Token usage: input: 2105; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.81; margin=0.66; probabilities: aligned=0.81, inconsistent=0.03, insufficient=0.15, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.01, outside=0.03, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.64; probabilities: evidence_missing=0.15, reachable=0.79, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.89; margin=0.79; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.89, scope_expansion=0.1, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

## Finding Low — R2-003

- Level: Low
- Position: 2
- Summary: Update-workflow tests exercise only OpenCode and do not pin the differing-agent count in the init-to-update parity test, leaving stated coverage partially unevidenced.
- Cause: tests/test_cli_project_agents_update.py and tests/test_project_agents_update.py run exclusively against an OpenCode project (the only Codex string is the unrelated global-installation fixture); test_update_check_accepts_reviewers_from_init asserts only the reviewer and reviewer-2 equality lines and 'Blocked agents: 0', while eligible-but-unblocked items do not affect the check exit code, so a planner or adopter item falsely classified different/indeterminate would still pass; no test drives project agents update against the Codex .toml or Claude Code renderings.
- Impact: A renderer-parity or display regression specific to the planner/adopter items at CLI level, or specific to Codex/Claude Code update output (target paths, TOML rendering, diff labels, missing-file handling), could pass the recorded suite. The criterion demanding renderer parity and all supported harnesses is therefore evidenced only indirectly for those harnesses, through the engine-level seam, not through the delivered command.
- Evidence: Repository grep: 'Codex' and 'Claude' do not appear in either update test file as project harnesses; 'Eligible differing agents' is pinned as 1 only in test_check_shows_count_diff_and_missing_without_writes and never asserted in the parity test; tests/test_init.py:413 provides engine-level plan_inventory_agent byte parity for Codex and Claude Code in adoption mode, and tests/test_dev_setup.py covers the developer profile seam, so the shared rendering seam itself is covered across harnesses.
- References:
  - tests/test_cli_project_agents_update.py:59
  - tests/test_cli_project_agents_update.py:78
  - tests/test_project_agents_update.py:15
  - tests/test_init.py:413
- Violated criterion: Acceptance criterion 7 (focused deterministic coverage of renderer parity, all supported harnesses, and onboarding/developer paths using isolated projects).
- Detail: The behavioral parity between what initialization and the update command render is genuinely tested: tests/test_project_agents_update.py pins planner equality through the engine API, tests/test_cli_project_agents_update.py pins reviewer and reviewer-2 equality plus zero blocked agents after init, and tests/test_init.py's per-entry plan_inventory_agent loop covers adopter, reviewers, and context-reviewer on Codex and Claude Code in adoption mode. What is missing is (a) a CLI-level assertion pinning 'Eligible differing agents: 0' and per-item equality for the planner or adopter entry in the init parity test, so a false positive in the headline classification of the delivered command would go unnoticed, and (b) any invocation of the update command itself on Codex or Claude Code, where target paths, .toml rendering, and diff presentation differ. This is an evidence gap rather than an observed behavioral defect; my inspection of render_profile_agent and the shared resolve seams found no structural divergence between the producers and the update renderer for these paths.
- Potential solution: Extend test_update_check_accepts_reviewers_from_init with 'Eligible differing agents: 0' and equality lines for the onboarding entry, and parametrize at least one check/apply round trip of the CLI update tests over Codex and Claude Code projects (covering .toml targets and the missing-file diff label).

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 7165.916206002294
- Token usage: input: 2135; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.83; probabilities: aligned=0.9, inconsistent=0.02, insufficient=0.07, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.89; margin=0.79; probabilities: conflict=0.01, outside=0.1, unclear=0.0, within=0.89
  - reachability: choice=evidence_missing; dominant_probability=0.83; margin=0.68; probabilities: evidence_missing=0.83, reachable=0.15, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.93; margin=0.87; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.93, scope_expansion=0.06, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.88; probabilities: aligned=0.93, mismatch=0.05, missing=0.02, unclear=0.0

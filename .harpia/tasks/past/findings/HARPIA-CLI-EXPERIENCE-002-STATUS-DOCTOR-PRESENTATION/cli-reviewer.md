---
participant_id: cli-reviewer
task_id: HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 862a5cbbbebfdafd113b8129833ea451cce5884a3e025a69eb26b504251a4ae4
findings:
- id: cli-002-undecided-hint-width-coupling
  level: Informational
  position: 0
  summary: The undecided-decider hint phrase "run harpia systemone set" survives the status/doctor human output intact only at console widths 36-59 and >=71; at widths 30-35 and 60-70 both rendered rows split it. The default non-TTY width (80) is safe and no active consumer breaks; this records the verified bounds of the known out-of-whitelist coupling for the record.
  cause: 'Rich greedy word-wrap at console width splits the 89-character UNDECIDED_HINT across lines. The phrase renders in two rows: the "Decider hint" label row (diagnostics.py _render_global_config) and the "decider_undecided" finding row (presentation.render_findings). At width 80 the Findings row splits the phrase ("...run harpia systemone " / "set to configure it.") while the Decider hint row keeps it intact; at widths 60-70 (and 30-35) both rows split and the phrase is absent from stdout entirely.'
  impact: 'No machine-contract impact: --json is byte-identical and exit codes are unchanged, and the human path is explicitly not a stable machine interface (task Risk 1; operator-approved redesign). The only in-repository consumer, tests/test_cli_models.py::test_undecided_provider_is_reported_without_changes (out of whitelist), passes at the default width 80 because CliRunner output is non-TTY (width 80; COLUMNS is a shell variable not exported by default shells). Latent vector: if that out-of-whitelist test were run with COLUMNS exported to a breaking width, its phrase assertion would fail; no such environment was observed in the architect''s evidence (hard gate 2062 passed; supplemental coupling run 2 passed). On narrow real terminals the hint text merely wraps visually at word boundaries with no data loss; design.md and the acceptance criteria do not promise phrase integrity in human output.'
  potential_solution: 'No correction required for this task; the file freeze after the architect-owned suite forbids further application/test changes without a new full-suite run. If phrase stability is later judged desirable: (a) pin or normalize COLUMNS in the out-of-whitelist consumer test (test-only change requiring whitelist/review agreement), or (b) render the hint row with a no-wrap/soft_wrap console context - a presentation-standard change requiring review agreement per the card rules. Scripts requiring stable text should use --json, the documented machine path. No investigation is outstanding for this task.'
  references:
  - src/harpia/adapters/cli/commands/diagnostics.py:170-171
  - src/harpia/adapters/cli/commands/diagnostics.py:227-233
  - src/harpia/engine/use_cases/diagnostics.py:196-198
  - src/harpia/config/global_config.py:25-27
  - tests/test_cli_models.py:97-102
  - tests/test_cli_diagnostics.py:31-36
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 862a5cbbbebfdafd113b8129833ea451cce5884a3e025a69eb26b504251a4ae4

## Finding Informational — cli-002-undecided-hint-width-coupling

- Level: Informational
- Position: 0
- Summary: The undecided-decider hint phrase "run harpia systemone set" survives the status/doctor human output intact only at console widths 36-59 and >=71; at widths 30-35 and 60-70 both rendered rows split it. The default non-TTY width (80) is safe and no active consumer breaks; this records the verified bounds of the known out-of-whitelist coupling for the record.
- Cause: Rich greedy word-wrap at console width splits the 89-character UNDECIDED_HINT across lines. The phrase renders in two rows: the "Decider hint" label row (diagnostics.py _render_global_config) and the "decider_undecided" finding row (presentation.render_findings). At width 80 the Findings row splits the phrase ("...run harpia systemone " / "set to configure it.") while the Decider hint row keeps it intact; at widths 60-70 (and 30-35) both rows split and the phrase is absent from stdout entirely.
- Impact: No machine-contract impact: --json is byte-identical and exit codes are unchanged, and the human path is explicitly not a stable machine interface (task Risk 1; operator-approved redesign). The only in-repository consumer, tests/test_cli_models.py::test_undecided_provider_is_reported_without_changes (out of whitelist), passes at the default width 80 because CliRunner output is non-TTY (width 80; COLUMNS is a shell variable not exported by default shells). Latent vector: if that out-of-whitelist test were run with COLUMNS exported to a breaking width, its phrase assertion would fail; no such environment was observed in the architect's evidence (hard gate 2062 passed; supplemental coupling run 2 passed). On narrow real terminals the hint text merely wraps visually at word boundaries with no data loss; design.md and the acceptance criteria do not promise phrase integrity in human output.
- Evidence: Supplemental checks only (isolated workspace /tmp/opencode/HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION, gate_checks.py + width_sweep.py, real .venv/bin/harpia against the working tree, synthetic undecided-provider config, isolated HOME/XDG): width sweep with COLUMNS=30..100 on "harpia status" shows phrase BROKEN at widths 30-35 and 60-70 and INTACT at 36-59 and 71-100. Width-80 output: "Decider hint: System One selection is pending; run harpia systemone set to " (intact) versus "info decider_undecided: System One selection is pending; run harpia systemone " (Findings row splits "set" to the next line). Width-64 output: "Decider hint: System One selection is pending; run harpia " / "systemone set to configure it." - phrase absent from stdout, exit code still 0. Rich Console.file resolves sys.stdout lazily and width resolves COLUMNS -> terminal size -> 80 (rich 15.0.0 console.py), confirming the default-width safety. Architect-recorded evidence: hard gate 2062 passed and the supplemental coupling run (test_undecided_provider_is_reported_without_changes, test_help_documents_complete_lifecycle) 2 passed at width 80.
- References:
  - src/harpia/adapters/cli/commands/diagnostics.py:170-171
  - src/harpia/adapters/cli/commands/diagnostics.py:227-233
  - src/harpia/engine/use_cases/diagnostics.py:196-198
  - src/harpia/config/global_config.py:25-27
  - tests/test_cli_models.py:97-102
  - tests/test_cli_diagnostics.py:31-36
- Violated criterion: None - no acceptance criterion or approved rendering decision is violated. Recorded against the gate focus on output stability and the known out-of-whitelist consumer coupling (implementer report item (e)(1); task verification-log entry 2026-12-21: "verified not broken at console width 80").
- Detail: Verification performed by the cli-reviewer gate (relaunch of the cancelled 2026-12-22 launch). Scope: the uncommitted working-tree diff on trail/cli-experience-evolution (src/harpia/adapters/cli/commands/diagnostics.py, tests/test_cli_diagnostics.py, tests/test_diagnostics.py) against the signed task HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION.

  Everything else in the CLI-experience gate verified clean: (1) command surface unchanged - status/doctor signatures and docstrings byte-identical to HEAD (git show comparison), --directory/--json options unchanged, usage errors exit 2, help text documents the exit-code contract; (2) exit codes - status exits 0 for reported findings, doctor exits 1 on error-severity findings and 0 otherwise, dispatch failure exits 1 with "Unable to run diagnostics" on stderr and empty stdout, and --json does not alter any exit code (verified on real subprocesses and via CliRunner); (3) --json invariant - output byte-identical to json.dumps(engine payload) + newline for both commands, emitted through presentation.emit_json which is the same typer.echo(json.dumps(payload)) call as before; (4) FORCE_COLOR clamp - non-TTY pipes never styled with FORCE_COLOR=1 or FORCE_COLOR=0, NO_COLOR honored, pty TTY renders styled, pty + NO_COLOR renders attributes without color codes; (5) debug hint present only in doctor human output and absent from status human and both --json outputs; (6) determinism - repeated in-process and subprocess runs byte-identical for the same state, no timestamps or randomness in the renderer; (7) redaction preserved on the human path; (8) 312 lines within the 450-line budget; git diff --check clean; only the three whitelisted files changed, presentation.py and coordination_presenter.py untouched.

  This finding is the sole recorded observation: the width sensitivity of the undecided-hint phrase in human output. It is real and objectively evidenced but bounded: default width 80 is safe, the machine contract is untouched, the only affected test is out of whitelist and verified passing at width 80, and word-boundary wrapping on narrow terminals loses no information. It does not block the task. The new test file pins COLUMNS=80 in its own fixture (_deterministic_terminal_env), showing the implementer accounted for the width dependency; the out-of-whitelist consumer test does not pin COLUMNS, which is the residual latent vector noted in the impact field.
- Potential solution: No correction required for this task; the file freeze after the architect-owned suite forbids further application/test changes without a new full-suite run. If phrase stability is later judged desirable: (a) pin or normalize COLUMNS in the out-of-whitelist consumer test (test-only change requiring whitelist/review agreement), or (b) render the hint row with a no-wrap/soft_wrap console context - a presentation-standard change requiring review agreement per the card rules. Scripts requiring stable text should use --json, the documented machine path. No investigation is outstanding for this task.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_budget_exceeded
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

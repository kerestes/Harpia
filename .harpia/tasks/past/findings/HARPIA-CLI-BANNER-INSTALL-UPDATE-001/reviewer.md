---
participant_id: reviewer
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 09263b8ffafab229fa1716faa11918038aee48630950b2ca4064407fadf7c9b8
findings:
- id: remote-invocation-evidence-gap
  level: Low
  position: 0
  summary: Remote-invocation integration test proves banner reach only and cannot fail on crash regressions; remote activity remains undemonstrated.
  cause: tests/test_remote_installation.py:244-245 asserts only `result.returncode != 0` plus a banner substring, in a scenario (stdin=/dev/null, fake harness commands exiting 1) that fails at or before the installer authorization prompt, before any staging activity; the PTY is drained with a single 8192-byte read and the inherited host PATH is appended to the fake bin directory.
  impact: 'AC-3''s claim that remote bootstrap invocation of install apply ''reaches the same behavior'' is evidenced only up to the banner: OBJ-002 explicitly includes remote-invoked install apply for activity, and this test observes none. The oracle also accepts any failure mode, so a remote-path crash (unhandled traceback, exit 1) or a silent activity regression would pass; if the host environment lets the install proceed further, the unpinned expectation and single read become flaky or can deadlock on a full PTY buffer.'
  potential_solution: Pin the preserved failure contract in the remote scenario (assert exit status 1 and the 'Harpia installation failed' diagnostic rather than any nonzero exit), and/or feed the remote install a PTY-backed affirmative stdin so it proceeds past authorization and assert the stage activity lines over the remote path; replace the single 8192-byte read with incremental draining of the master until EOF, and pin PATH to the fake bin plus a minimal controlled environment so detection is deterministic.
  references:
  - tests/test_remote_installation.py:244
  - tests/test_remote_installation.py:245
  - tests/test_remote_installation.py:239
  - tests/test_remote_installation.py:206
  - src/harpia/install/installer.py:1129
  - .harpia/tasks/current.md:98
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
- id: activity-prompt-boundary-unenforced
  level: Low
  position: 1
  summary: The 'activity is stopped around prompts' invariant has no enforcement mechanism or test; it holds only by call-order coincidence.
  cause: TerminalProgress renders a spinner line every 2 seconds from the first stage() call until context exit (src/harpia/install/terminal_progress.py:53-65) with no pause/resume or stop-around-prompt seam, and its integration never consults the Prompt abstraction; safety today comes solely from the fact that the only prompt in install() (src/harpia/install/installer.py:1006) precedes the first staging progress call (src/harpia/install/staging.py:399), and updater.main contains no prompts.
  impact: 'No delivered flow currently obstructs a prompt, so AC-2''s observable behavior holds today. But the task decision ''Ensure activity is stopped around prompts'' is not implemented as a guarantee: any future prompt occurring while the spinner is active (for example onboarding or registration prompting during staging) would have spinner frames printed mid-prompt (prompt text goes to stderr at src/harpia/install/installer.py:1073 while the spinner writes stdout at terminal_progress.py:47-51), visibly corrupting the prompt line, and no test would catch it.'
  potential_solution: Add an explicit pause/resume (or stop-restart) seam on TerminalProgress and call it around Prompt operations, or gate rendering on a prompt-active flag set by the prompt wrapper; add a behavioral test that opens a prompt while a stage is active and asserts no spinner output is written until the prompt returns.
  references:
  - src/harpia/install/terminal_progress.py:53
  - src/harpia/install/terminal_progress.py:57
  - src/harpia/install/installer.py:1006
  - src/harpia/install/installer.py:1073
  - src/harpia/install/staging.py:399
  - .harpia/tasks/current.md:38
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: tty-parse-error-startup-log-dropped
  level: Informational
  position: 2
  summary: Gating the installer startup log on sys.stdout.isatty() drops 'Starting Harpia installer' entirely on the interactive invalid-arguments path.
  cause: installer.main emits the log before argument parsing only when stdout is not a TTY (src/harpia/install/installer.py:1117-1119); on a TTY it is emitted inside the try/with after parser.parse_args (src/harpia/install/installer.py:1126-1131), so argparse exits (missing required --apply/--repo-root, exit 2, or --help) happen before any emission.
  impact: On a TTY invocation with invalid arguments the stderr startup diagnostic no longer appears at all, where it previously always did. Non-TTY output and semantics are preserved as required, the message is stderr-side logging rather than user-facing stdout, and normal install.sh invocations always pass valid arguments, so impact is limited to a developer-facing edge path.
  potential_solution: Emit the startup record unconditionally before parsing and let the banner follow it, or accept the delta and note it in the context handoff; if the ordering promise matters, emit the banner before parsing and keep the log unconditional.
  references:
  - src/harpia/install/installer.py:1117
  - src/harpia/install/installer.py:1130
  - src/harpia/logging.py:185
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 09263b8ffafab229fa1716faa11918038aee48630950b2ca4064407fadf7c9b8

## Finding Low — remote-invocation-evidence-gap

- Level: Low
- Position: 0
- Summary: Remote-invocation integration test proves banner reach only and cannot fail on crash regressions; remote activity remains undemonstrated.
- Cause: tests/test_remote_installation.py:244-245 asserts only `result.returncode != 0` plus a banner substring, in a scenario (stdin=/dev/null, fake harness commands exiting 1) that fails at or before the installer authorization prompt, before any staging activity; the PTY is drained with a single 8192-byte read and the inherited host PATH is appended to the fake bin directory.
- Impact: AC-3's claim that remote bootstrap invocation of install apply 'reaches the same behavior' is evidenced only up to the banner: OBJ-002 explicitly includes remote-invoked install apply for activity, and this test observes none. The oracle also accepts any failure mode, so a remote-path crash (unhandled traceback, exit 1) or a silent activity regression would pass; if the host environment lets the install proceed further, the unpinned expectation and single read become flaky or can deadlock on a full PTY buffer.
- Evidence: Code walkthrough: remote-install.sh:199-217 runs `bash install.sh --apply </dev/null` when stdin is not a TTY and exits with the installer status; installer.main prints the banner at TerminalProgress.__enter__ (src/harpia/install/terminal_progress.py:34-42, src/harpia/install/installer.py:1129) before install() runs; install() prompts at src/harpia/install/installer.py:1006 before StagingLifecycle at :1028, and ConsolePrompt.confirm maps EOF to a decline (src/harpia/install/installer.py:1071-1078), producing the handled exit 1. Both that graceful failure and any crash after the banner satisfy the assertions at tests/test_remote_installation.py:244-245. The architect's own record states end-to-end remote activity is unverified (.harpia/tasks/current.md:98). Not executed as a new run; evidence is trace-based plus the recorded suite result.
- References:
  - tests/test_remote_installation.py:244
  - tests/test_remote_installation.py:245
  - tests/test_remote_installation.py:239
  - tests/test_remote_installation.py:206
  - src/harpia/install/installer.py:1129
  - .harpia/tasks/current.md:98
- Violated criterion: Acceptance criterion 5 (focused tests covering remote-invocation integration as behavioral evidence) and acceptance criterion 3 (remote bootstrap invocation of install apply reaches the same behavior): the delivered oracle cannot distinguish preserved failure semantics or activity behavior over the remote path from a crash or silent regression.
- Detail: The remote test is the only evidence for AC-3's remote clause and OBJ-002's explicit inclusion of remote-invoked install apply. It genuinely exercises the real remote-install.sh, the real install.sh, the real installer, and a real PTY, so it is not mock-bound, and its banner assertion would fail if the banner stopped appearing (both approved renderings are covered: the compact 'HARPIA' string and the large-artwork glyph '██╗  ██╗'). However, the scenario drives stdin from /dev/null with fake harness stubs that exit 1, so installation fails at or before the authorization prompt and never reaches StagingLifecycle, where the stage activity lives. The second assertion, `result.returncode != 0`, is one-sided: the documented graceful failure (handled InstallError, exit 1, 'Harpia installation failed' diagnostic) and an unhandled crash after the banner both satisfy it, and an improvement that made this scenario succeed would fail the test spuriously. Two further fragilities compound this: `os.read(master, 8192)` reads the PTY once after the child exits (truncating beyond 8KB and never draining incrementally, so a child producing more output than the PTY buffer before exit can block and hang the test), and run_remote appends the host's real PATH after the fake bin directory, so which detection branch is reached depends on the host's installed harnesses. The implementer and architect already disclosed that remote activity is not verified; this finding records that the delivered oracle would not detect a remote-path behavioral regression beyond banner presence, which is the concrete test-strength deviation.
- Potential solution: Pin the preserved failure contract in the remote scenario (assert exit status 1 and the 'Harpia installation failed' diagnostic rather than any nonzero exit), and/or feed the remote install a PTY-backed affirmative stdin so it proceeds past authorization and assert the stage activity lines over the remote path; replace the single 8192-byte read with incremental draining of the master until EOF, and pin PATH to the fake bin plus a minimal controlled environment so detection is deterministic.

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

## Finding Low — activity-prompt-boundary-unenforced

- Level: Low
- Position: 1
- Summary: The 'activity is stopped around prompts' invariant has no enforcement mechanism or test; it holds only by call-order coincidence.
- Cause: TerminalProgress renders a spinner line every 2 seconds from the first stage() call until context exit (src/harpia/install/terminal_progress.py:53-65) with no pause/resume or stop-around-prompt seam, and its integration never consults the Prompt abstraction; safety today comes solely from the fact that the only prompt in install() (src/harpia/install/installer.py:1006) precedes the first staging progress call (src/harpia/install/staging.py:399), and updater.main contains no prompts.
- Impact: No delivered flow currently obstructs a prompt, so AC-2's observable behavior holds today. But the task decision 'Ensure activity is stopped around prompts' is not implemented as a guarantee: any future prompt occurring while the spinner is active (for example onboarding or registration prompting during staging) would have spinner frames printed mid-prompt (prompt text goes to stderr at src/harpia/install/installer.py:1073 while the spinner writes stdout at terminal_progress.py:47-51), visibly corrupting the prompt line, and no test would catch it.
- Evidence: Trace-based: grep across src/harpia/install/staging.py, registration.py, finalization.py and continuation.py finds no prompt, input or confirm usage; install() (src/harpia/install/installer.py:959-1062) contains exactly one prompt, before StagingLifecycle at :1028; updater.main (src/harpia/install/updater.py:772-800) prompts nowhere. test_install_terminal_activity_starts_after_authorization (tests/test_install_lifecycle_stage1_stage2.py:200-238) asserts only that no stage output exists before authorization, not that activity pauses around a prompt. The helper was executed in-memory during review only to confirm its banner and threading behavior; no prompt-during-activity case exists to run.
- References:
  - src/harpia/install/terminal_progress.py:53
  - src/harpia/install/terminal_progress.py:57
  - src/harpia/install/installer.py:1006
  - src/harpia/install/installer.py:1073
  - src/harpia/install/staging.py:399
  - .harpia/tasks/current.md:38
- Violated criterion: Task decision scope ('Ensure activity is stopped around prompts and ends for success, failure and interruption; no background activity persists') in its prompt clause, and acceptance criterion 2 ('does not obstruct prompts') as an unenforced, untested invariant rather than an observed violation.
- Detail: The three lifecycle ends named in the decision are implemented and tested: __exit__ sets the stop event and joins the thread on success, failure and interruption (terminal_progress.py:67-75), the thread is daemonized, and tests assert thread cleanup and that rendering stops after exit. The prompt clause, by contrast, has no counterpart in the code: TerminalProgress exposes only stage() and context exit, and nothing in installer.main or updater.main coordinates activity with Prompt. I confirmed by full-method reading that no prompt can currently execute while the spinner thread is alive: install() prompts once for config authorization before StagingLifecycle begins emitting stage messages, and staging, registration, finalization and continuation contain no interactive calls; the updater has no prompts at all. The invariant therefore holds vacuously today, which is why this is recorded at Low rather than as an observed defect: it is a confirmed absence of the decision's required mechanism and of any test pinning the prompt/activity boundary, so the first prompt introduced inside the staging window will interleave spinner frames with the prompt line without any failing test.
- Potential solution: Add an explicit pause/resume (or stop-restart) seam on TerminalProgress and call it around Prompt operations, or gate rendering on a prompt-active flag set by the prompt wrapper; add a behavioral test that opens a prompt while a stage is active and asserts no spinner output is written until the prompt returns.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 3835.771072997886
- Token usage: input: 2236; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.63; margin=0.44; probabilities: evidence_missing=0.19, reachable=0.63, unclear=0.04, unreachable=0.14
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.9; probabilities: defensive_only=0.04, overengineering=0.0, proportionate=0.94, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0

## Finding Informational — tty-parse-error-startup-log-dropped

- Level: Informational
- Position: 2
- Summary: Gating the installer startup log on sys.stdout.isatty() drops 'Starting Harpia installer' entirely on the interactive invalid-arguments path.
- Cause: installer.main emits the log before argument parsing only when stdout is not a TTY (src/harpia/install/installer.py:1117-1119); on a TTY it is emitted inside the try/with after parser.parse_args (src/harpia/install/installer.py:1126-1131), so argparse exits (missing required --apply/--repo-root, exit 2, or --help) happen before any emission.
- Impact: On a TTY invocation with invalid arguments the stderr startup diagnostic no longer appears at all, where it previously always did. Non-TTY output and semantics are preserved as required, the message is stderr-side logging rather than user-facing stdout, and normal install.sh invocations always pass valid arguments, so impact is limited to a developer-facing edge path.
- Evidence: Diff of installer.py:1114-1131 versus the previous unconditional `configure_logging(file_logging=False).info("Starting Harpia installer")`; logging configures a stderr StreamHandler at INFO by default (src/harpia/logging.py:185-190), so the record is visible whenever emitted. Verified by reading the final file state; not exercised by a new run.
- References:
  - src/harpia/install/installer.py:1117
  - src/harpia/install/installer.py:1130
  - src/harpia/logging.py:185
- Violated criterion: OBJ-003 (preserve error diagnostics and lifecycle contracts) in its TTY edge: a previously unconditional startup diagnostic is now conditionally dropped on one interactive path; the non-TTY guarantee of acceptance criterion 3 is not affected.
- Detail: The banner work reordered the installer startup so the banner is the first interactive output; to keep the 'Starting Harpia installer' record from preceding it, emission was split by TTY status. Both branches emit exactly once when arguments parse, and the non-TTY branch is byte-identical to the old behavior at the same position, satisfying the explicit preservation clause. The one regression is the interactive parse-error/help path: SystemExit from argparse now precedes the TTY emission, so the record is lost there. This is cosmetic and outside the operator-visible contract the criteria name, hence Informational, but it is a real, confirmed delta on a previously unconditional diagnostic and is recorded for completeness rather than as a blocker.
- Potential solution: Emit the startup record unconditionally before parsing and let the banner follow it, or accept the delta and note it in the context handoff; if the ordering promise matters, emit the banner before parsing and keep the log unconditional.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 1945.6483449976076
- Token usage: input: 1862; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.74; margin=0.57; probabilities: aligned=0.74, inconsistent=0.08, insufficient=0.17, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.67; margin=0.4; probabilities: conflict=0.05, outside=0.27, unclear=0.01, within=0.67
  - reachability: choice=reachable; dominant_probability=0.61; margin=0.33; probabilities: evidence_missing=0.28, reachable=0.61, unclear=0.05, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.75; margin=0.55; probabilities: defensive_only=0.02, overengineering=0.02, proportionate=0.75, scope_expansion=0.2, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.64; margin=0.33; probabilities: aligned=0.64, mismatch=0.31, missing=0.03, unclear=0.02

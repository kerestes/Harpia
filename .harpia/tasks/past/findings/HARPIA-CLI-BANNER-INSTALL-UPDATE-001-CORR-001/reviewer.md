---
participant_id: reviewer
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 88221fc9387b1dd352da10330a44ad33df155151b3008a86eb6cc55c8eaa5c9e
findings:
- id: corr-remote-eof-coverage-removed
  level: Medium
  position: 0
  summary: The strengthened remote integration replaced the prior EOF-scenario real-installer test instead of retaining it as separate coverage; the remote EOF-decline path and the remote banner assertion are now untested.
  cause: tests/test_remote_installation.py now contains exactly one scenario driving the real install.sh over remote-install.sh (test_remote_real_install_apply_reaches_terminal_activity, line 207), which answers the authorization prompt affirmatively over a PTY; the origin-cycle test that supplied EOF on stdin and observed the decline/failure path (archived at .harpia/tasks/past/findings/HARPIA-CLI-BANNER-INSTALL-UPDATE-001/qa-regression-reviewer.md:12-19, tests/test_remote_installation.py:195,206,244 in the origin tree) was removed rather than retained or strengthened, and the run_remote stdout parameter added for it (tests/test_remote_installation.py:160) is now unused by any caller.
  impact: 'Acceptance criterion 3''s clause ''separate EOF coverage retained'' is not met for the real installer invoked through the remote bootstrap: a regression in the EOF-decline composition (bootstrap passing EOF to install.sh --apply and the installer declining with exit 1 and the ''Harpia installation failed'' diagnostic) would pass both the focused and the complete suites. The sole remote-path banner assertion also disappeared, so banner reachability over remote invocation is no longer directly observed.'
  potential_solution: Reinstate the EOF-stdin remote scenario as a separate test alongside the new affirmative one, with the strengthened oracle the accepted finding requested (assert exit status 1 and the 'Harpia installation failed' diagnostic instead of 'any nonzero'), incremental PTY draining and controlled PATH, and restore a banner assertion over the remote path; alternatively, if the architect rules that the retained stub-installer EOF tests satisfy 'separate EOF coverage retained', record that ruling in the task and amend the criterion wording so the evidence expectation is explicit.
  references:
  - tests/test_remote_installation.py:207
  - tests/test_remote_installation.py:160
  - tests/test_remote_installation.py:516
  - tests/test_remote_installation.py:537
  - .harpia/tasks/current.md:63
  - .harpia/tasks/past/findings/HARPIA-CLI-BANNER-INSTALL-UPDATE-001/reviewer-2.md:14
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
- id: corr-encoding-guard-partial
  level: Low
  position: 1
  summary: The strict-encoding guard covers only the banner write; stage/activity rendering and progress diagnostics write to the same strict stream unguarded and can still abort install or update with an uncaught UnicodeEncodeError.
  cause: TerminalProgress._render prints stage labels through a bare print() to the destination stream with no UnicodeEncodeError guard, and stage() executes that render synchronously in the caller thread (src/harpia/install/terminal_progress.py:52-59, :65-70); Installer._progress prints harness-detection diagnostics to stdout unguarded (src/harpia/install/installer.py:821-822) and those diagnostics embed _safe_diagnostic(str(exc)) text (src/harpia/install/harness_detection.py:69) which strips only control characters and preserves non-ASCII letters (src/harpia/adapters/harness/base.py:364); the entrypoint except tuples do not catch ValueError subclasses such as UnicodeEncodeError (src/harpia/install/installer.py:1142 catches InstallError/OSError/URLError; src/harpia/install/updater.py:796 catches UpdateError/OSError/AttributeError, and update_stable wraps its first progress call only in except OSError at src/harpia/install/updater.py:734).
  impact: On a strict non-Unicode TTY (for example PYTHONIOENCODING=ascii:strict), one non-ASCII diagnostic or future non-ASCII stage label raises UnicodeEncodeError inside the install or update flow and aborts it with an uncaught traceback, the same failure class CLI-BANNER-001 corrected for the banner. The path is latent today because the delivered stage labels are ASCII literals and the default fixtures produce ASCII diagnostics, so no delivered content demonstrates an abort.
  potential_solution: Route every presentation write through one guarded helper (try/except UnicodeEncodeError with the same ASCII fallback or safe omission used for the banner) or wrap TerminalProgress.stage/_render and Installer._progress in the guard, and extend the strict-ASCII entrypoint tests with a fixture that emits a non-ASCII detection diagnostic to pin the non-abort behavior.
  references:
  - src/harpia/install/terminal_progress.py:52
  - src/harpia/install/terminal_progress.py:65
  - src/harpia/install/installer.py:821
  - src/harpia/install/installer.py:1142
  - src/harpia/adapters/harness/base.py:364
  - src/harpia/install/harness_detection.py:69
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
- id: corr-remote-activity-termination-unasserted
  level: Low
  position: 2
  summary: The remote activity test reaches a real install stage but never asserts that activity terminates; termination is inferred only from process exit, so post-failure spinner output would go unnoticed.
  cause: test_remote_real_install_apply_reaches_terminal_activity asserts the reached stage label, the failure diagnostics and the exit status (tests/test_remote_installation.py:291-296) but contains no check that activity output stops at or before the failure; the accepted remote-activity finding asked the strengthened fixture to 'assert banner/stage output plus no continuing activity after a failure or interrupt' (.harpia/tasks/past/findings/HARPIA-CLI-BANNER-INSTALL-UPDATE-001/reviewer-2.md:14).
  impact: A wiring regression in which the activity renderer keeps emitting spinner frames after the failure diagnostic (for example TerminalProgress.__exit__ no longer stopping the thread before the error is printed) would pass the remote test and the full suites; acceptance criterion 3's 'checks its termination' clause and the scope's 'observe ... termination' wording are evidenced only by the process exiting with status 1.
  potential_solution: Add a bounded post-failure assertion to the remote test that no activity frames appear after the 'Harpia installation failed' diagnostic (for example, the last spinner frame index precedes the failure line index in the drained output), mirroring the no-post-shutdown-output check the local activity test already performs.
  references:
  - tests/test_remote_installation.py:291
  - tests/test_remote_installation.py:295
  - .harpia/tasks/current.md:63
  - .harpia/tasks/past/findings/HARPIA-CLI-BANNER-INSTALL-UPDATE-001/reviewer-2.md:14
  - tests/test_install_terminal_progress.py:76
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 88221fc9387b1dd352da10330a44ad33df155151b3008a86eb6cc55c8eaa5c9e

## Finding Medium — corr-remote-eof-coverage-removed

- Level: Medium
- Position: 0
- Summary: The strengthened remote integration replaced the prior EOF-scenario real-installer test instead of retaining it as separate coverage; the remote EOF-decline path and the remote banner assertion are now untested.
- Cause: tests/test_remote_installation.py now contains exactly one scenario driving the real install.sh over remote-install.sh (test_remote_real_install_apply_reaches_terminal_activity, line 207), which answers the authorization prompt affirmatively over a PTY; the origin-cycle test that supplied EOF on stdin and observed the decline/failure path (archived at .harpia/tasks/past/findings/HARPIA-CLI-BANNER-INSTALL-UPDATE-001/qa-regression-reviewer.md:12-19, tests/test_remote_installation.py:195,206,244 in the origin tree) was removed rather than retained or strengthened, and the run_remote stdout parameter added for it (tests/test_remote_installation.py:160) is now unused by any caller.
- Impact: Acceptance criterion 3's clause 'separate EOF coverage retained' is not met for the real installer invoked through the remote bootstrap: a regression in the EOF-decline composition (bootstrap passing EOF to install.sh --apply and the installer declining with exit 1 and the 'Harpia installation failed' diagnostic) would pass both the focused and the complete suites. The sole remote-path banner assertion also disappeared, so banner reachability over remote invocation is no longer directly observed.
- Evidence: Test inventory comparison: the current test file's 20 tests versus HEAD's 19 differ only by test_remote_real_install_apply_reaches_terminal_activity (git diff --numstat tests/test_remote_installation.py shows 97 insertions, 1 deletion; the deleted origin test is invisible in the working-tree diff because all origin-cycle banner work is uncommitted). Grep for the real artifact construction (shutil.copy(ROOT/'install.sh'), tests/test_remote_installation.py:210-213) matches only the new affirmative-authorization test, whose assertions (lines 291-296) check answered prompt, returncode 1, stage label, failure diagnostic, and absence of a managed install but no EOF-decline case and no banner substring. The two retained EOF tests (tests/test_remote_installation.py:516, :537) drive stub install bodies and never the real installer. Layered coverage that survives is unit/installer-level only (tests/test_install_real.py:483, :504: ConsolePrompt EOF decline and installer 'not authorized' at EOF). The accepted finding solutions asked for retention and strengthening, not replacement: 'Keep the existing EOF/noninteractive test separately' (.harpia/tasks/past/findings/HARPIA-CLI-BANNER-INSTALL-UPDATE-001/reviewer-2.md:14) and 'assert exit status 1 and the "Harpia installation failed" diagnostic rather than any nonzero exit' (reviewer.md:14). Not executed as a new run; evidence is inventory and trace based plus the architect's recorded suite result.
- References:
  - tests/test_remote_installation.py:207
  - tests/test_remote_installation.py:160
  - tests/test_remote_installation.py:516
  - tests/test_remote_installation.py:537
  - .harpia/tasks/current.md:63
  - .harpia/tasks/past/findings/HARPIA-CLI-BANNER-INSTALL-UPDATE-001/reviewer-2.md:14
- Violated criterion: Acceptance criterion 3 ('...separate EOF coverage retained', .harpia/tasks/current.md:63) and the Included/excluded clause 'preserving separate EOF behavior; assert meaningful success/failure outcome and diagnostics instead of any nonzero outcome' (.harpia/tasks/current.md:48): the separate EOF scenario was removed with its weak oracle instead of being retained and strengthened.
- Detail: The new remote test is a genuine improvement over the superseded scenario: it uses a PTY for stdin and stdout, drives the authorization prompt affirmatively after seeing '[y/N]', reaches the real staging stage 'Creating managed virtual environment' through a sitecustomize-injected venv failure, drains the PTY incrementally under a bounded deadline, asserts the exact exit status 1 and both diagnostics ('synthetic venv failure', 'Harpia installation failed'), and proves no managed installation landed under the isolated XDG data home. That satisfies most of the strengthened-remote clause of the corrective scope. What it does not do is keep the other half of the required evidence. The corrective instructions pair the new affirmative-authorized scenario with 'preserving separate EOF behavior' and with replacing 'any nonzero outcome' by a meaningful oracle; the only test carrying the 'any nonzero outcome' oracle was the origin's EOF scenario, and the working tree shows that scenario deleted rather than fixed. Two readings of 'separate EOF coverage retained' exist: that it refers to the pre-existing stub-installer EOF tests (which are indeed untouched), or that it refers to the existing EOF/noninteractive test the accepted findings explicitly said to keep. Under the first reading the clause is satisfied trivially; under the second, endorsed by reviewer-2's accepted solution wording and by the 'instead of any nonzero outcome' phrase that maps exactly onto the deleted test's assertion at the origin-tree line 244, the delivered change drops required evidence. The concrete gap under either reading is the composition: no test exercises remote-install.sh handing EOF to the real install.sh --apply and observing the installer's graceful decline (exit 1 plus the 'Harpia installation failed' diagnostic) through that path; the pre-existing composition tests use stub install bodies and the installer-level tests never leave the process. Additionally the deleted test was the only one asserting banner output over the remote path; the replacement asserts stage labels but not the banner, so a silent remote banner regression (banner dropped while stage rendering works) is no longer observed anywhere. I could not recover the deleted test's exact name or body because it existed only in the uncommitted origin-cycle working tree and in the archived review excerpts cited above; that reconstruction limit is stated rather than hidden.
- Potential solution: Reinstate the EOF-stdin remote scenario as a separate test alongside the new affirmative one, with the strengthened oracle the accepted finding requested (assert exit status 1 and the 'Harpia installation failed' diagnostic instead of 'any nonzero'), incremental PTY draining and controlled PATH, and restore a banner assertion over the remote path; alternatively, if the architect rules that the retained stub-installer EOF tests satisfy 'separate EOF coverage retained', record that ruling in the task and amend the criterion wording so the evidence expectation is explicit.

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

## Finding Low — corr-encoding-guard-partial

- Level: Low
- Position: 1
- Summary: The strict-encoding guard covers only the banner write; stage/activity rendering and progress diagnostics write to the same strict stream unguarded and can still abort install or update with an uncaught UnicodeEncodeError.
- Cause: TerminalProgress._render prints stage labels through a bare print() to the destination stream with no UnicodeEncodeError guard, and stage() executes that render synchronously in the caller thread (src/harpia/install/terminal_progress.py:52-59, :65-70); Installer._progress prints harness-detection diagnostics to stdout unguarded (src/harpia/install/installer.py:821-822) and those diagnostics embed _safe_diagnostic(str(exc)) text (src/harpia/install/harness_detection.py:69) which strips only control characters and preserves non-ASCII letters (src/harpia/adapters/harness/base.py:364); the entrypoint except tuples do not catch ValueError subclasses such as UnicodeEncodeError (src/harpia/install/installer.py:1142 catches InstallError/OSError/URLError; src/harpia/install/updater.py:796 catches UpdateError/OSError/AttributeError, and update_stable wraps its first progress call only in except OSError at src/harpia/install/updater.py:734).
- Impact: On a strict non-Unicode TTY (for example PYTHONIOENCODING=ascii:strict), one non-ASCII diagnostic or future non-ASCII stage label raises UnicodeEncodeError inside the install or update flow and aborts it with an uncaught traceback, the same failure class CLI-BANNER-001 corrected for the banner. The path is latent today because the delivered stage labels are ASCII literals and the default fixtures produce ASCII diagnostics, so no delivered content demonstrates an abort.
- Evidence: Supplemental isolated check (script at /tmp/opencode/HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001/supplemental_terminal_progress.py, run outside any repository suite on synthetic streams only): the banner write to a strict-ASCII TTY-claiming TextIOWrapper fell back to the ASCII '------ HARPIA ------' without exception for both wide and narrow widths, UTF-8 TTYs kept the approved artwork, non-TTY streams produced zero output, but progress.stage('Cafe') on the same strict-ASCII stream raised UnicodeEncodeError ("'ascii' codec can't encode character '\xe9' ...") from the synchronous render in the caller thread. The strict-ASCII entrypoint regressions (tests/test_install_lifecycle_stage1_stage2.py test_install_apply_survives_ascii_terminal, tests/test_install_update.py test_update_survives_ascii_terminal) exercise only ASCII stage and diagnostic content, so they cannot reach this path.
- References:
  - src/harpia/install/terminal_progress.py:52
  - src/harpia/install/terminal_progress.py:65
  - src/harpia/install/installer.py:821
  - src/harpia/install/installer.py:1142
  - src/harpia/adapters/harness/base.py:364
  - src/harpia/install/harness_detection.py:69
- Violated criterion: Included/excluded clause 'without adding dependencies or allowing presentation encoding errors to abort install/update' (.harpia/tasks/current.md:46), held only for banner content, and acceptance criterion 1's unconditional 'strict ASCII or incompatible TTY streams do not raise an encoding exception or prevent install apply or update' (.harpia/tasks/current.md:61) on non-banner presentation content.
- Detail: The delivered fallback is correct for what it guards: __enter__ attempts the approved artwork, catches UnicodeEncodeError, writes the readable ASCII '------ HARPIA ------', and on a second failure omits silently, and the supplemental check confirms all of that for wide, narrow and non-TTY cases. The guard's boundary, however, is the banner write alone. Everything else the flow writes to the same strict stream is unguarded: the spinner frames and stage labels via _render (called synchronously from stage() in the main flow when StagingLifecycle reports progress, and from the daemon thread periodically), and the 'Harpia: ...' diagnostic echoes via Installer._progress. The synchronous path is the dangerous one because its exception lands in the caller: a UnicodeEncodeError raised from progress.stage(...) propagates through StagingLifecycle into Installer.install and out of main's except tuple (installer.py:1142 does not catch ValueError), terminating the run with a traceback instead of continuing or failing controlled, which is precisely the CLI-BANNER-001 abort mode the corrective scope says to prevent ('presentation encoding errors' are named generally, not only banner ones). The supported trigger is dynamic content rather than the ASCII literals the corrective added tests for: detection diagnostics are built from str(exc) of compatibility errors (harness_detection.py:69) and _safe_diagnostic only replaces Unicode category C characters (base.py:364), so an OSError or subprocess message containing a non-ASCII path or vendor text survives onto the strict stream. On the updater side the same stage rendering feeds _update_source, whose BaseException handler would convert the error into a controlled UpdateError during update(), but update_stable's first progress call sits outside that handler and the outer main except (updater.py:796) also misses ValueError, leaving a raw crash there. This is recorded as a risk with a supported path, not a demonstrated defect: no delivered stage label or fixture produces non-ASCII content today, and the architect's suite passes on that content.
- Potential solution: Route every presentation write through one guarded helper (try/except UnicodeEncodeError with the same ASCII fallback or safe omission used for the banner) or wrap TerminalProgress.stage/_render and Installer._progress in the guard, and extend the strict-ASCII entrypoint tests with a fixture that emits a non-ASCII detection diagnostic to pin the non-abort behavior.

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

## Finding Low — corr-remote-activity-termination-unasserted

- Level: Low
- Position: 2
- Summary: The remote activity test reaches a real install stage but never asserts that activity terminates; termination is inferred only from process exit, so post-failure spinner output would go unnoticed.
- Cause: test_remote_real_install_apply_reaches_terminal_activity asserts the reached stage label, the failure diagnostics and the exit status (tests/test_remote_installation.py:291-296) but contains no check that activity output stops at or before the failure; the accepted remote-activity finding asked the strengthened fixture to 'assert banner/stage output plus no continuing activity after a failure or interrupt' (.harpia/tasks/past/findings/HARPIA-CLI-BANNER-INSTALL-UPDATE-001/reviewer-2.md:14).
- Impact: A wiring regression in which the activity renderer keeps emitting spinner frames after the failure diagnostic (for example TerminalProgress.__exit__ no longer stopping the thread before the error is printed) would pass the remote test and the full suites; acceptance criterion 3's 'checks its termination' clause and the scope's 'observe ... termination' wording are evidenced only by the process exiting with status 1.
- Evidence: The assertion block at tests/test_remote_installation.py:291-296 checks answered prompt, returncode 1, 'Creating managed virtual environment', 'synthetic venv failure', 'Harpia installation failed' and absence of a managed install; nothing asserts ordering between the last spinner frame and the failure diagnostic or absence of output after it. The local counterparts do make that class of check (tests/test_install_terminal_progress.py:76 asserts no post-shutdown output; tests/test_install_lifecycle_stage1_stage2.py interrupt test asserts the activity thread is gone), but the remote route has no equivalent. Because the scenario runs a subprocess, activity cannot outlive the process, which bounds the impact; the observable ordering regression above is what the missing assertion would catch. Trace-based; not executed as a new run.
- References:
  - tests/test_remote_installation.py:291
  - tests/test_remote_installation.py:295
  - .harpia/tasks/current.md:63
  - .harpia/tasks/past/findings/HARPIA-CLI-BANNER-INSTALL-UPDATE-001/reviewer-2.md:14
  - tests/test_install_terminal_progress.py:76
- Violated criterion: Acceptance criterion 3's clause 'checks its termination' (.harpia/tasks/current.md:63) and the Included/excluded clause 'observe actual install stage activity and termination' (.harpia/tasks/current.md:48), observed only via process exit rather than an output-level termination check.
- Detail: The remote test is otherwise the strongest behavioral evidence in the delivery: it exercises the real remote-install.sh, the extracted real install.sh and installer, a real PTY pair, affirmative authorization, and a genuine staging stage reached under a synthetic venv failure, all bounded by a fifteen-second deadline with select-based draining and a kill-group fallback. The one oracle the accepted findings explicitly requested for the failure side is missing: after 'Harpia installation failed' is printed, the test never verifies that no further activity frames appear. A minimal check would assert that the tail of the captured output after the failure diagnostic contains no spinner frames (the frames are the distinct '| ', '/ ', '- ' prefixes from terminal_progress.py:55), or equivalently that the last activity line precedes the failure diagnostic. Without it, a regression where the spinner thread emits one or more frames between the failure print and process exit — the exact symptom of __exit__ no longer joining the renderer before the except handler prints — satisfies every current assertion. The parallel assertion style already exists in the local test (tests/test_install_terminal_progress.py:72-76), so this is a small, local oracle addition rather than new infrastructure.
- Potential solution: Add a bounded post-failure assertion to the remote test that no activity frames appear after the 'Harpia installation failed' diagnostic (for example, the last spinner frame index precedes the failure line index in the drained output), mirroring the no-post-shutdown-output check the local activity test already performs.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 2835.1185640058247
- Token usage: input: 2255; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.86; margin=0.76; probabilities: aligned=0.86, inconsistent=0.03, insufficient=0.1, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.59; probabilities: evidence_missing=0.16, reachable=0.75, unclear=0.03, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.99, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

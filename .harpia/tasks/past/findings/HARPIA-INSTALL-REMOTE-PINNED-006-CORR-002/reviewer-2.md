---
participant_id: reviewer-2
task_id: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 8905e0b82f2a9161249699cd09c719b323d85f99ecdf2a1867df7eb1d31dd635
findings:
- id: r22-001
  level: High
  position: 0
  summary: 'Archive-safety test oracle is vacuous: symlink/hardlink fixtures contain no members and escape assertions probe paths an escape can never reach.'
  cause: '_unsafe_artifact calls archive.addfile only in its else branch, so the symlink and hardlink cases build completely empty tarballs (probe A: members=[]). The failure oracle accepts the post-extraction phrase ''unexpected layout'', and the escape assertions check tmp_path/outside.txt and tmp_path/source/outside.txt while a traversal member extracted from $tmp_dir/extracted can only land at $tmp_dir/outside.txt, which the test never pins or inspects and cleanup deletes regardless.'
  impact: The acceptance criterion requiring proof that traversal, absolute, symlink and hardlink members are rejected before extraction and cannot escape the extraction root is not met for any of the four member kinds in a discriminating way; a regression that removes the extraction guard in remote-install.sh still passes the test for three of four kinds, reviving the exact gap recorded as accepted finding r2c-003.
  potential_solution: Add the link members to the archive (call archive.addfile for the symlink/hardlink branches), pin TMPDIR to a test-controlled directory and assert on the real escape target (the parent of the extraction root) and on the extraction root's post-run contents, and require the guard's own rejection text ('unsafe') rather than accepting 'unexpected layout', or assert ordering explicitly (for example an extractor stub or layout that proves no member was written when rejection fires).
  references:
  - tests/test_remote_installation.py:211
  - tests/test_remote_installation.py:219
  - tests/test_remote_installation.py:224
  - tests/test_remote_installation.py:243
  - tests/test_remote_installation.py:247
  - remote-install.sh:180
  - remote-install.sh:184
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: r22-002
  level: Medium
  position: 1
  summary: 'Installer-signal forwarding and reaping are not proven: mutants that drop the kill or drop both kill and wait pass the forwarding test verbatim.'
  cause: test_remote_install_forwards_termination_and_cleans_up observes only the bootstrap's exit code, one stderr phrase and post-run temp cleanup. Its fake installer sleeps 1 second while communicate allows 5, so a forward_signal that never signals or never waits the child still exits 143 from the trap's case statement, still prints the no-terminal diagnostic, and still cleans up after the orphan exits on its own; the child's death cause and timing are never observed.
  impact: The acceptance criterion for signals during installer execution has three claims (forwarded, child reaped, cleanup does not race a live child); two of them would remain unproven even if the forwarding code regressed to a bare exit, so the criterion's evidence would pass with the behavior wrong.
  potential_solution: Make the fake installer observable on termination (write a marker from its TERM trap or exit with a distinctive status) and assert that marker, or give it a natural lifetime well beyond the communicate timeout (for example sleep 30 with timeout 5) so the run can only complete if the child was actually signalled and reaped; optionally assert the bootstrap exits before the child's natural end.
  references:
  - tests/test_remote_installation.py:419
  - tests/test_remote_installation.py:425
  - tests/test_remote_installation.py:478
  - tests/test_remote_installation.py:479
  - tests/test_remote_installation.py:480
  - remote-install.sh:14
  - remote-install.sh:16
  - remote-install.sh:17
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: r22-003
  level: Medium
  position: 2
  summary: Metadata-validation rejections emit an empty failure reason, and the failure-reason oracle covers only the malformed-JSON branch.
  cause: 'The release metadata parser raises bare ValueError with no message in every validation branch (bad tag shape, draft, prerelease, non-list assets, non-dict asset, non-string name/url, duplicate asset name, unexpected asset set, non-https URL), and the shell diagnostic interpolates str(error), which is the empty string for ValueError(), producing ''Release metadata is missing, malformed, or not a stable release: '' with nothing after the colon.'
  impact: For every validation rejection the user-visible diagnostic loses the underlying failure reason, so duplicate assets, a draft release, and a bad tag shape are indistinguishable; the acceptance criterion requiring diagnostics surfaced without losing the underlying failure reason is met only for JSON syntax errors.
  potential_solution: Give each raise ValueError a short reason string (for example ValueError('duplicate asset name') or ValueError('unexpected asset set')) or replace the bare raises with a named error carrying a reason, and extend the diagnostic test to a validation rejection (duplicate asset or draft release) asserting the specific reason appears alongside the bounded framing.
  references:
  - remote-install.sh:62
  - remote-install.sh:65
  - remote-install.sh:70
  - remote-install.sh:76
  - remote-install.sh:79
  - remote-install.sh:88
  - tests/test_remote_installation.py:281
  - tests/test_remote_installation.py:297
  - tests/test_remote_installation.py:208
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: r22-004
  level: Low
  position: 3
  summary: 'Workflow test does not verify the strict stable-tag check: deleting the regex validation from release.yml leaves the assertion set passing.'
  cause: The workflow test asserts only the presence of substrings 'RELEASE_TAG' and 'v$version' and the ancestry command inside the validation step; nothing pins the strict vMAJOR.MINOR.PATCH regex or its rejection message, so the strict-tag half of the workflow acceptance criterion has no oracle.
  impact: A regression that loosens or removes the strict-tag validation in the release workflow passes the focused suite, so the workflow consistency evidence does not cover one of the three behaviors the criterion names (artifact naming and ancestry are covered).
  potential_solution: Assert the strict-tag pattern or its rejection message is present in the parsed validation script (for example checking for the regex fragment or the 'strict vMAJOR.MINOR.PATCH' error text), or extract and execute the validation script against synthetic RELEASE_TAG values and assert rejections for v1.2, v01.2.3 and v1.2.3-rc1.
  references:
  - .github/workflows/release.yml:23
  - .github/workflows/release.yml:24
  - tests/test_remote_installation.py:502
  - tests/test_remote_installation.py:503
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: r22-005
  level: Low
  position: 4
  summary: Signal-abort coverage exercises only the download phase; the parse and extraction phases named by the criterion have no signal oracle.
  cause: test_remote_install_signal_before_installer_aborts_without_invocation signals the bootstrap only while the stubbed curl download is running (its fake curl blocks for 10 seconds); no test signals the metadata-parser or archive-extraction windows, which use different pid juggling (parser_pid/extract_pid routed through active_pid) than the download path.
  impact: The acceptance criterion covers signals during download, parse and extraction; a defect in the trap bookkeeping of the parser or extraction windows (for example a cleared active_pid leaking a live python child) would pass the focused suite unobserved.
  potential_solution: 'Add focused variants of the pre-install signal test that inject a stall in the parser or extraction step (for example a release.json large enough or a stub that sleeps via a wrapper) and assert the same outcomes: nonzero exit, no installer invocation and empty temp dir.'
  references:
  - tests/test_remote_installation.py:372
  - tests/test_remote_installation.py:397
  - remote-install.sh:45
  - remote-install.sh:94
  - remote-install.sh:171
  - remote-install.sh:188
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: r22-006
  level: Low
  position: 5
  summary: No-terminal tests depend on pytest fd-capture redirecting stdin instead of pinning it; under pytest -s in an interactive runner three tests fail or hang.
  cause: run_remote passes stdin=None (inherit) to subprocess.run and the no-terminal, prompt-EOF and forwarding tests rely on the script seeing a non-tty on fd 0; this holds only because pytest's default fd capture replaces fd 0 with a temp file. The pty test pins stdin explicitly, but the non-tty counterparts do not pass subprocess.DEVNULL.
  impact: 'The terminal-dependent tests are hermetic for the recorded default command, but the hermeticity is an implicit side effect of the capture mode: under pytest -s or --capture=no in a terminal the script takes the TTY branch, so test_remote_install_reports_no_terminal_and_passes_eof and the forwarding test fail their assertions and test_remote_install_prompt_receives_real_eof_without_installer_invocation can block on a real terminal read.'
  potential_solution: Pass stdin=subprocess.DEVNULL (or an explicit pipe at EOF) in the no-terminal, prompt-EOF and forwarding tests, keeping the pty test as the explicit TTY-branch oracle; this makes the hermeticity independent of capture mode.
  references:
  - tests/test_remote_installation.py:39
  - tests/test_remote_installation.py:85
  - tests/test_remote_installation.py:301
  - tests/test_remote_installation.py:322
  - tests/test_remote_installation.py:481
  - remote-install.sh:200
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 8905e0b82f2a9161249699cd09c719b323d85f99ecdf2a1867df7eb1d31dd635

## Finding High — r22-001

- Level: High
- Position: 0
- Summary: Archive-safety test oracle is vacuous: symlink/hardlink fixtures contain no members and escape assertions probe paths an escape can never reach.
- Cause: _unsafe_artifact calls archive.addfile only in its else branch, so the symlink and hardlink cases build completely empty tarballs (probe A: members=[]). The failure oracle accepts the post-extraction phrase 'unexpected layout', and the escape assertions check tmp_path/outside.txt and tmp_path/source/outside.txt while a traversal member extracted from $tmp_dir/extracted can only land at $tmp_dir/outside.txt, which the test never pins or inspects and cleanup deletes regardless.
- Impact: The acceptance criterion requiring proof that traversal, absolute, symlink and hardlink members are rejected before extraction and cannot escape the extraction root is not met for any of the four member kinds in a discriminating way; a regression that removes the extraction guard in remote-install.sh still passes the test for three of four kinds, reviving the exact gap recorded as accepted finding r2c-003.
- Evidence: Supplemental probe /tmp/opencode/HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002/reviewer-2/probe_a_fixtures.py shows symlink/hardlink fixture tars have zero members. probe_d_archive.py runs the test's fixtures and assertions against a mutant of remote-install.sh with the guard at lines 180-185 deleted: absolute, symlink and hardlink cases still pass every assertion; the traversal case fails only because the venv Python 3.14.7 tarfile default filter rejects '..' members itself, so even that discriminator is an accident of interpreter version (on Python 3.11-3.13 unfiltered extractall would extract the member and the accepted 'unexpected layout' phrase would let the mutant pass).
- References:
  - tests/test_remote_installation.py:211
  - tests/test_remote_installation.py:219
  - tests/test_remote_installation.py:224
  - tests/test_remote_installation.py:243
  - tests/test_remote_installation.py:247
  - remote-install.sh:180
  - remote-install.sh:184
- Violated criterion: .harpia/tasks/current.md:107 - 'Archive tests prove traversal, absolute, symlink, and hardlink members are rejected before extraction and cannot create paths outside the extraction root.'
- Detail: The corrective was scoped to strengthen the archive-safety oracle (accepted finding r2c-003: tests accept post-extraction layout failure and do not prove no escape). The delivered test still accepts 'unexpected layout' as satisfying the failure condition (tests/test_remote_installation.py:243-246), which is a post-extraction observation, not evidence of rejection before extraction. The symlink and hardlink iterations never exercise the member-type rejection because the fixture builder configures the TarInfo but adds it to the archive only in the non-link branch, leaving empty archives whose only failure is the later layout check. The 'cannot escape' claim has no effective oracle: the asserted paths are under the pytest tmp_path while extraction happens inside a fresh mktemp -d directory under the default TMPDIR, so an escaped ../outside.txt would land in a directory the test neither pins nor examines and that the EXIT cleanup removes before inspection. A mutant with the entire guard deleted passes 3 of 4 fixture kinds against the test's exact assertions (probe D). The extraction guard in remote-install.sh itself (realpath plus commonpath containment and islnk/issym rejection before extractall) is sound; the finding is that the promised proof does not exist.
- Potential solution: Add the link members to the archive (call archive.addfile for the symlink/hardlink branches), pin TMPDIR to a test-controlled directory and assert on the real escape target (the parent of the extraction root) and on the extraction root's post-run contents, and require the guard's own rejection text ('unsafe') rather than accepting 'unexpected layout', or assert ordering explicitly (for example an extractor stub or layout that proves no member was written when rejection fires).

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 200.2972830014187
- Token usage: input: 2335; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=unreachable; dominant_probability=0.57; margin=0.36; probabilities: evidence_missing=0.19, reachable=0.21, unclear=0.03, unreachable=0.57
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.92; margin=0.86; probabilities: aligned=0.92, mismatch=0.06, missing=0.02, unclear=0.0

## Finding Medium — r22-002

- Level: Medium
- Position: 1
- Summary: Installer-signal forwarding and reaping are not proven: mutants that drop the kill or drop both kill and wait pass the forwarding test verbatim.
- Cause: test_remote_install_forwards_termination_and_cleans_up observes only the bootstrap's exit code, one stderr phrase and post-run temp cleanup. Its fake installer sleeps 1 second while communicate allows 5, so a forward_signal that never signals or never waits the child still exits 143 from the trap's case statement, still prints the no-terminal diagnostic, and still cleans up after the orphan exits on its own; the child's death cause and timing are never observed.
- Impact: The acceptance criterion for signals during installer execution has three claims (forwarded, child reaped, cleanup does not race a live child); two of them would remain unproven even if the forwarding code regressed to a bare exit, so the criterion's evidence would pass with the behavior wrong.
- Evidence: Supplemental probe /tmp/opencode/HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002/reviewer-2/probe_b_forward.py replays the test scenario verbatim against remote-install.sh and against two mutants of forward_signal (kill removed; kill and wait removed). All three satisfy every assertion of the repository test (rc!=0, 'no terminal' in stderr, temp dir empty). By contrast probe_b2_preinstall.py shows the pre-install signal test does discriminate: both mutants fail it via its 10-second fake-curl sleep against communicate(timeout=5).
- References:
  - tests/test_remote_installation.py:419
  - tests/test_remote_installation.py:425
  - tests/test_remote_installation.py:478
  - tests/test_remote_installation.py:479
  - tests/test_remote_installation.py:480
  - remote-install.sh:14
  - remote-install.sh:16
  - remote-install.sh:17
- Violated criterion: .harpia/tasks/current.md:105 - 'Signals during installer execution are forwarded, the child is reaped, and cleanup does not race a live child.'
- Detail: The forwarding implementation in remote-install.sh looks correct (kill the active child with the received signal, wait for it, then exit through the cleanup trap), and the pre-install test in the same file is a sound oracle. The installer-execution test, however, cannot distinguish the correct implementation from a trap that merely exits: with the child's natural lifetime (1s) far below the observation timeout (5s), the orphaned child holds the captured pipes just long enough for communicate to return normally, the parent's status is 143 in both worlds, and cleanup happens after the child has gone in both worlds. Removing the kill and wait lines from forward_signal therefore leaves the suite green, meaning the specific promises of forwarding and reaping have no oracle at all.
- Potential solution: Make the fake installer observable on termination (write a marker from its TERM trap or exit with a distinctive status) and assert that marker, or give it a natural lifetime well beyond the communicate timeout (for example sleep 30 with timeout 5) so the run can only complete if the child was actually signalled and reaped; optionally assert the bootstrap exits before the child's natural end.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 189.58568800007924
- Token usage: input: 2018; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=evidence_missing; dominant_probability=0.42; margin=0.12; probabilities: evidence_missing=0.42, reachable=0.25, unclear=0.03, unreachable=0.3
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Medium — r22-003

- Level: Medium
- Position: 2
- Summary: Metadata-validation rejections emit an empty failure reason, and the failure-reason oracle covers only the malformed-JSON branch.
- Cause: The release metadata parser raises bare ValueError with no message in every validation branch (bad tag shape, draft, prerelease, non-list assets, non-dict asset, non-string name/url, duplicate asset name, unexpected asset set, non-https URL), and the shell diagnostic interpolates str(error), which is the empty string for ValueError(), producing 'Release metadata is missing, malformed, or not a stable release: ' with nothing after the colon.
- Impact: For every validation rejection the user-visible diagnostic loses the underlying failure reason, so duplicate assets, a draft release, and a bad tag shape are indistinguishable; the acceptance criterion requiring diagnostics surfaced without losing the underlying failure reason is met only for JSON syntax errors.
- Evidence: Supplemental probe /tmp/opencode/HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002/reviewer-2/probe_e_diagnostics.py captures stderr for the duplicate-asset and draft-release cases: both print '...not a stable release: ' followed by a newline with an empty reason. The only failure-reason assertion in the suite (tests/test_remote_installation.py:297 'expecting') exercises exclusively the json.JSONDecodeError path via release_json='{ malformed'.
- References:
  - remote-install.sh:62
  - remote-install.sh:65
  - remote-install.sh:70
  - remote-install.sh:76
  - remote-install.sh:79
  - remote-install.sh:88
  - tests/test_remote_installation.py:281
  - tests/test_remote_installation.py:297
  - tests/test_remote_installation.py:208
- Violated criterion: .harpia/tasks/current.md:112 - 'Parser diagnostics are surfaced without losing the underlying failure reason.'
- Detail: The corrective fixed the masking of parser stderr (accepted finding r2c-009) by surfacing a bounded 512-byte diagnostic, which is an improvement, but the content it surfaces is empty for the most likely failure modes. Every explicit raise ValueError in the parser loses which invariant failed; only KeyError/TypeError accidental messages and json.JSONDecodeError carry text. The dedicated test named for this criterion feeds malformed JSON and asserts 'expecting' appears, so it cannot detect the empty-reason regression on the validation branches; test_remote_install_rejects_invalid_release_metadata asserts only the generic word 'metadata', which the fixed framing line 'Harpia release metadata is invalid' satisfies independently of the diagnostic content. Fail-closed behavior and exit codes are correct; the defect is diagnostic fidelity and the evidence gap is oracle scope.
- Potential solution: Give each raise ValueError a short reason string (for example ValueError('duplicate asset name') or ValueError('unexpected asset set')) or replace the bare raises with a named error carrying a reason, and extend the diagnostic test to a validation rejection (duplicate asset or draft release) asserting the specific reason appears alongside the bounded framing.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 191.60826499864925
- Token usage: input: 2014; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.58; probabilities: evidence_missing=0.17, reachable=0.75, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Low — r22-004

- Level: Low
- Position: 3
- Summary: Workflow test does not verify the strict stable-tag check: deleting the regex validation from release.yml leaves the assertion set passing.
- Cause: The workflow test asserts only the presence of substrings 'RELEASE_TAG' and 'v$version' and the ancestry command inside the validation step; nothing pins the strict vMAJOR.MINOR.PATCH regex or its rejection message, so the strict-tag half of the workflow acceptance criterion has no oracle.
- Impact: A regression that loosens or removes the strict-tag validation in the release workflow passes the focused suite, so the workflow consistency evidence does not cover one of the three behaviors the criterion names (artifact naming and ancestry are covered).
- Evidence: Supplemental probe /tmp/opencode/HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002/reviewer-2/probe_f_workflow.py runs the test's exact assertion set against a workflow with the strict-tag block at .github/workflows/release.yml:23-26 deleted: it still passes. The same probe shows the ancestry block deletion is caught by the 'git merge-base --is-ancestor' substring assertion, confirming only the strict-tag coverage is missing.
- References:
  - .github/workflows/release.yml:23
  - .github/workflows/release.yml:24
  - tests/test_remote_installation.py:502
  - tests/test_remote_installation.py:503
- Violated criterion: .harpia/tasks/current.md:111 - 'Workflow tests derive README expectations from harpia.__version__, parse the workflow YAML, and verify artifact naming and strict tag/ancestry checks.'
- Detail: The workflow test's other obligations are met: it parses the YAML, pins the immutable checkout SHA exactly, checks artifact naming, and derives README expectations from harpia.__version__. The strict-tag validation exists and is correct in the workflow (regex rejecting leading zeros and suffixes plus the version-equality test), but the test would not notice its removal. This is a residual of accepted finding r2c-008's spirit: the checks moved from hardcoded to parsed, yet the new strict-tag behavior was added without a corresponding oracle.
- Potential solution: Assert the strict-tag pattern or its rejection message is present in the parsed validation script (for example checking for the regex fragment or the 'strict vMAJOR.MINOR.PATCH' error text), or extract and execute the validation script against synthetic RELEASE_TAG values and assert rejections for v1.2, v01.2.3 and v1.2.3-rc1.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 192.61337100033415
- Token usage: input: 1833; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.64; probabilities: evidence_missing=0.15, reachable=0.79, unclear=0.02, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, mismatch=0.02, missing=0.02, unclear=0.0

## Finding Low — r22-005

- Level: Low
- Position: 4
- Summary: Signal-abort coverage exercises only the download phase; the parse and extraction phases named by the criterion have no signal oracle.
- Cause: test_remote_install_signal_before_installer_aborts_without_invocation signals the bootstrap only while the stubbed curl download is running (its fake curl blocks for 10 seconds); no test signals the metadata-parser or archive-extraction windows, which use different pid juggling (parser_pid/extract_pid routed through active_pid) than the download path.
- Impact: The acceptance criterion covers signals during download, parse and extraction; a defect in the trap bookkeeping of the parser or extraction windows (for example a cleared active_pid leaking a live python child) would pass the focused suite unobserved.
- Evidence: tests/test_remote_installation.py:372-416 is the only pre-install signal test and its fake curl (lines 397-404) owns the entire blocking window; no test constructs a slow parser or extraction step and signals during it. Supplemental reasoning only: the same active_pid mechanism at remote-install.sh:94-101 and 188-191 is unexercised under signals.
- References:
  - tests/test_remote_installation.py:372
  - tests/test_remote_installation.py:397
  - remote-install.sh:45
  - remote-install.sh:94
  - remote-install.sh:171
  - remote-install.sh:188
- Violated criterion: .harpia/tasks/current.md:104 - 'Signals during download/parse/extraction abort the bootstrap and clean up without invoking the installer.'
- Detail: The download-phase oracle is sound (probe_b2_preinstall.py confirmed it rejects forward_signal mutants via its long blocking child). The criterion names three phases; parse and extraction run python children with the same kill-wait-exit trap pattern but distinct pid variables and no test drives a signal into those windows, so the claim rests on inspection rather than evidence. The implementation was traced and appears consistent (active_pid is set to parser_pid/checksum_pid/extract_pid before wait and cleared after), but the criterion demands tested abort behavior across all three phases.
- Potential solution: Add focused variants of the pre-install signal test that inject a stall in the parser or extraction step (for example a release.json large enough or a stub that sleeps via a wrapper) and assert the same outcomes: nonzero exit, no installer invocation and empty temp dir.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 174.36964600346982
- Token usage: input: 1796; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.83; margin=0.67; probabilities: aligned=0.83, inconsistent=0.01, insufficient=0.16, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=evidence_missing; dominant_probability=0.93; margin=0.86; probabilities: evidence_missing=0.93, reachable=0.07, unclear=0.0, unreachable=0.0
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Low — r22-006

- Level: Low
- Position: 5
- Summary: No-terminal tests depend on pytest fd-capture redirecting stdin instead of pinning it; under pytest -s in an interactive runner three tests fail or hang.
- Cause: run_remote passes stdin=None (inherit) to subprocess.run and the no-terminal, prompt-EOF and forwarding tests rely on the script seeing a non-tty on fd 0; this holds only because pytest's default fd capture replaces fd 0 with a temp file. The pty test pins stdin explicitly, but the non-tty counterparts do not pass subprocess.DEVNULL.
- Impact: The terminal-dependent tests are hermetic for the recorded default command, but the hermeticity is an implicit side effect of the capture mode: under pytest -s or --capture=no in a terminal the script takes the TTY branch, so test_remote_install_reports_no_terminal_and_passes_eof and the forwarding test fail their assertions and test_remote_install_prompt_receives_real_eof_without_installer_invocation can block on a real terminal read.
- Evidence: Supplemental probe /tmp/opencode/HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002/reviewer-2/probe_c_stdin.py run under a pty-attached stdin: with default capture os.isatty(0) is False inside pytest (tests behave identically on interactive and non-interactive runners), with -s it is True and the probe fails, which is the condition under which the no-terminal branch is skipped in the three tests that inherit stdin.
- References:
  - tests/test_remote_installation.py:39
  - tests/test_remote_installation.py:85
  - tests/test_remote_installation.py:301
  - tests/test_remote_installation.py:322
  - tests/test_remote_installation.py:481
  - remote-install.sh:200
- Violated criterion: .harpia/tasks/current.md:106 - 'No-terminal fallback emits only bounded intentional diagnostics; terminal-dependent tests are hermetic in both interactive and non-interactive runners.'
- Detail: Under the architect's recorded command (uv run pytest with default fd capture) the tests are runner-independent, so the criterion is met for the authorized verification path; the fragility is that the property is carried by a pytest side effect rather than by explicit input control, which is what the prior finding r2c-004 demanded. The contrast inside the same file makes the gap concrete: test_remote_install_terminal_branch_uses_inherited_terminal passes stdin=slave explicitly and is robust in every mode, while its three non-tty counterparts inherit whatever fd 0 pytest leaves them. A developer debugging with -s in a terminal gets failures or a hang that look like product defects.
- Potential solution: Pass stdin=subprocess.DEVNULL (or an explicit pipe at EOF) in the no-terminal, prompt-EOF and forwarding tests, keeping the pty test as the explicit TTY-branch oracle; this makes the hermeticity independent of capture mode.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 198.25691300502513
- Token usage: input: 1935; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.82; margin=0.7; probabilities: evidence_missing=0.12, reachable=0.82, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0

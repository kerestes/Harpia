---
participant_id: reviewer
task_id: HARPIA-INSTALL-HARNESS-003-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 3ba592d44d543a2ab7cd2ae1f3bb5aad7cf54f28234d239b920585683407e218
findings:
- id: rev-corr-001
  level: High
  position: 0
  summary: Installation-level rollback still rewrites files behind pre-existing symlinked harness-config parents that registration rejected as unsafe
  cause: register_installation snapshots every supported adapter target via _snapshot_targets (registration.py:111), which checks only target.is_symlink() (registration.py:229), unlike the corrected per-harness snapshot that checks target and every parent (registration.py:42); on any installation failure the except handler (registration.py:168-181) restores via _restore_targets, whose Path.write_bytes (registration.py:257) follows the pre-existing symlinked parent and truncates the external file.
  impact: 'The exact FS-INSTALL-003-002 harm survives end-to-end: a rolled-back installation with a pre-existing symlinked configuration parent truncates and rewrites a file outside the intended harness directory even though registration reported the unsafe outcome and wrote nothing, including for harnesses never attempted; a failed restore write can corrupt that external file. The new regression test covers only register_harnesses, so the acceptance evidence gives no protection for this path.'
  potential_solution: Apply the same lexical parent and regular-file safety checks used by the per-harness snapshot (registration.py:42-45) to _snapshot_targets and/or gate _restore_targets so targets rejected as unsafe or never written are never written or unlinked through a symlinked parent; extend the isolated regression test to drive register_installation to the zero-success rollback and assert the external target's content and mtime remain untouched, mirroring the per-harness test.
  references:
  - src/harpia/install/registration.py:42
  - src/harpia/install/registration.py:111
  - src/harpia/install/registration.py:168
  - src/harpia/install/registration.py:229
  - src/harpia/install/registration.py:257
  - tests/test_harness_detection_install.py:512
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: rev-corr-002
  level: Medium
  position: 1
  summary: Real non-OSError operational adapter failures still abort remaining compatible harnesses; the sanitized surface covers only exception classes no adapter raises
  cause: register_harnesses sanitizes only (OSError, subprocess.SubprocessError) (registration.py:62) and re-raises every other exception after restore (registration.py:73-75); CodexAdapter.register calls _replace_table (codex.py:141) outside any try/except and _remove_table raises ValueError('Codex ownership table could not be located uniquely') (codex.py:327) on TOML-valid unusual mcp_servers.harpia forms; no real adapter raises subprocess.SubprocessError from register() (subprocess appears in codex.py/claude_code.py not at all, and opencode.py contains its command runner in except Exception).
  impact: One harness with an unusual or malformed configuration still prevents later compatible harnesses from registering and fails the installation, reproducing the accepted QA-HARNESS-002 and R2-HARNESS-REG-001 impact on the real adapter surface; the new continuation test proves the behavior only for a synthetic exception class, so the acceptance criterion's continuation guarantee is unproven for failures that can actually occur.
  potential_solution: Define the recoverable operational exception surface explicitly at the registration boundary - including ValueError-shaped parsing/state failures that file-backed adapters leak, or wrap adapter.register so leaks become failed RegistrationResult outcomes - sanitize it after successful snapshot restoration and continue with remaining adapters, while keeping true programming errors explicit; replace the synthetic SubprocessError fixture with the reproducible CodexAdapter inline-table case and keep the incomplete-recovery and programming-error tests.
  references:
  - src/harpia/install/registration.py:62
  - src/harpia/install/registration.py:73
  - src/harpia/adapters/harness/codex.py:141
  - src/harpia/adapters/harness/codex.py:327
  - tests/test_harness_detection_install.py:533
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-INSTALL-HARNESS-003-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 3ba592d44d543a2ab7cd2ae1f3bb5aad7cf54f28234d239b920585683407e218

## Finding High — rev-corr-001

- Level: High
- Position: 0
- Summary: Installation-level rollback still rewrites files behind pre-existing symlinked harness-config parents that registration rejected as unsafe
- Cause: register_installation snapshots every supported adapter target via _snapshot_targets (registration.py:111), which checks only target.is_symlink() (registration.py:229), unlike the corrected per-harness snapshot that checks target and every parent (registration.py:42); on any installation failure the except handler (registration.py:168-181) restores via _restore_targets, whose Path.write_bytes (registration.py:257) follows the pre-existing symlinked parent and truncates the external file.
- Impact: The exact FS-INSTALL-003-002 harm survives end-to-end: a rolled-back installation with a pre-existing symlinked configuration parent truncates and rewrites a file outside the intended harness directory even though registration reported the unsafe outcome and wrote nothing, including for harnesses never attempted; a failed restore write can corrupt that external file. The new regression test covers only register_harnesses, so the acceptance evidence gives no protection for this path.
- Evidence: Supplemental reproduction in /tmp/opencode/HARPIA-INSTALL-HARNESS-003-CORR-001/repro_outer_rollback_symlink.py (synthetic HOME sandbox, no repository writes): home/.codex symlinked to an outside directory containing config.toml with bytes b'original external config'; supported_adapters monkeypatched to a sandbox CodexAdapter (same technique as repository tests); register_installation(..., harnesses=('Codex',)). Observed output: 'install raised: RuntimeError No harness registration succeeded: Codex MCP registration failed: Harness configuration could not be safely inspected' followed by 'external file rewritten (mtime changed): True' - the external file behind the symlinked parent was truncated and rewritten by _restore_targets although the per-harness path correctly rejected it and nothing was written. Code reading confirms _snapshot_targets records the external bytes through the parent symlink (registration.py:229-231) and _restore_targets rewrites them (registration.py:256-257). The isolated regression test test_symlink_parent_is_not_rewritten_on_rejection (tests/test_harness_detection_install.py:512-530) observes the target and mtime only for register_harnesses, so criterion 1's test evidence does not exercise the installation-level rollback.
- References:
  - src/harpia/install/registration.py:42
  - src/harpia/install/registration.py:111
  - src/harpia/install/registration.py:168
  - src/harpia/install/registration.py:229
  - src/harpia/install/registration.py:257
  - tests/test_harness_detection_install.py:512
- Violated criterion: Acceptance criterion 1: 'A pre-existing symlinked configuration parent rejected before adapter mutation is not written by the per-harness rollback; an isolated regression test observes the target and reports outcome accurately.' Scope statement: 'Correct unsafe pre-existing symlink rollback when an adapter rejects the target without writing; preserve recovery for actual partial writes' (accepted findings FS-INSTALL-003-002 and the non-race pre-existing-symlink aspect of HARPIA-INSTALL-HARNESS-003-SEC-001).
- Detail: The corrective fix (registration.py:41-45) rejects any target whose final component or any parent is a symlink before calling the adapter, so the per-harness rollback can no longer write an unsafe pre-existing path; that part of criterion 1 is genuinely satisfied and the regression test at tests/test_harness_detection_install.py:512-530 correctly observes content and mtime. However, the same coordinator module keeps a second snapshot/restore pair used by register_installation: _snapshot_targets (registration.py:218-234) checks only the final component for symlinks, so with a pre-existing ~/.codex -> outside-dir symlink it reads the external config.toml through the parent and stores its bytes; any exception inside the try block - including the ordinary 'No harness registration succeeded' RuntimeError raised precisely when the unsafe-path rejection leaves zero successes - reaches the except handler (registration.py:168-181) and calls _restore_targets, which performs target.parent.mkdir + target.write_bytes(content) (registration.py:256-257) through the symlinked parent. The reproduction confirms the external file is truncated and rewritten on a failed installation where registration correctly refused the path. The mechanism also rewrites every supported adapter target regardless of the compatible harness set, so a config behind a symlinked parent of a harness that was never attempted is equally rewritten. This is the FS-INSTALL-003-002 impact ('An installation can truncate and rewrite a file outside the intended harness directory even though registration returned an unsafe-path outcome') without any race, and it contradicts the scope sentence demanding correction of unsafe pre-existing symlink rollback when an adapter rejects the target without writing. The fix pattern already exists at registration.py:42-45 and was simply not applied to _snapshot_targets/_restore_targets. Related observation, not counted as a separate finding: _restore_targets is also invoked for dispositions where the adapter wrote nothing (skipped/preserved, registration.py:77-78), an unconditional-restore behavior the corrective criteria did not require changing and whose concurrent-update aspect is an accepted residual.
- Potential solution: Apply the same lexical parent and regular-file safety checks used by the per-harness snapshot (registration.py:42-45) to _snapshot_targets and/or gate _restore_targets so targets rejected as unsafe or never written are never written or unlinked through a symlinked parent; extend the isolated regression test to drive register_installation to the zero-success rollback and assert the external target's content and mtime remain untouched, mirroring the per-harness test.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_too_long
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

## Finding Medium — rev-corr-002

- Level: Medium
- Position: 1
- Summary: Real non-OSError operational adapter failures still abort remaining compatible harnesses; the sanitized surface covers only exception classes no adapter raises
- Cause: register_harnesses sanitizes only (OSError, subprocess.SubprocessError) (registration.py:62) and re-raises every other exception after restore (registration.py:73-75); CodexAdapter.register calls _replace_table (codex.py:141) outside any try/except and _remove_table raises ValueError('Codex ownership table could not be located uniquely') (codex.py:327) on TOML-valid unusual mcp_servers.harpia forms; no real adapter raises subprocess.SubprocessError from register() (subprocess appears in codex.py/claude_code.py not at all, and opencode.py contains its command runner in except Exception).
- Impact: One harness with an unusual or malformed configuration still prevents later compatible harnesses from registering and fails the installation, reproducing the accepted QA-HARNESS-002 and R2-HARNESS-REG-001 impact on the real adapter surface; the new continuation test proves the behavior only for a synthetic exception class, so the acceptance criterion's continuation guarantee is unproven for failures that can actually occur.
- Evidence: Supplemental reproduction in /tmp/opencode/HARPIA-INSTALL-HARNESS-003-CORR-001/repro_value_error_leak.py (synthetic sandbox under /tmp, no repository writes): CodexAdapter with .codex/config.toml containing the TOML-valid inline-table form '[mcp_servers]\nharpia = { command = "old", args = [] }' followed by ClaudeCodeAdapter in register_harnesses. Observed output: 'RAISED: ValueError Codex ownership table could not be located uniquely', '=> remaining adapters (Claude Code) were NOT attempted'. tomllib parses the entry so register() proceeds to _replace_table (codex.py:141); _remove_table finds zero exact [mcp_servers.harpia] headers and raises ValueError (codex.py:327), which is neither OSError nor SubprocessError and therefore re-raises at registration.py:73-75. The new test test_operational_exception_recovers_and_continues (tests/test_harness_detection_install.py:533-566) raises subprocess.SubprocessError from a fake adapter; code reading confirms no production adapter raises that class from register(): codex.py and claude_code.py contain no subprocess usage, and opencode.py's subprocess calls are in its health-check and _run_registration_command paths, the latter wrapped in except Exception (opencode.py:304-311).
- References:
  - src/harpia/install/registration.py:62
  - src/harpia/install/registration.py:73
  - src/harpia/adapters/harness/codex.py:141
  - src/harpia/adapters/harness/codex.py:327
  - tests/test_harness_detection_install.py:533
- Violated criterion: Acceptance criterion 3: 'A defined recoverable non-OS operational adapter failure is sanitized and does not prevent attempts for other compatible harnesses after successful recovery; test an observable later success and incomplete recovery separately. Unexpected programming errors remain explicit.' Accepted findings QA-HARNESS-002 and R2-HARNESS-REG-001 demand sanitizing the adapter's expected operational exception surface (explicitly naming ValueError and malformed-file/parser states) or ensuring adapter implementations never leak it.
- Detail: The delivered boundary treats OSError and subprocess.SubprocessError as recoverable and everything else as a programming error to re-raise. The problem is twofold. First, the sanitized non-OS class is not part of any adapter's register() failure surface: subprocess.SubprocessError cannot escape CodexAdapter.register, ClaudeCodeAdapter.register, or OpenCodeAdapter.register in production code, so the only sanitized non-OS class is unreachable and the new two-adapter continuation test (tests/test_harness_detection_install.py:533) exercises a fictional failure mode. Second, the non-OSError operational failures the file-backed adapters can genuinely produce - ValueError-shaped parsing/state errors such as codex._remove_table's 'ownership table could not be located uniquely', reachable from any TOML-valid config whose mcp_servers.harpia entry is written as an inline table, dotted key, or a whitespace-variant header like '[ mcp_servers.harpia ]' - still take the except Exception branch (registration.py:73-75), restore, and re-raise, aborting the remaining compatible harnesses and failing the whole installation. The reproduction shows exactly this with the real CodexAdapter and ClaudeCodeAdapter. This is the residual the accepted findings named: R2-HARNESS-REG-001 explicitly listed 'any ValueError, RuntimeError, parsing exception, or other non-OSError' escaping the generic handler and required that either the expected operational surface be sanitized at the boundary or 'adapter implementations never leak them'; neither holds. The corrective perimeter excluded adapter files (src/harpia/adapters/harness/**), so the registration boundary was the only place to absorb these leaks. Unexpected programming errors remaining explicit and the separate incomplete-recovery test (tests/test_harness_detection_install.py:592) are fine; the deviation is confined to the recoverable non-OS operational surface and its synthetic test fixture.
- Potential solution: Define the recoverable operational exception surface explicitly at the registration boundary - including ValueError-shaped parsing/state failures that file-backed adapters leak, or wrap adapter.register so leaks become failed RegistrationResult outcomes - sanitize it after successful snapshot restoration and continue with remaining adapters, while keeping true programming errors explicit; replace the synthetic SubprocessError fixture with the reproducible CodexAdapter inline-table case and keep the incomplete-recovery and programming-error tests.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_too_long
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

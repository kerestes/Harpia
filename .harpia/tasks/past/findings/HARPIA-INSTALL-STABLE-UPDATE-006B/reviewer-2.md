---
participant_id: reviewer-2
task_id: HARPIA-INSTALL-STABLE-UPDATE-006B
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: fcb99a5f40b513aab5c0af7f29444b442e05e8fc1ac3fb441f9118f1647e6160
findings:
- id: R2-001
  level: Critical
  position: 0
  summary: 'Stable update can never complete: update_stable delegates to _update_source, which re-validates the extracted release source with require_git=True and rejects the .git-less artifact the release workflow publishes.'
  cause: Updater.update_stable correctly validates the extracted root with require_git=False (updater.py:549) but then calls self._update_source(source, managed_root) (updater.py:550), whose first step is source = self._validate_source(repository_root) with the require_git=True default (updater.py:368, signature at updater.py:235). The relaxed .git exemption is silently undone one call later.
  impact: Every bare 'harpia update' against a real stable release fails after download and extraction with 'Update requires the current directory to be a valid Harpia source checkout'. The headline behavior of the task is non-functional end to end. The failure is fail-closed (no candidate is created, the managed environment is untouched) but the stable update path cannot ever succeed, and no delivered test detects it.
  potential_solution: 'Make the require_git policy explicit through the shared path: either give _update_source a require_git parameter that update_stable sets to False (update keeps True), or have _update_source trust a pre-validated source instead of re-validating. Add a hermetic end-to-end test that drives update_stable from a fake release whose artifact has no .git through promotion, so the integrated contract is covered rather than the helper.'
  references:
  - src/harpia/install/updater.py:368
  - src/harpia/install/updater.py:235
  - src/harpia/install/updater.py:549-550
  - .github/workflows/release.yml:39
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R2-002
  level: High
  position: 1
  summary: Focused tests never exercise update_stable, archive extraction, or the stable-default and --dev CLI wiring; the new assertions would pass unchanged even with the R2-001 break present.
  cause: The delivered stable tests operate on helpers in isolation (resolve_latest_stable_release with a patched _http_get, _validate_source called directly, _validate_dev_checkout with every collaborator stubbed), and the CLI test only asserts that '--dev' appears in help output. No test constructs an archive and extracts it, no test calls Updater.update_stable, and no test invokes the CLI with --dev or bare update into the stable path.
  impact: The acceptance criterion requiring focused tests to explicitly cover stable-default and --dev mode behavior, including mode isolation, is unmet; the recorded 'Isolated stable-artifact extraction test without a .git directory' check does not extract any archive (tests/test_install_update_stable.py:82-91 builds a tmp directory by hand and calls the static validator); and the evidence gap is exactly where the Critical defect sits, so the suite's green result carries no evidence about the delivered feature working.
  potential_solution: Add hermetic end-to-end tests that (a) drive update_stable from a fake release boundary (patched _http_get) with a real tar artifact lacking .git through candidate promotion, (b) run the real extraction and unsafe-member/layout rejection cases, and (c) invoke the CLI or main with --dev and bare default, asserting respectively that no release lookup occurs and that the stable release path is taken. Keep fakes at the network and runner boundaries, not at the logic under test.
  references:
  - tests/test_install_update_stable.py:82-91
  - tests/test_install_update_stable.py:94-116
  - tests/test_cli.py:513-524
  - tests/test_cli.py:528-546
  - src/harpia/install/updater.py:513-550
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: R2-003
  level: Medium
  position: 2
  summary: main's duck-typed getattr fallback silently downgrades a bare update to a cwd-based checkout update whenever the updater lacks update_stable, a fail-open path kept alive by a test double.
  cause: At updater.py:605-611, bare main() probes getattr(updater, 'update_stable', None) and, when absent, calls updater.update(repository_root=Path.cwd(), managed_root=root) under a comment claiming compatibility with 'older callers'. main accepts no updater parameter (updater.py:588-593), so such injection is only possible by monkeypatching build_production_updater; the only exerciser is the FailingUpdater double in tests/test_cli.py:528-546, which has update() but no update_stable().
  impact: 'On this path bare ''harpia update'' consults the current working directory and performs a checkout update, directly contradicting the mode-isolation guarantee that bare update never consults the working directory, and violating the operator-approved fail-closed release handling: a missing capability silently changes the update source instead of erroring. Any future updater variant or test double lacking update_stable silently reverts to the pre-change behavior, and the CLI failure-presentation test currently depends on that fallback rather than on the real stable path.'
  potential_solution: 'Remove the getattr fallback: call updater.update_stable(managed_root=root) directly and let a wrong updater type fail loudly, or raise a clear UpdateError when stable mode is unavailable. Adjust test_update_failure_is_presented_on_stderr to use a double implementing update_stable (or inject via main(repository_root=...)) so the failure-presentation contract is tested without creating a cwd-fallback on the bare path.'
  references:
  - src/harpia/install/updater.py:604-613
  - src/harpia/install/updater.py:588-593
  - tests/test_cli.py:528-546
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R2-004
  level: Low
  position: 3
  summary: Non-UTF-8 SHA256SUMS bytes escape the bounded update error contract as a raw UnicodeDecodeError traceback instead of a classified fail-closed rejection.
  cause: In resolve_latest_stable_release the checksum body is decoded with .decode('utf-8') at updater.py:98 outside the UpdateError conversion (the try at updater.py:60-65 covers only the metadata fetch/parse), and main's handler catches only (UpdateError, OSError) at updater.py:614.
  impact: 'Malformed checksum metadata that is invalid UTF-8 crashes the CLI with a Python traceback and the generic interpreter exit instead of the bounded ''Harpia update failed: ...'' message with exit 1; the intended rejection ''Stable release checksum metadata is invalid'' is never produced. Managed state remains unchanged (still fail-closed for mutation), but error classification, the bounded presentation contract, and the strict-malformed-metadata rejection are degraded.'
  potential_solution: 'Decode the checksum body inside the existing error conversion: catch UnicodeDecodeError (for example by decoding within the try at updater.py:60-65 or wrapping the decode) and raise UpdateError(''Stable release checksum metadata is invalid''), and add a focused test asserting a bounded ''Harpia update failed:'' stderr message with exit 1 and no traceback for non-UTF-8 checksum bytes.'
  references:
  - src/harpia/install/updater.py:98
  - src/harpia/install/updater.py:60-65
  - src/harpia/install/updater.py:614-616
  - tests/test_install_update.py:305-321
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R2-005
  level: Low
  position: 4
  summary: The extraction call uses tarfile's filter kwarg, which does not exist on Python 3.11.0-3.11.3 although pyproject declares support for >=3.11; the resulting TypeError escapes the bounded failure path.
  cause: updater.py:539 calls archive.extractall(extract_root, filter='data'), and the filter parameter exists only since Python 3.12, backported to 3.11.4/3.10.12/3.9.17 (PEP 706). pyproject.toml line 10 declares requires-python = '>=3.11,<3.16', which includes interpreters without the kwarg.
  impact: 'On declared-range interpreters below 3.11.4 the stable extraction raises TypeError: extractall() got an unexpected keyword argument ''filter'', which updater.py:540''s except (tarfile.TarError, OSError) does not catch and main''s (UpdateError, OSError) handler does not bound, producing a traceback instead of a classified failure. Combined with R2-001 the stable path is blocked twice on those interpreters; dev mode is unaffected.'
  potential_solution: Either raise the declared floor to a version carrying PEP 706 (>=3.11.4, which requires operator approval because pyproject.toml is outside this task's permitted files) or add an explicit interpreter guard in update_stable that raises a bounded UpdateError on interpreters lacking extraction filters; extend the manual member rejection to cover special file types (devices, FIFOs) as defense in depth.
  references:
  - src/harpia/install/updater.py:539-545
  - pyproject.toml:10
  - pyproject.toml:229
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R2-006
  level: Low
  position: 5
  summary: 'The stable-default success output ends with dev-only guidance (''Next step: run harpia dev setup in this checkout.'') although a stable update never involved a checkout.'
  cause: main prints the closing guidance unconditionally at updater.py:623 for both source modes; the text and the docstring example were written for the former checkout-only behavior and were not differentiated for the new stable default.
  impact: After a successful bare 'harpia update' run from an arbitrary directory, the command instructs the user to run 'harpia dev setup in this checkout' where no checkout exists and dev setup is not applicable, producing misleading user-facing output on the newly default mode. The stable-default output behavior was explicitly in the task's included scope.
  potential_solution: 'Branch the closing guidance by mode: keep ''Next step: run harpia dev setup in this checkout.'' for --dev (and the legacy repository_root path) and print stable-mode-appropriate guidance (or nothing) after a release update; consider making ''harpia update --dev'' the secondary example with bare ''harpia update'' first.'
  references:
  - src/harpia/install/updater.py:617-624
  - src/harpia/install/updater.py:588-613
  - src/harpia/adapters/cli/commands/install_lifecycle.py:10-24
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-INSTALL-STABLE-UPDATE-006B
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: fcb99a5f40b513aab5c0af7f29444b442e05e8fc1ac3fb441f9118f1647e6160

## Finding Critical — R2-001

- Level: Critical
- Position: 0
- Summary: Stable update can never complete: update_stable delegates to _update_source, which re-validates the extracted release source with require_git=True and rejects the .git-less artifact the release workflow publishes.
- Cause: Updater.update_stable correctly validates the extracted root with require_git=False (updater.py:549) but then calls self._update_source(source, managed_root) (updater.py:550), whose first step is source = self._validate_source(repository_root) with the require_git=True default (updater.py:368, signature at updater.py:235). The relaxed .git exemption is silently undone one call later.
- Impact: Every bare 'harpia update' against a real stable release fails after download and extraction with 'Update requires the current directory to be a valid Harpia source checkout'. The headline behavior of the task is non-functional end to end. The failure is fail-closed (no candidate is created, the managed environment is untouched) but the stable update path cannot ever succeed, and no delivered test detects it.
- Evidence: Isolated probe (reviewer-2 workspace): update_stable on an archive matching the release workflow layout (single prefixed root, no .git) raises UpdateError 'Update requires the current directory to be a valid Harpia source checkout' with zero candidate venvs created; the identical artifact with a .git entry added passes that stage and proceeds into the shared lifecycle (reaching active-interpreter validation). The release workflow packages the artifact with git archive, which never includes .git.
- References:
  - src/harpia/install/updater.py:368
  - src/harpia/install/updater.py:235
  - src/harpia/install/updater.py:549-550
  - .github/workflows/release.yml:39
- Violated criterion: Stable downloads and extracts only inside a bounded temporary directory, rejects unsafe archive members, validates canonical Harpia source markers without requiring .git, and removes temporary material on success and failure.
- Detail: The task explicitly separated two source-validity regimes: dev/legacy sources require .git, stable artifacts must not. The implementation modeled this with the require_git flag but only applied the flag at one of the two validation sites. update() at updater.py:508-511 double-validates with require_git=True (harmless for dev), while update_stable() validates relaxed and then funnels into _update_source which validates strict. Because _update_source is the shared lifecycle entry for both modes, the strict default belongs to the dev regime yet governs the stable regime. The result is deterministic, not environmental: any artifact produced by .github/workflows/release.yml line 39 ('git archive --format=tar.gz --prefix=...') lacks .git and is rejected at updater.py:368 before any candidate work. The bug survived the suite because the only stable-related test asserts the validator helper in isolation (tests/test_install_update_stable.py:82-91) instead of the integrated path, and no test calls update_stable at all. Secondary effect: the error message blames 'the current directory', which is wrong for a release update and will misdirect operators.
- Potential solution: Make the require_git policy explicit through the shared path: either give _update_source a require_git parameter that update_stable sets to False (update keeps True), or have _update_source trust a pre-validated source instead of re-validating. Add a hermetic end-to-end test that drives update_stable from a fake release whose artifact has no .git through promotion, so the integrated contract is covered rather than the helper.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 196.43387399992207
- Token usage: input: 2287; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.61; margin=0.39; probabilities: evidence_missing=0.14, reachable=0.61, unclear=0.03, unreachable=0.22
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding High — R2-002

- Level: High
- Position: 1
- Summary: Focused tests never exercise update_stable, archive extraction, or the stable-default and --dev CLI wiring; the new assertions would pass unchanged even with the R2-001 break present.
- Cause: The delivered stable tests operate on helpers in isolation (resolve_latest_stable_release with a patched _http_get, _validate_source called directly, _validate_dev_checkout with every collaborator stubbed), and the CLI test only asserts that '--dev' appears in help output. No test constructs an archive and extracts it, no test calls Updater.update_stable, and no test invokes the CLI with --dev or bare update into the stable path.
- Impact: The acceptance criterion requiring focused tests to explicitly cover stable-default and --dev mode behavior, including mode isolation, is unmet; the recorded 'Isolated stable-artifact extraction test without a .git directory' check does not extract any archive (tests/test_install_update_stable.py:82-91 builds a tmp directory by hand and calls the static validator); and the evidence gap is exactly where the Critical defect sits, so the suite's green result carries no evidence about the delivered feature working.
- Evidence: Repository grep: 'update_stable' appears in zero test files; '--dev' appears only in the help-substring assertion at tests/test_cli.py:524; test_update_command_is_registered monkeypatches harpia.install.updater.main with a zero-argument lambda (tests/test_cli.py:516), so install_lifecycle's dev=True branch is never executed and would fail on this double; test_update_failure_is_presented_on_stderr (tests/test_cli.py:528-546) exercises the bare update path only through the getattr fallback of updater.py:605-611. Supplemental probe confirmed the untested integrated path is broken (see R2-001).
- References:
  - tests/test_install_update_stable.py:82-91
  - tests/test_install_update_stable.py:94-116
  - tests/test_cli.py:513-524
  - tests/test_cli.py:528-546
  - src/harpia/install/updater.py:513-550
- Violated criterion: CLI help and focused tests explicitly cover stable-default and --dev mode behavior, including mode isolation.
- Detail: Mode isolation has partial evidence at best: test_dev_validation_is_exact_root_and_does_not_need_release_lookup asserts that resolve_latest_stable_release is not called while _validate_dev_checkout runs, but it stubs git_output, _validate_source, and resolve_local_instance, so neither the exact-git-root rejection, the pyproject name check, nor the kernel resolve_local_instance equality is exercised against real components anywhere; and nothing covers main(dev=True) or the CLI --dev flag reaching that path. On the stable side, the happy-path resolution test proves metadata binding but nothing proves the default mode of the command resolves a release, extracts it, or promotes a candidate. The task's verification section also names 'Isolated stable-artifact extraction test without a .git directory' as an other-check; the file delivered under that intent performs no extraction, so that evidence item is asserted but not demonstrated.
- Potential solution: Add hermetic end-to-end tests that (a) drive update_stable from a fake release boundary (patched _http_get) with a real tar artifact lacking .git through candidate promotion, (b) run the real extraction and unsafe-member/layout rejection cases, and (c) invoke the CLI or main with --dev and bare default, asserting respectively that no release lookup occurs and that the stable release path is taken. Keep fakes at the network and runner boundaries, not at the logic under test.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 207.79889899858972
- Token usage: input: 2217; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=evidence_missing; dominant_probability=0.81; margin=0.64; probabilities: evidence_missing=0.81, reachable=0.01, unclear=0.01, unreachable=0.17
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Medium — R2-003

- Level: Medium
- Position: 2
- Summary: main's duck-typed getattr fallback silently downgrades a bare update to a cwd-based checkout update whenever the updater lacks update_stable, a fail-open path kept alive by a test double.
- Cause: At updater.py:605-611, bare main() probes getattr(updater, 'update_stable', None) and, when absent, calls updater.update(repository_root=Path.cwd(), managed_root=root) under a comment claiming compatibility with 'older callers'. main accepts no updater parameter (updater.py:588-593), so such injection is only possible by monkeypatching build_production_updater; the only exerciser is the FailingUpdater double in tests/test_cli.py:528-546, which has update() but no update_stable().
- Impact: On this path bare 'harpia update' consults the current working directory and performs a checkout update, directly contradicting the mode-isolation guarantee that bare update never consults the working directory, and violating the operator-approved fail-closed release handling: a missing capability silently changes the update source instead of erroring. Any future updater variant or test double lacking update_stable silently reverts to the pre-change behavior, and the CLI failure-presentation test currently depends on that fallback rather than on the real stable path.
- Evidence: updater.py:605-611 contains the fallback; tests/test_cli.py:531-546 defines FailingUpdater with only 'update' and invokes bare ['update'], so the passing assertion 'Harpia update failed: synthetic update failure' is produced by the cwd fallback branch, not by stable mode. In the production updater the branch is unreachable (Updater always defines update_stable), which is what makes it latent rather than immediately observable.
- References:
  - src/harpia/install/updater.py:604-613
  - src/harpia/install/updater.py:588-593
  - tests/test_cli.py:528-546
- Violated criterion: Bare harpia update resolves and uses one latest eligible stable release identified by its returned tag, without consulting the current working directory or installed version (and the approved fail-closed release handling).
- Detail: The comment misstates the compatibility surface: the legacy direct API that must be preserved is Updater.update (documented at updater.py:508-509) and main(repository_root=...), both of which still work without this fallback. Duck-typing the stable mode turns a structural programming error (AttributeError on a wrong updater type) into silently different update semantics on the user-facing default command. In a design where every release-handling failure must fail closed before managed mutation, a fallback that switches source mode is the one degradation that should not exist. The blast radius is small today because only monkeypatched tests reach it, but it is exactly the branch those tests must keep passing, so refactors will preserve it.
- Potential solution: Remove the getattr fallback: call updater.update_stable(managed_root=root) directly and let a wrong updater type fail loudly, or raise a clear UpdateError when stable mode is unavailable. Adjust test_update_failure_is_presented_on_stderr to use a double implementing update_stable (or inject via main(repository_root=...)) so the failure-presentation contract is tested without creating a cwd-fallback on the bare path.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 188.9620290021412
- Token usage: input: 2135; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.91; probabilities: aligned=0.94, inconsistent=0.03, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.03, outside=0.01, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.54; margin=0.12; probabilities: evidence_missing=0.03, reachable=0.54, unclear=0.01, unreachable=0.42
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.92; probabilities: defensive_only=0.04, overengineering=0.0, proportionate=0.96, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

## Finding Low — R2-004

- Level: Low
- Position: 3
- Summary: Non-UTF-8 SHA256SUMS bytes escape the bounded update error contract as a raw UnicodeDecodeError traceback instead of a classified fail-closed rejection.
- Cause: In resolve_latest_stable_release the checksum body is decoded with .decode('utf-8') at updater.py:98 outside the UpdateError conversion (the try at updater.py:60-65 covers only the metadata fetch/parse), and main's handler catches only (UpdateError, OSError) at updater.py:614.
- Impact: Malformed checksum metadata that is invalid UTF-8 crashes the CLI with a Python traceback and the generic interpreter exit instead of the bounded 'Harpia update failed: ...' message with exit 1; the intended rejection 'Stable release checksum metadata is invalid' is never produced. Managed state remains unchanged (still fail-closed for mutation), but error classification, the bounded presentation contract, and the strict-malformed-metadata rejection are degraded.
- Evidence: Supplemental probe: a fake release whose SHA256SUMS asset contains byte 0xff makes resolve_latest_stable_release raise UnicodeDecodeError ('utf-8' codec can't decode byte 0xff) with a traceback, and updater.main(managed_root=...) lets the same UnicodeDecodeError escape its handler entirely. Contrast tests/test_install_update.py:305-321, which pins the bounded contract for invalid UTF-8 project metadata ('Traceback' must not appear in stderr).
- References:
  - src/harpia/install/updater.py:98
  - src/harpia/install/updater.py:60-65
  - src/harpia/install/updater.py:614-616
  - tests/test_install_update.py:305-321
- Violated criterion: Stable mode binds the tag, source artifact, and SHA256SUMS metadata to the same release identity and rejects malformed, draft, prerelease, missing, duplicate, unexpected, or non-HTTPS release assets (malformed checksum metadata must be rejected through the bounded update failure path).
- Detail: The neighboring malformed-input case (invalid UTF-8 in pyproject.toml) is deliberately converted into a bounded failure and tested for absence of traceback; the new checksum surface introduces an equivalent malformed-input case that bypasses that discipline. The same escape applies to any UnicodeDecodeError raised while decoding the checksum asset, since neither resolve_latest_stable_release nor main maps it to UpdateError. Note also that json.loads accepts bytes and its decode errors are already caught, so only the SHA256SUMS decode is exposed.
- Potential solution: Decode the checksum body inside the existing error conversion: catch UnicodeDecodeError (for example by decoding within the try at updater.py:60-65 or wrapping the decode) and raise UpdateError('Stable release checksum metadata is invalid'), and add a focused test asserting a bounded 'Harpia update failed:' stderr message with exit 1 and no traceback for non-UTF-8 checksum bytes.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 173.9885690039955
- Token usage: input: 2032; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.73; margin=0.51; probabilities: evidence_missing=0.22, reachable=0.73, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.03, overengineering=0.0, proportionate=0.97, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Low — R2-005

- Level: Low
- Position: 4
- Summary: The extraction call uses tarfile's filter kwarg, which does not exist on Python 3.11.0-3.11.3 although pyproject declares support for >=3.11; the resulting TypeError escapes the bounded failure path.
- Cause: updater.py:539 calls archive.extractall(extract_root, filter='data'), and the filter parameter exists only since Python 3.12, backported to 3.11.4/3.10.12/3.9.17 (PEP 706). pyproject.toml line 10 declares requires-python = '>=3.11,<3.16', which includes interpreters without the kwarg.
- Impact: On declared-range interpreters below 3.11.4 the stable extraction raises TypeError: extractall() got an unexpected keyword argument 'filter', which updater.py:540's except (tarfile.TarError, OSError) does not catch and main's (UpdateError, OSError) handler does not bound, producing a traceback instead of a classified failure. Combined with R2-001 the stable path is blocked twice on those interpreters; dev mode is unaffected.
- Evidence: PEP 706 and the Python security backports confirm the filter kwarg landed in 3.12 and only in patch releases 3.11.4+ of the 3.11 series (public reports of exactly this TypeError on 3.11.0-3.11.3 exist for tar extraction code using filter=). The declared floor is pyproject.toml:10 ('>=3.11,<3.16'); the call site is updater.py:539.
- References:
  - src/harpia/install/updater.py:539-545
  - pyproject.toml:10
  - pyproject.toml:229
- Violated criterion: Declared Python support contract in pyproject.toml (requires-python >=3.11,<3.16) must be honored by the new stable extraction path.
- Detail: The change introduced a runtime dependency on a patch-level stdlib feature while the packaging contract promises a whole-minor-version floor. The failure mode is the same uncaught-exception class as R2-004 but its cause is a compatibility boundary rather than hostile input: nothing in the code, tests, or task records notes a raised interpreter floor, and mypy is even configured for python_version 3.11 (pyproject.toml:229), which type-checks as if the floor were 3.11.0. Realistically most 3.11 installations are patched, so exposure is limited to stale patch levels; nonetheless the contract as written is not satisfied and the error on such systems is an unhandled traceback. Note the manual member checks (updater.py:527-538) partially mitigate unsafe members even if the filter call is replaced, but they do not cover device/FIFO members the data filter would reject.
- Potential solution: Either raise the declared floor to a version carrying PEP 706 (>=3.11.4, which requires operator approval because pyproject.toml is outside this task's permitted files) or add an explicit interpreter guard in update_stable that raises a bounded UpdateError on interpreters lacking extraction filters; extend the manual member rejection to cover special file types (devices, FIFOs) as defense in depth.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 208.0719110017526
- Token usage: input: 2230; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.85; probabilities: aligned=0.9, inconsistent=0.04, insufficient=0.05, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.64; margin=0.36; probabilities: conflict=0.07, outside=0.28, unclear=0.01, within=0.64
  - reachability: choice=reachable; dominant_probability=0.71; margin=0.55; probabilities: evidence_missing=0.16, reachable=0.71, unclear=0.07, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.58; margin=0.26; probabilities: defensive_only=0.09, overengineering=0.01, proportionate=0.58, scope_expansion=0.32, unclear=0.0
  - criterion_relation: choice=mismatch; dominant_probability=0.41; margin=0.1; probabilities: aligned=0.31, mismatch=0.41, missing=0.26, unclear=0.02

## Finding Low — R2-006

- Level: Low
- Position: 5
- Summary: The stable-default success output ends with dev-only guidance ('Next step: run harpia dev setup in this checkout.') although a stable update never involved a checkout.
- Cause: main prints the closing guidance unconditionally at updater.py:623 for both source modes; the text and the docstring example were written for the former checkout-only behavior and were not differentiated for the new stable default.
- Impact: After a successful bare 'harpia update' run from an arbitrary directory, the command instructs the user to run 'harpia dev setup in this checkout' where no checkout exists and dev setup is not applicable, producing misleading user-facing output on the newly default mode. The stable-default output behavior was explicitly in the task's included scope.
- Evidence: updater.py:617-624 prints the message for every successful run; the stable branch (updater.py:604-613) has no checkout to reference. The update docstring's only example is 'harpia update --dev' (install_lifecycle.py), reinforcing the dev framing on a command whose default is now stable.
- References:
  - src/harpia/install/updater.py:617-624
  - src/harpia/install/updater.py:588-613
  - src/harpia/adapters/cli/commands/install_lifecycle.py:10-24
- Violated criterion: Explicit CLI --dev mode and stable default help/output behavior.
- Detail: This is user-facing polish rather than a safety or contract break: exit codes, stderr/stdout separation, and the mode mechanics are otherwise correct, and the help text does describe both modes. It is reported because the task scoped stable-default output behavior as delivered surface, and the shared success message now asserts a dev-context fact that is false on the default path. Fixing it is trivial and should not be folded into the R2-001/R2-002 rework to keep those corrections reviewable.
- Potential solution: Branch the closing guidance by mode: keep 'Next step: run harpia dev setup in this checkout.' for --dev (and the legacy repository_root path) and print stable-mode-appropriate guidance (or nothing) after a release update; consider making 'harpia update --dev' the secondary example with bare 'harpia update' first.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 188.87254399305675
- Token usage: input: 1858; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.89; margin=0.81; probabilities: aligned=0.89, inconsistent=0.02, insufficient=0.08, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.93; margin=0.87; probabilities: conflict=0.01, outside=0.06, unclear=0.0, within=0.93
  - reachability: choice=reachable; dominant_probability=0.68; margin=0.42; probabilities: evidence_missing=0.26, reachable=0.68, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.86; margin=0.77; probabilities: aligned=0.86, mismatch=0.09, missing=0.04, unclear=0.01

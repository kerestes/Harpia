---
participant_id: reviewer-2
task_id: HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 85bd680dad63a96e8500bd163ca442ba8814bf147d835e416cae033bcf97f6ae
findings:
- id: R2C-001
  level: Medium
  position: 0
  summary: Extraction silently accepts internally corrupt or truncated release archives, producing a partial or corrupt source tree with no error
  cause: _extract_release never verifies that each member's copied byte count equals its declared size and never distinguishes a clean tar end-of-archive from an early EOF; tarfile treats a member stream cut short by a desynchronized deflate stream as a clean archive end
  impact: A checksum-consistent but corrupt artifact can yield a silently incomplete or corrupt source tree that still passes canonical source validation when marker files survive; the incomplete tree is then built into a wheel and may be promoted as the active managed environment with no diagnostic
  potential_solution: After the copy loop, verify each regular member's copied byte count equals member.size and raise UpdateError on mismatch; after getmembers(), confirm the archive ended with a genuine end-of-archive marker rather than a short read (for example by requiring tarfile to have consumed the stream, or by reading the underlying gzip stream to EOF and converting gzip BadGzipFile, EOFError, and zlib.error into UpdateError so the CRC and ISIZE trailer are actually checked). Add a regression test with a bit-flipped deflate stream that asserts bounded failure and no extracted output.
  references:
  - src/harpia/install/updater.py:248-309
  - src/harpia/install/updater.py:284-303
  - src/harpia/install/updater.py:253-255
  - tests/test_install_update_stable.py:200-206
  - .harpia/tasks/current.md:86-96
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: R2C-002
  level: Low
  position: 1
  summary: Approved byte limits do not bound archive member count or member-name metadata, allowing memory amplification within the size limits
  cause: The extracted-content limit counts only summed regular-file bytes; getmembers() and the normalized-path bookkeeping allocate per-member memory that no approved limit constrains
  impact: An artifact within the 3,567,815-byte compressed limit can contain hundreds of thousands to millions of tiny members or very long pax names, driving getmembers() and path validation into multi-gigabyte memory use and long CPU time before any limit triggers, exhausting resources on the machine running the update
  potential_solution: Propose an operator-approved additional bound (for example a maximum member count and maximum total member-name bytes enforced during the validation pass before any write) and reject excess with the same bounded UpdateError; until such a limit is approved, record the unbounded member-metadata dimension as a known limitation in the task and context.
  references:
  - src/harpia/install/updater.py:47-48
  - src/harpia/install/updater.py:253-282
  - .harpia/tasks/current.md:126-139
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R2C-003
  level: Low
  position: 2
  summary: Hermetic tests never assert temporary cleanup on the stable success path, and malformed release metadata beyond draft=true is untested
  cause: Test additions focus on failure-path cleanup and eligible-but-draft metadata; no success-path test pins the temporary directory to a controlled location and asserts emptiness after a successful update, and no test feeds non-JSON or structurally broken metadata
  impact: The acceptance criterion requiring test coverage of cleanup on success and of malformed metadata is only partially evidenced; a regression that leaked the release temporary directory on success, or one that mishandled a metadata JSON parse error, would keep the suite green
  potential_solution: Add a success-path test that pins tempfile.gettempdir to a controlled directory (as the failure tests already do) and asserts it is empty after update_stable and after the CLI stable flow; add a malformed-metadata case serving invalid JSON and asserting the bounded UpdateError with no candidate creation.
  references:
  - tests/test_install_update_stable.py:46-52
  - tests/test_install_update_stable.py:96-112
  - tests/test_install_update_stable.py:470-502
  - tests/test_install_update_stable.py:524-542
  - .harpia/tasks/current.md:221-222
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R2C-004
  level: Informational
  position: 3
  summary: Stable tag regex accepts leading-zero versions that the release workflow can never produce
  cause: The consumer-side _STABLE_TAG pattern uses v[0-9]+ per component while the release workflow enforces strict (0|[1-9][0-9]*) components for vMAJOR.MINOR.PATCH tags
  impact: An ineligible tag form such as v01.2.3 would be treated as an eligible stable release; no exploitable path follows because assets remain bound to the returned tag, but consumer and producer tag grammars disagree
  potential_solution: Tighten _STABLE_TAG to ^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ to match the producer grammar, and add a metadata case with v01.2.3 asserting rejection; alternatively record the accepted superset explicitly as a known limitation.
  references:
  - src/harpia/install/updater.py:37
  - .github/workflows/release.yml:24-27
  - .harpia/tasks/current.md:183-185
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
- Task: HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 85bd680dad63a96e8500bd163ca442ba8814bf147d835e416cae033bcf97f6ae

## Finding Medium — R2C-001

- Level: Medium
- Position: 0
- Summary: Extraction silently accepts internally corrupt or truncated release archives, producing a partial or corrupt source tree with no error
- Cause: _extract_release never verifies that each member's copied byte count equals its declared size and never distinguishes a clean tar end-of-archive from an early EOF; tarfile treats a member stream cut short by a desynchronized deflate stream as a clean archive end
- Impact: A checksum-consistent but corrupt artifact can yield a silently incomplete or corrupt source tree that still passes canonical source validation when marker files survive; the incomplete tree is then built into a wheel and may be promoted as the active managed environment with no diagnostic
- Evidence: Supplemental probes in /tmp/opencode/HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001/reviewer-2 over production _extract_release: byte-flip mutations inside the deflate stream of a realistic git archive (95 tracked files, markers early) were silently accepted as partial extractions in 290 sampled cases, 190 of which still passed Updater._validate_source (example: offset 1072 extracted 34 of 95 files, all markers intact, templates/tests/docs and src/harpia/sub/mod.py dropped); single-file content corruption was likewise silent (corrupt_files=1 with no error); behavior reproduced identically on Python 3.11.0rc1
- References:
  - src/harpia/install/updater.py:248-309
  - src/harpia/install/updater.py:284-303
  - src/harpia/install/updater.py:253-255
  - tests/test_install_update_stable.py:200-206
  - .harpia/tasks/current.md:86-96
- Violated criterion: DEV-006B-002 approved plan: validate all members before writing, reject unsafe input and never silently skip it, and convert archive and ordinary I/O failures into bounded UpdateError; acceptance criterion that extraction enforces the restricted tar contract and that unsafe or invalid archive members fail closed before candidate creation
- Detail: The copy loop at updater.py:284-303 enforces only a ceiling on actual bytes copied (copied > _MAX_EXTRACTED) and never a floor: when the gzip stream ends early because a deflate error is silently converted into a short member stream, source.read returns b'' and the loop exits with a short file written under 'xb' and no error. Likewise, getmembers() at line 253 treats a short read as a clean end-of-archive (tarfile EOFHeaderError path), so a truncated member list is returned and fully validated as if complete; no end-of-archive marker or gzip CRC/ISIZE verification runs over the consumed range. The repository test test_corrupt_deflate_stream_is_reported_as_update_error covers only a corruption variant that raises, so the suite cannot distinguish this silent class. Reachability is limited: the artifact is SHA256-verified against SHA256SUMS before extraction, so transit corruption is rejected; the trigger is an artifact whose published bytes are themselves internally corrupt (origin-side corruption before hashing, or a compromised origin, which the task explicitly acknowledges the checksum cannot authenticate). Even under that limitation, the approved contract requires rejection or a bounded error, not silent success, and the impact is a silently incomplete promoted installation rather than a clean failure. The existing candidate and final import checks reduce but do not close the gap, since files not exercised by pip check and the two module imports can be missing or corrupt while verification passes.
- Potential solution: After the copy loop, verify each regular member's copied byte count equals member.size and raise UpdateError on mismatch; after getmembers(), confirm the archive ended with a genuine end-of-archive marker rather than a short read (for example by requiring tarfile to have consumed the stream, or by reading the underlying gzip stream to EOF and converting gzip BadGzipFile, EOFError, and zlib.error into UpdateError so the CRC and ISIZE trailer are actually checked). Add a regression test with a bit-flipped deflate stream that asserts bounded failure and no extracted output.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 203.958280995721
- Token usage: input: 2500; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.65; probabilities: evidence_missing=0.15, reachable=0.8, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Low — R2C-002

- Level: Low
- Position: 1
- Summary: Approved byte limits do not bound archive member count or member-name metadata, allowing memory amplification within the size limits
- Cause: The extracted-content limit counts only summed regular-file bytes; getmembers() and the normalized-path bookkeeping allocate per-member memory that no approved limit constrains
- Impact: An artifact within the 3,567,815-byte compressed limit can contain hundreds of thousands to millions of tiny members or very long pax names, driving getmembers() and path validation into multi-gigabyte memory use and long CPU time before any limit triggers, exhausting resources on the machine running the update
- Evidence: Supplemental probe in /tmp/opencode/HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001/reviewer-2: a 120,606-byte gzip containing 20,000 empty members passed _extract_release in 1.69 s writing 20,001 entries with no limit triggered; linear scaling to the 3,567,815-byte compressed cap implies several hundred thousand members, and highly repetitive long names compress far better still
- References:
  - src/harpia/install/updater.py:47-48
  - src/harpia/install/updater.py:253-282
  - .harpia/tasks/current.md:126-139
- Violated criterion: DEV-006B-004 approved plan intent to reject excess before candidate creation and bound extraction resources; corrective objective of bounded streaming and bounded extraction within the approved limits
- Detail: The implementation enforces the two operator-approved byte limits exactly as written (declared sizes before extraction at updater.py:274-277 and actual bytes copied at 297-302), so the letter of the approved limits is honored; the gap is that member count and member-name bytes are a third unbounded dimension the limit definition does not cover. _MAX_EXTRACTED bounds only regular-file content, so zero-size members and large normalized path tuples cost memory without consuming the budget. Exploitation requires an artifact whose bytes match the published SHA256SUMS, so this is the same origin-trust limitation the task records, and the practical risk is local denial of service during update rather than installation corruption. Because the size limits are operator-approved values, closing this gap needs an operator decision on an additional bound (member count and/or total path bytes) rather than a unilateral implementation change.
- Potential solution: Propose an operator-approved additional bound (for example a maximum member count and maximum total member-name bytes enforced during the validation pass before any write) and reject excess with the same bounded UpdateError; until such a limit is approved, record the unbounded member-metadata dimension as a known limitation in the task and context.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 176.03631000383757
- Token usage: input: 2067; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.85; margin=0.76; probabilities: aligned=0.85, inconsistent=0.05, insufficient=0.09, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.93; margin=0.89; probabilities: conflict=0.04, outside=0.03, unclear=0.0, within=0.93
  - reachability: choice=evidence_missing; dominant_probability=0.49; margin=0.1; probabilities: evidence_missing=0.49, reachable=0.39, unclear=0.06, unreachable=0.06
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.53; margin=0.14; probabilities: defensive_only=0.08, overengineering=0.0, proportionate=0.39, scope_expansion=0.53, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.75; margin=0.58; probabilities: aligned=0.75, mismatch=0.17, missing=0.07, unclear=0.01

## Finding Low — R2C-003

- Level: Low
- Position: 2
- Summary: Hermetic tests never assert temporary cleanup on the stable success path, and malformed release metadata beyond draft=true is untested
- Cause: Test additions focus on failure-path cleanup and eligible-but-draft metadata; no success-path test pins the temporary directory to a controlled location and asserts emptiness after a successful update, and no test feeds non-JSON or structurally broken metadata
- Impact: The acceptance criterion requiring test coverage of cleanup on success and of malformed metadata is only partially evidenced; a regression that leaked the release temporary directory on success, or one that mishandled a metadata JSON parse error, would keep the suite green
- Evidence: tests/test_install_update_stable.py asserts temporary-directory emptiness only in test_non_ascii_checksum_cli_error_is_bounded_and_preserves_installation (lines 524-542) and test_stable_failure_preserves_environment_and_cleans_release (lines 668-693), both failure paths; the success-path tests test_gitless_stable_archive_reaches_candidate_promotion (line 96) and test_cli_stable_resolves_once_and_promotes_gitless_source (line 470) assert no cleanup; the only malformed-metadata case is draft=true in test_invalid_release_fails_closed_without_fallback (lines 46-52)
- References:
  - tests/test_install_update_stable.py:46-52
  - tests/test_install_update_stable.py:96-112
  - tests/test_install_update_stable.py:470-502
  - tests/test_install_update_stable.py:524-542
  - .harpia/tasks/current.md:221-222
- Violated criterion: DEV-006B-005 and the acceptance criterion that hermetic tests cover the listed paths including cleanup on success/failure and malformed metadata
- Detail: Success-path cleanup is deterministic TemporaryDirectory behavior today, so this is an evidence gap rather than an observed defect; however the corrective acceptance criteria explicitly demand coverage of cleanup on success/failure and of malformed metadata, and the DEV-006B-005 lesson was precisely that green tests failed to exercise promised behavior at public boundaries. The invalid JSON metadata path (json.loads failure at updater.py:176-179) is implemented and bounded but has no oracle distinguishing it from a regression. Supplemental probes I ran confirmed the current implementation does clean the release temporary directory and converts metadata errors to UpdateError, so the gap is test evidence only.
- Potential solution: Add a success-path test that pins tempfile.gettempdir to a controlled directory (as the failure tests already do) and asserts it is empty after update_stable and after the CLI stable flow; add a malformed-metadata case serving invalid JSON and asserting the bounded UpdateError with no candidate creation.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 208.1322320009349
- Token usage: input: 2013; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.65; margin=0.32; probabilities: evidence_missing=0.65, reachable=0.33, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Informational — R2C-004

- Level: Informational
- Position: 3
- Summary: Stable tag regex accepts leading-zero versions that the release workflow can never produce
- Cause: The consumer-side _STABLE_TAG pattern uses v[0-9]+ per component while the release workflow enforces strict (0|[1-9][0-9]*) components for vMAJOR.MINOR.PATCH tags
- Impact: An ineligible tag form such as v01.2.3 would be treated as an eligible stable release; no exploitable path follows because assets remain bound to the returned tag, but consumer and producer tag grammars disagree
- Evidence: src/harpia/install/updater.py:37 defines _STABLE_TAG as ^v[0-9]+\.[0-9]+\.[0-9]+$, which fullmatches v01.2.3; .github/workflows/release.yml validates ^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ before publishing, so the accepted set of the updater is a strict superset of producible tags
- References:
  - src/harpia/install/updater.py:37
  - .github/workflows/release.yml:24-27
  - .harpia/tasks/current.md:183-185
- Violated criterion: The release contract that stable mode selects strict vMAJOR.MINOR.PATCH tags and fails closed on invalid latest metadata (task 006B context and release.yml producer grammar)
- Detail: A leading-zero tag cannot be created by the release workflow, and a manually created release with such a tag would require repository write access, which the trust model already treats as origin control. The finding records a strictness mismatch between the validated producer grammar and the consumer eligibility check, not a reachable failure; aligning the regex would make the fail-closed claim for invalid tags exactly true rather than approximately true.
- Potential solution: Tighten _STABLE_TAG to ^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ to match the producer grammar, and add a metadata case with v01.2.3 asserting rejection; alternatively record the accepted superset explicitly as a known limitation.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 173.19564599893056
- Token usage: input: 1855; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, inconsistent=0.05, insufficient=0.03, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.91; probabilities: conflict=0.01, outside=0.04, unclear=0.0, within=0.95
  - reachability: choice=unreachable; dominant_probability=0.51; margin=0.25; probabilities: evidence_missing=0.19, reachable=0.26, unclear=0.04, unreachable=0.51
  - solution_proportionality: choice=proportionate; dominant_probability=0.86; margin=0.78; probabilities: defensive_only=0.08, overengineering=0.02, proportionate=0.86, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.78; margin=0.61; probabilities: aligned=0.78, mismatch=0.17, missing=0.04, unclear=0.01

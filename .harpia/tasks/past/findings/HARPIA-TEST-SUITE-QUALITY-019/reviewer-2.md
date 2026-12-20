---
participant_id: reviewer-2
task_id: HARPIA-TEST-SUITE-QUALITY-019
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: cce1704a2dc98e6327aac5afc78bece86dc82aa1118880b564de05f8d2376865
findings:
- id: R2-TESTSUITE019-01
  level: Medium
  position: 0
  summary: Required per-candidate duplication and brittleness/value-only classification is missing from the durable record, leaving acceptance criterion 5 only partially evidenced.
  cause: The delivered 88-file inventory is a filename/AST heuristic scan whose declared method explicitly excludes runtime measurements and individual quality judgments, and the durable record carries only one global sentence about assertion-text substitutions instead of the concrete duplication candidates and brittleness candidates with recommended treatment that the developer work package required.
  impact: The duplicated-test dimension has no classification at all, and the 75 files flagged with literal/text assertions carry no disposition, so neither reviewer nor operator can verify from the record that distinct contracts are not duplicated or that literal assertions were actually adjudicated as contracts.
  potential_solution: 'Extend the inventory artifact with an explicit disposition per duplication candidate and per flagged literal/assertion candidate: name the distinct contract protected, mark each candidate contract-protected, treatable, or consolidated, and record the recommended treatment. No code change is required unless the operator then approves consolidation; a single compact table appended to the task record or the /tmp artifact suffices.'
  references:
  - .harpia/tasks/current.md:88
  - .harpia/tasks/current.md:204
  - .harpia/tasks/current.md:254
  - /tmp/opencode/harpia-suite-inventory/file-inventory.json
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R2-TESTSUITE019-02
  level: Low
  position: 1
  summary: owned_process cleanup can replace the originating test failure with a cleanup TimeoutExpired when a descendant escapes the process group and holds the pipes.
  cause: The finally block runs an unconditional second process.communicate(timeout=5) after forced SIGKILL escalation, outside any exception handling; a descendant that leaves the process group (setsid or double-fork) and keeps the inherited stdout/stderr pipe ends open prevents EOF, so that call raises and its exception replaces the one propagating from the test body.
  impact: 'In exactly the abnormal-failure paths the new cleanup tests characterize (startup assertion failure, signal failure, communicate timeout), the reported error becomes a generic cleanup TimeoutExpired and the real failure reason is lost. The tests cannot fail silently: the timeout variant''s expected exception type matches a cleanup TimeoutExpired too, but its later returncode assertion then fails loudly, so the damage is diagnostic attribution, not false green. Escaped-descendant residue itself is the operator-accepted forced-escalation limitation.'
  potential_solution: 'In the finally path, preserve the in-flight body exception: wrap the final communicate in try/except TimeoutExpired and either re-raise the original exception (for example via raise original from None inside an except-Exception guard) or record the cleanup failure as secondary context. In the timeout variant, disambiguate body timeout from cleanup timeout by asserting the timeout value or message. Disclose the masking scenario alongside the existing forced-escalation limitation if no correction is adopted.'
  references:
  - tests/test_remote_installation.py:55
  - tests/test_remote_installation.py:85
  - .harpia/tasks/current.md:200
  - .harpia/tasks/current.md:242
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R2-TESTSUITE019-03
  level: Informational
  position: 2
  summary: The dev-setup registry projection closure assumes every relation is a present skill id and crashes with an opaque KeyError otherwise.
  cause: The projection code iterates each entry's references, dependencies, and conflicts values and indexes entries[pending.pop()] without validating membership or value type, hard-coupling the reference-refresh test to the current registry relation schema.
  impact: 'If a future registry entry references a missing skill id, or stores a relation as a scalar string (which iterates character by character), test_refresh_updates_native_skill_package_reference fails with KeyError(''ghost'') or KeyError on a single character instead of a meaningful diagnostic. Today no failure occurs: all relations across the 75 registry entries resolve to existing skill ids (verified by scan).'
  potential_solution: 'Validate relations before indexing: intersect related ids with entries and fail with an explicit message naming the skill id and relation kind for unknown ids, and reject non-list relation values explicitly. Optionally add a small invariant test asserting the registry relation closure resolves, which also documents the schema assumption.'
  references:
  - tests/test_dev_setup.py:898
  - tests/test_dev_setup.py:886
  - .harpia/tasks/current.md:199
  - .harpia/tasks/current.md:252
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R2-TESTSUITE019-04
  level: Informational
  position: 3
  summary: The new descendant-reaping oracles depend on Linux-only /proc and os.waitid and become vacuous on other POSIX platforms, a strength limit the record does not disclose.
  cause: The cleanup tests prove descendant reaping by asserting absence of /proc/<pid>/stat and use os.waitid for child liveness; on non-Linux POSIX hosts /proc does not exist, so those existence checks pass unconditionally regardless of whether the descendant was actually reaped.
  impact: 'On a macOS or other non-Linux POSIX runner the reaping assertions would pass even if descendants leaked, silently turning the strongest new cleanup oracle into a no-op. The recorded gate ran on Linux (coverage header: platform linux, python 3.14.7-final-0) where the oracles are genuine, so current evidence is valid; the exposure is only unannounced cross-platform weakening.'
  potential_solution: Record the Linux-only oracle strength in the task and final report, and either gate the /proc-based assertions with an explicit platform check that skips meaningfully elsewhere or replace them with an oracle valid per supported platform (for example a waitpid-based child check plus a parent-side wait for the direct child).
  references:
  - tests/test_remote_installation.py:94
  - tests/test_remote_installation.py:132
  - tests/test_remote_installation.py:61
  - .harpia/tasks/current.md:200
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-TEST-SUITE-QUALITY-019
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: cce1704a2dc98e6327aac5afc78bece86dc82aa1118880b564de05f8d2376865

## Finding Medium — R2-TESTSUITE019-01

- Level: Medium
- Position: 0
- Summary: Required per-candidate duplication and brittleness/value-only classification is missing from the durable record, leaving acceptance criterion 5 only partially evidenced.
- Cause: The delivered 88-file inventory is a filename/AST heuristic scan whose declared method explicitly excludes runtime measurements and individual quality judgments, and the durable record carries only one global sentence about assertion-text substitutions instead of the concrete duplication candidates and brittleness candidates with recommended treatment that the developer work package required.
- Impact: The duplicated-test dimension has no classification at all, and the 75 files flagged with literal/text assertions carry no disposition, so neither reviewer nor operator can verify from the record that distinct contracts are not duplicated or that literal assertions were actually adjudicated as contracts.
- Evidence: file-inventory.json declares method 'AST test-function counts and filename/text heuristics; not parameterized collection counts, runtime measurements, or individual quality judgments' and contains only file, boundary_heuristic, test_functions_ast, static_indicators fields, with 'literal/text assertions' flagging 75 of 88 files and no duplication dimension; current.md:254 records only 'Developer reports no defensible assertion-text substitution identified'; no duplication-candidate list exists in the task record or in any artifact.
- References:
  - .harpia/tasks/current.md:88
  - .harpia/tasks/current.md:204
  - .harpia/tasks/current.md:254
  - /tmp/opencode/harpia-suite-inventory/file-inventory.json
- Violated criterion: Acceptance criterion: Heavy, duplicated, brittle, value-only, and environment/concurrency tests have a file/test-level classification with evidence-based rationale; no distinct public contract is removed (current.md:88), and developer work package 7 deliverable 'concrete duplication candidates with distinct contracts protected, brittleness candidates and recommended treatment' (current.md:204).
- Detail: Cross-checking the gate evidence, the heavy dimension is genuinely measured (JUnit parses to 1895 tests, 0 failures/errors/skips, and the per-file aggregates in the record match the artifact exactly) and the environment/concurrency dimension is at least flagged (fifo, timing, subprocess, tree-copy indicators plus the remote-installation cleanup redesign and preserved conditional skips). The gap is narrow but real: the duplication dimension is absent everywhere in the durable record despite being an explicit work-package deliverable, and the brittle/value-only dimension stops at static flags plus one global rejection of substitution, with no per-candidate rationale or recommended treatment. The record honestly labels the scan as not a per-test quality audit, so this is incomplete delivery rather than misrepresentation, but the criterion demands the classification itself. Note also that the tiered workflow's costly-integration tier is described procedurally ('by exact named case and timeout') rather than with a concrete command, a minor residual of the same documentation gap.
- Potential solution: Extend the inventory artifact with an explicit disposition per duplication candidate and per flagged literal/assertion candidate: name the distinct contract protected, mark each candidate contract-protected, treatable, or consolidated, and record the recommended treatment. No code change is required unless the operator then approves consolidation; a single compact table appended to the task record or the /tmp artifact suffices.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 216.37633600039408
- Token usage: input: 2017; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.87; margin=0.77; probabilities: aligned=0.87, inconsistent=0.02, insufficient=0.1, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.56; margin=0.2; probabilities: evidence_missing=0.56, reachable=0.36, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, mismatch=0.04, missing=0.02, unclear=0.0

## Finding Low — R2-TESTSUITE019-02

- Level: Low
- Position: 1
- Summary: owned_process cleanup can replace the originating test failure with a cleanup TimeoutExpired when a descendant escapes the process group and holds the pipes.
- Cause: The finally block runs an unconditional second process.communicate(timeout=5) after forced SIGKILL escalation, outside any exception handling; a descendant that leaves the process group (setsid or double-fork) and keeps the inherited stdout/stderr pipe ends open prevents EOF, so that call raises and its exception replaces the one propagating from the test body.
- Impact: In exactly the abnormal-failure paths the new cleanup tests characterize (startup assertion failure, signal failure, communicate timeout), the reported error becomes a generic cleanup TimeoutExpired and the real failure reason is lost. The tests cannot fail silently: the timeout variant's expected exception type matches a cleanup TimeoutExpired too, but its later returncode assertion then fails loudly, so the damage is diagnostic attribution, not false green. Escaped-descendant residue itself is the operator-accepted forced-escalation limitation.
- Evidence: Isolated probe in /tmp/opencode/HARPIA-TEST-SUITE-QUALITY-019/probe.py using a verbatim copy of the helper: with a TERM-ignoring leader and a setsid descendant holding stdout, a body raising AssertionError('meaningful original failure') surfaced TimeoutExpired(['bash','-c',...], 5) instead of the AssertionError.
- References:
  - tests/test_remote_installation.py:55
  - tests/test_remote_installation.py:85
  - .harpia/tasks/current.md:200
  - .harpia/tasks/current.md:242
- Violated criterion: Developer work package 3 (current.md:200): keep owned children and descendants bounded and preserve real cleanup evidence even if startup assertion, signal, or communicate times out; acceptance criterion 6 (current.md:89): bounded subprocess/timeout cleanup. The continuation-3 disclosure duty (current.md:235, 242) covers orphan residue after forced escalation but not this masking.
- Detail: The group-reuse guard itself is sound: killpg only runs when process.returncode is None, and an unreaped leader (running or zombie) pins its process-group ID, so the earlier architect concern about signaling a reused group is closed; probe 3 confirms wait_for_marker's waitid semantics on Linux, and the five new tests plus the two rewritten remote tests all passed in the gate. The residual defect is the unguarded final communicate: when it raises, a contextmanager finally replaces the in-flight exception. A secondary nuance in test_owned_process_bounds_cleanup_on_failure[timeout] is that the expected exception is matched by type only (subprocess.TimeoutExpired), so a cleanup failure of the same type would satisfy pytest.raises for the wrong reason; the subsequent assert process.returncode == 143 disambiguates in practice. The boundedness contract (2s then 5s) is preserved, which is why this is Low rather than Medium.
- Potential solution: In the finally path, preserve the in-flight body exception: wrap the final communicate in try/except TimeoutExpired and either re-raise the original exception (for example via raise original from None inside an except-Exception guard) or record the cleanup failure as secondary context. In the timeout variant, disambiguate body timeout from cleanup timeout by asserting the timeout value or message. Disclose the masking scenario alongside the existing forced-escalation limitation if no correction is adopted.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 188.1515059940284
- Token usage: input: 2072; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.91; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.03, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.93; margin=0.87; probabilities: conflict=0.01, outside=0.06, unclear=0.0, within=0.93
  - reachability: choice=reachable; dominant_probability=0.71; margin=0.49; probabilities: evidence_missing=0.22, reachable=0.71, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.91; probabilities: defensive_only=0.02, overengineering=0.01, proportionate=0.94, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.68; margin=0.52; probabilities: aligned=0.68, mismatch=0.14, missing=0.16, unclear=0.02

## Finding Informational — R2-TESTSUITE019-03

- Level: Informational
- Position: 2
- Summary: The dev-setup registry projection closure assumes every relation is a present skill id and crashes with an opaque KeyError otherwise.
- Cause: The projection code iterates each entry's references, dependencies, and conflicts values and indexes entries[pending.pop()] without validating membership or value type, hard-coupling the reference-refresh test to the current registry relation schema.
- Impact: If a future registry entry references a missing skill id, or stores a relation as a scalar string (which iterates character by character), test_refresh_updates_native_skill_package_reference fails with KeyError('ghost') or KeyError on a single character instead of a meaningful diagnostic. Today no failure occurs: all relations across the 75 registry entries resolve to existing skill ids (verified by scan).
- Evidence: Probe 2 in /tmp/opencode/HARPIA-TEST-SUITE-QUALITY-019/probe.py running the exact closure logic on a synthetic registry with references: ['ghost'] raised KeyError('ghost'); a scan of libraries/skills/registry.yml found zero relations pointing at nonexistent skill ids.
- References:
  - tests/test_dev_setup.py:898
  - tests/test_dev_setup.py:886
  - .harpia/tasks/current.md:199
  - .harpia/tasks/current.md:252
- Violated criterion: Developer work package 2 and continuation 3 (current.md:199, 244): bounded test-only quality improvements should reduce brittle coupling and must preserve behavioral intent without introducing new fragile assumptions; the change is otherwise compliant (per-test tmp_path copy, assertions intact, full-resource path retained elsewhere).
- Detail: The projection itself is semantically sound on current data: the closure over agent-bound skills plus references/dependencies/conflicts preserves the registry relationships the loader consumes, the safe_dump rewrite is loader-compatible, the test's behavioral assertions (materialized reference content, changed_targets disclosure, refresh update) are unchanged, and the claimed full-resource coverage is real because the non-projected dev-setup tests resolve the true 75-entry resource root through resource_root(). The finding is limited to latent brittleness in a change whose stated purpose includes reducing brittleness; the failure mode is loud, not silent, which keeps this Informational.
- Potential solution: Validate relations before indexing: intersect related ids with entries and fail with an explicit message naming the skill id and relation kind for unknown ids, and reject non-list relation values explicitly. Optionally add a small invariant test asserting the registry relation closure resolves, which also documents the schema assumption.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 207.61669000785332
- Token usage: input: 1783; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.87; probabilities: aligned=0.92, inconsistent=0.03, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.91; probabilities: conflict=0.01, outside=0.04, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.59; probabilities: evidence_missing=0.17, reachable=0.76, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.92; margin=0.88; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.92, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.66; margin=0.49; probabilities: aligned=0.66, mismatch=0.17, missing=0.15, unclear=0.02

## Finding Informational — R2-TESTSUITE019-04

- Level: Informational
- Position: 3
- Summary: The new descendant-reaping oracles depend on Linux-only /proc and os.waitid and become vacuous on other POSIX platforms, a strength limit the record does not disclose.
- Cause: The cleanup tests prove descendant reaping by asserting absence of /proc/<pid>/stat and use os.waitid for child liveness; on non-Linux POSIX hosts /proc does not exist, so those existence checks pass unconditionally regardless of whether the descendant was actually reaped.
- Impact: On a macOS or other non-Linux POSIX runner the reaping assertions would pass even if descendants leaked, silently turning the strongest new cleanup oracle into a no-op. The recorded gate ran on Linux (coverage header: platform linux, python 3.14.7-final-0) where the oracles are genuine, so current evidence is valid; the exposure is only unannounced cross-platform weakening.
- Evidence: tests/test_remote_installation.py:94 asserts not (Path('/proc')/pid/'stat').exists() and tests/test_remote_installation.py:132 asserts not (Path('/proc')/str(process.pid)).exists(); probe 3 confirmed the waitid liveness semantics hold on this Linux host (None while running, waitid_result after exit); the task record discloses forced-escalation reaping limits but not the /proc platform dependence.
- References:
  - tests/test_remote_installation.py:94
  - tests/test_remote_installation.py:132
  - tests/test_remote_installation.py:61
  - .harpia/tasks/current.md:200
- Violated criterion: Developer work package 3 (current.md:200) and continuation 2 (current.md:235): observe reaping where the OS and test parent can actually prove it and disclose exactly what is and is not proved.
- Detail: The file is already POSIX-bound (pty, signal, /proc-adjacent semantics), so this narrows only cross-POSIX portability rather than introducing a new platform surface; on the recorded platform the oracles distinguish a reaped descendant from a leaked one, and probe 3 verified the waitid assertion helper behaves as the tests assume. The defect in evidence terms is that an assertion which would pass even if the behavior were wrong is acceptable only with a disclosure or a platform guard, and neither is present: a non-Linux POSIX host would report green cleanup tests while proving nothing about reaping.
- Potential solution: Record the Linux-only oracle strength in the task and final report, and either gate the /proc-based assertions with an explicit platform check that skips meaningfully elsewhere or replace them with an oracle valid per supported platform (for example a waitpid-based child check plus a parent-side wait for the direct child).

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 195.60519899823703
- Token usage: input: 1821; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.04, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.64; probabilities: evidence_missing=0.15, reachable=0.79, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.9; probabilities: aligned=0.93, mismatch=0.03, missing=0.03, unclear=0.01

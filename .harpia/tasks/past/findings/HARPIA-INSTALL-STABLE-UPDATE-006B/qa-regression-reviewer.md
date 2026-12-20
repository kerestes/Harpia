---
participant_id: qa-regression-reviewer
task_id: HARPIA-INSTALL-STABLE-UPDATE-006B
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 6bf47a96092863b40459d4d11f35a0987a6f285a439b488e8e8a1b2fafaf1eaa
findings:
- id: QA-006B-STABLE-NOGIT-001
  level: High
  position: 0
  summary: Stable updates reject the extracted release before candidate creation.
  cause: update_stable first validates the extracted root with require_git=False, but then passes it to _update_source, which unconditionally revalidates it with the default require_git=True.
  impact: Every normal source archive without a .git directory fails as an invalid checkout, so bare harpia update cannot consume the release format required by the task. The active environment remains unchanged, but the new default update mode is unusable.
  potential_solution: Carry the source-mode requirement into _update_source or avoid revalidating an already validated stable root; retain require_git=True for the explicit development/local API and add an end-to-end stable update test with a .git-free archive.
  references:
  - src/harpia/install/updater.py:365-369
  - src/harpia/install/updater.py:513-550
  - tests/test_install_update_stable.py:82-91
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-006B-PY311-TARFILTER-002
  level: High
  position: 1
  summary: Stable extraction uses a tarfile API unavailable in the supported Python 3.11 runtime.
  cause: update_stable calls TarFile.extractall(..., filter='data'), but the project advertises Python >=3.11 and install.sh explicitly accepts Python 3.11; the extractall filter keyword is not present in Python 3.11.
  impact: On a supported Python 3.11 installation, a valid stable archive raises TypeError during extraction rather than producing a controlled update failure or proceeding to candidate verification. The exception is not caught by the tarfile/OSError handler, so the stable command can escape its normal CLI error boundary.
  potential_solution: Use an extraction implementation compatible with Python 3.11 while retaining explicit member safety checks, or conditionally use the filter keyword only where supported; add a stable-flow compatibility check on every advertised Python version and normalize extraction failures to UpdateError.
  references:
  - src/harpia/install/updater.py:523-545
  - pyproject.toml:10
  - install.sh:17-25
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-006B-CHECKSUM-UTF8-003
  level: Medium
  position: 2
  summary: Malformed checksum bytes escape the stable CLI error boundary.
  cause: The SHA256SUMS response is decoded with .decode('utf-8') outside the resolver's guarded parsing block, while main catches only UpdateError and OSError.
  impact: A malformed non-UTF-8 checksum asset produces an uncaught UnicodeDecodeError/traceback instead of the declared controlled fail-closed update error. No managed candidate is created because the failure is early, but the user-facing failure contract and automation exit behavior are not preserved.
  potential_solution: Catch UnicodeDecodeError around checksum decoding and raise a sanitized UpdateError such as invalid checksum metadata; add a public main() regression test asserting exit 1, stderr-only bounded diagnostics, and unchanged managed state.
  references:
  - src/harpia/install/updater.py:57-108
  - src/harpia/install/updater.py:588-615
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-006B-STABLE-ORACLE-004
  level: Medium
  position: 3
  summary: Focused tests do not exercise the public stable/default mode or its shared lifecycle.
  cause: The added stable tests cover resolve_latest_stable_release, _validate_source(require_git=False), and _validate_dev_checkout in isolation, but never call Updater.update_stable or bare main/CLI with a real stable fake boundary.
  impact: The suite reports stable coverage while remaining regression-blind to the no-Git revalidation defect, Python extraction behavior, temporary-directory cleanup, checksum failure at the public boundary, stable candidate/final verification, and stable rollback/recovery. The CLI test only mocks updater.main for bare update and checks help text, so it cannot distinguish stable mode from the old checkout behavior or verify --dev forwarding.
  potential_solution: Add hermetic public-boundary tests that invoke bare main/CLI and --dev with injected updater/network seams, run a real synthetic .git-free archive through update_stable, assert checksum/metadata/extraction rejection leaves the active environment unchanged, assert temporary cleanup on success/failure, and exercise stable final-verification rollback through the same shared lifecycle.
  references:
  - tests/test_install_update_stable.py:34-116
  - tests/test_cli.py:513-546
  - .harpia/tasks/current.md:151-177
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-INSTALL-STABLE-UPDATE-006B
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 6bf47a96092863b40459d4d11f35a0987a6f285a439b488e8e8a1b2fafaf1eaa

## Finding High — QA-006B-STABLE-NOGIT-001

- Level: High
- Position: 0
- Summary: Stable updates reject the extracted release before candidate creation.
- Cause: update_stable first validates the extracted root with require_git=False, but then passes it to _update_source, which unconditionally revalidates it with the default require_git=True.
- Impact: Every normal source archive without a .git directory fails as an invalid checkout, so bare harpia update cannot consume the release format required by the task. The active environment remains unchanged, but the new default update mode is unusable.
- Evidence: Updater.update_stable calls _validate_source(roots[0], require_git=False) at updater.py:549, then calls _update_source at updater.py:550; _update_source calls _validate_source(repository_root) with the default at updater.py:365-369. A supplemental synthetic probe built a valid four-marker tarball with no .git and observed UpdateError before any candidate was created (candidate_created=False; active interpreter remained old). The focused test at tests/test_install_update_stable.py:82-91 only tests the helper directly and does not traverse update_stable, so it passes despite this defect.
- References:
  - src/harpia/install/updater.py:365-369
  - src/harpia/install/updater.py:513-550
  - tests/test_install_update_stable.py:82-91
- Violated criterion: Stable source validation requires canonical Harpia markers without requiring .git, and bare harpia update must consume the latest eligible stable release.
- Detail: The public stable path extracts a release archive and correctly performs a no-Git validation once, but the shared lifecycle entry point throws that validation away by running the local-checkout validation again. This is observable with the exact artifact shape accepted by the no-Git helper and blocks the shared candidate lifecycle before it starts. The failure is deterministic and independent of release metadata or managed-root state.
- Potential solution: Carry the source-mode requirement into _update_source or avoid revalidating an already validated stable root; retain require_git=True for the explicit development/local API and add an end-to-end stable update test with a .git-free archive.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 195.62040800519753
- Token usage: input: 1798; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.81; probabilities: aligned=0.88, inconsistent=0.07, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.01, outside=0.0, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.68; probabilities: evidence_missing=0.13, reachable=0.81, unclear=0.01, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

## Finding High — QA-006B-PY311-TARFILTER-002

- Level: High
- Position: 1
- Summary: Stable extraction uses a tarfile API unavailable in the supported Python 3.11 runtime.
- Cause: update_stable calls TarFile.extractall(..., filter='data'), but the project advertises Python >=3.11 and install.sh explicitly accepts Python 3.11; the extractall filter keyword is not present in Python 3.11.
- Impact: On a supported Python 3.11 installation, a valid stable archive raises TypeError during extraction rather than producing a controlled update failure or proceeding to candidate verification. The exception is not caught by the tarfile/OSError handler, so the stable command can escape its normal CLI error boundary.
- Evidence: The implementation passes filter='data' at src/harpia/install/updater.py:523-545. pyproject.toml:10 declares >=3.11,<3.16, and install.sh:17-25 and :39-40 explicitly select/describe Python 3.11-3.15. A direct Python 3.11 API probe in the approved environment reported TarFile.extractall(self, path='.', members=None, *, numeric_owner=False), with no filter parameter. The current environment's Python 3.14 signature does include filter, so the architect's recorded full-suite result does not exercise the supported 3.11 branch.
- References:
  - src/harpia/install/updater.py:523-545
  - pyproject.toml:10
  - install.sh:17-25
- Violated criterion: Stable mode must safely extract the release source and the declared verification must preserve supported Linux Python 3.11-3.15 behavior.
- Detail: This is a runtime compatibility failure separate from the no-Git revalidation defect: on Python 3.11 the failure occurs at extraction before the second validation. The except clause only handles tarfile.TarError and OSError; TypeError is not converted into UpdateError, while main catches only UpdateError and OSError. The temporary-directory context still cleans its directory, but the stable update cannot reach the shared lifecycle on the oldest supported interpreter.
- Potential solution: Use an extraction implementation compatible with Python 3.11 while retaining explicit member safety checks, or conditionally use the filter keyword only where supported; add a stable-flow compatibility check on every advertised Python version and normalize extraction failures to UpdateError.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 204.7191110032145
- Token usage: input: 1903; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.87; probabilities: aligned=0.91, inconsistent=0.04, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.69; probabilities: evidence_missing=0.07, reachable=0.8, unclear=0.02, unreachable=0.11
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.92; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.95, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, mismatch=0.05, missing=0.04, unclear=0.0

## Finding Medium — QA-006B-CHECKSUM-UTF8-003

- Level: Medium
- Position: 2
- Summary: Malformed checksum bytes escape the stable CLI error boundary.
- Cause: The SHA256SUMS response is decoded with .decode('utf-8') outside the resolver's guarded parsing block, while main catches only UpdateError and OSError.
- Impact: A malformed non-UTF-8 checksum asset produces an uncaught UnicodeDecodeError/traceback instead of the declared controlled fail-closed update error. No managed candidate is created because the failure is early, but the user-facing failure contract and automation exit behavior are not preserved.
- Evidence: src/harpia/install/updater.py:97-101 decodes the checksum response without catching UnicodeDecodeError; src/harpia/install/updater.py:614-615 catches only UpdateError and OSError. A supplemental fake release probe supplied valid metadata and artifact bytes plus b'\xff' for SHA256SUMS; updater.main escaped with UnicodeDecodeError rather than returning the normal failure status.
- References:
  - src/harpia/install/updater.py:57-108
  - src/harpia/install/updater.py:588-615
- Violated criterion: Malformed or unverifiable stable release metadata must fail closed before managed-installation mutation with the declared CLI failure behavior.
- Detail: The invalid checksum content is an input explicitly covered by the release fail-closed contract. JSON decoding errors are normalized earlier, but equivalent invalid bytes in the checksum asset are not. This makes failure handling dependent on encoding details and causes a traceback at the public update boundary.
- Potential solution: Catch UnicodeDecodeError around checksum decoding and raise a sanitized UpdateError such as invalid checksum metadata; add a public main() regression test asserting exit 1, stderr-only bounded diagnostics, and unchanged managed state.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 170.98813300253823
- Token usage: input: 1715; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.86; margin=0.76; probabilities: evidence_missing=0.1, reachable=0.86, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.94; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.96, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Medium — QA-006B-STABLE-ORACLE-004

- Level: Medium
- Position: 3
- Summary: Focused tests do not exercise the public stable/default mode or its shared lifecycle.
- Cause: The added stable tests cover resolve_latest_stable_release, _validate_source(require_git=False), and _validate_dev_checkout in isolation, but never call Updater.update_stable or bare main/CLI with a real stable fake boundary.
- Impact: The suite reports stable coverage while remaining regression-blind to the no-Git revalidation defect, Python extraction behavior, temporary-directory cleanup, checksum failure at the public boundary, stable candidate/final verification, and stable rollback/recovery. The CLI test only mocks updater.main for bare update and checks help text, so it cannot distinguish stable mode from the old checkout behavior or verify --dev forwarding.
- Evidence: tests/test_install_update_stable.py:34-116 contains four tests and no call to update_stable or updater.main; its no-Git test calls the private helper directly at :91. tests/test_cli.py:513-524 invokes bare update with updater.main replaced by a zero-argument lambda and only asserts registration/help, with no --dev invocation. The architect reports the focused perimeter as 58 passed/1 skipped and the full suite as 1822 passed/71 skipped, but those counts cannot provide the missing public stable-flow oracle because the added tests do not traverse it.
- References:
  - tests/test_install_update_stable.py:34-116
  - tests/test_cli.py:513-546
  - .harpia/tasks/current.md:151-177
- Violated criterion: Focused tests must explicitly cover stable-default and --dev mode behavior, including mode isolation, stable checksum/extraction cleanup, and the shared candidate/promotion/recovery lifecycle.
- Detail: A valid implementation mutant that re-applies require_git=True after stable extraction passes the current stable test file. Likewise, an implementation that keeps bare update on the checkout path or ignores --dev can pass the current CLI test because the mocked main is not inspected for mode or source behavior. The missing boundary is especially material because the implementation defect is already observable only when the full stable flow is called.
- Potential solution: Add hermetic public-boundary tests that invoke bare main/CLI and --dev with injected updater/network seams, run a real synthetic .git-free archive through update_stable, assert checksum/metadata/extraction rejection leaves the active environment unchanged, assert temporary cleanup on success/failure, and exercise stable final-verification rollback through the same shared lifecycle.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 170.19548200187273
- Token usage: input: 1870; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=evidence_missing; dominant_probability=0.41; margin=0.02; probabilities: evidence_missing=0.41, reachable=0.39, unclear=0.06, unreachable=0.14
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.01, missing=0.02, unclear=0.0

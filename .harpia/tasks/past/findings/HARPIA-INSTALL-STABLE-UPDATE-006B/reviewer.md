---
participant_id: reviewer
task_id: HARPIA-INSTALL-STABLE-UPDATE-006B
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: fd1c20471bfa9a404ab92c3194d0ea8da06e491abe7142f98fab03fdce7cf18b
findings:
- id: STABLE-UPDATE-006B-001
  level: High
  position: 0
  summary: Stable releases are rejected because the shared update path re-enables the Git requirement
  cause: update_stable validates the extracted source with require_git=False, but then passes it to _update_source, which unconditionally calls _validate_source with the default require_git=True.
  impact: Every normal source release archive without a .git directory fails before candidate creation, so bare stable update cannot install the release and the stable-mode acceptance path is unusable.
  potential_solution: Carry an explicit source-validation mode into the shared lifecycle (or validate once before entering it) so stable sources retain require_git=False while development sources retain the Git requirement, without weakening the direct development API.
  references:
  - src/harpia/install/updater.py:365-369
  - src/harpia/install/updater.py:546-550
  - .harpia/tasks/current.md:89-91
  - .harpia/tasks/current.md:126-137
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: STABLE-UPDATE-006B-002
  level: High
  position: 1
  summary: Stable extraction is incompatible with the project's Python 3.11 minimum
  cause: The implementation calls tarfile.TarFile.extractall with the filter keyword, an API added after Python 3.11, while the package declares support for Python >=3.11,<3.16.
  impact: On the minimum supported interpreter, every otherwise-valid stable release fails during extraction with an unhandled TypeError, before candidate creation; bare stable update therefore cannot work on a declared supported environment.
  potential_solution: Use a Python-3.11-compatible extraction call after the existing explicit member validation, or feature-detect the filter API and retain equivalent containment/type checks; convert extraction API failures to the bounded UpdateError contract.
  references:
  - src/harpia/install/updater.py:523-545
  - pyproject.toml:10
  - .harpia/tasks/current.md:134-137
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-INSTALL-STABLE-UPDATE-006B
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: fd1c20471bfa9a404ab92c3194d0ea8da06e491abe7142f98fab03fdce7cf18b

## Finding High — STABLE-UPDATE-006B-001

- Level: High
- Position: 0
- Summary: Stable releases are rejected because the shared update path re-enables the Git requirement
- Cause: update_stable validates the extracted source with require_git=False, but then passes it to _update_source, which unconditionally calls _validate_source with the default require_git=True.
- Impact: Every normal source release archive without a .git directory fails before candidate creation, so bare stable update cannot install the release and the stable-mode acceptance path is unusable.
- Evidence: The stable path explicitly allows an extracted source without Git at updater.py:546-550, but _update_source immediately revalidates that same path via _validate_source(repository_root) at updater.py:365-369. The task explicitly requires stable extraction to validate canonical markers without requiring .git.
- References:
  - src/harpia/install/updater.py:365-369
  - src/harpia/install/updater.py:546-550
  - .harpia/tasks/current.md:89-91
  - .harpia/tasks/current.md:126-137
- Violated criterion: Stable downloads and extracts only inside a bounded temporary directory, rejects unsafe archive members, validates canonical Harpia source markers without requiring .git; bare harpia update must use the latest stable release.
- Detail: The first validation in update_stable is correctly configured for a release artifact that has no repository metadata. However, the candidate lifecycle entrypoint does not preserve that mode: _update_source performs its own default validation and requires a .git directory or file. GitHub source archives and the task's isolated stable-artifact requirement do not contain .git, so a valid archive reaches the shared lifecycle and is then rejected as an invalid source. This occurs before the candidate virtual environment is created, leaving the active environment unchanged but making the required stable update behavior fail closed on every ordinary release.
- Potential solution: Carry an explicit source-validation mode into the shared lifecycle (or validate once before entering it) so stable sources retain require_git=False while development sources retain the Git requirement, without weakening the direct development API.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 219.7938909957884
- Token usage: input: 1818; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.66; margin=0.47; probabilities: aligned=0.66, inconsistent=0.19, insufficient=0.12, unclear=0.03
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.56; margin=0.22; probabilities: evidence_missing=0.34, reachable=0.56, unclear=0.03, unreachable=0.07
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding High — STABLE-UPDATE-006B-002

- Level: High
- Position: 1
- Summary: Stable extraction is incompatible with the project's Python 3.11 minimum
- Cause: The implementation calls tarfile.TarFile.extractall with the filter keyword, an API added after Python 3.11, while the package declares support for Python >=3.11,<3.16.
- Impact: On the minimum supported interpreter, every otherwise-valid stable release fails during extraction with an unhandled TypeError, before candidate creation; bare stable update therefore cannot work on a declared supported environment.
- Evidence: updater.py:539 calls archive.extractall(extract_root, filter="data"). pyproject.toml:10 declares requires-python = ">=3.11,<3.16". The exception handler at updater.py:540-545 catches only tarfile.TarError and OSError, so a missing-keyword TypeError is not converted into the bounded UpdateError path.
- References:
  - src/harpia/install/updater.py:523-545
  - pyproject.toml:10
  - .harpia/tasks/current.md:134-137
- Violated criterion: Stable downloads and extracts only inside a bounded temporary directory, rejects unsafe archive members, validates canonical Harpia source markers without requiring .git, and removes temporary material on success and failure.
- Detail: The code performs manual member checks before extraction, but it then relies on the newer filter argument. Python 3.11's tarfile extractall does not accept that keyword. Since 3.11 is within the declared supported range, a stable update on that interpreter raises TypeError rather than producing a bounded UpdateError. The temporary directory context will still clean up, and no managed candidate has yet been promoted, but the required stable mode is unavailable on the minimum supported runtime. This is independent of the .git revalidation defect: even after preserving require_git=False through the shared lifecycle, 3.11 still fails at this call.
- Potential solution: Use a Python-3.11-compatible extraction call after the existing explicit member validation, or feature-detect the filter API and retain equivalent containment/type checks; convert extraction API failures to the bounded UpdateError contract.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 175.63957400125219
- Token usage: input: 1879; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.87; probabilities: aligned=0.92, inconsistent=0.05, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.74; probabilities: evidence_missing=0.1, reachable=0.84, unclear=0.01, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.99, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.87; probabilities: aligned=0.93, mismatch=0.06, missing=0.01, unclear=0.0

---
participant_id: cli-reviewer
task_id: HARPIA-INSTALL-STABLE-UPDATE-006B
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 1c52b55e04029f409f482bb8ec9dca241f3dbb82c2554a2837a7ca6a24cf9205
findings:
- id: CLI-UPDATE-STABLE-NOGIT-001
  level: High
  position: 0
  summary: Bare stable update rejects its own extracted release because the shared lifecycle re-enables the Git requirement.
  cause: update_stable validates the extracted tree with require_git=False, but immediately passes it to _update_source, which calls _validate_source with its default require_git=True.
  impact: Every bare stable update fails after extraction with the canonical-checkout error before candidate creation, so the newly declared stable-default CLI path cannot update any managed installation.
  potential_solution: Carry the source-mode validation result into the shared lifecycle or add an explicit require_git/source-validation parameter to _update_source; keep require_git=True for --dev and require_git=False for the extracted stable artifact.
  references:
  - src/harpia/install/updater.py:235-263
  - src/harpia/install/updater.py:365-369
  - src/harpia/install/updater.py:513-550
  - .harpia/tasks/current.md:126-139
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-UPDATE-STABLE-PY311-002
  level: High
  position: 1
  summary: Stable archive extraction uses the Python 3.12-only tarfile filter argument despite supporting Python 3.11.
  cause: update_stable calls TarFile.extractall(..., filter='data') without a compatibility branch, while pyproject.toml declares Python >=3.11,<3.16.
  impact: On the supported Python 3.11 runtime, every bare stable update raises TypeError during extraction, before candidate creation, and the CLI does not convert it into its bounded update-failure diagnostic.
  potential_solution: Use a version-compatible safe extraction implementation for Python 3.11, or conditionally use the filter keyword only where supported while retaining explicit member validation; normalize any extraction TypeError into UpdateError if it can still occur.
  references:
  - src/harpia/install/updater.py:523-545
  - pyproject.toml:10
  - src/harpia/install/updater.py:588-616
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-UPDATE-MALFORMED-CHECKSUM-DIAGNOSTIC-003
  level: Medium
  position: 2
  summary: Malformed checksum encoding escapes the CLI's bounded error handling.
  cause: SHA256SUMS is decoded as UTF-8 outside a protective exception boundary, and main catches only UpdateError and OSError.
  impact: A stable release with non-UTF-8 checksum metadata terminates with an uncaught UnicodeDecodeError/traceback rather than the command's stderr diagnostic and controlled exit path, even though no managed candidate is created.
  potential_solution: Catch UnicodeDecodeError around checksum decoding and raise UpdateError with the existing sanitized checksum-metadata diagnostic, or broaden the resolver's bounded decode/metadata exception conversion while preserving the generic message.
  references:
  - src/harpia/install/updater.py:57-108
  - src/harpia/install/updater.py:588-616
  - .harpia/tasks/current.md:63-65
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-INSTALL-STABLE-UPDATE-006B
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 1c52b55e04029f409f482bb8ec9dca241f3dbb82c2554a2837a7ca6a24cf9205

## Finding High — CLI-UPDATE-STABLE-NOGIT-001

- Level: High
- Position: 0
- Summary: Bare stable update rejects its own extracted release because the shared lifecycle re-enables the Git requirement.
- Cause: update_stable validates the extracted tree with require_git=False, but immediately passes it to _update_source, which calls _validate_source with its default require_git=True.
- Impact: Every bare stable update fails after extraction with the canonical-checkout error before candidate creation, so the newly declared stable-default CLI path cannot update any managed installation.
- Evidence: Updater.update_stable obtains the extracted root and validates it without Git at updater.py:546-550, then _update_source revalidates the same source at updater.py:365-369 using _validate_source's default Git requirement. Stable archives are explicitly extracted without a .git directory, and the supplemental in-process check returned UpdateError: 'Update requires the current directory to be a valid Harpia source checkout; canonical Harpia source checkout metadata is required' before any candidate lifecycle work.
- References:
  - src/harpia/install/updater.py:235-263
  - src/harpia/install/updater.py:365-369
  - src/harpia/install/updater.py:513-550
  - .harpia/tasks/current.md:126-139
- Violated criterion: Stable source validation requires canonical Harpia package and resource markers but does not require .git; bare harpia update resolves and uses one latest eligible stable release.
- Detail: The stable mode's no-.git validation is not preserved across the shared candidate lifecycle. The first validation correctly permits an extracted release, but _update_source unconditionally applies the development checkout validator again. Consequently, the CLI's bare stable mode is operationally unusable on every supported interpreter: it resolves/downloads/extracts the release and then fails closed before creating or promoting a candidate. The existing --dev path still needs the Git requirement, so the fix should make the shared source update accept an already-validated stable source (or pass the mode explicitly) without weakening --dev validation.
- Potential solution: Carry the source-mode validation result into the shared lifecycle or add an explicit require_git/source-validation parameter to _update_source; keep require_git=True for --dev and require_git=False for the extracted stable artifact.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 177.90942799911136
- Token usage: input: 1870; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.56; probabilities: evidence_missing=0.19, reachable=0.75, unclear=0.02, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding High — CLI-UPDATE-STABLE-PY311-002

- Level: High
- Position: 1
- Summary: Stable archive extraction uses the Python 3.12-only tarfile filter argument despite supporting Python 3.11.
- Cause: update_stable calls TarFile.extractall(..., filter='data') without a compatibility branch, while pyproject.toml declares Python >=3.11,<3.16.
- Impact: On the supported Python 3.11 runtime, every bare stable update raises TypeError during extraction, before candidate creation, and the CLI does not convert it into its bounded update-failure diagnostic.
- Evidence: Stable extraction calls archive.extractall(extract_root, filter='data') at src/harpia/install/updater.py:523-540. The package requirement is Python >=3.11,<3.16 at pyproject.toml:10. Python 3.11's tarfile API does not accept the filter keyword (the keyword was introduced after 3.11), so the exception is outside the caught (tarfile.TarError, OSError) set and also outside main's (UpdateError, OSError) handler at updater.py:614-616.
- References:
  - src/harpia/install/updater.py:523-545
  - pyproject.toml:10
  - src/harpia/install/updater.py:588-616
- Violated criterion: Stable downloads and extracts the source safely on the supported CLI runtime; operational failures return a bounded non-zero CLI result rather than an uncaught exception.
- Detail: The stable path must work across the declared interpreter range. The new extraction call relies on a newer stdlib signature than the project's minimum Python version. On 3.11 this is a deterministic TypeError, not an UpdateError, so a terminal invocation can expose a traceback instead of the documented failure presentation. This is independent of the no-.git defect: after that defect is corrected, 3.11 users will still be unable to consume stable artifacts unless extraction is made version-compatible or the minimum is raised and documented (which is outside this task's stated compatibility).
- Potential solution: Use a version-compatible safe extraction implementation for Python 3.11, or conditionally use the filter keyword only where supported while retaining explicit member validation; normalize any extraction TypeError into UpdateError if it can still occur.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 184.7039920030511
- Token usage: input: 1897; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.77; margin=0.61; probabilities: aligned=0.77, inconsistent=0.16, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.01, outside=0.03, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.6; probabilities: evidence_missing=0.15, reachable=0.75, unclear=0.02, unreachable=0.08
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.92; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.95, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, mismatch=0.03, missing=0.02, unclear=0.0

## Finding Medium — CLI-UPDATE-MALFORMED-CHECKSUM-DIAGNOSTIC-003

- Level: Medium
- Position: 2
- Summary: Malformed checksum encoding escapes the CLI's bounded error handling.
- Cause: SHA256SUMS is decoded as UTF-8 outside a protective exception boundary, and main catches only UpdateError and OSError.
- Impact: A stable release with non-UTF-8 checksum metadata terminates with an uncaught UnicodeDecodeError/traceback rather than the command's stderr diagnostic and controlled exit path, even though no managed candidate is created.
- Evidence: resolve_latest_stable_release executes _http_get(...).decode('utf-8') at src/harpia/install/updater.py:97-101. The supplemental in-process malformed-metadata check produced UnicodeDecodeError ("'utf-8' codec can't decode byte 0xff..."). main handles only (UpdateError, OSError) at updater.py:614-616, so this exception is not translated to 'Harpia update failed: ...'.
- References:
  - src/harpia/install/updater.py:57-108
  - src/harpia/install/updater.py:588-616
  - .harpia/tasks/current.md:63-65
- Violated criterion: Malformed stable-release metadata must fail closed with a clear CLI diagnostic; operational failures must use the declared non-zero command result without an uncaught traceback.
- Detail: The release contract explicitly rejects malformed checksum metadata, but rejection is not sufficient for the terminal contract: invalid bytes are a realistic malformed asset response and currently escape both the resolver's metadata-error handling and the CLI boundary. A script sees an exception-driven failure and a user sees an unbounded traceback rather than the same bounded stderr presentation used for UpdateError failures. The active environment remains untouched, so this is a diagnostics/automation defect rather than a mutation-safety defect.
- Potential solution: Catch UnicodeDecodeError around checksum decoding and raise UpdateError with the existing sanitized checksum-metadata diagnostic, or broaden the resolver's bounded decode/metadata exception conversion while preserving the generic message.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 185.79513399890857
- Token usage: input: 1811; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.94; probabilities: conflict=0.0, outside=0.03, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.83; margin=0.7; probabilities: evidence_missing=0.13, reachable=0.83, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.93; margin=0.87; probabilities: defensive_only=0.06, overengineering=0.0, proportionate=0.93, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.9; margin=0.84; probabilities: aligned=0.9, mismatch=0.06, missing=0.04, unclear=0.0

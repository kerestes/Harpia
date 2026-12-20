---
participant_id: filesystem-reviewer
task_id: HARPIA-INSTALL-SIMPLIFIED-004
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 3e7cca012d46cc613094a7fa29f77759bd5cf8a46f52dce3df2a5a38971bc8de
findings:
- id: FS-004-001
  level: Low
  position: 0
  summary: Reinstall staging copy silently loosens global config permissions from 0600 to the umask default (0644)
  cause: The new staging copy in StagingLifecycle.commit reads the previous config through a safe descriptor but writes it with Path.write_bytes, which creates the staged file subject to the process umask instead of preserving the source file's mode. save_global_config then preserves that copied mode (it chmods its temporary replacement to the existing staged file's mode), so the loosened mode survives into the promoted managed root.
  impact: On a typical Linux umask of 022, every reinstall through the new preservation path returns config.yml world-readable (0644) instead of the 0600 mode Harpia itself creates via mkstemp, silently loosening a pre-existing restrictive permission without notice. The exposed fields (endpoint, model, non-secret auth_reference name, harness lists, model preferences) are not credentials, so impact is limited to local information disclosure to other users on a shared host during and after the reinstall window, including while the staged copy sits in the staging root.
  potential_solution: Capture stat.S_IMODE(os.fstat(source.fileno()).st_mode) during the staged copy and apply it to the staged file (os.chmod or fchmod on the destination descriptor) before/after write_bytes, or create the staged file with os.open(O_CREAT|O_EXCL|O_NOFOLLOW, mode) using the source mode. Add a focused test asserting a 0600 previous config remains 0600 after a reinstall, and consider asserting the staged copy carried into staging continuation has the preserved mode.
  references:
  - src/harpia/install/staging.py:545
  - src/harpia/config/global_config.py:208
  - src/harpia/config/global_config.py:218
  - src/harpia/install/finalization.py:128
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-INSTALL-SIMPLIFIED-004
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 3e7cca012d46cc613094a7fa29f77759bd5cf8a46f52dce3df2a5a38971bc8de

## Finding Low — FS-004-001

- Level: Low
- Position: 0
- Summary: Reinstall staging copy silently loosens global config permissions from 0600 to the umask default (0644)
- Cause: The new staging copy in StagingLifecycle.commit reads the previous config through a safe descriptor but writes it with Path.write_bytes, which creates the staged file subject to the process umask instead of preserving the source file's mode. save_global_config then preserves that copied mode (it chmods its temporary replacement to the existing staged file's mode), so the loosened mode survives into the promoted managed root.
- Impact: On a typical Linux umask of 022, every reinstall through the new preservation path returns config.yml world-readable (0644) instead of the 0600 mode Harpia itself creates via mkstemp, silently loosening a pre-existing restrictive permission without notice. The exposed fields (endpoint, model, non-secret auth_reference name, harness lists, model preferences) are not credentials, so impact is limited to local information disclosure to other users on a shared host during and after the reinstall window, including while the staged copy sits in the staging root.
- Evidence: Supplemental isolated check in /tmp/opencode/HARPIA-INSTALL-SIMPLIFIED-004/check.py (exit 0, not the repo suite): a config created by save_global_config had mode 0o600; after the exact staging write_bytes copy it was 0o644; after finalize_local_installation staging=True it remained 0o644. Code: staging.py:545 uses (stage / CONFIG_FILENAME).write_bytes(source.read()) with no chmod/fchmod, while global_config.py:208 mkstemp creates 0600 and global_config.py:218-219 chmods the replacement temp to S_IMODE of the existing (staged) file.
- References:
  - src/harpia/install/staging.py:545
  - src/harpia/config/global_config.py:208
  - src/harpia/config/global_config.py:218
  - src/harpia/install/finalization.py:128
- Violated criterion: Task Risks: 'preserve validated old config before promotion, avoid exposing secrets' and acceptance 'Preserve secret store; no credentials in process arguments, logs, or config' read together with the filesystem expectation that a reinstall preserving valid existing configuration does not silently loosen its pre-existing restrictive permissions
- Detail: The descriptor-based read at staging.py:534-544 is sound (O_NOFOLLOW|O_NONBLOCK plus fstat regular-file check; supplemental check confirmed a FIFO is rejected without blocking and a symlink raises ELOOP). The defect is only on the write side of the copy: write_bytes creates the staged config.yml with mode 0666 & ~umask and nothing restores the source mode captured from fstat. Because save_global_config deliberately preserves the existing file's mode on replacement (global_config.py:218-219), the 0644 staged mode, not the original 0600, is what the promoted and finalized root receives. Fresh installs are unaffected (finalization writes via save_global_config's mkstemp 0600 path); only reinstalls that copy a previous config are loosened. No test in the diff asserts the resulting file mode: tests/test_install_real.py reinstall tests assert decider values and symlink rejection but not permissions, and tests/test_install_simplified.py likewise checks values only.
- Potential solution: Capture stat.S_IMODE(os.fstat(source.fileno()).st_mode) during the staged copy and apply it to the staged file (os.chmod or fchmod on the destination descriptor) before/after write_bytes, or create the staged file with os.open(O_CREAT|O_EXCL|O_NOFOLLOW, mode) using the source mode. Add a focused test asserting a 0600 previous config remains 0600 after a reinstall, and consider asserting the staged copy carried into staging continuation has the preserved mode.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 249.25235300906934
- Token usage: input: 2316; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.88; margin=0.77; probabilities: conflict=0.01, outside=0.11, unclear=0.0, within=0.88
  - reachability: choice=reachable; dominant_probability=0.89; margin=0.82; probabilities: evidence_missing=0.07, reachable=0.89, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.92; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.95, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.81; margin=0.68; probabilities: aligned=0.81, mismatch=0.13, missing=0.05, unclear=0.01

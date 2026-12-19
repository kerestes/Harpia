---
participant_id: cli-reviewer
task_id: HARPIA-INSTALL-SIMPLIFIED-004-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 61571e2a797ceb0c7282c06488176a75fa77bc8e92b5afe59df3676ced4e0a5c
findings:
- id: CLI-CORR001-HELP-001
  level: Low
  position: 0
  summary: Top-level install.sh --help is rejected instead of showing help.
  cause: The shell wrapper validates the first argument as --dry-run or --apply before dispatching to the argparse parser, so --help never reaches the parser.
  impact: Users invoking the conventional top-level help command receive exit code 2 and only a terse usage error, reducing discoverability of the simplified installer and its options.
  potential_solution: Handle --help (and optionally -h) in install.sh before mode validation, printing the public usage plus the simplified preview/options, or forward it to the Python parser through an explicit help path while preserving the existing exit code 0.
  references:
  - install.sh:9-13
  - src/harpia/install/cli.py:12-26
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-INSTALL-SIMPLIFIED-004-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 61571e2a797ceb0c7282c06488176a75fa77bc8e92b5afe59df3676ced4e0a5c

## Finding Low — CLI-CORR001-HELP-001

- Level: Low
- Position: 0
- Summary: Top-level install.sh --help is rejected instead of showing help.
- Cause: The shell wrapper validates the first argument as --dry-run or --apply before dispatching to the argparse parser, so --help never reaches the parser.
- Impact: Users invoking the conventional top-level help command receive exit code 2 and only a terse usage error, reducing discoverability of the simplified installer and its options.
- Evidence: Supplemental command check: ./install.sh --help exited 2 and emitted "Usage: install.sh --dry-run | install.sh --apply" on stderr; it did not emit the dry-run parser description or an option listing. The same wrapper accepted ./install.sh --dry-run --help and that path exited 0 with the simplified-preview description.
- References:
  - install.sh:9-13
  - src/harpia/install/cli.py:12-26
- Violated criterion: CLI help and discoverability require help text at every command level.
- Detail: The Python installer parser defines -h/--help and describes the simplified preview, but the public shell entrypoint intercepts --help as an invalid mode. This creates two different help contracts: the internal command supports help only after a mode has already been supplied, while the documented/public install.sh command has no working top-level help invocation. The defect is limited to discoverability; the accepted dry-run-specific help path itself was exercised successfully.
- Potential solution: Handle --help (and optionally -h) in install.sh before mode validation, printing the public usage plus the simplified preview/options, or forward it to the Python parser through an explicit help path while preserving the existing exit code 0.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 218.61831100000018
- Token usage: input: 1705; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.87; probabilities: aligned=0.92, inconsistent=0.05, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.78; margin=0.61; probabilities: conflict=0.04, outside=0.17, unclear=0.01, within=0.78
  - reachability: choice=reachable; dominant_probability=0.7; margin=0.5; probabilities: evidence_missing=0.2, reachable=0.7, unclear=0.02, unreachable=0.08
  - solution_proportionality: choice=proportionate; dominant_probability=0.83; margin=0.7; probabilities: defensive_only=0.0, overengineering=0.04, proportionate=0.83, scope_expansion=0.13, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.42; margin=0.03; probabilities: aligned=0.42, mismatch=0.39, missing=0.16, unclear=0.03

---
participant_id: observability-reviewer
task_id: HARPIA-CLI-DIAGNOSTICS-007
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: e9822ce40f4f7ad4fdb233bda7d12d57bb0cb11644fdc8245189a725364745ba
findings:
- id: OBS-001
  level: High
  position: 0
  summary: Diagnostics expose credentials embedded in non-HTTP URL-shaped model identifiers.
  cause: The identifier sanitizer passes through every value not beginning with http:// or https://, despite model identifiers accepting arbitrary URL-shaped strings.
  impact: Both status and doctor emit credential-bearing model values to stdout in text and JSON, exposing credentials to terminal captures and downstream consumers.
  potential_solution: Identify and safely sanitize URL-shaped identifiers with arbitrary schemes, including compound schemes, before presentation while retaining ordinary opaque identifiers; add synthetic canary tests through both CLI commands and output modes for global and reviewer model fields.
  references:
  - src/harpia/engine/use_cases/diagnostics.py:32
  - src/harpia/engine/use_cases/diagnostics.py:127
  - src/harpia/engine/use_cases/diagnostics.py:201
  - src/harpia/adapters/cli/commands/diagnostics.py:26
  - tests/test_diagnostics.py:112
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): observability-reviewer
- Task: HARPIA-CLI-DIAGNOSTICS-007
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: e9822ce40f4f7ad4fdb233bda7d12d57bb0cb11644fdc8245189a725364745ba

## Finding High — OBS-001

- Level: High
- Position: 0
- Summary: Diagnostics expose credentials embedded in non-HTTP URL-shaped model identifiers.
- Cause: The identifier sanitizer passes through every value not beginning with http:// or https://, despite model identifiers accepting arbitrary URL-shaped strings.
- Impact: Both status and doctor emit credential-bearing model values to stdout in text and JSON, exposing credentials to terminal captures and downstream consumers.
- Evidence: A supplemental isolated CliRunner check supplied a valid global harness model preference containing a synthetic credential in a git+https URL. The global configuration was valid and the canary appeared in stdout for both status and doctor, with and without --json. Existing redaction coverage exercises only an https URL.
- References:
  - src/harpia/engine/use_cases/diagnostics.py:32
  - src/harpia/engine/use_cases/diagnostics.py:127
  - src/harpia/engine/use_cases/diagnostics.py:201
  - src/harpia/adapters/cli/commands/diagnostics.py:26
  - tests/test_diagnostics.py:112
- Violated criterion: Text and JSON report corresponding sanitized information; no credential values. Validate URL-shaped identifiers carefully, retaining existing opaque identifier semantics.
- Detail: The guard in _identifier returns non-http(s) strings unchanged before parsing. Global harness model preferences and resolved/materialized reviewer model identifiers are passed to this function and are then serialized directly. Opaque identifier rules allow a git+https URL with userinfo, so a valid configuration containing a credential in such a value reaches all four output variants without redaction. The synthetic check used isolated HOME and XDG directories and asserted canary presence without printing the canary or any real credential. Ordinary non-URL opaque model identifiers still need to retain their existing semantics.
- Potential solution: Identify and safely sanitize URL-shaped identifiers with arbitrary schemes, including compound schemes, before presentation while retaining ordinary opaque identifiers; add synthetic canary tests through both CLI commands and output modes for global and reviewer model fields.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 248.66063400986604
- Token usage: input: 1610; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.85; probabilities: aligned=0.9, inconsistent=0.05, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.85; margin=0.75; probabilities: evidence_missing=0.1, reachable=0.85, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.79; probabilities: defensive_only=0.02, overengineering=0.01, proportionate=0.88, scope_expansion=0.09, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

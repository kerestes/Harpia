---
participant_id: cli-reviewer
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: c96c301b5554071ac5ca625fedd880b18fac4407b6c8fb4d8b5df12321e02115
findings:
- id: CLI-006-001
  level: Medium
  position: 0
  summary: Model output and dry-run diffs silently alter valid opaque identifiers
  cause: The generic recursive redactor treats every question mark or hash in every string as the start of secret-bearing URL data, including opaque reviewer model identifiers.
  impact: Show and JSON consumers receive incorrect identifiers, and a dry-run can present two different changes as identical.
  potential_solution: Use field-aware sanitization that preserves non-secret opaque identifiers and distinctly marks genuinely sensitive URL-shaped values; verify query/hash identifier cases and secret-bearing URL cases together.
  references:
  - src/harpia/adapters/cli/commands/models.py:25
  - src/harpia/adapters/cli/commands/models.py:78
  - src/harpia/adapters/cli/commands/models.py:105
  - src/harpia/config/global_config.py:92
  - src/harpia/agents/reviewer_models.py:11
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-006-002
  level: Medium
  position: 1
  summary: System One endpoint display drops legitimate configured URL paths
  cause: The show presenter reconstructs every endpoint solely from scheme, hostname and port, unconditionally omitting its path.
  impact: Operators and JSON consumers see a different endpoint from the one configured and used, obscuring path-based proxy routing and making endpoint inspection misleading.
  potential_solution: Preserve safe path information or explicitly identify any omitted portion as redacted while preventing credentials in user info, paths, query strings and fragments from leaking; test both safe path and sensitive endpoints.
  references:
  - src/harpia/adapters/cli/commands/models.py:67
  - src/harpia/config/global_config.py:75
  - tests/test_cli_models.py:158
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: c96c301b5554071ac5ca625fedd880b18fac4407b6c8fb4d8b5df12321e02115

## Finding Medium — CLI-006-001

- Level: Medium
- Position: 0
- Summary: Model output and dry-run diffs silently alter valid opaque identifiers
- Cause: The generic recursive redactor treats every question mark or hash in every string as the start of secret-bearing URL data, including opaque reviewer model identifiers.
- Impact: Show and JSON consumers receive incorrect identifiers, and a dry-run can present two different changes as identical.
- Evidence: An isolated synthetic config with global model vendor/model#v1 returned reviewer and raw global model vendor/model#[redacted] from models show --json --global. models set --global --dry-run vendor/model#v2 exited 0 while displaying identical before and after values vendor/model#[redacted]. The original model IDs are accepted by HarnessSettings.
- References:
  - src/harpia/adapters/cli/commands/models.py:25
  - src/harpia/adapters/cli/commands/models.py:78
  - src/harpia/adapters/cli/commands/models.py:105
  - src/harpia/config/global_config.py:92
  - src/harpia/agents/reviewer_models.py:11
- Violated criterion: Show reports each reviewer model and raw scopes with equivalent JSON; dry-run shows the diff; preserve existing validation and opaque identifier semantics without exposing secrets.
- Detail: The URL-query redaction expression runs indiscriminately on nested result strings, even when they are not URLs. Both live and raw assignment values, materialized evidence, and before/after values consequently lose their legitimate suffixes. Distinct changes become indistinguishable and scripts cannot recover the actual configured model. This is separate from required safe redaction of actual credential-bearing values.
- Potential solution: Use field-aware sanitization that preserves non-secret opaque identifiers and distinctly marks genuinely sensitive URL-shaped values; verify query/hash identifier cases and secret-bearing URL cases together.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 262.56058798753656
- Token usage: input: 1654; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.88; margin=0.8; probabilities: evidence_missing=0.08, reachable=0.88, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.97, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Medium — CLI-006-002

- Level: Medium
- Position: 1
- Summary: System One endpoint display drops legitimate configured URL paths
- Cause: The show presenter reconstructs every endpoint solely from scheme, hostname and port, unconditionally omitting its path.
- Impact: Operators and JSON consumers see a different endpoint from the one configured and used, obscuring path-based proxy routing and making endpoint inspection misleading.
- Evidence: With a valid synthetic Ollaya endpoint http://example.test:11435/api, models show --json --global exited 0 and returned endpoint http://example.test:11435, without a redaction indication. The focused endpoint test only asserts a root-only URL.
- References:
  - src/harpia/adapters/cli/commands/models.py:67
  - src/harpia/config/global_config.py:75
  - tests/test_cli_models.py:158
- Violated criterion: Show System One provider, endpoint and model separately as read-only, without exposing secrets; JSON carries equivalent structured information.
- Detail: A valid path can be essential to identify a reverse-proxied decider endpoint. The presenter removes it even when it contains no credentials, yet labels the shortened URL as the endpoint rather than indicating it is partial. Existing tests check port preservation but do not cover a path-bearing endpoint.
- Potential solution: Preserve safe path information or explicitly identify any omitted portion as redacted while preventing credentials in user info, paths, query strings and fragments from leaking; test both safe path and sensitive endpoints.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 303.8691890105838
- Token usage: input: 1549; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.87; margin=0.77; probabilities: evidence_missing=0.1, reachable=0.87, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.91; margin=0.86; probabilities: defensive_only=0.02, overengineering=0.02, proportionate=0.91, scope_expansion=0.05, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

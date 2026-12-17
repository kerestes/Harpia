---
participant_id: cli-reviewer
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: bc97d9560e83a697a4cd2f112887f4392eaca0ea3942da80f7c742ff7a243813
findings:
- id: CLI-CORR-001
  level: Medium
  position: 0
  summary: URL-shaped opaque reviewer model identifiers are still altered in show and dry-run output
  cause: The recursive presenter treats every HTTP(S)-prefixed string as an endpoint and strips its path, query and fragment, regardless of the field's model-identifier semantics.
  impact: Valid distinct models can appear identical in JSON, text and before/after previews, misleading users and scripts about the actual reviewer assignments and proposed change.
  potential_solution: Use field-aware handling for model values versus endpoint values, preserving demonstrably non-secret opaque identifiers while still redacting credential-bearing values; define and test the security/fidelity boundary without printing secrets.
  references:
  - src/harpia/adapters/cli/commands/models.py:25
  - src/harpia/adapters/cli/commands/models.py:91
  - src/harpia/adapters/cli/commands/models.py:126
  - src/harpia/config/global_config.py:92
  - tests/test_cli_models.py:312
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: bc97d9560e83a697a4cd2f112887f4392eaca0ea3942da80f7c742ff7a243813

## Finding Medium — CLI-CORR-001

- Level: Medium
- Position: 0
- Summary: URL-shaped opaque reviewer model identifiers are still altered in show and dry-run output
- Cause: The recursive presenter treats every HTTP(S)-prefixed string as an endpoint and strips its path, query and fragment, regardless of the field's model-identifier semantics.
- Impact: Valid distinct models can appear identical in JSON, text and before/after previews, misleading users and scripts about the actual reviewer assignments and proposed change.
- Evidence: A supplemental isolated CliRunner check configured https://vendor.example/model#variant and invoked models show --json --global: exit 0 displayed https://vendor.example/[redacted] for both reviewer models and the global raw scope. A dry-run set to https://vendor.example/other?variant also exited 0 and displayed the same redacted string for both before and after. Neither identifier contains a synthetic secret.
- References:
  - src/harpia/adapters/cli/commands/models.py:25
  - src/harpia/adapters/cli/commands/models.py:91
  - src/harpia/adapters/cli/commands/models.py:126
  - src/harpia/config/global_config.py:92
  - tests/test_cli_models.py:312
- Violated criterion: Valid opaque model identifiers are faithfully displayed in every show/preview surface; secrets are never printed.
- Detail: HarnessSettings permits these nonempty whitespace-free identifiers. The fix for # and ? handles vendor/model forms but routes all HTTP(S)-prefixed values through endpoint-specific redaction recursively, including reviewer slots, materialized values, raw scopes and before/after values. The test only covers vendor/model prefixes, so it misses valid URL-shaped non-secret identifiers. Preview can incorrectly suggest no difference between distinct models.
- Potential solution: Use field-aware handling for model values versus endpoint values, preserving demonstrably non-secret opaque identifiers while still redacting credential-bearing values; define and test the security/fidelity boundary without printing secrets.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 269.5228369993856
- Token usage: input: 1679; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.59; probabilities: evidence_missing=0.17, reachable=0.76, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

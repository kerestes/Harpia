---
participant_id: qa-regression-reviewer
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 8ce15e72a3d9d44dfabdf736b7fc394015f93d692790af17192119cb629ff7ef
findings:
- id: QA-CORR-001
  level: Medium
  position: 0
  summary: URL-shaped opaque reviewer model identifiers are still redacted in show and previews.
  cause: The presenter recursively treats every HTTP(S)-prefixed string as an endpoint instead of distinguishing reviewer model fields.
  impact: A valid configured model cannot be identified accurately and before/after previews can hide a change, contrary to the display-fidelity acceptance criterion.
  potential_solution: Resolve the fidelity-versus-secret ambiguity for URL-shaped identifiers, implement the agreed field-aware policy, and add CLI-level show/raw/preview regression examples for safe URL-shaped identifiers alongside the existing synthetic-secret checks.
  references:
  - src/harpia/adapters/cli/commands/models.py:25
  - src/harpia/adapters/cli/commands/models.py:91
  - src/harpia/adapters/cli/commands/models.py:126
  - src/harpia/config/global_config.py:92
  - tests/test_cli_models.py:312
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
- Task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 8ce15e72a3d9d44dfabdf736b7fc394015f93d692790af17192119cb629ff7ef

## Finding Medium — QA-CORR-001

- Level: Medium
- Position: 0
- Summary: URL-shaped opaque reviewer model identifiers are still redacted in show and previews.
- Cause: The presenter recursively treats every HTTP(S)-prefixed string as an endpoint instead of distinguishing reviewer model fields.
- Impact: A valid configured model cannot be identified accurately and before/after previews can hide a change, contrary to the display-fidelity acceptance criterion.
- Evidence: A custom isolated CliRunner check set the valid identifier https://provider.example/model#variant successfully and verified it was stored exactly. The update receipt, JSON show reviewer slots and global scope, and dry-run preview all displayed https://provider.example/[redacted] instead. The regression test at tests/test_cli_models.py:312 uses only vendor/model#variant and vendor/model?variant, neither beginning with an HTTP scheme.
- References:
  - src/harpia/adapters/cli/commands/models.py:25
  - src/harpia/adapters/cli/commands/models.py:91
  - src/harpia/adapters/cli/commands/models.py:126
  - src/harpia/config/global_config.py:92
  - tests/test_cli_models.py:312
- Violated criterion: Valid opaque model identifiers are faithfully displayed in every show/preview surface; secrets are never printed.
- Detail: The current validation permits any nonempty identifier without whitespace or controls, including the synthetic URL-shaped identifier. _safe applies _safe_endpoint based solely on the value prefix regardless of the owning field, and _safe_endpoint removes the path and fragment. This affects reviewer slots, materialized values, raw global/local scopes, and mutation receipts. Two distinct identifiers under the same origin can render identically, preventing meaningful preview comparison. The existing opaque-identifier test proves only non-URL-shaped examples and therefore does not detect this defect. Secret-bearing URL test coverage must be retained: because accepted identifiers can also contain secrets, the apparent conflict between universal opaque fidelity and secret redaction should be explicitly resolved rather than printing arbitrary sensitive values.
- Potential solution: Resolve the fidelity-versus-secret ambiguity for URL-shaped identifiers, implement the agreed field-aware policy, and add CLI-level show/raw/preview regression examples for safe URL-shaped identifiers alongside the existing synthetic-secret checks.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 247.5497660052497
- Token usage: input: 1793; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.85; probabilities: aligned=0.91, inconsistent=0.03, insufficient=0.06, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.94; probabilities: conflict=0.02, outside=0.02, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.7; margin=0.45; probabilities: evidence_missing=0.25, reachable=0.7, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.93; margin=0.86; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.93, scope_expansion=0.07, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

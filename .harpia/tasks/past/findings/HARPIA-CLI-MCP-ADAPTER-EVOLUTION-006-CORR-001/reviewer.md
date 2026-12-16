---
participant_id: reviewer
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: fc5e2afdbd2e68b0f5aaeb9b2b2963c8e67094c244be0ecd2765d7aa147533f8
findings:
- id: REV-CORR-001
  level: Low
  position: 0
  summary: URL-shaped opaque reviewer model identifiers are still rewritten to a redacted form on every show and preview surface, so valid identifiers remain misreported and distinct changes can display identically.
  cause: 'The presenter redactor keys on value shape rather than field or credential content: _safe routes every string starting with http:// or https:// into _safe_endpoint (src/harpia/adapters/cli/commands/models.py:25-34), which replaces everything after the origin, including a benign path, with ''/[redacted]'' (src/harpia/adapters/cli/commands/models.py:37-57). Identifier fields therefore receive endpoint-grade redaction, and no delivered test covers a benign URL-shaped identifier; tests/test_cli_models.py:191-201 only exercises a secret-bearing URL-shaped model input and asserts the redacted form as desired behavior.'
  impact: For a valid identifier such as 'https://example.test/m', models show (text, --json, and raw scopes) and set/clear --dry-run before/after lines report 'https://example.test/[redacted]' instead of the configured value; two identifiers differing only in path collapse to the same display, recreating the 'two different changes look identical' harm of CLI-006-001 on this subclass. Secret safety is preserved; the display-fidelity half of the acceptance criterion is not.
  potential_solution: 'Make redaction field-aware: route identifier-bearing fields (reviewer models, raw global/local scopes, before/after preview values) through a redactor that preserves opaque value bytes and removes only credential-shaped components (userinfo before ''@'', query and fragment), while keeping the current endpoint presenter policy for the decider endpoint. Extend the preview/serializer tests with a benign URL-shaped identifier case asserting faithful display alongside the existing secret-bearing case. Alternatively, record the URL-shaped identifier tradeoff explicitly in the task and context as accepted behavior and adjust the acceptance criterion wording, since the current tests assert redaction without stating the benign case.'
  references:
  - src/harpia/adapters/cli/commands/models.py:25
  - src/harpia/adapters/cli/commands/models.py:32
  - src/harpia/adapters/cli/commands/models.py:54
  - tests/test_cli_models.py:191
  - tests/test_cli_models.py:312
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: FS-CORR-001
  level: Low
  position: 1
  summary: Incomplete-rollback reporting drops safe instance-relative recovery paths outside the single hardcoded .harpia/project.yml target.
  cause: 'On ProjectWriteError with nonempty recovery_paths, the local use case maps them through a whitelist: it emits (''.harpia/project.yml'',) only when the metadata target is among the failed paths, otherwise an empty tuple (src/harpia/engine/use_cases/model_configuration.py:155-163). Any other failed path, such as a leftover ''.harpia/.project.yml.<rand>.tmp'' that rollback could not remove (the case named in FS-006-001''s impact), is silently discarded even though it is instance-relative and safe to render. The bounded writer reports every failed path (src/harpia/scaffolding/writer.py:86-103 and 358-363) and even formats them into the exception message (src/harpia/scaffolding/writer.py:43-48), which the CLI never echoes.'
  impact: When rollback fails on a path other than the metadata file, the operator sees the fixed 'Model configuration rollback incomplete.' notice but no recovery path; when both fail, only the metadata path is listed and the leftover temporary remains unreported. The corrective criterion's actionable-recovery deliverable is therefore only partially met, although the fixed notice and the ordinary-failure sanitization are correct.
  potential_solution: Render every recovery path that resolves inside instance.directory as its instance-relative string (for example str(path.relative_to(instance.directory))) while continuing to drop anything outside the instance, and add a deterministic failure-injection case where recovery_paths contains only a leftover instance-relative temporary file, asserting the relative path is shown and that out-of-instance paths are never printed.
  references:
  - src/harpia/engine/use_cases/model_configuration.py:155
  - src/harpia/engine/use_cases/model_configuration.py:157
  - src/harpia/scaffolding/writer.py:43
  - src/harpia/scaffolding/writer.py:86
  - tests/test_cli_models.py:445
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: fc5e2afdbd2e68b0f5aaeb9b2b2963c8e67094c244be0ecd2765d7aa147533f8

## Finding Low — REV-CORR-001

- Level: Low
- Position: 0
- Summary: URL-shaped opaque reviewer model identifiers are still rewritten to a redacted form on every show and preview surface, so valid identifiers remain misreported and distinct changes can display identically.
- Cause: The presenter redactor keys on value shape rather than field or credential content: _safe routes every string starting with http:// or https:// into _safe_endpoint (src/harpia/adapters/cli/commands/models.py:25-34), which replaces everything after the origin, including a benign path, with '/[redacted]' (src/harpia/adapters/cli/commands/models.py:37-57). Identifier fields therefore receive endpoint-grade redaction, and no delivered test covers a benign URL-shaped identifier; tests/test_cli_models.py:191-201 only exercises a secret-bearing URL-shaped model input and asserts the redacted form as desired behavior.
- Impact: For a valid identifier such as 'https://example.test/m', models show (text, --json, and raw scopes) and set/clear --dry-run before/after lines report 'https://example.test/[redacted]' instead of the configured value; two identifiers differing only in path collapse to the same display, recreating the 'two different changes look identical' harm of CLI-006-001 on this subclass. Secret safety is preserved; the display-fidelity half of the acceptance criterion is not.
- Evidence: Supplemental probe in the isolated workspace: 'models set --global https://example.test/m' exits 0 and the stored file keeps the faithful identifier, but a subsequent 'models show --json --global' reports global ['https://example.test/[redacted]'] instead of ['https://example.test/m'] (case C1, recorded as a fidelity failure). Non-URL opaque identifiers with '#' and '?' were verified faithful on text show, JSON, raw scopes, dry-run before/after, and the stored file (cases A1-A4, all PASS). Probe: /tmp/opencode/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001/reviewer-probe/probe.py.
- References:
  - src/harpia/adapters/cli/commands/models.py:25
  - src/harpia/adapters/cli/commands/models.py:32
  - src/harpia/adapters/cli/commands/models.py:54
  - tests/test_cli_models.py:191
  - tests/test_cli_models.py:312
- Violated criterion: Valid opaque model identifiers are faithfully displayed in every show/preview surface; secrets are never printed. (first clause, acceptance criteria of HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001)
- Detail: The named cases of the correction are fixed: identifiers such as 'vendor/model#variant' and 'vendor/model?variant' now flow verbatim through show, --json, raw scopes and dry-run diffs (probe A1-A4), and secret-bearing URL-shaped strings are redacted with no leakage (probe H1, and the delivered test_presenter_redacts_endpoint_parts). The residual is the benign URL-shaped subclass of valid identifiers: validators permit any non-whitespace, non-control string (src/harpia/config/global_config.py:92-104), so 'https://example.test/m' is a valid opaque identifier, yet every display surface reports a different value than configured. The two halves of the acceptance criterion conflict only for genuinely secret-bearing URL-shaped strings; for a benign URL-shaped identifier, faithful display would print no secret, so fidelity is achievable without weakening secret safety (for example by removing only credential-shaped components such as userinfo, query and fragment while preserving the opaque path — the remedy already suggested in REV-002's potential solution). The task asked for field-aware secret redaction, but the delivered redaction is shape-aware and treats identifier fields exactly like endpoint fields. Because the '#'/ '?' cases that motivated CLI-006-001 are corrected, the URL-shaped class is unusual, and the secret-bearing URL case is deliberately redacted by delivered tests, severity is Low; no test or task text records the benign-URL-identifier outcome, so the acceptance criterion as written is not met for that class.
- Potential solution: Make redaction field-aware: route identifier-bearing fields (reviewer models, raw global/local scopes, before/after preview values) through a redactor that preserves opaque value bytes and removes only credential-shaped components (userinfo before '@', query and fragment), while keeping the current endpoint presenter policy for the decider endpoint. Extend the preview/serializer tests with a benign URL-shaped identifier case asserting faithful display alongside the existing secret-bearing case. Alternatively, record the URL-shaped identifier tradeoff explicitly in the task and context as accepted behavior and adjust the acceptance criterion wording, since the current tests assert redaction without stating the benign case.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_too_long
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

## Finding Low — FS-CORR-001

- Level: Low
- Position: 1
- Summary: Incomplete-rollback reporting drops safe instance-relative recovery paths outside the single hardcoded .harpia/project.yml target.
- Cause: On ProjectWriteError with nonempty recovery_paths, the local use case maps them through a whitelist: it emits ('.harpia/project.yml',) only when the metadata target is among the failed paths, otherwise an empty tuple (src/harpia/engine/use_cases/model_configuration.py:155-163). Any other failed path, such as a leftover '.harpia/.project.yml.<rand>.tmp' that rollback could not remove (the case named in FS-006-001's impact), is silently discarded even though it is instance-relative and safe to render. The bounded writer reports every failed path (src/harpia/scaffolding/writer.py:86-103 and 358-363) and even formats them into the exception message (src/harpia/scaffolding/writer.py:43-48), which the CLI never echoes.
- Impact: When rollback fails on a path other than the metadata file, the operator sees the fixed 'Model configuration rollback incomplete.' notice but no recovery path; when both fail, only the metadata path is listed and the leftover temporary remains unreported. The corrective criterion's actionable-recovery deliverable is therefore only partially met, although the fixed notice and the ordinary-failure sanitization are correct.
- Evidence: Supplemental probe injecting ProjectWriteError at the bounded-writer boundary (monkeypatched write_project_files, synthetic fixtures): with recovery_paths=(.harpia/.project.yml.abc123.tmp,) only, 'models set --local' exits 1 and prints exactly 'Model configuration rollback incomplete.' with no recovery path (case G1). With recovery_paths=(.harpia/project.yml, out-of-instance synthetic-secret) the CLI prints 'Recovery paths: [".harpia/project.yml"]' and hides both the absolute root and the synthetic secret (case G2). With empty recovery_paths the generic sanitized message appears (case G3) and metadata bytes are untouched (case G4). Probe: /tmp/opencode/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001/reviewer-probe/probe.py. The repository test tests/test_cli_models.py:444-474 drives only the metadata-target and empty-recovery cases, so the temp-only case has no repository coverage.
- References:
  - src/harpia/engine/use_cases/model_configuration.py:155
  - src/harpia/engine/use_cases/model_configuration.py:157
  - src/harpia/scaffolding/writer.py:43
  - src/harpia/scaffolding/writer.py:86
  - tests/test_cli_models.py:445
- Violated criterion: A local rollback failure surfaces a fixed incomplete-rollback notice and safe instance-relative recovery paths; normal failure stays sanitized. (second deliverable, acceptance criteria of HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001)
- Detail: The headline case of FS-006-001 is corrected: an unrestored metadata file is reported as a fixed, safe, instance-relative path and out-of-instance paths and exception text are never disclosed (probe G2/G3), and the incomplete-versus-ordinary distinction is deterministic and tested. The whitelist approach is deliberately conservative for secrecy — the injected out-of-instance secret path is correctly dropped — but it also drops paths that are unambiguously instance-relative and safe, such as a leftover temporary under .harpia/, which the corrective scope's phrase 'safe instance-relative recovery paths' contemplates and which FS-006-001's impact explicitly named ('or a leftover temporary file'). Reachability in production is narrow: with the single-file write plan, a temp-only recovery failure needs asymmetric rollback failures (for example _remove_created_file failing while _restore_file succeeds, writer.py:86-103), so severity is Low. This is a residual gap of the accepted finding's leftover-temporary case, not a regression and not related to the operator-rejected concurrent parent-swap race, which remains out of scope.
- Potential solution: Render every recovery path that resolves inside instance.directory as its instance-relative string (for example str(path.relative_to(instance.directory))) while continuing to drop anything outside the instance, and add a deterministic failure-injection case where recovery_paths contains only a leftover instance-relative temporary file, asserting the relative path is shown and that out-of-instance paths are never printed.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 336.15735299827065
- Token usage: input: 2431; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.85; probabilities: aligned=0.9, inconsistent=0.05, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.89; margin=0.81; probabilities: conflict=0.03, outside=0.08, unclear=0.0, within=0.89
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.58; probabilities: evidence_missing=0.17, reachable=0.75, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.92; margin=0.84; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.92, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.89; margin=0.8; probabilities: aligned=0.89, mismatch=0.09, missing=0.02, unclear=0.0

---
participant_id: auth-and-secrets-reviewer
task_id: HARPIA-SYSTEMONE-SET-002
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 919c593b3a86fbaba31dd5739ba562effc23d0649b121064898c72cb01904d18
findings:
- id: AUTH-SET-002-001
  level: Low
  position: 0
  summary: Deferred Jev publication handle SecretCommit exposes the credential in its default repr
  cause: SecretCommit is a plain @dataclass (src/harpia/secret_store.py:40-49) holding the validated Jev credential in _secret without repr=False, unlike JevConfig.credential which is explicitly declared field(repr=False) (src/harpia/decider/jev_client.py:73). The new use case retains this handle across the config write in _publish_and_save (src/harpia/engine/use_cases/set_system_one.py:699-726), so any future logging, traceback-local, or diagnostic formatting of the deferred object would print the secret.
  impact: 'No current sink that reprs SecretCommit was found in the repository, so this is a latent hazard rather than a demonstrated leak: if the handle is ever logged or surfaced in diagnostics, the Jev credential would leave the protected 0600 store and appear in logs/output, contradicting the task rule that credentials never appear in output or logs. The supplemental probe confirmed repr() of a SecretCommit constructed with a synthetic canary contains the canary value verbatim.'
  potential_solution: Declare _secret (and consider _previous) with field(repr=False) on SecretCommit, mirroring JevConfig.credential, and add a focused regression test asserting a synthetic secret does not appear in repr(commit). secret_store.py is within this task's whitelist only as needed for safe deferred publication/compensation, so this is a minimal in-scope hardening if the operator accepts it; otherwise record it as a deferred residual.
  references:
  - src/harpia/secret_store.py:40
  - src/harpia/secret_store.py:46
  - src/harpia/decider/jev_client.py:73
  - src/harpia/engine/use_cases/set_system_one.py:699
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: AUTH-SET-002-002
  level: Informational
  position: 1
  summary: Click usage error echoes a value placed after the boolean --credential flag
  cause: The CLI correctly models --credential as a boolean prompt flag (commands/system_one.py:85-94), but when a user mistakenly supplies a separate positional value after it, Typer/Click's usage-error rendering echoes that unexpected argument back to the terminal. The equals form (--credential=<value>) is rejected without echoing, but the space form is echoed in the 'Got unexpected extra argument(s)' usage error.
  impact: 'Limited and user-mediated: the value is one the operator themselves typed into argv (already visible in shell history/process listings), and the protected getpass path is not involved. Incremental harm is that a credential mistakenly pasted after --credential is printed once more into terminal scrollback/session captures by the usage error. No credential entered through the intended protected prompt is affected, and no config, log file, or secret-store write occurs on this path (probe confirmed exit code 2 and no writes).'
  potential_solution: No correction is obvious within the whitelist without custom Click error handling; if the operator judges the residual acceptable, record it as accepted (the value originates from the operator's own argv and the command fails closed with exit 2 and no writes). Optionally, a future CLI-wide change could suppress echoing unexpected argument values in usage errors.
  references:
  - src/harpia/adapters/cli/commands/system_one.py:85
  - src/harpia/engine/use_cases/set_system_one.py:754
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): auth-and-secrets-reviewer
- Task: HARPIA-SYSTEMONE-SET-002
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 919c593b3a86fbaba31dd5739ba562effc23d0649b121064898c72cb01904d18

## Finding Low — AUTH-SET-002-001

- Level: Low
- Position: 0
- Summary: Deferred Jev publication handle SecretCommit exposes the credential in its default repr
- Cause: SecretCommit is a plain @dataclass (src/harpia/secret_store.py:40-49) holding the validated Jev credential in _secret without repr=False, unlike JevConfig.credential which is explicitly declared field(repr=False) (src/harpia/decider/jev_client.py:73). The new use case retains this handle across the config write in _publish_and_save (src/harpia/engine/use_cases/set_system_one.py:699-726), so any future logging, traceback-local, or diagnostic formatting of the deferred object would print the secret.
- Impact: No current sink that reprs SecretCommit was found in the repository, so this is a latent hazard rather than a demonstrated leak: if the handle is ever logged or surfaced in diagnostics, the Jev credential would leave the protected 0600 store and appear in logs/output, contradicting the task rule that credentials never appear in output or logs. The supplemental probe confirmed repr() of a SecretCommit constructed with a synthetic canary contains the canary value verbatim.
- Evidence: Code inspection: @dataclass SecretCommit at secret_store.py:40-49 has no repr exclusion on _secret (line 46), while JevConfig.credential uses field(repr=False) at jev_client.py:73. Supplemental canary probe (isolated /tmp workspace, synthetic values only, values not reproduced here): constructing SecretCommit with a synthetic credential and calling repr() returned text containing the synthetic secret (probe label A_secretcommit_repr_contains_secret=True). Repository grep found no logging of the commit object, so no reachable sink is claimed.
- References:
  - src/harpia/secret_store.py:40
  - src/harpia/secret_store.py:46
  - src/harpia/decider/jev_client.py:73
  - src/harpia/engine/use_cases/set_system_one.py:699
- Violated criterion: Task acceptance: Credentials never appear in arguments, config, output, or logs; credential replacement is confirmed and validated before publication (current.md:53).
- Detail: The deferred-publication design itself is sound in the paths exercised: _publish_and_save defers store.store() under defer_secret_persistence(), saves config first, and only then calls commit.commit() (set_system_one.py:697-726); the production _LocalFileSecretStore honors the deferral ContextVar (secret_store.py:136-143). The residual risk is confined to the handle type: because SecretCommit is generated by dataclass with default repr=True, the credential-bearing _secret field participates in repr. JevConfig in the same codebase already demonstrates the intended convention (field(repr=False)), so SecretCommit is inconsistent with the project's own secret-repr hygiene. Reachability today is limited: grep across src/harpia found no log/print/traceback path that formats a SecretCommit, and the CLI generic handlers print only fixed strings (commands/system_one.py:111-133). The finding is therefore a missing control on a secret-bearing object newly relied upon by this task, not a demonstrated disclosure.
- Potential solution: Declare _secret (and consider _previous) with field(repr=False) on SecretCommit, mirroring JevConfig.credential, and add a focused regression test asserting a synthetic secret does not appear in repr(commit). secret_store.py is within this task's whitelist only as needed for safe deferred publication/compensation, so this is a minimal in-scope hardening if the operator accepts it; otherwise record it as a deferred residual.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 190.24897799863538
- Token usage: input: 2236; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.89; probabilities: conflict=0.01, outside=0.05, unclear=0.0, within=0.94
  - reachability: choice=unreachable; dominant_probability=0.51; margin=0.09; probabilities: evidence_missing=0.05, reachable=0.42, unclear=0.02, unreachable=0.51
  - solution_proportionality: choice=proportionate; dominant_probability=0.77; margin=0.58; probabilities: defensive_only=0.19, overengineering=0.0, proportionate=0.77, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

## Finding Informational — AUTH-SET-002-002

- Level: Informational
- Position: 1
- Summary: Click usage error echoes a value placed after the boolean --credential flag
- Cause: The CLI correctly models --credential as a boolean prompt flag (commands/system_one.py:85-94), but when a user mistakenly supplies a separate positional value after it, Typer/Click's usage-error rendering echoes that unexpected argument back to the terminal. The equals form (--credential=<value>) is rejected without echoing, but the space form is echoed in the 'Got unexpected extra argument(s)' usage error.
- Impact: Limited and user-mediated: the value is one the operator themselves typed into argv (already visible in shell history/process listings), and the protected getpass path is not involved. Incremental harm is that a credential mistakenly pasted after --credential is printed once more into terminal scrollback/session captures by the usage error. No credential entered through the intended protected prompt is affected, and no config, log file, or secret-store write occurs on this path (probe confirmed exit code 2 and no writes).
- Evidence: Supplemental canary probe via Typer CliRunner with synthetic values only: '--credential=<canary>' exited 2 without the canary in output, while '--credential <canary>' exited 2 but the canary appeared in the usage-error output ('canary_in_output=True', output contains 'Got unexpected extra argument(s)'). Code inspection: credential option is bool at commands/system_one.py:85-94 with no custom error rendering; engine combination checks (set_system_one.py:754-763) reject none/ollaya combinations before any prompt or write.
- References:
  - src/harpia/adapters/cli/commands/system_one.py:85
  - src/harpia/engine/use_cases/set_system_one.py:754
- Violated criterion: Task command rule: --credential is a boolean prompt for protected secret input, never argv secret (current.md:36), and acceptance that credentials never appear in arguments/output (current.md:53) — the design satisfies this for the intended paths; only the framework usage-error echo of a user-supplied argv value remains.
- Detail: This is framework behavior shared by Typer commands, not a defect in the credential-entry, validation-before-publication, or deferred-compensation logic reviewed: protected input goes through getpass (secret_store.py:297-307) via TerminalSystemOneInteraction.read_secret (commands/system_one.py:46-47), validation against the provider happens before any publication (set_system_one.py:246-334), and deferred publication with rollback was probe-verified to preserve the old secret and config on commit failure and on config-save failure, and to reject provider discovery responses containing the credential without echoing or persisting it. The finding records only the residual usage-error echo so the operator can disposition it explicitly rather than discovering it later.
- Potential solution: No correction is obvious within the whitelist without custom Click error handling; if the operator judges the residual acceptable, record it as accepted (the value originates from the operator's own argv and the command fails closed with exit 2 and no writes). Optionally, a future CLI-wide change could suppress echoing unexpected argument values in usage errors.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 198.87840899900766
- Token usage: input: 2024; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.04, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.92; probabilities: conflict=0.02, outside=0.03, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.69; margin=0.48; probabilities: evidence_missing=0.21, reachable=0.69, unclear=0.05, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.53; margin=0.28; probabilities: defensive_only=0.14, overengineering=0.07, proportionate=0.53, scope_expansion=0.25, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.72; margin=0.48; probabilities: aligned=0.72, mismatch=0.24, missing=0.03, unclear=0.01

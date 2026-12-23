---
participant_id: reviewer-2
task_id: HARPIA-HARNESS-RECONCILE-002
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 1d2c19a24e2ebbea17cd08bfea3195d96a6d8755a62804548ac82c5e4ef969c8
findings:
- id: R2-HARNESS-001
  level: Medium
  position: 0
  summary: Launcher validation accepts a symlinked managed interpreter
  cause: _launcher_is_valid rejects symlinks in the launcher path but validates the .venv/bin/python target with Path.is_file(), which follows symlinks, and never requires that interpreter to be a regular non-symlink file.
  impact: An attacker or accidental replacement of the managed interpreter with a symlink to an arbitrary executable can still pass the pre-write check. The reconciliation then authorizes external harness configuration to invoke the canonical harpia-mcp launcher, whose shebang execution uses that unverified interpreter, weakening the stated canonical-launcher verification and potentially causing an arbitrary executable to run when a harness starts Harpia.
  potential_solution: Before authorizing registration, lstat the interpreter and require a regular, non-symlink file (and apply the same no-symlink ancestor checks used for the launcher), then compare the verified interpreter path/content as appropriate. Add an isolated regression that replaces .venv/bin/python with a symlink to a synthetic executable and asserts no harness configuration write occurs.
  references:
  - src/harpia/engine/use_cases/harness_reconcile.py:36
  - src/harpia/engine/use_cases/harness_reconcile.py:177
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-HARNESS-RECONCILE-002
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 1d2c19a24e2ebbea17cd08bfea3195d96a6d8755a62804548ac82c5e4ef969c8

## Finding Medium — R2-HARNESS-001

- Level: Medium
- Position: 0
- Summary: Launcher validation accepts a symlinked managed interpreter
- Cause: _launcher_is_valid rejects symlinks in the launcher path but validates the .venv/bin/python target with Path.is_file(), which follows symlinks, and never requires that interpreter to be a regular non-symlink file.
- Impact: An attacker or accidental replacement of the managed interpreter with a symlink to an arbitrary executable can still pass the pre-write check. The reconciliation then authorizes external harness configuration to invoke the canonical harpia-mcp launcher, whose shebang execution uses that unverified interpreter, weakening the stated canonical-launcher verification and potentially causing an arbitrary executable to run when a harness starts Harpia.
- Evidence: The validator checks launcher lstat/bytes and executable status, but only interpreter.is_file() and os.access(interpreter, os.X_OK); Path.is_file() follows a final symlink. The registration path calls this validator immediately before adapter registration, so the accepted state directly authorizes external writes.
- References:
  - src/harpia/engine/use_cases/harness_reconcile.py:36
  - src/harpia/engine/use_cases/harness_reconcile.py:177
- Violated criterion: Expected managed launcher is checked before registration; registration must use the canonical managed MCP launcher rather than an unverified executable path.
- Detail: The check is stronger for the launcher path itself than for the interpreter it embeds. It rejects a symlinked launcher and compares launcher bytes against launcher_content(interpreter,...), but it does not lstat the interpreter or reject a symlinked .venv/bin/python. Because the launcher content intentionally executes that interpreter, a symlink substitution at the interpreter path changes the executable reached by the harness without changing the launcher bytes or causing _launcher_is_valid to fail. This is reachable before any external write: after consent, line 177 invokes the validator and line 181 calls the adapter registration if it returns true. The criterion requires verification before external writes and the task's safe-registration boundary does not authorize an unverified runtime. This is not a concurrency claim; it is a directly accepted filesystem state that the validator currently treats as valid.
- Potential solution: Before authorizing registration, lstat the interpreter and require a regular, non-symlink file (and apply the same no-symlink ancestor checks used for the launcher), then compare the verified interpreter path/content as appropriate. Add an isolated regression that replaces .venv/bin/python with a symlink to a synthetic executable and asserts no harness configuration write occurs.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 259.2240470003162
- Token usage: input: 1925; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.78; margin=0.59; probabilities: evidence_missing=0.19, reachable=0.78, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.91; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.94, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

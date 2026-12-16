---
participant_id: reviewer
task_id: HARPIA-CLI-DIAGNOSTICS-007-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: ddc1261211efa919f8180e90bc172a7611b3ed9591b201699295104e69aedeb8
findings:
- id: HARPIA-CLI-DIAGNOSTICS-007-CORR-001-REV-001
  level: Low
  position: 0
  summary: Reconciliation remedy's trailing sentence period binds to the interpolated project path, so executing the suggested command verbatim targets a nonexistent sibling instead of the resolved project
  cause: The remedy string appends '.' directly after the shlex-quoted resolved root (src/harpia/engine/use_cases/diagnostics.py:273-274 builds 'Inspect the family with harpia reconcile --check {shlex.quote(str(local.directory))}.'), with no delimiter between the executable snippet and the sentence punctuation; POSIX shell word concatenation merges the period into the path token.
  impact: 'Copying the suggested command exactly as presented makes `harpia reconcile --check` target `<resolved>.` rather than the resolved project: on Linux the paste fails with a clean ''Local instance path does not exist'' reconciliation error (or checks the wrong family if a sibling directory literally named `<root>.` exists), and for roots without spaces or metacharacters the unquoted rendering leaves no visual boundary between path and punctuation.'
  potential_solution: Render the remedy so the command is the final text span with no trailing punctuation (or place the period before the command), or always delimit the path with explicit quoting instead of shlex.quote's conditional quoting (e.g. wrap the resolved root in literal single quotes), or adopt the criterion's alternative of clear non-executable instructions naming the resolved root; extend the regression assertion in tests/test_cli_diagnostics.py to parse the unmodified remedy tail to exactly the resolved root rather than stripping trailing characters first.
  references:
  - src/harpia/engine/use_cases/diagnostics.py:273
  - src/harpia/engine/use_cases/diagnostics.py:274
  - tests/test_cli_diagnostics.py:51
  - src/harpia/adapters/cli/commands/reconcile.py:21
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-CLI-DIAGNOSTICS-007-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: ddc1261211efa919f8180e90bc172a7611b3ed9591b201699295104e69aedeb8

## Finding Low — HARPIA-CLI-DIAGNOSTICS-007-CORR-001-REV-001

- Level: Low
- Position: 0
- Summary: Reconciliation remedy's trailing sentence period binds to the interpolated project path, so executing the suggested command verbatim targets a nonexistent sibling instead of the resolved project
- Cause: The remedy string appends '.' directly after the shlex-quoted resolved root (src/harpia/engine/use_cases/diagnostics.py:273-274 builds 'Inspect the family with harpia reconcile --check {shlex.quote(str(local.directory))}.'), with no delimiter between the executable snippet and the sentence punctuation; POSIX shell word concatenation merges the period into the path token.
- Impact: Copying the suggested command exactly as presented makes `harpia reconcile --check` target `<resolved>.` rather than the resolved project: on Linux the paste fails with a clean 'Local instance path does not exist' reconciliation error (or checks the wrong family if a sibling directory literally named `<root>.` exists), and for roots without spaces or metacharacters the unquoted rendering leaves no visual boundary between path and punctuation.
- Evidence: Supplemental isolated probe (/tmp/opencode/HARPIA-CLI-DIAGNOSTICS-007-CORR-001/test_probe.py, run against live code on synthetic fixtures) captured remedy 'Inspect the family with harpia reconcile --check /tmp/.../plainproject.'; shlex.split of the full tail after the lead-in yields the argv token '/tmp/.../plainproject.' with the trailing dot inside the path. For root 'sp ace;$(echo bad)' the remedy is "... --check '/tmp/.../sp ace;$(echo bad)'." and shlex.split of the unmodified tail yields '/tmp/.../sp ace;$(echo bad).', confirming quote-removal concatenation appends '.' even to quoted roots. The repository regression test strips the trailing '.' via removesuffix before shlex.split (tests/test_cli_diagnostics.py:51), encoding period-as-punctuation, so it passes while the verbatim-execution reading diverges from the resolved project for every root shape.
- References:
  - src/harpia/engine/use_cases/diagnostics.py:273
  - src/harpia/engine/use_cases/diagnostics.py:274
  - tests/test_cli_diagnostics.py:51
  - src/harpia/adapters/cli/commands/reconcile.py:21
- Violated criterion: When doctor reports an actionable instance reconciliation warning for a selected --directory, its remedy directs the user to reconcile the resolved project rather than the caller's unrelated working directory. Provide safe and unambiguous presentation for roots with spaces and shell metacharacters, or clear instructions rather than unsafe executable interpolation. Text and JSON reflect same remedy.
- Detail: The correction resolves the core of both accepted findings and this record covers only a residual of the CLI-001 remedy presentation. Verified fixed: the remedy names the resolved project root from resolve_local_instance (project_origin.py:129 returns the marker-bearing ancestor of the resolved path) instead of the caller's working directory; shlex.quote makes the interpolation injection-safe for spaces and shell metacharacters; text and JSON carry the identical remedy (probe: parsed JSON equals the parsed text rows). However, the presentation style chosen is an executable snippet, and its verbatim execution never targets the resolved project: the trailing sentence period sits adjacent to the interpolated word, so shell quote-removal concatenation appends '.' to the path token for quoted roots ('/x/sp ace;$(echo bad).') and for unquoted roots ('/x/plainproject.'). For roots with spaces or metacharacters the quoting keeps the prose boundary visible and safe, so the criterion's named class is met on safety and largely on visual clarity; but for ordinary unquoted roots the boundary is visually indistinguishable and a user copying the command as written is routed to a different path than the resolved project — the same failure mode class as the accepted CLI-001 finding (remedy, when followed, does not reconcile the diagnosed project), albeit deterministically failing (reconcile_instances wraps LocalInstanceNotFoundError in ReconcileInstancesError at src/harpia/engine/use_cases/reconcile_instances.py:250, so the CLI prints 'Reconciliation failed: ...') rather than silently reporting a wrong family. The regression test's removesuffix('.') before shlex.split shows the intended punctuation reading but also masks the ambiguity: recovering the executable boundary requires string surgery the user cannot perform on terminal text. Mitigating reading, recorded for the architect: the period is standard sentence punctuation, the test authors clearly intend it as such, and the criterion explicitly stresses roots with spaces and shell metacharacters, for which quoting is safe; a reviewer could judge criterion 2 satisfied under a prose-only reading. I record the deviation because the criterion demands unambiguous presentation and the remedy invites execution, yet no root shape yields a command that runs as presented against the resolved project. Severity Low proportionate to the deterministic-and-clean failure and the fully verified fixes for QA-001 and CLI-001.
- Potential solution: Render the remedy so the command is the final text span with no trailing punctuation (or place the period before the command), or always delimit the path with explicit quoting instead of shlex.quote's conditional quoting (e.g. wrap the resolved root in literal single quotes), or adopt the criterion's alternative of clear non-executable instructions naming the resolved root; extend the regression assertion in tests/test_cli_diagnostics.py to parse the unmodified remedy tail to exactly the resolved root rather than stripping trailing characters first.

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

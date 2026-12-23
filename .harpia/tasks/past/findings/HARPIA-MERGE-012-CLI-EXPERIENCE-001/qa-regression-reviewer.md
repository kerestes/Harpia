---
participant_id: qa-regression-reviewer
task_id: HARPIA-MERGE-012-CLI-EXPERIENCE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 45b8827f10cf0765234a31bd556267925f6d325b740742411e03c0fb1b60d82f
findings:
- id: QA-MERGE-001
  level: Low
  position: 0
  summary: No public regression test combines preserved native reviewer models with the new configured-assignment report.
  cause: The report assertions exercise a fresh setup or the presenter in isolation, while preservation and retry tests do not assert the CLI assignment report for a divergent preserved reviewer.
  impact: The suite can pass if the merged setup reports native models as configured values, or otherwise misreports assignment specifically when existing reviewer files are preserved, despite this being the merge's explicit cross-branch acceptance concern.
  potential_solution: Add a public CLI regression using a synthetic checkout with valid preserved reviewer targets and a configured assignment that differs from their native contents. Assert successful setup, exact configured values and explicit qualification in output, unchanged native bytes and preserved inventory, then repeat and check for drift.
  references:
  - tests/test_dev_setup.py:1900
  - tests/test_dev_setup.py:2015
  - tests/test_dev_setup.py:2031
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:24
  - .harpia/tasks/current.md:34
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-MERGE-012-CLI-EXPERIENCE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 45b8827f10cf0765234a31bd556267925f6d325b740742411e03c0fb1b60d82f

## Finding Low — QA-MERGE-001

- Level: Low
- Position: 0
- Summary: No public regression test combines preserved native reviewer models with the new configured-assignment report.
- Cause: The report assertions exercise a fresh setup or the presenter in isolation, while preservation and retry tests do not assert the CLI assignment report for a divergent preserved reviewer.
- Impact: The suite can pass if the merged setup reports native models as configured values, or otherwise misreports assignment specifically when existing reviewer files are preserved, despite this being the merge's explicit cross-branch acceptance concern.
- Evidence: The presenter-only test asserts the disclaimer with an independently constructed assignment; the CLI assignment test creates a fresh checkout. The preservation test checks file bytes and a decline failure, but never examines a successful CLI report with divergent preserved native reviewer contents.
- References:
  - tests/test_dev_setup.py:1900
  - tests/test_dev_setup.py:2015
  - tests/test_dev_setup.py:2031
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:24
  - .harpia/tasks/current.md:34
- Violated criterion: Developer setup retains lifecycle inventory/preservation safeguards and reviewer-assignment reporting; verify whether reporting describes configured rather than preserved native models.
- Detail: This is an evidence gap, not an observed production failure. The merge specifically brings together lifecycle preservation and configured reviewer-assignment reporting. A unit call to the presenter proves the fixed disclaimer exists, and the fresh CLI test proves output for newly generated matching files, but neither establishes that a successful public setup reports the configured assignment while preserving reviewer files containing different model values. The existing model-less preservation test inspects engine behavior; it declines replacement with an error or confirms replacement and does not check the successful divergent-preservation report. The integration can regress across this boundary without those assertions distinguishing it.
- Potential solution: Add a public CLI regression using a synthetic checkout with valid preserved reviewer targets and a configured assignment that differs from their native contents. Assert successful setup, exact configured values and explicit qualification in output, unchanged native bytes and preserved inventory, then repeat and check for drift.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 339.2371549998643
- Token usage: input: 1547; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.61; margin=0.26; probabilities: aligned=0.61, inconsistent=0.02, insufficient=0.35, unclear=0.02
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=evidence_missing; dominant_probability=0.97; margin=0.94; probabilities: evidence_missing=0.97, reachable=0.03, unclear=0.0, unreachable=0.0
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0

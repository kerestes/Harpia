---
signature_version: 2
task_id: HARPIA-INSTALL-SIMPLIFIED-004-CORR-001
kind: corrective
status: promoted
date: '2026-12-18'
module: install
objective: Correct accepted simplified-installation findings, principally restore
  global model configuration.
scope_summary: Fix models command HarnessSettings.name breakage, installer prompt
  EOF, staging config mode, installer evidence gaps, and stale docs/help.
keywords:
- corrective
- harness
- install
- models
origin_task: HARPIA-INSTALL-SIMPLIFIED-004
replacement_task: null
accepted_findings:
- cli-004-001
- cli-004-002
- cli-004-003
- fs-004-001
- qa-004-001
- qa-004-002
- rev2-01
result_summary: Corrective simplified-installation cycle completed. Restored global
  model configuration, fixed installer EOF handling for supported empty-input cases,
  preserved config file modes during reinstall, added installer-boundary evidence,
  aligned help and translated installation documentation, and recorded accepted residual
  findings.
verification_summary: 'Focused perimeter: 113 passed, 1 skipped. Architect full suite:
  uv run pytest exit 0, 1762 passed, 104 skipped, 2 warnings, 439.92s. Ruff passed;
  git diff --check passed. Mypy exit 1 with 18 downstream HarnessSettings.name errors
  outside corrective whitelist, explicitly recorded as accepted residual. Reviewer-2,
  reviewer, QA and CLI reports persisted; closed-fd stdin, top-level install.sh help,
  test-oracle, and scope-attribution observations accepted by operator. Final context-reviewer
  updated four context documents; context diff checked with git diff --check.'
source_path: .harpia/tasks/past/2026-12-18-HARPIA-INSTALL-SIMPLIFIED-004.md
---

# Corrective simplified installation findings

## Authorization and lineage
Operator requested this corrective cycle after reviewing HARPIA-INSTALL-SIMPLIFIED-004, mainly REV2-01. Origin task was deprecated and archived at .harpia/tasks/past/2026-12-18-HARPIA-INSTALL-SIMPLIFIED-004.md with its findings bundle. This task addresses only accepted findings below. REV2-02, SEC-INSTALL-SIMPLIFIED-004-001, and REV2-03 are not accepted code corrections here; they remain residuals for later cleanup/restoration. Reviewer was operator-bypassed in origin and remains bypassed here unless operator changes instruction; reviewer-2 is the independent reviewer.

## Lifecycle events
```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-INSTALL-SIMPLIFIED-004
    origin_task: .harpia/tasks/past/2026-12-18-HARPIA-INSTALL-SIMPLIFIED-004.md
    accepted_findings:
      - CLI-004-001
      - QA-004-001
      - REV2-01
      - CLI-004-002
      - CLI-004-003
      - FS-004-001
      - QA-004-002
```

## Acceptance criteria
- [ ] REV2-01: `harpia models show` and global model set/clear work against a valid schema-v1 config without referencing removed HarnessSettings.name; global model_preferences persist and are shown correctly, with project/local behavior unchanged except where the same removed-field breakage must be repaired.
- [ ] CLI-004-001: production installer confirmation with closed/empty stdin exits cleanly with typed not-authorized/stderr behavior, no traceback, and no prompt on stdout; interactive decline remains unchanged.
- [ ] QA-004-001: an Installer.install-boundary test exercises invalid prior config through staging finalization and asserts failure with original root/config unchanged and no promotion.
- [ ] FS-004-001: reinstall staging copy preserves config file mode, demonstrated by a focused 0600 preservation test (or equivalent asserting no loosening).
- [ ] QA-004-002: an Installer.install-boundary reinstall test proves an isolated synthetic secret-store credential survives unchanged and does not appear in config/argv/state/logs.
- [ ] CLI-004-002: dry-run `--help` describes the simplified preview and does not claim onboarding.
- [ ] CLI-004-003: FR/PT installation docs and translated README installer claims align with simplified English behavior, or deviations are explicitly impossible/intentional—expected outcome is alignment.
- [ ] No accepted-finding fix broadens into init/downstream harness restoration, managed-onboarding deletion, schema migration, or new concurrency guarantees. Fresh full-suite, Ruff, diff check and recorded mypy outcome are required before review; remaining downstream mypy errors, if any, are recorded not waived.

## Permitted files
- src/harpia/engine/use_cases/model_configuration.py; src/harpia/adapters/cli/commands/models.py only if needed for the same typed behavior
- src/harpia/install/installer.py, src/harpia/install/cli.py, src/harpia/install/staging.py
- tests/test_cli_models.py, tests/test_install_simplified.py, tests/test_install_real.py, tests/test_install_script.py, tests/test_install_lifecycle_stage1_stage2.py and new focused corrective tests if needed
- docs/installation.md, docs/installation.fr.md, docs/installation.pt-BR.md, README.md, README.fr.md, README.pt-BR.md
Ask architect before any other path. Do not edit context (context-reviewer owns final handoff), tasks, skills, or application code outside this list.

## Verification ownership
Implementer focused tests: run exact affected files with isolated HOME/XDG, at least tests/test_cli_models.py tests/test_install_simplified.py tests/test_install_real.py tests/test_install_script.py tests/test_install_lifecycle_stage1_stage2.py; never full suite.
Architect hard gate after implementer perimeter passes: uv run pytest once; uv run ruff check .; uv run mypy; git diff --check. Record exact exit codes/durations/skips; failures block review unless operator explicitly dispositions them.

## Risks
REV2-01 fix must respect the new multi-harness HarnessSettings fields and not reintroduce global harness.name. Preserve local project model behavior and strict config validation. Staging mode fix must not follow symlinks or weaken O_NOFOLLOW checks. Any code/test change after architect full suite invalidates it.

Gate selector for corrective task: selected yes qa-regression-reviewer, cli-reviewer, filesystem-reviewer, security-reviewer; all others no; unclear none. Four suggested gates require operator choice per two-gate rule before delegation. Launch only after architect full-suite gate passes.
Operator gate choice for corrective cycle: launch only qa-regression-reviewer and cli-reviewer after architect full-suite gate. filesystem-reviewer and security-reviewer are not launched in this corrective cycle; their origin findings FS-004-001 is nevertheless accepted for correction, while SEC-INSTALL-SIMPLIFIED-004-001 remains residual.

## Architect corrective verification
Implementer focused perimeter: 113 passed, 1 skipped. Architect hard gate `uv run pytest` exit 0, 439.92 s: 1762 passed, 104 skipped, 2 warnings. `uv run ruff check .` exit 0. `git diff --check` exit 0. Fresh `uv run mypy` exit 1 in 0.53 s: 18 errors in 6 files, all downstream HarnessSettings.name references (resolve_reviewer_models, initialize_project, implement_stack, dev_setup, bind_skills, diagnostics); model_configuration errors from REV2-01 are gone. Remaining errors are outside corrective whitelist/next restoration and are not waived or claimed passing. Reviewer model resolution returned distinct matched assignments, unattested; explicit model launch parameter not authorized by a particular-model user request, so reviewer-2 launches harness-default with requested assignment recorded only.

## Reviewer disposition update
Operator now authorizes launching the previously bypassed reviewer for this corrective cycle. Launch reviewer and retry cli-reviewer after the prior CLI gate failed due to provider usage limit. Reviewer-2 and qa-regression-reviewer have persisted reports. No application/test changes occurred after the architect suite; reviewer/gate reports are read-only evidence.

## Final corrective review evidence
resume_findings returned four present participants: cli-reviewer, qa-regression-reviewer, reviewer, reviewer-2. Consolidated reports: closed-fd stdin defect (QA High; reviewer-2 Medium duplicate), CLI top-level help Low, test-oracle gap Low, and reviewer scope-attribution High observation. The closed-fd finding is ordered High due confirmed production traceback; REV2-C-001 is duplicate corroboration. The scope observation is classified as out-of-scope/environment pending attribution: the working tree includes origin-task changes, context-review handoff, governance skill correction, and current-task lifecycle edits; implementer reported corrective application changes only within the corrective whitelist. It is not treated as a confirmed corrective code deviation without attribution.
Advisory `harpia_review_findings` was called write-free after consolidation; result `human_review_required` with `finding_malformed` for all four submitted advisory records, no alerts/model/diagnostics. This is recorded as unavailable/uncertain advisory evidence and did not alter severity, correct code, or promote.
No corrective changes or promotion were initiated after review. Operator disposition is pending.

## Operator disposition
Operator approves promotion with accepted residual findings: closed-stdin automation is unsupported; the remaining closed-fd observation is accepted as non-blocking, and top-level `install.sh --help` is accepted because install.sh is not treated as a standalone public command in this scope. Test-oracle gap and scope-attribution observation are accepted residuals. No corrective cycle requested. REV2-02/SEC retained onboarding and REV2-03 downstream mypy errors remain previously recorded residuals. This disposition does not claim the findings were corrected.

## Final context handoff
Context-reviewer updated only .harpia/context/architecture.md, current_state.md, decisions.md, and modules.md. Architect inspected the context diff and confirmed git diff --check exit 0. No application/test changes were made by the handoff. Operator disposition is approval with accepted residuals; promotion may proceed.

---
participant_id: reviewer
task_id: HARPIA-REVIEWER-MODEL-SETUP-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 0fbf5f4329053b281a3f57e7072d73678051b225f8fc7a2f0204af1a163f5082
findings:
- id: reviewer-cancellation-boundary-coverage-gap
  level: Medium
  position: 0
  summary: No fresh regression covers a model-selection cancellation boundary, and the dev-setup cancellation contract is untested entirely.
  cause: The new lifecycle and dev-setup regressions exercise prompts, zero/one/two resolution, global fallback, live resolution, conflict, and replacement-refusal paths, but none drives EOFError, StopIteration, or terminal EOF through the model-selection call site that this change reworked (dev-setup now dispatches to choose_agents_with_fallback inside the unchanged except clauses).
  impact: A future regression in the cancellation contract of `harpia dev setup` (clean 'Project-local model selection was cancelled' failure with nothing written) or in its ValueError-to-DeveloperSetupError mapping would pass the recorded suite unnoticed, so criterion 4's required failure/cancellation boundary coverage is only half met (failure covered, cancellation only for init via a pre-existing test).
  potential_solution: Add dev-setup regressions that (a) raise EOFError and StopIteration from a custom interaction's choose_agents/choose_agents_with_fallback and assert DeveloperSetupError with the cancellation message and no project writes, (b) assert the ValueError mapping to the invalid-model error, and (c) simulate terminal EOF (Abort) through the CLI and assert non-zero exit with no partial checkout state.
  references:
  - src/harpia/engine/use_cases/dev_setup.py:592
  - src/harpia/engine/use_cases/dev_setup.py:606
  - tests/test_reviewer_model_lifecycle.py:1
  - tests/test_dev_setup.py:1
  - tests/test_init_optional_models.py:86
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
- id: reviewer-wheel-limitation-disclosure-gap
  level: Low
  position: 1
  summary: Criterion 5's required disclosure of dependency, resource and platform limitations omits the platform/tooling assumptions of the real wheel regression.
  cause: The implementation handoff discloses only the borrowed test-environment dependencies and possible network build dependencies; tests/test_installed_artifact_provenance.py additionally assumes a POSIX venv layout (venv/bin/python), requires `uv` on PATH via a hard assert rather than a skip, builds with a reset UV_CACHE_DIR so an offline run fails the suite instead of degrading, and uses fixed 60-180s subprocess timeouts.
  impact: On Windows, offline, or resource-constrained runners the regression errors or fails instead of degrading under a stated limitation, and the recorded evidence does not disclose these boundaries as the acceptance criterion explicitly requires.
  potential_solution: Extend the recorded evidence for this test with the POSIX venv-layout assumption, the hard `uv` requirement (or convert it to a skip with a stated reason), the subprocess timeout bounds, and the offline/network failure mode; alternatively move the disclosure into the test module docstring and reference it from the handoff.
  references:
  - tests/test_installed_artifact_provenance.py:42
  - tests/test_installed_artifact_provenance.py:55
  - tests/test_installed_artifact_provenance.py:40
  - tests/test_installed_artifact_provenance.py:118
  - .harpia/tasks/current.md:86
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: reviewer-label-line-style-nonconformance
  level: Low
  position: 2
  summary: Label lines added under the new Reviewers presentation render plain instead of the CLI presentation standard's dim style, while the same change renders other label rows dim.
  cause: 'The change introduces a Reviewers section heading and per-agent `label: value` assignment lines emitted via plain typer.echo, while the identical diff routes the policy summary rows and the dev-setup preview rows through the presenter''s dim Text rows as design.md requires.'
  impact: The init and dev setup outputs only partially conform to the operator-approved CLI presentation standard on lines introduced or newly framed by this change; the visual hierarchy of the Reviewers section deviates from the pinned label-line styling contract.
  potential_solution: Render the new label lines through render_section rows or Text(..., style="dim") consistent with the rows introduced elsewhere in this change, keeping non-TTY output text identical, and optionally extend presentation tests to pin the styling of the Reviewers section rows.
  references:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:361
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:33
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:218
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:98
  - .harpia/context/design.md:33
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-REVIEWER-MODEL-SETUP-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 0fbf5f4329053b281a3f57e7072d73678051b225f8fc7a2f0204af1a163f5082

## Finding Medium — reviewer-cancellation-boundary-coverage-gap

- Level: Medium
- Position: 0
- Summary: No fresh regression covers a model-selection cancellation boundary, and the dev-setup cancellation contract is untested entirely.
- Cause: The new lifecycle and dev-setup regressions exercise prompts, zero/one/two resolution, global fallback, live resolution, conflict, and replacement-refusal paths, but none drives EOFError, StopIteration, or terminal EOF through the model-selection call site that this change reworked (dev-setup now dispatches to choose_agents_with_fallback inside the unchanged except clauses).
- Impact: A future regression in the cancellation contract of `harpia dev setup` (clean 'Project-local model selection was cancelled' failure with nothing written) or in its ValueError-to-DeveloperSetupError mapping would pass the recorded suite unnoticed, so criterion 4's required failure/cancellation boundary coverage is only half met (failure covered, cancellation only for init via a pre-existing test).
- Evidence: Grep over tests/test_dev_setup.py (67 test functions) and tests/test_reviewer_model_lifecycle.py (9 test functions) finds zero references to EOFError, StopIteration, Abort, KeyboardInterrupt, or 'cancelled'. The reworked call site is src/harpia/engine/use_cases/dev_setup.py:592-608 (choose_agents_with_fallback dispatched at line 602-604, wrapped by the except (EOFError, StopIteration) at 606-608 and except ValueError below). The only cancellation regression is the pre-existing tests/test_init_optional_models.py:86 test_model_prompt_cancellation_writes_no_project, which predates this change and covers init only. A supplemental isolated check (synthetic fixtures under /tmp/opencode/HARPIA-REVIEWER-MODEL-SETUP-001/, not the repository suite) confirmed the EOFError/StopIteration/ValueError mappings currently behave as declared, so this is a test-evidence gap, not an observed behavioral defect.
- References:
  - src/harpia/engine/use_cases/dev_setup.py:592
  - src/harpia/engine/use_cases/dev_setup.py:606
  - tests/test_reviewer_model_lifecycle.py:1
  - tests/test_dev_setup.py:1
  - tests/test_init_optional_models.py:86
- Violated criterion: Acceptance criterion 4: 'Fresh isolated project regressions cover init and dev setup, zero/one/two models, ordering and global fallback, changes after setup, stack application, independent live model resolution, actual modified-file protection, repeated behavior and failure/cancellation boundaries.' Cancellation boundaries are not covered by any fresh regression and not at all for dev setup; criterion 1's 'preserve cancellation and automation contracts' also lacks a regression at its changed call site.
- Detail: Criterion 4 enumerates failure/cancellation boundaries among the dimensions the fresh isolated-project regressions must cover. The fresh suite covers the failure side (implement_stack conflict ValueError with custom content and unchanged metadata in tests/test_reviewer_model_lifecycle.py:118-162; DeveloperSetupError on declined replacement in the renamed tests/test_dev_setup.py:1904-1969), but no fresh test exercises a cancellation boundary. For init the boundary is covered only by the unchanged tests/test_init_optional_models.py:86-96 (EOF at the first model prompt -> non-zero exit, no .harpia written). For dev setup there is no cancellation coverage at all, old or new, while the call site changed in this diff: src/harpia/engine/use_cases/dev_setup.py:589-611 now dispatches through the new optional choose_agents_with_fallback before falling back to choose_agents, and the except (EOFError, StopIteration) -> 'Project-local model selection was cancelled.' and except ValueError -> 'Invalid project-local model ...' mappings now wrap a different call than before. Note that on the terminal path click converts EOF into Abort rather than EOFError, so the use-case mapping is exercised only by custom interactions; both layers (terminal Abort and interaction EOFError/StopIteration) are untested for dev setup. My supplemental check in /tmp/opencode/HARPIA-REVIEWER-MODEL-SETUP-001/supplemental_checks.py (custom interactions raising EOFError and StopIteration; a ValueError interaction; an empty-selection interaction) confirmed the mappings and the empty-selection-to-installation-fallback behavior currently work, so severity reflects missing regression evidence at an explicitly enumerated criterion item and a changed call site, not a demonstrated defect.
- Potential solution: Add dev-setup regressions that (a) raise EOFError and StopIteration from a custom interaction's choose_agents/choose_agents_with_fallback and assert DeveloperSetupError with the cancellation message and no project writes, (b) assert the ValueError mapping to the invalid-model error, and (c) simulate terminal EOF (Abort) through the CLI and assert non-zero exit with no partial checkout state.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_budget_exceeded
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

## Finding Low — reviewer-wheel-limitation-disclosure-gap

- Level: Low
- Position: 1
- Summary: Criterion 5's required disclosure of dependency, resource and platform limitations omits the platform/tooling assumptions of the real wheel regression.
- Cause: The implementation handoff discloses only the borrowed test-environment dependencies and possible network build dependencies; tests/test_installed_artifact_provenance.py additionally assumes a POSIX venv layout (venv/bin/python), requires `uv` on PATH via a hard assert rather than a skip, builds with a reset UV_CACHE_DIR so an offline run fails the suite instead of degrading, and uses fixed 60-180s subprocess timeouts.
- Impact: On Windows, offline, or resource-constrained runners the regression errors or fails instead of degrading under a stated limitation, and the recorded evidence does not disclose these boundaries as the acceptance criterion explicitly requires.
- Evidence: tests/test_installed_artifact_provenance.py:42-43 asserts `uv = shutil.which("uv"); assert uv is not None`; :55 uses `venv / "bin/python"` (POSIX layout); :33-41 resets UV_CACHE_DIR to a fresh temp dir so `uv build` needs network build backends on first use; :47, :53, :58, :118 impose timeout=180/60/60/60 on subprocesses. The disclosure in .harpia/tasks/current.md line 86 ('Implementation handoff and advisory triage') names only borrowed test-environment dependencies and possible network build dependencies; no platform limitation is recorded anywhere in the task record or the test module.
- References:
  - tests/test_installed_artifact_provenance.py:42
  - tests/test_installed_artifact_provenance.py:55
  - tests/test_installed_artifact_provenance.py:40
  - tests/test_installed_artifact_provenance.py:118
  - .harpia/tasks/current.md:86
- Violated criterion: Acceptance criterion 5: 'Disclose dependency, resource and platform limitations; investigate any reproduced provenance defect and fix only a demonstrated defect within the permitted perimeter.' The dependency and network parts are disclosed; the platform (and tooling/resource) part is not.
- Detail: The real wheel/install regression itself is sound and honest: it builds a wheel from a disposable copy, installs it into an isolated venv with --no-deps, asserts the installed package and resource roots live inside that venv, byte-compares selected installed sources (agents/materialization.py, agents/reviewer_models.py, engine/use_cases/list_agents.py, adapters/cli/commands/project_lifecycle/interactions.py) and libraries/agents/registry.yml against the copied source, and exercises list_agents with no directory and with an exact valid instance (including instance_id and materialized evidence). The deviation is limited to the disclosure the criterion mandates: the environment boundaries that determine when this regression can run are only partially recorded. The handoff sentence covers 'borrows test-environment dependencies' and 'may require network build dependencies', but not the POSIX venv-layout assumption (venv/bin/python at line 55 would fail on Windows), the hard `uv` availability requirement (line 42-43 fails rather than skips when uv is absent), the fixed subprocess timeouts (lines 47/53/58/118) as a resource bound, and the offline failure mode induced by the fresh UV_CACHE_DIR (line 40). Recording these is cheap and unblocks correct interpretation of a red run on a constrained platform.
- Potential solution: Extend the recorded evidence for this test with the POSIX venv-layout assumption, the hard `uv` requirement (or convert it to a skip with a stated reason), the subprocess timeout bounds, and the offline/network failure mode; alternatively move the disclosure into the test module docstring and reference it from the handoff.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 261.51913100329693
- Token usage: input: 2283; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.82; margin=0.7; probabilities: evidence_missing=0.12, reachable=0.82, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — reviewer-label-line-style-nonconformance

- Level: Low
- Position: 2
- Summary: Label lines added under the new Reviewers presentation render plain instead of the CLI presentation standard's dim style, while the same change renders other label rows dim.
- Cause: The change introduces a Reviewers section heading and per-agent `label: value` assignment lines emitted via plain typer.echo, while the identical diff routes the policy summary rows and the dev-setup preview rows through the presenter's dim Text rows as design.md requires.
- Impact: The init and dev setup outputs only partially conform to the operator-approved CLI presentation standard on lines introduced or newly framed by this change; the visual hierarchy of the Reviewers section deviates from the pinned label-line styling contract.
- Evidence: Newly added plain label lines at src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:361-364 (`typer.echo(f"{agent_id}: ...")`) under the section heading at line 318, and the new `render_section(build_console(), "Reviewers", [])` at src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:33 followed by plain label lines at :34-49; contrast the dim rows the same change introduced at src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:218-222 and src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:98-100. The standard states 'Section titles are bold; `label: value` lines are dim' (.harpia/context/design.md:33-35; src/harpia/adapters/cli/shared/presentation.py:18-21 and render_section at :122-133).
- References:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:361
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:33
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:218
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:98
  - .harpia/context/design.md:33
- Violated criterion: Acceptance criterion 2: 'Both commands follow the existing CLI design standard, preserving machine-readable behavior, non-TTY safety, accessibility and existing command semantics.' The heading mechanism and titles follow the standard, but the new `label: value` lines do not use the standard's dim label styling.
- Detail: The diff shows deliberate conformance work: confirm_policy rows moved from typer.echo to dim Text rows (interactions.py:213-222) and the dev-setup preview rows moved to dim Text with soft_wrap (dev_setup.py:95-100), both matching the standard's 'label: value lines are dim' rule and the render_section row mechanism. However, the per-agent assignment lines added at the end of TerminalInitInteraction.choose_agents (interactions.py:361-364) and the summary/assignment lines sitting under the newly added 'Reviewers' heading in _echo_reviewer_assignment (dev_setup.py:33-49) are exact `label: value` lines emitted via plain typer.echo, so they render flat in TTY output. Machine-readable behavior is unaffected (non-TTY strips styles and the --json path uses emit_json untouched), and pre-existing commands such as `models show` render label lines plainly too, so the enforcement is inconsistent across the CLI; the finding is scoped to lines added or newly framed by this change, where the same diff demonstrates the intended rendering. No test asserts the label styling for these lines (tests/test_reviewer_model_lifecycle.py:67-81 asserts only the section title and redaction).
- Potential solution: Render the new label lines through render_section rows or Text(..., style="dim") consistent with the rows introduced elsewhere in this change, keeping non-TTY output text identical, and optionally extend presentation tests to pin the styling of the Reviewers section rows.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 212.33601199492114
- Token usage: input: 2359; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.03, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.92; probabilities: conflict=0.0, outside=0.04, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.74; margin=0.57; probabilities: evidence_missing=0.17, reachable=0.74, unclear=0.05, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, mismatch=0.05, missing=0.01, unclear=0.0

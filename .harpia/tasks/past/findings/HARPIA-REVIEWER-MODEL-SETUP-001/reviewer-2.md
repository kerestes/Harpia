---
participant_id: reviewer-2
task_id: HARPIA-REVIEWER-MODEL-SETUP-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 17db8779f83965c0293d3df64113dbdc28c73c395f564a1935aa31a13e73b504
findings:
- id: R2-HRMS-01
  level: Low
  position: 0
  summary: A model typed only at the 'Second reviewer model' prompt is applied to reviewer and shared into both slots, contradicting the prompt label.
  cause: TerminalInitInteraction.choose_agents collects non-empty answers into a flat ordered selection list; an empty 'First reviewer model' answer is skipped, so a lone 'Second reviewer model' answer becomes the first selected model and the zero/one/two resolver shares it into both slots. The change delegates TerminalDevSetupInteraction to this chooser, extending the behavior to dev setup.
  impact: A user who leaves 'First reviewer model' blank intending 'keep the default for reviewer, set only reviewer-2' silently gets the typed model on both reviewers and a single shared declaration in .harpia/project.yml; the supported resolution contract cannot express slot-2-only intent, and the prompt labels imply slot binding that does not exist. The post-prompt summary discloses the effective assignment, limiting the damage to informed-but-misled users.
  potential_solution: Either bind answers to slots ('Second reviewer model' requires a first answer, or empty first with non-empty second is rejected as invalid input), or relabel the prompts to make the ordered-selection semantics explicit (e.g. 'First model (reviewer)' / 'Second model (reviewer-2), only when a first model is given'). Any change must update the codifying matrix tests in tests/test_reviewer_model_lifecycle.py and tests/test_init_optional_models.py and stay within the zero/one/two resolver contract, or that contract needs an explicit operator decision to change.
  references:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:329
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:343
  - src/harpia/agents/reviewer_models.py:84
  - tests/test_reviewer_model_lifecycle.py:231
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: R2-HRMS-02
  level: Low
  position: 1
  summary: New per-slot echo lines print model values raw, bypassing the escaping used by adjacent output, and project-local declarations accept control characters.
  cause: The per-slot lines added at the end of TerminalInitInteraction.choose_agents interpolate _safe(model) into an f-string; _safe only redacts http(s) URL credentials and passes other strings unchanged, while the adjacent Local reviewer choice / Effective reviewer models lines escape via json.dumps. AgentModelDeclaration.validate_identifier rejects whitespace but not control characters, unlike HarnessSettings.model_preferences which rejects ord<32 and 127.
  impact: A model identifier containing ANSI/CSI escape sequences (reachable via piped/automated prompt input, and echoed later from a stored .harpia/project.yml through _echo_reviewer_assignment's equally raw echo) is written to the terminal unescaped, enabling terminal escape injection and non-deterministic output on the interactive paths this change touched.
  potential_solution: Render the per-slot values through the same json.dumps(_safe(...)) escaping used by the neighboring summary lines (or a Text-literal renderer in presentation.py), and align AgentModelDeclaration validation with HarnessSettings.model_preferences by rejecting control characters; a minimal fix is output-side escaping only, which does not change the stored-declaration contract.
  references:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:361
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:364
  - src/harpia/config/project_config.py:115
  - src/harpia/config/global_config.py:114
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:36
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: R2-HRMS-03
  level: Low
  position: 2
  summary: The real wheel/install regression omits the required platform limitation disclosure and hard-fails instead of skipping when uv is unavailable.
  cause: tests/test_installed_artifact_provenance.py asserts uv is not None and hardcodes the POSIX venv layout (venv/bin/python), while the recorded disclosure covers only borrowed test-environment dependencies and possible network build dependencies, not platform requirements.
  impact: 'On hosts without uv on PATH or on Windows (Scripts/python.exe layout) the repository suite fails at this test rather than skipping, and the acceptance criterion''s ''Disclose dependency, resource and platform limitations'' is only partially met: dependency and resource (network) limitations are disclosed in the task record, the platform limitation is not.'
  potential_solution: Record the platform limitation (POSIX venv layout, uv on PATH required) next to the existing dependency/network disclosure in the task record and the test docstring, and convert the uv lookup to a skip (pytest.skip) or a platform-conditional marker so environments lacking the tool do not fail the suite.
  references:
  - tests/test_installed_artifact_provenance.py:42
  - tests/test_installed_artifact_provenance.py:55
  - .harpia/tasks/current.md:86
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: R2-HRMS-04
  level: Informational
  position: 3
  summary: 'Label lines under the newly added section headings are rendered with plain typer.echo instead of the dim label: value style the CLI presentation standard prescribes.'
  cause: 'The change adds render_section headings (''Reviewers'' in _echo_reviewer_assignment, the per-slot lines under the ''Reviewers'' heading in TerminalInitInteraction.choose_agents) but emits their label: value rows via typer.echo, while the same change renders comparable rows dim via Text(..., style=''dim'') in confirm_policy and the dev-setup preview.'
  impact: 'Partial conformance with the approved presentation standard: section content under the new headings is not dim-styled label rendering, so output styling is inconsistent between sections produced by this same change and the standard''s stated section contract.'
  potential_solution: 'Render the label: value rows under the Reviewers headings through render_section rows or Text(..., style=''dim'') via build_console, keeping typer.echo only for prose lines. Any change should keep the existing output-string assertions in tests/test_dev_setup.py and tests/test_reviewer_model_lifecycle.py passing or update them deliberately.'
  references:
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:33
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:361
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:218
  - .harpia/context/design.md:33
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-REVIEWER-MODEL-SETUP-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 17db8779f83965c0293d3df64113dbdc28c73c395f564a1935aa31a13e73b504

## Finding Low — R2-HRMS-01

- Level: Low
- Position: 0
- Summary: A model typed only at the 'Second reviewer model' prompt is applied to reviewer and shared into both slots, contradicting the prompt label.
- Cause: TerminalInitInteraction.choose_agents collects non-empty answers into a flat ordered selection list; an empty 'First reviewer model' answer is skipped, so a lone 'Second reviewer model' answer becomes the first selected model and the zero/one/two resolver shares it into both slots. The change delegates TerminalDevSetupInteraction to this chooser, extending the behavior to dev setup.
- Impact: A user who leaves 'First reviewer model' blank intending 'keep the default for reviewer, set only reviewer-2' silently gets the typed model on both reviewers and a single shared declaration in .harpia/project.yml; the supported resolution contract cannot express slot-2-only intent, and the prompt labels imply slot binding that does not exist. The post-prompt summary discloses the effective assignment, limiting the damage to informed-but-misled users.
- Evidence: Probe-free reading: the prompt loop breaks on empty without slot binding and resolve_reviewer_model_assignment(('b',), ...) returns ('b','b') shared. tests/test_reviewer_model_lifecycle.py:231 codifies (['g1'], '\nb\n') -> local ['b'], resolved ['b','b']; tests/test_init_optional_models.py:36 and :106 codify the same for init (pre-existing there, commit c1234f0).
- References:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:329
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:343
  - src/harpia/agents/reviewer_models.py:84
  - tests/test_reviewer_model_lifecycle.py:231
- Violated criterion: Acceptance criterion 1: both interactive commands distinctly ask for reviewer model 1 and model 2 and apply the existing zero/one/two ordered resolution.
- Detail: The resolution semantics themselves (zero -> none, one -> shared, two -> ordered) are the established contract and are correctly applied to the collected selection; the defect is at the input contract: the second question is labelled and understood as 'the second reviewer's model', but its answer is bound to the ordered selection list, not to slot 2. Two answer patterns are indistinguishable in intent but map differently than labelled: ('', 'b') yields reviewer=b, reviewer-2=b, while ('a', '') yields reviewer=a, reviewer-2=a. In both cases the answered slot is effectively slot 1. The behavior pre-exists in init (this change only routes dev setup through the same chooser, which is the task's stated conformance goal), and the regression tests deliberately assert it, so this is a designed-but-mislabelled contract rather than a silent regression. The user-visible summary lines (Local reviewer choice, Effective reviewer models, per-slot lines) do disclose the outcome before any write, which is why severity is Low.
- Potential solution: Either bind answers to slots ('Second reviewer model' requires a first answer, or empty first with non-empty second is rejected as invalid input), or relabel the prompts to make the ordered-selection semantics explicit (e.g. 'First model (reviewer)' / 'Second model (reviewer-2), only when a first model is given'). Any change must update the codifying matrix tests in tests/test_reviewer_model_lifecycle.py and tests/test_init_optional_models.py and stay within the zero/one/two resolver contract, or that contract needs an explicit operator decision to change.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 457.92841100046644
- Token usage: input: 2175; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.89; margin=0.83; probabilities: aligned=0.89, inconsistent=0.06, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.93; margin=0.88; probabilities: conflict=0.05, outside=0.02, unclear=0.0, within=0.93
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.65; probabilities: evidence_missing=0.15, reachable=0.8, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.77; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.88, scope_expansion=0.11, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.89; margin=0.79; probabilities: aligned=0.89, mismatch=0.1, missing=0.01, unclear=0.0

## Finding Low — R2-HRMS-02

- Level: Low
- Position: 1
- Summary: New per-slot echo lines print model values raw, bypassing the escaping used by adjacent output, and project-local declarations accept control characters.
- Cause: The per-slot lines added at the end of TerminalInitInteraction.choose_agents interpolate _safe(model) into an f-string; _safe only redacts http(s) URL credentials and passes other strings unchanged, while the adjacent Local reviewer choice / Effective reviewer models lines escape via json.dumps. AgentModelDeclaration.validate_identifier rejects whitespace but not control characters, unlike HarnessSettings.model_preferences which rejects ord<32 and 127.
- Impact: A model identifier containing ANSI/CSI escape sequences (reachable via piped/automated prompt input, and echoed later from a stored .harpia/project.yml through _echo_reviewer_assignment's equally raw echo) is written to the terminal unescaped, enabling terminal escape injection and non-deterministic output on the interactive paths this change touched.
- Evidence: Supplemental probe in /tmp (uv run python, read-only): AgentModelDeclaration(agent='OpenCode', model='a\x1b[31m') is accepted and stored as 'a\x1b[31m'; the same value in HarnessSettings.model_preferences raises ValidationError; json.dumps escapes it to a\u001b[31m while the f-string echo emits the raw ESC byte.
- References:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:361
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:364
  - src/harpia/config/project_config.py:115
  - src/harpia/config/global_config.py:114
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:36
- Violated criterion: Acceptance criterion 2: follow the existing CLI design standard, preserving machine-readable behavior, non-TTY safety and accessibility (design.md pins deterministic output and the shared presenter as the single rendering source).
- Detail: The adjacent, also-new summary lines in the same method demonstrate the safe pattern (json.dumps(_safe(...)) escapes control characters), so the per-slot lines are an inconsistency introduced by this change rather than an unavoidable limitation. The enabling weak validator (AgentModelDeclaration accepting control characters) pre-dates the change and the raw echo in _echo_reviewer_assignment pre-dates it too (this change added _safe there for URL redaction only), so the incremental exposure is the new init per-slot echo plus the newly shared dev-setup path reaching the same raw-echo helper. Reachability requires either the operator's own piped input or a semi-trusted project.yml (for example a cloned repository) echoed during dev setup; the live resolve_reviewer_models use case separately rejects control characters (resolve_reviewer_models._validate_selected_models), confirming the project-declaration validator is the inconsistent boundary.
- Potential solution: Render the per-slot values through the same json.dumps(_safe(...)) escaping used by the neighboring summary lines (or a Text-literal renderer in presentation.py), and align AgentModelDeclaration validation with HarnessSettings.model_preferences by rejecting control characters; a minimal fix is output-side escaping only, which does not change the stored-declaration contract.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 207.83572900108993
- Token usage: input: 2087; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.04, insufficient=0.03, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.93; margin=0.87; probabilities: conflict=0.01, outside=0.06, unclear=0.0, within=0.93
  - reachability: choice=reachable; dominant_probability=0.92; margin=0.88; probabilities: evidence_missing=0.04, reachable=0.92, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.86; margin=0.76; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.86, scope_expansion=0.1, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0

## Finding Low — R2-HRMS-03

- Level: Low
- Position: 2
- Summary: The real wheel/install regression omits the required platform limitation disclosure and hard-fails instead of skipping when uv is unavailable.
- Cause: tests/test_installed_artifact_provenance.py asserts uv is not None and hardcodes the POSIX venv layout (venv/bin/python), while the recorded disclosure covers only borrowed test-environment dependencies and possible network build dependencies, not platform requirements.
- Impact: On hosts without uv on PATH or on Windows (Scripts/python.exe layout) the repository suite fails at this test rather than skipping, and the acceptance criterion's 'Disclose dependency, resource and platform limitations' is only partially met: dependency and resource (network) limitations are disclosed in the task record, the platform limitation is not.
- Evidence: tests/test_installed_artifact_provenance.py:42-43 ('uv = shutil.which('uv'); assert uv is not None') and :55 ('python = venv / "bin/python"'); the implementation handoff in .harpia/tasks/current.md:86 discloses borrowed test-environment dependencies and possible network build dependencies but no platform constraint; the test docstring carries no limitation note.
- References:
  - tests/test_installed_artifact_provenance.py:42
  - tests/test_installed_artifact_provenance.py:55
  - .harpia/tasks/current.md:86
- Violated criterion: Acceptance criterion 5: disclose dependency, resource and platform limitations for the isolated real build/install verification.
- Detail: The test otherwise satisfies criterion 5: it builds a real wheel from a copied checkout with an isolated UV cache and XDG/HOME, installs it into a disposable venv with --no-deps, asserts the installed package and resource root live inside the venv, byte-compares four selected source files and the agent registry against the checkout, and exercises installed list_agents with no directory and with an exact valid instance including materialization detection. The deficiency is disclosure and environment-robustness only: the suite's behavior on uv-less or non-POSIX hosts is a hard failure (assert), and the platform half of the mandated disclosure is absent from both the test and the handoff. This is why the finding is Low and does not question the packaging verification itself.
- Potential solution: Record the platform limitation (POSIX venv layout, uv on PATH required) next to the existing dependency/network disclosure in the task record and the test docstring, and convert the uv lookup to a skip (pytest.skip) or a platform-conditional marker so environments lacking the tool do not fail the suite.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 221.8746669968823
- Token usage: input: 1859; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.66; probabilities: evidence_missing=0.13, reachable=0.79, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.97, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Informational — R2-HRMS-04

- Level: Informational
- Position: 3
- Summary: Label lines under the newly added section headings are rendered with plain typer.echo instead of the dim label: value style the CLI presentation standard prescribes.
- Cause: The change adds render_section headings ('Reviewers' in _echo_reviewer_assignment, the per-slot lines under the 'Reviewers' heading in TerminalInitInteraction.choose_agents) but emits their label: value rows via typer.echo, while the same change renders comparable rows dim via Text(..., style='dim') in confirm_policy and the dev-setup preview.
- Impact: Partial conformance with the approved presentation standard: section content under the new headings is not dim-styled label rendering, so output styling is inconsistent between sections produced by this same change and the standard's stated section contract.
- Evidence: design.md:33-34 ('Section titles are bold; label: value lines are dim'); dev_setup.py:33 adds render_section(..., 'Reviewers', []) followed by typer.echo rows at :34-40; interactions.py:318 heading followed by typer.echo rows at :345-364; contrast interactions.py:218-222 (dim Text rows) added by the same change.
- References:
  - src/harpia/adapters/cli/commands/project_lifecycle/dev_setup.py:33
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:361
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:218
  - .harpia/context/design.md:33
- Violated criterion: Acceptance criterion 2: both commands follow the existing CLI design standard.
- Detail: The pre-existing echo lines in these functions (Configured reviewer model assignment:, Effective reviewer models from ...) already deviated before the change; what is new is that the change introduces section headings over rows it leaves unstyled while simultaneously adopting dim styling elsewhere (confirm_policy present(), the preview rows). No machine-readable or behavioral contract is affected (the --json path is untouched and byte-identical via emit_json), and the FORCE_COLOR clamp tests pass; this is a styling-conformance gap only.
- Potential solution: Render the label: value rows under the Reviewers headings through render_section rows or Text(..., style='dim') via build_console, keeping typer.echo only for prose lines. Any change should keep the existing output-string assertions in tests/test_dev_setup.py and tests/test_reviewer_model_lifecycle.py passing or update them deliberately.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 189.86106899683364
- Token usage: input: 1816; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.85; probabilities: aligned=0.9, inconsistent=0.05, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.94; probabilities: conflict=0.0, outside=0.03, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.78; margin=0.62; probabilities: evidence_missing=0.16, reachable=0.78, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.87; probabilities: aligned=0.93, mismatch=0.06, missing=0.01, unclear=0.0

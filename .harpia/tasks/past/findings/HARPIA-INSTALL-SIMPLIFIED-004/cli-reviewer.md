---
participant_id: cli-reviewer
task_id: HARPIA-INSTALL-SIMPLIFIED-004
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: ae4273d79ad45b124cec556c53d8067f72f71e08b4696b0d1c604e3584bce33f
findings:
- id: CLI-004-001
  level: Medium
  position: 0
  summary: Production apply confirmation prompt crashes with traceback on closed stdin and writes prompt to stdout
  cause: This task removed the managed-session production branch, leaving ConsolePrompt.confirm (builtin input) as the sole production config-write prompt. input() writes its prompt to stdout and raises EOFError on closed/piped-empty stdin; Installer.install lets EOFError propagate and installer main() catches only InstallError/OSError/URLError, so cancellation-by-EOF surfaces as an uncaught traceback instead of the typed not-authorized failure.
  impact: Non-interactive/scripted ./install.sh --apply with stdin closed or empty (a deterministic automation shape) exits 1 via traceback leaking internal paths, and the prompt pollutes stdout which the success path otherwise uses for the installed-command report. The decline-by-EOF case is not distinguished from an operational/code failure, weakening the preserved explicit-authorization/cancellation contract.
  potential_solution: Make ConsolePrompt.confirm treat EOFError (and KeyboardInterrupt where appropriate) as a decline or raise the existing typed RealInstallError('... was not authorized'), write the prompt to stderr instead of relying on input()'s stdout prompt, and/or add EOFError to main()'s handled set mapped to the same clean stderr message and exit 1. Add a focused non-interactive test feeding empty stdin through the production prompt/installer entry asserting exit 1, no traceback, and no prompt text on stdout.
  references:
  - src/harpia/install/installer.py:1002
  - src/harpia/install/installer.py:1068
  - src/harpia/install/installer.py:1096
  - src/harpia/install/installer.py:1121
  - .harpia/tasks/current.md:29
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-004-002
  level: Low
  position: 1
  summary: Dry-run --help still describes the removed installer onboarding flow
  cause: build_parser() description was not updated when the onboarding preview options and text were removed from the dry-run output.
  impact: Users and scripts inspecting help are told the preview covers an onboarding flow that no longer exists (no provider/model/harness questions), contradicting the simplified undecided flow and the updated docs/installation.md; help is the discoverability surface for the only remaining dry-run flag.
  potential_solution: Change the parser description to describe the simplified preview, e.g. 'Preview Harpia's Linux-only installer (System One left undecided on fresh install)' and extend the focused dry-run test to assert --help output/exit 0 and absence of 'onboarding'.
  references:
  - src/harpia/install/cli.py:15
  - src/harpia/install/cli.py:39
  - docs/installation.md:31
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-004-003
  level: Low
  position: 2
  summary: French and Portuguese install docs still describe removed provider onboarding and selected-harness verification
  cause: English installation documentation was updated for the simplified flow but the translated behavior-facing documents describing the same commands were not aligned.
  impact: FR/PT users following docs/installation.fr.md or docs/installation.pt-BR.md (and the translated READMEs linking to them) are told the installer performs provider onboarding (Ollaya/Jev/no-decider choice with credentials) and selected-harness health verification before promotion—behavior this task removed—so their expectations for prompts, credentials, and registration outcomes are wrong.
  potential_solution: Align the FR/PT installation pages (flow diagram, onboarding paragraph, promotion/registration order) and the translated README installer sentences with the simplified English text, or explicitly record translation alignment as deferred in the task/context if the operator does not want it in this cycle.
  references:
  - docs/installation.fr.md:13
  - docs/installation.fr.md:35
  - docs/installation.pt-BR.md:13
  - docs/installation.pt-BR.md:34
  - README.fr.md:107
  - README.pt-BR.md:107
  - docs/installation.md:13
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-INSTALL-SIMPLIFIED-004
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: ae4273d79ad45b124cec556c53d8067f72f71e08b4696b0d1c604e3584bce33f

## Finding Medium — CLI-004-001

- Level: Medium
- Position: 0
- Summary: Production apply confirmation prompt crashes with traceback on closed stdin and writes prompt to stdout
- Cause: This task removed the managed-session production branch, leaving ConsolePrompt.confirm (builtin input) as the sole production config-write prompt. input() writes its prompt to stdout and raises EOFError on closed/piped-empty stdin; Installer.install lets EOFError propagate and installer main() catches only InstallError/OSError/URLError, so cancellation-by-EOF surfaces as an uncaught traceback instead of the typed not-authorized failure.
- Impact: Non-interactive/scripted ./install.sh --apply with stdin closed or empty (a deterministic automation shape) exits 1 via traceback leaking internal paths, and the prompt pollutes stdout which the success path otherwise uses for the installed-command report. The decline-by-EOF case is not distinguished from an operational/code failure, weakening the preserved explicit-authorization/cancellation contract.
- Evidence: Supplemental isolated subprocess check (PYTHONDONTWRITEBYTECODE=1, python from .venv, empty stdin): ConsolePrompt().confirm('Write config?') exited 1, stdout='Write config? [y/N] ' (prompt on stdout), stderr traceback ending 'EOFError: EOF when reading a line' at installer.py:1071. With 'y\n' piped it returned True with prompt again on stdout. Empty-line input correctly returned False. Code trace: install() calls prompt.confirm when authorize_config is None (installer.py:1002-1011) and raises the typed not-authorized RealInstallError only on a False return; production build wires ConsolePrompt (installer.py:1096-1105); main() except clause is (InstallError, OSError, urllib.error.URLError) (installer.py:1128-1130), which does not include EOFError.
- References:
  - src/harpia/install/installer.py:1002
  - src/harpia/install/installer.py:1068
  - src/harpia/install/installer.py:1096
  - src/harpia/install/installer.py:1121
  - .harpia/tasks/current.md:29
- Violated criterion: Task acceptance: preserve explicit configuration-write authorization and validate cancellation/failure; CLI contract: non-interactive stdin-closed behavior deterministic, prompts/diagnostics not on data stdout, usage/operational failures reported cleanly not as tracebacks.
- Detail: Before this change the production path ran provider onboarding through the managed session, whose prompt channel was stdin/stderr with EOF classified into a fixed terminal diagnostic. The simplified install() deletes that branch, so the legacy injected-collaborator ConsolePrompt is now what build_production_installer() uses for the one remaining prompt. A user who declines by pressing Enter or answering n gets the correct typed refusal; a user (or script) whose stdin is closed/empty at that point—the normal shape for `install.sh --apply < /dev/null` or a CI step expecting a clean refusal—gets EOFError escaping install() and main()'s handler. Severity Medium rather than High because no write occurs before this prompt in the traced order (detection, then authorization, then staging), so the failure is fail-closed and the exit code is still non-zero; the harm is misclassification, internal-path leakage in a traceback, and stdout pollution.
- Potential solution: Make ConsolePrompt.confirm treat EOFError (and KeyboardInterrupt where appropriate) as a decline or raise the existing typed RealInstallError('... was not authorized'), write the prompt to stderr instead of relying on input()'s stdout prompt, and/or add EOFError to main()'s handled set mapped to the same clean stderr message and exit 1. Add a focused non-interactive test feeding empty stdin through the production prompt/installer entry asserting exit 1, no traceback, and no prompt text on stdout.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 187.92917499376927
- Token usage: input: 2287; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.9; margin=0.83; probabilities: evidence_missing=0.07, reachable=0.9, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.97, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Low — CLI-004-002

- Level: Low
- Position: 1
- Summary: Dry-run --help still describes the removed installer onboarding flow
- Cause: build_parser() description was not updated when the onboarding preview options and text were removed from the dry-run output.
- Impact: Users and scripts inspecting help are told the preview covers an onboarding flow that no longer exists (no provider/model/harness questions), contradicting the simplified undecided flow and the updated docs/installation.md; help is the discoverability surface for the only remaining dry-run flag.
- Evidence: Supplemental run `./install.sh --dry-run --help` exited 0 with stdout 'Preview Harpia's Linux-only installer onboarding flow.' Source: src/harpia/install/cli.py:15 description='Preview Harpia's Linux-only installer onboarding flow.' while the dry-run body (cli.py:39-63) now states fresh installs leave System One undecided and asks no provider questions. Verified companion behavior is otherwise correct: obsolete --endpoint exits 2 on stderr, extra positional exits 2, no-args exits 2.
- References:
  - src/harpia/install/cli.py:15
  - src/harpia/install/cli.py:39
  - docs/installation.md:31
- Violated criterion: Task acceptance: remove provider onboarding from install/dry-run and align dry-run; CLI contract: help text present and accurate at every level, examples/descriptions matching observed behavior.
- Detail: The runtime dry-run output was correctly rewritten and obsolete options are rejected (verified exit 2 for --endpoint/extra args), but the argparse description—the first text a user sees via -h/--help—still advertises 'onboarding flow'. This is cosmetic relative to behavior (no option is actually offered), hence Low, but it is exactly the surface a user consults to learn whether installation will ask provider/model questions.
- Potential solution: Change the parser description to describe the simplified preview, e.g. 'Preview Harpia's Linux-only installer (System One left undecided on fresh install)' and extend the focused dry-run test to assert --help output/exit 0 and absence of 'onboarding'.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 184.16300701210275
- Token usage: input: 1769; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.03, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.9; margin=0.84; probabilities: evidence_missing=0.06, reachable=0.9, unclear=0.01, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0

## Finding Low — CLI-004-003

- Level: Low
- Position: 2
- Summary: French and Portuguese install docs still describe removed provider onboarding and selected-harness verification
- Cause: English installation documentation was updated for the simplified flow but the translated behavior-facing documents describing the same commands were not aligned.
- Impact: FR/PT users following docs/installation.fr.md or docs/installation.pt-BR.md (and the translated READMEs linking to them) are told the installer performs provider onboarding (Ollaya/Jev/no-decider choice with credentials) and selected-harness health verification before promotion—behavior this task removed—so their expectations for prompts, credentials, and registration outcomes are wrong.
- Evidence: docs/installation.fr.md:13 lists 'onboarding du fournisseur (Ollaya, Jev ou aucun décodeur)' and :17 'vérification de santé du harness choisi' before promotion; docs/installation.fr.md:35 states provider onboarding is always the user's explicit choice with credentials in the secret store. Same pattern in docs/installation.pt-BR.md:13 and :34. README.fr.md:107 and README.pt-BR.md:107 state the installer runs provider onboarding. Contrast updated docs/installation.md:13 ('harness detection and configuration-write authorization') and :34-38 (fresh config undecided, no credential access, all compatible harnesses attempted).
- References:
  - docs/installation.fr.md:13
  - docs/installation.fr.md:35
  - docs/installation.pt-BR.md:13
  - docs/installation.pt-BR.md:34
  - README.fr.md:107
  - README.pt-BR.md:107
  - docs/installation.md:13
- Violated criterion: Task acceptance: 'Necessary behavior-facing documentation only' aligned with removing installer provider onboarding; CLI contract: documented behavior matching what a user/script would observe for install.sh --dry-run/--apply.
- Detail: The English docs and dry-run output now consistently say fresh installs leave System One undecided, valid existing settings are preserved, the installer does not access credentials, and registration is attempted for every compatible harness with promotion preceding registration. The translated installation pages still describe the pre-task contract, including promotion only after selected-harness health verification, which contradicts the new post-promotion registration/recovery order in docs/installation.md:18-21. No runtime behavior is affected, hence Low; the risk is user-facing misdescription in shipped documentation for two locales. Note the task whitelist permits 'documentation directly describing installation if needed', so this file set is within the documentation surface the task itself opened.
- Potential solution: Align the FR/PT installation pages (flow diagram, onboarding paragraph, promotion/registration order) and the translated README installer sentences with the simplified English text, or explicitly record translation alignment as deferred in the task/context if the operator does not want it in this cycle.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 226.5968079882441
- Token usage: input: 2005; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.85; probabilities: aligned=0.91, inconsistent=0.06, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.91; probabilities: conflict=0.01, outside=0.04, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.6; probabilities: evidence_missing=0.16, reachable=0.76, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.9; margin=0.8; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.9, scope_expansion=0.1, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.9; margin=0.81; probabilities: aligned=0.9, mismatch=0.09, missing=0.01, unclear=0.0

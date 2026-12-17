---
signature_version: 2
task_id: HARPIA-CLI-HELP-PARITY-008
kind: standard
status: deprecated
date: '2026-12-16'
module: cli
objective: Make CLI help a reliable guide and add version and uninstall dry-run parity.
scope_summary: Update current Typer command and group help and listing order, add
  version alias and mutually exclusive uninstall dry-run, and extend focused CLI tests
  without changing other behavior.
keywords:
- cli
- dry-run
- help
- uninstall
- version
origin_task: null
replacement_task: HARPIA-CLI-HELP-PARITY-008-CORR-001
accepted_findings: []
result_summary: Operator requested correction of CLI-008-001 and CLI-008-002 only
  with TDD and authorized extending the uninstaller presenter; three other findings
  remain pending. General independent reviewer pair did not run.
verification_summary: Architect suite 1709 passed with two FastMCP deprecation warnings;
  ruff and mypy passed. CLI and QA gates submitted findings; general reviewers did
  not launch; final context handoff validated.
source_path: .harpia/tasks/future/cli-mcp-adapter-evolution/008-cli-help-and-command-parity.md
---

# CLI help and command parity

## Authorization and decisions

The operator authorized the development cycle for future card 008 on 2026-12-16 and requested to inspect and confirm or modify the selected gates before implementation starts. Pause before delegation until that decision. The operator selected dry-run option 1: the preview must not remove artifacts or apply uninstall, while existing entrypoint file logging may write and may create the managed root. Do not promise zero filesystem writes or change logging semantics.

## Scope and non-goals

- Update concise and extended Typer help for the current root, groups and commands, including models, status and doctor; document real examples, effects and exit codes. Order the root listing by the lifecycle specified in card 008 without changing grouping or parsing.
- Register `harpia version` with the same version output as `harpia --version`.
- Add `uninstall --dry-run` through the existing uninstaller, reject combination with `--apply`, retain no-mode exit 2 and apply behavior, and replace stale manifest-owned help.
- Extend behavioral help inventories without golden-text snapshots; cover entrypoint logging effects in isolated paths.
- Do not change engine, MCP, uninstaller internals, logging policy, installer behavior, unrelated CLI behavior, documentation sweeps, or add speculative frameworks, modules, or commands. Preserve existing entrypoint and 450-line CLI module layout test.

## Permitted implementation files

- `src/harpia/adapters/cli/**` limited to help/ordering and the two parity changes.
- `tests/test_cli.py`, `tests/test_cli_layout.py`, `tests/test_cli_diagnostics.py`, `tests/test_cli_models.py`, `tests/test_cli_reconcile.py`, `tests/test_cli_worktree.py`, `tests/test_uninstall_script.py`, `tests/test_uninstaller.py` for focused verification only.
- Task record: architect-owned coordination and evidence. Context changes only by final context reviewer, subject to architect validation.

## Acceptance criteria

1. Every current command/group help succeeds, lists applicable options and accurately documents examples, effects and relevant exits; root listing follows the card lifecycle without new groups.
2. Version command and flag both exit 0 with identical version stdout; unrelated unknown commands retain their behavior.
3. Uninstall preview forwards to the existing planner without removing artifacts or applying removal; combined flags and no mode exit 2; apply remains unchanged. Document existing entrypoint logging accurately.
4. Help inventory includes diagnostics and parity additions; focused behavioral tests exercise isolated preview safety and entrypoint logging; other command behavior is preserved.
5. No speculative help framework or placeholder structure; existing module-size rule remains satisfied.

## Verification ownership

- Implementer: TDD and focused tests only: `uv run pytest tests/test_cli.py tests/test_cli_layout.py tests/test_cli_diagnostics.py tests/test_cli_models.py tests/test_cli_reconcile.py tests/test_cli_worktree.py tests/test_uninstall_script.py tests/test_uninstaller.py`.
- Architect full-suite hard gate exactly once after implementation: `uv run pytest`. Architect additionally runs `uv run ruff check .` and `uv run mypy`, recording commands, exit codes, warnings, duration and limitations. Application/test changes after the suite invalidate it and require a fresh architect suite before review/promotion.
- Reviewers and gates rely on architect suite evidence; no repository suite reruns unless explicitly authorized and recorded. Supplemental isolated custom tests under `/tmp/opencode/HARPIA-CLI-HELP-PARITY-008/` are permitted.

## Participants and risks

- Implementer: `backend-developer`, after gate selection and the operator's requested confirmation.
- Independent reviewers: `reviewer`, `reviewer-2`; resolve live models immediately before launch. Optional gates are selected via MCP and confirmed or modified by the operator. Final handoff: `context-reviewer`.
- Risks: misleading dry-run or exit-code claims; root creation by entrypoint logging before preview; ordering differences between Typer commands and groups; destructive uninstall testing; terminal formatting brittleness; accepted prior diagnostics/model residuals remain outside scope.

## Gate selection and lifecycle evidence

Pending selector result and operator confirmation; no implementation delegated.

2026-12-16 `select_gates` receipt: status `selected`; `qa-regression-reviewer=yes`, `cli-reviewer=yes`; `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`, `system-design-reviewer`, `auth-and-secrets-reviewer`, `performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`, `filesystem-reviewer`, and `security-reviewer` all `no`. No unclear answers; selector reports no confirmation required. Operator explicitly requested a confirmation or modification before delegation, so that separate requested checkpoint remains pending. Selected set: `qa-regression-reviewer`, `cli-reviewer`. No implementation or review started.

2026-12-16 operator confirmed launching with the selector's two gates: `qa-regression-reviewer` and `cli-reviewer`. No selector choices overridden. Implementation may now be delegated to `backend-developer`.

## Implementation and verification progress

Implementer reported focused perimeter command `uv run pytest tests/test_cli.py tests/test_cli_layout.py tests/test_cli_diagnostics.py tests/test_cli_models.py tests/test_cli_reconcile.py tests/test_cli_worktree.py tests/test_uninstall_script.py tests/test_uninstaller.py`: 105 passed; RED/GREEN focused help tests reported. Architect inspected the diff. Architect `uv run ruff check .`: exit 0, duration <1s. Architect `uv run mypy`: exit 1, duration 2s; `src/harpia/adapters/cli/commands/root.py:13` has incompatible `list_commands` argument type (`override`). The architect started `uv run pytest`, but an incorrectly configured one-second background timeout terminated it with SIGTERM/exit 143; it did not complete and provides no suite result. Reason for subsequent full-suite run: the initial attempt was interrupted, and an in-scope type correction is required before the suite gate. Review is blocked pending correction and fresh suite and checks.

2026-12-16 type-fix attempt: implementer changed the override annotation to `click.Context`, reported focused help tests 2 passed and separate layout test 1 passed. Architect reran `uv run ruff check .`: exit 0 (<1s); `uv run mypy`: exit 1 (2s), still incompatible: Typer expects `typer._click.core.Context`, plus super call rejects `click.core.Context`. Architect full-suite run is in progress; implementer asked to investigate read-only while it runs, with no concurrent edits. A further in-scope correction and another architect full-suite run are required after the current run completes, because application changes invalidate prior evidence.

Architect `uv run pytest`: exit 0, 1709 passed, two FastMCP deprecation warnings, pytest duration 1077.95s / wall 1080s. This evidence will be invalidated by the necessary subsequent application type fix and must be rerun before review. No review launched.

2026-12-16 type correction: `LifecycleGroup.list_commands` now uses Typer's private `_click.Context` to match the installed parent signature; this private API dependency is a review risk. Implementer focused tests: `uv run pytest tests/test_cli.py -k 'help_documents_complete_lifecycle or help_inventory_preserved'` 2 passed; `uv run pytest tests/test_cli_layout.py` 1 passed. Architect `uv run mypy`: exit 0, 1s, 128 source files; `uv run ruff check .`: exit 0, <1s. Full suite must rerun due to application change after previous passing suite.

2026-12-16 post-fix architect hard gate `uv run pytest`: exit 0; 1709 passed, 2 FastMCP deprecation warnings (`inputSchema` and `outputSchema` in `tests/test_stack_integration_phase4.py`), pytest 984.76s, wall 986s. Architect `uv run ruff check .`: exit 0; `uv run mypy`: exit 0, 128 source files. Application and test files are frozen; any authorized change invalidates this suite. Reviews and gates must not rerun repository suites without explicit recorded authorization.

2026-12-16 live `resolve_reviewer_models` for the exact instance returned OpenCode, `distinct`, materialized drift false: reviewer requested `mimo/mimo-V2.6-pro` from installation, matched; reviewer-2 requested `openai/gpt-5.6-luna` from installation, matched. Harness launch schema forbids passing a model unless the operator explicitly asks for a particular model or variant; the operator has not specified these particular models. Therefore canonical explicit-model reviewer launches are blocked pending operator instruction; no model is attested, no cross-family review claimed. Optional gate launches use defaults and are independent of this reviewer limitation.

## Interim findings report requested by operator

2026-12-16 operator requested complete findings report before general reviewers were launched. `resume_findings` returned only actual participants `cli-reviewer` (3 findings) and `qa-regression-reviewer` (2 findings); both submitted created receipts. General reviewer pair has not been launched or submitted because explicit model use is blocked pending operator specification under harness tool rules; this report cannot claim their review. `cli-reviewer` reported supplemental isolated test blocked by external-directory permission denial. Both gates relied on architect suite and did not rerun it.

Consolidated severity order: High CLI-008-001; Medium CLI-008-002, QA-001; Low CLI-008-003, QA-002. Participant System One dispositions: CLI-008-001 consistent, CLI-008-002 human_review_required, CLI-008-003 consistent, QA-001 human_review_required, QA-002 consistent; all have no triage tags. Individual dispositions and severities unchanged; all await operator decision. CLI-008-002 involves pre-existing uninstaller presenter and changes there are outside this task; disclosure in CLI help could be in scope. CLI-008-003 stdout also reflects previous no-mode behavior; stream-change scope needs operator decision. QA findings are coverage gaps, not evidence that destructive behavior currently occurs.

Canonical advisory `harpia_review_findings` called without participant_id using the five structured summaries; overall `human_review_required`; per-finding CLI-008-001, CLI-008-002, CLI-008-003, QA-001 and QA-002 each `human_review_required`, diagnostic `review_context_unavailable`, alerts empty. Advisory only; no automatic correction or promotion. No finding accepted, rejected, or corrected by this record.

## Operator corrective disposition

2026-12-16: operator requested a corrective cycle limited to CLI-008-001 and CLI-008-002, explicitly authorizing expansion into the existing uninstaller presenter to display recognized removable external launchers, with tests. Operator additionally required TDD for all corrective work. QA-001, CLI-008-003, and QA-002 are not accepted into this correction and remain pending disposition, not corrected or silently accepted. The initial reviewer pair did not run; operator was previously informed and requested correction from available findings. Final context handoff and deprecated archive are pending before the replacement task; no correction delegated.

2026-12-16 final context-reviewer handoff completed before corrective archival. Architect inspected `.harpia/context/current_state.md` and `.harpia/context/modules.md` diff and checked factual global-config location/removal against source; requested correction of a pre-existing false preservation assertion, and context reviewer corrected it, marking CLI-008-001 and CLI-008-002 unresolved. `git diff --check` exit 0. No repository suite rerun by reviewer. General reviewer pair not launched or completed; no cross-family review claim. Operator requested correction with those reviews still absent; this is not evidence that they passed. Context diff is factual working-tree handoff, not approval of implementation.

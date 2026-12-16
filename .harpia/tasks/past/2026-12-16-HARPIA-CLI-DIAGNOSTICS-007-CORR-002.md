---
signature_version: 2
task_id: HARPIA-CLI-DIAGNOSTICS-007-CORR-002
kind: corrective
status: promoted
date: '2026-12-16'
module: cli diagnostics
objective: Correct reconciliation command punctuation and expose installation reviewer
  assignments without a valid local project.
scope_summary: Remove the erroneous trailing period from reconciliation remedies and
  show configured global reviewer assignment when no valid local instance exists,
  with focused tests.
keywords:
- corrective
- doctor
- reconciliation
- reviewers
- status
origin_task: .harpia/tasks/past/2026-12-16-HARPIA-CLI-DIAGNOSTICS-007-CORR-001.md
replacement_task: null
accepted_findings:
- harpia-cli-diagnostics-007-corr-001-rev-001
- r2-007-reviewer-absent-001
result_summary: Operator approved corrective diagnostics changes for reconciliation
  command punctuation and global reviewer assignments without valid local project;
  final context updated. Other residual findings accepted or explicitly rejected,
  not fixed.
verification_summary: Architect suite 1704 passed with two FastMCP deprecation warnings;
  ruff and mypy passed. Reviewer-2 submitted context finding resolved by final context
  handoff; reviewer reported no findings but empty MCP batch was rejected and no receipt
  exists. Optional gates bypassed by operator.
source_path: .harpia/tasks/future/cli-mcp-adapter-evolution/007-status-and-doctor-diagnostics.md
---

# Correct command punctuation and global reviewer reporting

## Authorization and scope

The operator authorized a new correction for `HARPIA-CLI-DIAGNOSTICS-007-CORR-001-REV-001` (trailing period in the reconciliation command) and origin `R2-007-REVIEWER-ABSENT-001` (missing installation reviewer assignments without a valid local project). Immediate predecessor `.harpia/tasks/past/2026-12-16-HARPIA-CLI-DIAGNOSTICS-007-CORR-001.md` was archived with a deprecated receipt; the earlier finding is in `.harpia/tasks/past/findings/HARPIA-CLI-DIAGNOSTICS-007/reviewer-2.md`. Other open findings are accepted as residual except the previously explicitly rejected OBS-001 and duplicate identifier-sanitization finding; none is silently claimed fixed.

The operator expressly bypassed all optional specialized gates for this corrective cycle and requested only the two independent reviewers. Do not launch any optional gate; preserve selector results and disclose bypassed validation. Final context review remains required.

## Permitted files

- `src/harpia/engine/use_cases/diagnostics.py` and `src/harpia/adapters/cli/commands/diagnostics.py` only as needed for these two findings.
- `tests/test_diagnostics.py` and `tests/test_cli_diagnostics.py` for focused regression tests.
- `.harpia/tasks/current.md` lifecycle; final context-reviewer may edit `.harpia/context/**`.

No unrelated files, behavior, shared loader changes, MCP changes, or other findings are authorized. Do not alter model configuration, project data, or model resolution precedence.

## Acceptance criteria

- Instance reconciliation remedy identifies the resolved project via a safely shell-quoted positional argument with no trailing sentence punctuation contaminating the command. Assert the unmodified command text tokenizes to exactly the resolved project path, including roots containing whitespace or metacharacters, in text and JSON.
- When global config is valid but no valid local instance can be resolved, report the installation reviewer assignment using the existing shared assignment semantics, including slot model, source and shared/distinct/none semantics. Clearly distinguish installation-only assignment from verified project-effective assignment; local/native materialization and drift remain not checked or unavailable, not falsely healthy.
- Missing/invalid global config remains partial and must not invent reviewer assignments; invalid nearest marker remains an error without ancestor fallback. Valid project retains existing project-over-installation precedence and native drift behavior; no project or global writes, no provider calls, and no new secret exposure. Existing managed logging exception remains.
- TDD tests cover absent and invalid local project, one/two/zero global models, global config invalid, valid project precedence and command argument fidelity. Existing unaddressed origin findings remain accurately recorded.

## Verification ownership

Implementer `backend-developer` uses TDD and runs `uv run pytest tests/test_diagnostics.py tests/test_cli_diagnostics.py tests/test_cli_reconcile.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_cli_layout.py tests/test_cli.py`; no full suite.

Architect runs `uv run pytest` exactly once as complete-suite hard gate after implementer evidence and before reviews; also runs `uv run ruff check .` and `uv run mypy`. Record exact command, exit, duration and warnings. After full suite passes freeze app/tests; later changes invalidate evidence. Reviewers do not rerun repository suite unless explicitly authorized; isolated supplemental checks may use `/tmp/opencode/HARPIA-CLI-DIAGNOSTICS-007-CORR-002/`.

Independent `reviewer` and `reviewer-2`; final `context-reviewer`. Resolve reviewer models according to same-session reuse and harness restrictions; distinguish requested from attested. No optional gate delegation under operator override.

## Lifecycle events

- type: corrective-cycle
  root_task_id: HARPIA-CLI-DIAGNOSTICS-007
  origin_task: .harpia/tasks/past/2026-12-16-HARPIA-CLI-DIAGNOSTICS-007-CORR-001.md
  accepted_findings:
    - HARPIA-CLI-DIAGNOSTICS-007-CORR-001-REV-001
    - R2-007-REVIEWER-ABSENT-001
- type: operator-bypass
  authorized_at: "2026-12-16"
  authorized_by: operator
  scope: "All optional specialized gates for this corrective cycle"
  skipped_stages:
    - optional specialized gates
  reason: "Operator explicitly requested only independent reviewers."
- Gate selector returned `yes` for `cli-reviewer`, `no` for `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`, `system-design-reviewer`, `qa-regression-reviewer`, `auth-and-secrets-reviewer`, `performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`, `filesystem-reviewer`, and `security-reviewer`; `unclear` none. The operator bypass covers the selected `cli-reviewer`; it will not be invoked and no gate review evidence will be claimed.
- Implementer launched: `backend-developer`, session `ses_d80e30510ffexxj27M22V8QJ5y`, harness default, model unattested.
- Implementer reports TDD RED (8 failed), GREEN (34 passed), and perimeter command `uv run pytest tests/test_diagnostics.py tests/test_cli_diagnostics.py tests/test_cli_reconcile.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_cli_layout.py tests/test_cli.py` exit 0, 164 passed. Architect `git diff --check` exit 0; `uv run mypy` exit 0 (128 source files); `uv run ruff check .` exit 1 for E501 at `tests/test_diagnostics.py:166,175`. Full suite `uv run pytest` launched before lint result and remains in progress; review blocked by lint failure. Any necessary test edits require fresh full-suite evidence before review.
- Architect full suite completed: `uv run pytest` exit 0, 1704 passed, 2 FastMCP deprecation warnings, pytest 1297.94 s, wall 1299.53 s. This result is valid only for the pre-formatting tree; correcting lint changes test files and requires rerunning the full suite before review. No review launched.
- Implementer corrected only formatting of the two test definitions; `uv run pytest tests/test_diagnostics.py tests/test_cli_diagnostics.py -q` exit 0, 36 passed; `uv run ruff check tests/test_diagnostics.py` exit 0. Prior full-suite evidence invalidated by test edit; architect must rerun.
- Architect after formatting: `uv run ruff check .` exit 0; `uv run mypy` exit 0, 128 source files. Full `uv run pytest` rerun launched exactly once after the test edit; pending before review.
- Architect full-suite rerun after test edit: `uv run pytest` exit 0, 1704 passed, 2 FastMCP deprecation warnings on inputSchema/outputSchema; pytest duration 1109.83 s, elapsed 1111.42 s. Application/test files frozen pending reviews.
- Reviewer assignments reused from live same-session resolver: distinct semantics, installation sources `mimo/mimo-V2.6-pro` and `openai/gpt-5.6-luna`, both materialized matched. Operator specifically instructed the MiMo lowercase identifier; requested launch `mimo/mimo-v2.6-pro` and `openai/gpt-5.6-luna`. Launch metadata must be treated as unattested absent harness evidence; no cross-family review claim.
- Independent reviews launched: `reviewer` session `ses_d80bb1e71ffey4Sr6BHKgQsi0X`, requested `mimo/mimo-v2.6-pro`; `reviewer-2` session `ses_d80bb1e59ffeN949pHfWaxqGp8`, requested `openai/gpt-5.6-luna`. No model attestation returned; pending submissions. No optional gates launched per operator bypass.
- Reviewer completed independent review reporting no findings, but participant submission with empty list was rejected (`field 'findings' must not be empty`); no persisted reviewer report or MCP receipt exists. Do not fabricate one. Reviewer-2 submitted one Low finding `R2-CORR002-CONTEXT-STALE-001`: context still describes corrected features as broken; planned final context-reviewer handoff is pending operator disposition. `resume_findings` returned only reviewer-2; no expected-participant inference. Finding participant System One `human_review_required` / `review_context_unavailable`, no triage. Advisory `harpia_review_findings`: same status and diagnostic, no alerts; advisory only. Operator must be informed of missing persisted reviewer report, skipped optional gates, and context handoff pending.
- Operator approved the task and asked for the context-reviewer to correct the stale context before promotion; operator was informed that reviewer no-finding submission was rejected and no receipt exists, and that optional gates were bypassed. Previously accepted residuals and rejected credential finding remain unresolved, not corrected.
- Final context-reviewer updated `.harpia/context/current_state.md`, `decisions.md`, and `modules.md`, resolving stale-context finding R2-CORR002-CONTEXT-STALE-001. Architect reviewed the diff against the frozen code, recorded dispositions and `git diff --check -- .harpia/context` exit 0. No application/test edits; full-suite evidence remains valid. Promotion authorized.

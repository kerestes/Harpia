---
signature_version: 2
task_id: HARPIA-CLI-DIAGNOSTICS-007
kind: standard
status: deprecated
date: '2026-12-16'
module: cli diagnostics
objective: Add read-only CLI status and doctor diagnostics for installation and project
  health.
scope_summary: Aggregate sanitized configuration, installation, instance, reviewer
  drift and read-only reconciliation; add CLI text and JSON output without MCP changes.
keywords:
- cli
- diagnostics
- doctor
- reconciliation
- status
origin_task: null
replacement_task: HARPIA-CLI-DIAGNOSTICS-007-CORR-001
accepted_findings: []
result_summary: Deprecated for operator-requested correction of QA-001 global configuration
  symlink handling and CLI-001 selected-directory reconciliation remedy; other findings
  remain unresolved and not accepted.
verification_summary: Architect suite 1689 passed with two warnings; ruff and mypy
  passed; independent reviews and selected gates submitted; final context handoff
  reviewed.
source_path: .harpia/tasks/future/cli-mcp-adapter-evolution/007-status-and-doctor-diagnostics.md
---

# Read-only status and doctor diagnostics

## Authorization and decisions

The operator authorized the canonical cycle and approved the proposed classifications on 2026-12-16. The operator explicitly requires presentation and validation of selected gates before implementation starts, even if selector answers are definite. Pause for that validation; this overrides the default no-second-confirmation rule, not any review or validation requirement.

## Objective and scope

Implement CLI-only `harpia status [--directory PATH] [--json]` and `harpia doctor [--directory PATH] [--json]`, with read-only engine aggregation and thin CLI presentation. Report version, managed installation and venv paths/presence, global config validity and sanitized non-secret harness/decider settings, local instance when present, index state and reviewer assignment/materialized drift. Doctor composes family-scoped reconciliation explicitly using `apply=False`; it reports findings and a remedy per finding. Preserve partial diagnostic results when dependencies are invalid, distinguishing not-checked from healthy. Do not copy reconcile's exit policy. Reuse existing resolvers and preserve nearest-invalid-marker behavior and model-absence-versus-drift semantics. JSON and human output represent the same data; JSON uses stdout, no raw secrets or untrusted error text.

`status` is informative, exit 0 unless the command itself fails. `doctor` returns 1 for invalid or missing global config, invalid local/project metadata or nearest marker, and unavailable coordination index. Missing managed installation/venv is a warning; absent local project is informational; an explicitly supplied nonexistent directory is a command error. Drift and reconciliation pending/stale/moved/duplicate, divergent edge or family are warnings; informational anomalies do not fail. Missing index is distinct from unavailable. A missing project leaves project-dependent checks not performed. Reconciliation is scoped to the current family, not a global index audit.

Neither command writes project/config/index files, registers, heals, changes models, calls providers or network services; existing managed-root logging behavior is an explicit exception to filesystem writes. MCP tools and schemas, existing model behavior, existing reconcile behavior, help polish and dev setup classification are out of scope. Do not silently change existing shared global loader semantics; take care that diagnostic reads of unsafe special files do not block and do not expose secrets.

## Permitted implementation files

- `src/harpia/engine/requests.py`, `src/harpia/engine/dispatcher.py`, and new `src/harpia/engine/use_cases/diagnostics.py` or bounded diagnostics use-case modules.
- `src/harpia/adapters/cli/app.py`, new `src/harpia/adapters/cli/commands/diagnostics.py` or bounded diagnostics presentation modules, and `src/harpia/adapters/cli/shared/coordination_presenter.py` only if genuine reuse requires it.
- New `tests/test_cli_diagnostics.py`, `tests/test_diagnostics.py`; existing CLI inventory tests `tests/test_cli.py` and `tests/test_cli_layout.py` only as needed for new commands, without weakening preservation assertions.
- Task record `.harpia/tasks/current.md`; final handoff may update `.harpia/context/**` through context-reviewer.

Do not change other application, test, MCP, config, or agent files without renewed authorization. Respect 450-line CLI module budget.

## Acceptance criteria

- Healthy, missing, invalid, unavailable and partial states produce correct classifications, documented remedies and requested exit status; no invalid-marker fallback; only actual drift is drift.
- Text and JSON report corresponding sanitized information; no credential values or unsanitized exception text. Validate URL-shaped identifiers carefully, retaining existing opaque identifier semantics.
- Verify no network/provider calls, no registration/healing or mutations, with isolated HOME/XDG/temp roots and subprocess/entrypoint logging exception clearly separated. Ensure `apply=False` explicitly.
- Test family scope, matched/moved/stale/duplicate/pending, edge/family divergence, absent/model-less/unparseable reviewer evidence, invalid/missing config and marker, and nonexistent directory. Do not misrepresent unchecked state as healthy.
- Existing CLI/reconcile/model/MCP inventory contracts remain unchanged apart from the two new CLI routes.

## Implementation and verification ownership

Implementer: `backend-developer`, using TDD. Perimeter commands: `uv run pytest tests/test_diagnostics.py tests/test_cli_diagnostics.py tests/test_cli_reconcile.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_cli_layout.py tests/test_cli.py`. The implementer must not run the complete suite.

Architect-owned complete-suite hard gate: `uv run pytest`, exactly once after perimeter verification and before review; record exact command, exit code, warnings, duration if available, and limitations. Architect additionally runs `uv run ruff check .` and `uv run mypy`. Reviewers/gates do not rerun repository suites unless specifically authorized with reason recorded; isolated supplemental checks are allowed under `/tmp/opencode/HARPIA-CLI-DIAGNOSTICS-007/`. After passing suite freeze application/tests; any subsequent authorized change invalidates suite evidence.

Independent reviewers: `reviewer`, `reviewer-2`; final handoff: `context-reviewer`. Optional gates are selected by Harpia MCP from available registered roles; operator validation is required before implementation starts. Reviewer models must be resolved live immediately before their launch; report requested versus attested identity and any diversity limitation.

## Lifecycle events

- 2026-12-16: Operator authorized cycle, accepted absence and reconciliation classifications, and requested validation of selected gates before implementation. No validation stage bypassed.
- 2026-12-16: `select_gates` returned `selected`; yes: `qa-regression-reviewer`, `cli-reviewer`, `observability-reviewer`; no: `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`, `system-design-reviewer`, `auth-and-secrets-reviewer`, `performance-reviewer`, `concurrency-reviewer`, `filesystem-reviewer`, `security-reviewer`; unclear: none. Selected gates are the three yes answers. Despite selector indicating no confirmation required, operator-requested validation is pending before implementation. No implementation or review delegated.
- 2026-12-16: Operator explicitly accepted `qa-regression-reviewer`, `cli-reviewer`, and `observability-reviewer` and authorized launch. Delegated implementation to available `backend-developer` (harness default model; no model attestation provided). No implementation or review stage bypassed.
- Implementer evidence: RED for missing route, subsequent GREEN and focused regression command `uv run pytest tests/test_diagnostics.py tests/test_cli_diagnostics.py tests/test_cli_reconcile.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_cli_layout.py tests/test_cli.py` reported exit 0, 149 passed in 17.75 seconds. Implementer reports special-file TOCTOU limitations in existing shared readers. No full suite was run by implementer.
- Architect checks: `uv run ruff check .` exit 0, all checks passed; `uv run mypy` exit 0, no issues in 128 source files. Architect full suite `uv run pytest` launched once, currently running; review launch waits for its result.
- Architect full-suite hard gate: `uv run pytest` (timed via `/usr/bin/time -p`), exit 0, 1689 passed, 2 FastMCP deprecation warnings (`Tool.inputSchema` and `Tool.outputSchema` in `tests/test_stack_integration_phase4.py`), pytest duration 1032.01 s, elapsed 1033.30 s. No application/test changes authorized after this result; files frozen for review.
- Live `resolve_reviewer_models`: distinct semantics; reviewer requested `mimo/mimo-V2.6-pro` from installation (materialized matched); reviewer-2 requested `openai/gpt-5.6-luna` from installation (materialized matched); drift false. These assignments are not attested launch identities. Harness tool rules prohibit explicitly passing a model unless operator explicitly asks for that particular model/variant; waiting for such a request before the reviewer pair can be launched as specified. No review or gate launched, no cross-family review claim.
- 2026-12-16: Operator explicitly requested the two resolved reviewer models and specified lowercase `v` for MiMo. Live resolver reported `mimo/mimo-V2.6-pro`, while harness model catalog lists `mimo/mimo-v2.6-pro`; operator-authorized case correction is a launch-time override only and does not change configuration or claim resolver agreement. Reviewer-2 uses catalog-listed `openai/gpt-5.6-luna`. Both requested launch identities remain unattested unless harness provides metadata; no family-diversity claim. No reviews skipped.
- Review launch after passing suite: `reviewer` session `ses_d8160d342ffe67QgSRJzUWQeWP` requested `mimo/mimo-v2.6-pro` (operator-authorized case correction); `reviewer-2` session `ses_d8160d30cffe7xrk5709TNe9Tj` requested `openai/gpt-5.6-luna`. Harness launch receipts have no model metadata, so both identities unattested, no cross-family diversity claim. Optional gate sessions: `cli-reviewer` `ses_d8160d30bffeue3N7CvC0pGGIv`, `qa-regression-reviewer` `ses_d8160d2f3ffeNcdquyYaJNSO1a`, `observability-reviewer` `ses_d8160d2d8ffeucDvU9c4M2AaSQ`; harness defaults, no model attestation. Initial reports isolated; completion and MCP submissions pending.
- `cli-reviewer` initial submission reported rejected with `Participant submission requires a valid signed current task for the exact local instance`; no receipt. Same participant/session asked to retry once; no fabricated submission. Other initial reviews remain independent and in progress.
- Participant submission failure root cause: architect authored the acceptance section as `## Acceptance and risks`, but `review_sources` requires the exact `## Acceptance criteria` heading. Corrected the body heading only; signed header and criteria content unchanged. Earlier submissions were rejected; retry same participants with their already independently completed findings, without reading peer reports.
- All five independent participants submitted one batch, receipts created: `cli-reviewer` (1 finding), `observability-reviewer` (1), `qa-regression-reviewer` (3), `reviewer` (2), `reviewer-2` (1). `resume_findings` returned these actual participants. Initial CLI, QA and observability attempts before acceptance-heading repair failed; retries succeeded.
- Advisory `harpia_review_findings`: first attempt mistakenly used summary without required `content`; all 8 returned `human_review_required` / `finding_malformed`, no alerts. Retried with structured `content` and attribution: all 8 returned `human_review_required`, diagnostics `review_context_unavailable`, no alerts; dimension outputs are advisory only, no automatic correction or promotion. Participant metadata: OBS-001, CLI-DIAGNOSTICS-007-CLI-001, QA-001 and diagnostics-identifier-sanitization-gap `consistent` (no tags); QA-002, QA-003, diagnostics-missing-state-test-oracles and R2-007-REVIEWER-ABSENT-001 `human_review_required` (no tags). Severity unchanged. Finding duplicate: reviewer diagnostics-identifier-sanitization-gap (Medium) describes same leak as OBS-001 (High); retain both attributions and original levels. Await operator disposition; no correction or promotion.
- 2026-12-16: Operator requested a corrective cycle limited to `HARPIA-CLI-DIAGNOSTICS-007-QA-001` (global config final symlink diagnostic semantics) and `CLI-DIAGNOSTICS-007-CLI-001` (reconciliation remedy for selected directory). Operator explicitly bypasses all optional gates for the corrective cycle; both independent reviewers remain required. Other findings remain unresolved/outside corrective scope; no blanket residual-risk acceptance inferred. Final context handoff and deprecated archival required before opening corrective task.
- Final context-review handoff completed before corrective archival: context-reviewer updated `.harpia/context/current_state.md` and `modules.md` with current implementation and unresolved risk, without approval claim. Architect inspected the diff against code, review findings, and operator disposition; `git diff --check -- .harpia/context` exited 0. No application/test changes; full-suite evidence remains as recorded.

---
signature_version: 2
task_id: HARPIA-CLI-HELP-PARITY-008-CORR-001
kind: corrective
status: promoted
date: '2026-12-16'
module: cli uninstall
objective: Correct uninstall help and show removable external launchers in the preview
  using TDD.
scope_summary: Fix misleading global configuration preservation help and display recognized
  removable external launchers in existing uninstall plan output; add isolated behavior
  tests.
keywords:
- corrective
- help
- launcher
- preview
- tdd
- uninstall
origin_task: .harpia/tasks/past/2026-12-16-HARPIA-CLI-HELP-PARITY-008.md
replacement_task: null
accepted_findings:
- cli-008-001
- cli-008-002
result_summary: Operator requested direct clarification of removed global model settings
  followed by promotion. Uninstall preview now lists recognized removable launchers;
  two Low corrective findings and three original observations remain unresolved. Direct
  final edit was not independently reviewed; CLI and QA gate receipts absent.
verification_summary: 'Architect post-edit uv run pytest: 1714 passed, 2 FastMCP deprecation
  warnings, exit 0; ruff and mypy passed. TDD RED/GREEN recorded. General reviewers
  submitted before the direct edit; final context handoff validated.'
source_path: null
---

# Correct uninstall help and preview

## Authorization and lineage

Operator requested a corrective cycle limited to CLI-008-001 and CLI-008-002 and authorized changing the existing uninstaller presenter to display recognized removable external launchers. Operator explicitly requires TDD for all corrective work. Original archived task `.harpia/tasks/past/2026-12-16-HARPIA-CLI-HELP-PARITY-008.md` has deprecated receipt; its findings bundle is under `.harpia/tasks/past/findings/HARPIA-CLI-HELP-PARITY-008/`. Original general reviewers were not launched or completed; do not claim they passed. QA-001, CLI-008-003, QA-002 are not accepted into this corrective scope and remain pending disposition.

## Scope and acceptance

1. Correct CLI uninstall help to accurately state that Harpia global `config.yml` inside the managed root is removed when that root is removed, while accurately identifying what is preserved. Do not change `--apply` behavior.
2. In the existing uninstaller presenter, when a real applicable preview plan includes recognized removable external launchers, display their exact paths along with the managed root and removable registrations. Never present preserved, missing or rejected launchers as removable; respect root safety and actual no-root behavior. Do not change planning or deletion behavior.
3. Add deterministic isolated tests for help and real preview using recognized Harpia and Harpia-MCP launchers, plus unrelated/preserved launcher cases and a reserved registration where feasible. Verify output reflects the plan, originals remain byte-identical across repeated dry runs, no apply occurs, and no real home/XDG targets are touched. Preserve existing entrypoint logging behavior; no claim of zero writes.
4. Use TDD: add focused behavioral tests first, demonstrate failing RED for each accepted finding, then implement minimum change and show GREEN and refactor evidence. Do not alter unrelated behavior or findings, including stdout/stderr choice or help-order test.

## Permitted implementation files

- `src/harpia/adapters/cli/commands/install_lifecycle.py`
- `src/harpia/install/uninstaller.py` (plan presentation only)
- `tests/test_cli.py`, `tests/test_uninstaller.py`, `tests/test_uninstall_script.py` (targeted tests for accepted findings)
- Architect task record; context reviewer alone may update `.harpia/context/**` for final handoff.

## Verification

- Implementer TDD and focused perimeter only: `uv run pytest tests/test_cli.py tests/test_uninstaller.py tests/test_uninstall_script.py`. Record RED/GREEN exact commands, exit codes, and results; do not run the full suite.
- Architect hard gate after implementer finishes: `uv run pytest` exactly once; additionally `uv run ruff check .` and `uv run mypy`. Record exit codes, warnings, durations and limitations. Any later authorized app/test change invalidates suite evidence and requires a fresh architect suite before review/promotion.
- Reviewers and gates read architect evidence and do not rerun repository suites absent explicit recorded architect authorization. Custom supplemental tests, if needed, only under `/tmp/opencode/HARPIA-CLI-HELP-PARITY-008-CORR-001/`.

## Participants and risks

Implementer `backend-developer`. Independent `reviewer` and `reviewer-2`; models resolved live per session. Optional gates selected by MCP; final handoff `context-reviewer`. Risks: user misled about destructive effects, misleading preview for missing/unsafe roots, accidental touching actual external files, startup logging writes. No change to confirmation, path-safety checks, installer behavior, unrelated finding dispositions, or MCP.

## Lifecycle events

```yaml
- type: corrective-cycle
  root_task_id: HARPIA-CLI-HELP-PARITY-008
  origin_task: .harpia/tasks/past/2026-12-16-HARPIA-CLI-HELP-PARITY-008.md
  accepted_findings:
    - CLI-008-001
    - CLI-008-002
```

## Gate selection

Pending.

2026-12-16 `select_gates` result: status `selected`; yes `qa-regression-reviewer`, `cli-reviewer`; no `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`, `system-design-reviewer`, `auth-and-secrets-reviewer`, `performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`, `filesystem-reviewer`, `security-reviewer`; unclear none; no additional confirmation required. Gate selection matches the two gates the operator confirmed on original task. Implementation may be delegated.

## Implementation verification in progress

Implementer reported RED for both accepted findings, GREEN 5 passed, and focused `uv run pytest tests/test_cli.py tests/test_uninstaller.py tests/test_uninstall_script.py` 48 passed (8.46s), using isolated HOME/XDG and UV cache environment. Architect inspection identified that `test_preview_never_lists_preserved_or_inapplicable_launchers` creates tmp home but does not itself set HOME/XDG, relying on outer environment; it must self-isolate for the architect suite. Architect `uv run mypy` exit 0, 1s; `uv run ruff check .` exit 1, E501 tests/test_cli.py:134. Full suite has not started. In-scope fixes required before hard gate.

Follow-up: implementer fixed test-local HOME/XDG isolation and E501, no application changes; focused isolated tests 5 passed in 2.35s with deliberately different outer home/XDG; targeted Ruff passed. Architect reran `uv run ruff check .`: exit 0 (<1s); `uv run mypy`: exit 0 (1s; 128 files). Starting task-declared complete suite hard gate.

Architect corrective hard gate: `uv run pytest` exit 0; 1714 passed, 2 FastMCP deprecation warnings (tests/test_stack_integration_phase4.py inputSchema/outputSchema), pytest 1048.17s / wall 1049s. `uv run ruff check .` exit 0; `uv run mypy` exit 0, 128 files. Application/test files frozen; later changes invalidate the suite. Previous same-session live reviewer resolution: reviewer `mimo/mimo-V2.6-pro`, reviewer-2 `openai/gpt-5.6-luna`, installation source, distinct, materialized matched; no model attestation. Harness requires operator explicitly request particular model before tool can pass it; operator has not done so. General reviewer launch blocked pending instruction; no cross-family claim. Optional gates may proceed independently.

CLI gate session completed with no findings reported in its session, but no participant submission/receipt: reviewer states participant validation rejects empty batches. This is a missing receipt, not a passed gate. No repository tests rerun. QA gate remains in progress; general reviewers await operator instruction on model launch.

QA gate session submission failed: Harpia returned `Participant submission requires a valid signed current task for the exact local instance.` No participant receipt exists and no passed gate is claimed. In its session, QA reported a task-record TDD evidence gap (exact RED/GREEN commands, exit codes, per-finding failure and refactor outcome absent); this is an unsubmitted observation pending operator review, not proof that TDD did not occur. QA reported the code/tests address the accepted corrections by inspection and did not rerun suites. The implementer session separately reported: RED `uv run pytest -q tests/test_cli.py::test_uninstall_help_describes_removed_config_and_preserved_data` exit 1 due to missing config removal text; RED `uv run pytest -q tests/test_cli.py::test_entrypoint_preview_lists_recognized_launchers` exit 1 due to absent recognized launcher path (earlier fixture-shape failure corrected before RED); GREEN `uv run pytest -q tests/test_cli.py::test_uninstall_help_describes_removed_config_and_preserved_data tests/test_cli.py::test_entrypoint_preview_lists_recognized_launchers tests/test_uninstaller.py::test_preview_never_lists_preserved_or_inapplicable_launchers` exit 0, 5 passed (two earlier assertion issues corrected); REFACTOR `uv run pytest tests/test_cli.py tests/test_uninstaller.py tests/test_uninstall_script.py` exit 0, 48 passed in 8.46s. Implementer reported fresh `/tmp/opencode/harpia-tdd-*` HOME/XDG sandbox and `UV_CACHE_DIR=/tmp/opencode/uv-cache` for commands, but did not supply the exact sandbox setup command. These are relayed implementer claims, not independently rerun RED evidence.

## Acceptance criteria

- Uninstall help accurately states that the managed root contains Harpia global config.yml and removal removes it, while accurately identifying preserved data; apply behavior is unchanged.
- An applicable safe preview lists exact recognized removable external launcher paths; preserved, missing, rejected, absent-root, and unsafe-root cases do not falsely present launchers as removable.
- Isolated behavioral tests demonstrate both findings and repeated preview preservation without touching actual HOME/XDG paths; entrypoint logging remains unchanged.
- Corrective work follows TDD with focused RED/GREEN evidence and architect-owned complete-suite validation; unrelated behavior and unaccepted findings remain out of scope.

## Submission diagnostic

The architect verified current signed header SHA-256 `ce2b7eea793dea5552e1f1c47b2fc41a25c26270595889545ad11211ca923ada`, byte-identical to the `sign_task` receipt. The header was not altered. The previous body used `## Scope and acceptance`, but `review_sources._acceptance_criteria` requires the exact heading `## Acceptance criteria`; the generic participant error covers missing criteria as well as invalid signed headers. The architect appended this acceptance-criteria section without modifying the signed header; this repairs task context rather than re-signing or asserting the header was invalid. QA resubmission is requested.

QA resubmission follow-up: after acceptance criteria heading was appended and TDD evidence recorded, QA withdrew its prior evidence-gap observation and reported no applicable finding. It declined the architect's explicit request to attempt an empty participant batch, citing its gate instructions; no submission was attempted, no fresh MCP error or receipt exists. This is a reported review outcome without participant receipt, not a passed gate. Signed header remains byte-identical to signing receipt.

## Operator disposition

2026-12-16 operator explicitly requested promotion after being informed that `reviewer` and `reviewer-2` were not launched and that both selected gates reported no findings in their sessions but have no participant receipts. This promotes with those independent general reviews skipped and gate submission evidence absent; it does not assert passed reviews, model-family diversity, or fabricated receipts. Original task findings QA-001, CLI-008-003, QA-002 remain pending, not corrected or silently accepted. Final context handoff and verified promotion receipt remain required.

```yaml
- type: operator-bypass
  authorized_at: "2026-12-16"
  authorized_by: operator
  scope: "Promote corrective task despite unlaunched general reviewer pair and no CLI/QA participant receipts"
  skipped_stages:
    - reviewer
    - reviewer-2
    - cli-reviewer participant receipt
    - qa-regression-reviewer participant receipt
  reason: "Operator requested promotion after these limitations were disclosed"
```

2026-12-16 operator paused promotion to investigate review submission. Previous promotion request is paused; no context handoff or promotion call has run. The operator requested creating then deleting a test report. Task lifecycle safety prohibits deleting findings, so no participant test report is created in the live task and none will be deleted. Diagnostic checks remain read-only unless a separate safe isolated method is authorized.

2026-12-16 operator paused promotion and explicitly requested general reviewers now. Live resolver returned distinct assignments from installation: reviewer `mimo/mimo-V2.6-pro`, reviewer-2 `openai/gpt-5.6-luna`, both materialized matched. Operator explicitly overrode reviewer spelling to `mimo/mimo-v2.6-pro` (lowercase v) and confirmed reviewer-2 `openai/gpt-5.6-luna`. Launch requested values are those operator-specified strings, unattested unless harness provides model metadata; no cross-family identity claim. This supersedes earlier promotion-time bypass for the two reviewer launches, but not missing CLI/QA receipts. Findings from general reviewers must be independently submitted before consolidation.

## Independent review results and advisory

2026-12-16 reviewers completed independent initial submissions: `reviewer` receipt created hash `4e94e3d12f9310c23829403b59ca80b161916b70859fdf2d9f089836f4566488` with High `REVIEW-CLI-008-CORR-001`, Low `REVIEW-CLI-008-CORR-002`; `reviewer-2` receipt hash `e11ef7e6b49df39345606224494379d76f990354e6777061bddd55d10fa1c56b` with Low `CLI-CORR-001`. Requested models recorded above, harness did not attest model identity. Gates remain no participant receipts. `resume_findings` returned only reviewer and reviewer-2. Participant System One: High reviewer finding `consistent`, Low reviewer finding `human_review_required` with diagnostic `review_context_unavailable`, Low reviewer-2 finding `consistent`; no triage tags. Consolidated advisory `harpia_review_findings` (no participant) returned overall and all three per-finding `human_review_required`, diagnostic `review_context_unavailable`, no alerts. Advisory does not change severity, dispositions, correction or promotion. Findings pending operator disposition. High describes ambiguity between preserved external model artifacts and deleted global model preferences/settings; low findings cover registration file wording and conditional confirmation prompt. Original task findings QA-001, CLI-008-003, QA-002 remain pending separately.

## Operator direct-change override

2026-12-16 operator explicitly instructed the architect to change the High-finding phrase directly and then promote. Scope is limited to clarifying that external model artifacts remain while global reviewer/decider model settings in removed config.yml do not, plus the minimal corresponding test. This bypasses implementer delegation and a new corrective/review cycle for that direct edit; existing independent review predates the edit and is not evidence that the revised text was reviewed. Operator previously required TDD; test is changed first and red/green evidence will be recorded. Original QA-001, CLI-008-003, QA-002 and corrective Low REVIEW-CLI-008-CORR-002, CLI-CORR-001 remain unresolved; promotion request does not mean they were corrected. A fresh architect full suite is mandatory before promotion because application/test files change; final context handoff and promotion receipt remain required.

Direct TDD evidence: architect first updated `tests/test_cli.py::test_uninstall_help_describes_removed_config_and_preserved_data`; `uv run pytest -q tests/test_cli.py::test_uninstall_help_describes_removed_config_and_preserved_data` RED exit 1, missing explicit removed global reviewer/decider settings text. Architect edited CLI help only; identical command GREEN exit 0, 1 passed in 0.92s. `uv run ruff check .` exit 0 (<1s); `uv run mypy` exit 0 (2s, 128 files). Per operator direct-change override, no additional independent implementation/review for this edit. Starting fresh full-suite gate because frozen application/test changed.

Architect post-direct-edit full suite `uv run pytest`: exit 0, 1714 passed, 2 FastMCP deprecation warnings (inputSchema/outputSchema), pytest 1036.34s, wall 1038s. Ruff and mypy passed as above. Files frozen again. Direct High-finding text fix not independently reviewed per operator direct-change/promotion instruction; full suite is not a review. Low findings and missing gate receipts remain disclosed.

Final context-reviewer handoff completed; architect inspected `.harpia/context/current_state.md` and `.harpia/context/modules.md` diff against current source and ran `git diff --check` exit 0. Context records corrected text and launcher preview plus unresolved Low and prior observations. Operator requested direct phrase change then promotion after receiving all three reviewer findings; remaining findings are unresolved, not corrected and not represented as a more specific acceptance than the requested promotion. General reviewers submitted before the direct edit, which they did not independently review. CLI/QA no participant receipts.

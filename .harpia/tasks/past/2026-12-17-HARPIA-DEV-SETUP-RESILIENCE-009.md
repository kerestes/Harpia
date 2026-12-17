---
signature_version: 2
task_id: HARPIA-DEV-SETUP-RESILIENCE-009
kind: standard
status: promoted
date: '2026-12-17'
module: dev-setup
objective: Make Harpia developer setup resilient to stale local metadata while preserving
  identity and preventing unsafe downgrades.
scope_summary: Add checkout-only setup preview, explicit repair and refresh, byte-exact
  backup, diagnostics and update hint while retaining strict runtime loading and graph
  safety.
keywords:
- dev-setup
- identity
- preview
- refresh
- repair
- schema
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implemented checkout-only dev setup preview, repair, refresh, byte-exact
  backup, diagnostics and update hint. Operator approved with REV-002 unresolved,
  QA-009-001 nonblocking, and rejected REV-001 local concurrency protection; informational
  observations remain.
verification_summary: 'Architect uv run pytest: 1742 passed, 2 deprecation warnings;
  ruff and mypy passed. First suite attempt timed out. Reviewer and QA findings persisted;
  reviewer-2 and CLI session-only with no receipts. Four selected specialized gates
  bypassed by operator. Context handoff reviewed.'
source_path: .harpia/tasks/future/cli-mcp-adapter-evolution/009-dev-setup-resilience.md
---

## Objective and approved decisions

Make `harpia dev setup` resilient after an update when a checkout's metadata is stale while preserving valid identity and graph safety. The operator approved the proposal and, on 2026-12-17, specifically authorized repair from an older schema version to the implementation's current schema (e.g. 2 to 3) but not a downgrade (e.g. 3 to 2). Compare exact integer source and current schema versions: an older or equal version may be repaired if identity independently validates; a newer version is refused before writes. Do not invent migration semantics for future fields; regenerate the current developer setup configuration. If version ordering cannot be established, fail closed with a diagnostic. Keep runtime project loading strict and do not implement generic project migration.

For an existing regular file whose identity is absent, invalid, or cannot be extracted, refuse repair and provide a remedy; do not mint or derive another identity. An absent project file retains existing fresh setup behavior. Preserve valid identity field-for-field, refuse symlink and graph conflicts, and do not silently discard identity. Preserve unrelated native files; report identifiable retired orphan files without deleting them or claiming uncertain ownership. `--check` writes no checkout files, native files, or coordination index; disclose existing CLI-startup managed logging as a limitation rather than promising no writes anywhere.

## Scope

- Add typed setup mode fields and a common read-only classification and plan for check, repair, and refresh. `--check` previews the requested combination, reports classification, identity decision, target changes, and only a conditional coordination outcome; it does not mint a committed identity. Support text and JSON presentation.
- `--repair` explicitly permits a valid identity in otherwise invalid metadata, backs up exact original bytes before replacement using the bounded write boundary, handles collision and failure safely, reports backup and safely identifiable dropped metadata/inventory, and preserves graph-integrity refusals. Use observed bytes as a replacement precondition; report recovery limitations and avoid claiming serialized atomic compare-and-swap or durable crash recovery.
- `--refresh` preauthorizes only listed exact changed generated targets; without it retain explicit confirmation. Use current materialization plans including skill packages. Preserve current valid-config behavior and best-effort coordination after the local transaction.
- Expose checkout-specific classification in doctor without relaxing generic project resolution. On successful update in a Harpia checkout show the next-step hint; never run setup automatically.
- Keep no schema migration of generic projects, no automatic orphan deletion, no MCP endpoint, no changes to update promotion semantics, and no unrelated refactor.

## Permitted files

- `src/harpia/engine/use_cases/dev_setup.py` and focused new dev-setup helpers in that directory.
- `src/harpia/engine/requests.py`, `src/harpia/config/project_config.py`, `src/harpia/scaffolding/writer.py` only for bounded binary backup support where necessary.
- `src/harpia/engine/use_cases/diagnostics.py`, `src/harpia/adapters/cli/commands/project_lifecycle/**`, `src/harpia/adapters/cli/commands/diagnostics.py`, `src/harpia/adapters/cli/commands/install_lifecycle.py`, focused CLI presenter helpers, and `src/harpia/install/updater.py` only if required for the update hint.
- Focused tests in `tests/test_dev_setup.py`, `tests/test_cli.py`, `tests/test_cli_diagnostics.py`, `tests/test_diagnostics.py`, `tests/test_install_update.py`, existing writer tests, and new focused tests if warranted. Update relevant contributor documentation if required by the actual behavior. No other application paths without architect approval.
- Context updates are reserved for the final context reviewer, not the implementer.

## Acceptance criteria

- Existing identity survives field-for-field, with older/equal source versions accepted only under explicit repair and newer/unorderable versions refused; runtime loader remains strict. Test current v2 and simulated older/newer versions without claiming a real v3 schema exists.
- Preserve exact original bytes in a non-overwriting backup; validate write ordering, rollback and recovery reporting, symlinks, non-regular files, unsafe paths, and changed snapshots. Protect metadata that cannot be parsed; no backup or writes on graph conflicts.
- Test same-checkout duplicate, family mismatch, multiple matching families/empty family where applicable, unavailable index, and no rollback after successful local commit due to coordination failure.
- `--check` covers all mode combinations with unchanged checkout/index snapshots; text/JSON agree. `--refresh` only affects the disclosed changed generated targets, and retired or unrelated files survive. Repeated successful repair/setup is idempotent.
- Report fields that would be discarded where reliably known; do not claim a complete list for unreadable structure. Preserve existing behavior for fully valid metadata and normal setup; apply current dev policy and harness.
- Run tests with isolated temporary checkouts and coordination roots. Include failure injection, backup collisions, non-UTF-8 backup evidence, schema versions, native skill packages, CLI exit behavior, diagnostic and update hint coverage.

## Ownership and verification

Implementer: `backend-developer`. Required independent reviewers: `reviewer`, `reviewer-2`; final handoff: `context-reviewer`. Optional gates are selected by Harpia MCP. The operator explicitly requires validation of the selected gates before implementation starts, even if selector answers are definite. Pause for that confirmation; no implementation or review delegation beforehand.

Implementer perimeter (not the complete repository suite): `uv run pytest tests/test_dev_setup.py tests/test_cli.py tests/test_cli_diagnostics.py tests/test_diagnostics.py tests/test_install_update.py` plus focused writer/new tests where applicable; run focused TDD subsets as needed. Architect hard gate after implementer evidence: `uv run pytest` exactly once before review. Architect additionally runs `uv run ruff check .` and `uv run mypy`; record commands, exit codes, warnings, duration if available, and limitations. Reviewers/gates do not rerun repository suites by default; supplemental custom tests may use `/tmp/opencode/HARPIA-DEV-SETUP-RESILIENCE-009/`. Freeze application/test files after the suite; any authorized later change invalidates suite evidence and requires a new architect-owned full-suite run before review/promotion.

## Gate selection and lifecycle

- Task signed by Harpia MCP on 2026-12-17; created receipt `596e869b610c79483755d1ea8ff6c15794d5299ac448e3e8eb2cb4220157d035`. Coordination reported registered.
- Operator override: present selected gates for validation before implementation even on a definite selection; no validation stage skipped.
- Gate selection: pending.
- Harpia MCP `select_gates` returned `selected`: yes = `system-design-reviewer`, `qa-regression-reviewer`, `auth-and-secrets-reviewer`, `cli-reviewer`, `filesystem-reviewer`, `security-reviewer`; no = `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`, `performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`; unclear = none. Selector indicated no confirmation required, but the explicit operator instruction requires confirmation before implementation. Awaiting validation.
- Operator disposition 2026-12-17: launch with only `qa-regression-reviewer` and `cli-reviewer`. Explicit override bypasses selected `system-design-reviewer`, `auth-and-secrets-reviewer`, `filesystem-reviewer`, and `security-reviewer`; these specialized validations are skipped and must not be reported as passed. Independent reviewer pair and final context handoff remain required.
- Operator reviewer-model instruction 2026-12-17: use `openai/gpt-5.6-luna` and `mimo/mimo-v2.5-pro` for the two independent reviewers after implementation and the architect suite gate, subject to harness availability; resolve the live reviewer assignments before launch, disclose any divergence or unavailable model, and do not claim model attestation from requested IDs alone.
- Operator correction 2026-12-17: replace the requested `mimo/mimo-v2.5-pro` reviewer model with `mimo/mimo-v2.6-pro`; the requested pair is `openai/gpt-5.6-luna` and `mimo/mimo-v2.6-pro`. Availability, live resolution and attestation limitations remain as above.
- Implementer latest-state perimeter: isolated `uv run pytest tests/test_dev_setup.py tests/test_cli.py tests/test_cli_diagnostics.py tests/test_diagnostics.py tests/test_install_update.py tests/test_project_writer.py`, exit 0, 163 passed in 8m50s (reported by resumed implementer). Earlier TDD trace was unavailable in the resumed session. `git diff --check` exit 0.
- Architect `uv run ruff check .`: exit 0, no warnings reported, 0.269s. Architect `uv run mypy`: exit 0, 128 source files, no warnings reported, 4.258s.
- Architect `uv run pytest` launched in isolated HOME/XDG directories; result pending. No review has been launched.
- Architect full-suite attempt `uv run pytest` in isolated HOME/XDG: interrupted by harness timeout at 120 seconds, exit 143 (SIGTERM), 1,742 items collected; no pass/fail conclusion. Explicitly authorized additional full-suite run of the same command because the infrastructure timeout terminated the first attempt; no application/test edits between attempts.
- Architect full-suite retry: `uv run pytest`, isolated HOME/XDG `/tmp/opencode/harpia-009-architect-cQIX6u`, exit 0; 1742 passed, 2 FastMCP deprecation warnings (`Tool.inputSchema` and `Tool.outputSchema`), 1237.14s pytest / 20m38.656s wall. Application and test files frozen for review; changes invalidate this evidence.
- Live reviewer model resolution (OpenCode): distinct, source installation, `reviewer` = `mimo/mimo-V2.6-pro` (materialized matched), `reviewer-2` = `openai/gpt-5.6-luna` (materialized matched). Harness model catalog lists `mimo/mimo-v2.6-pro` (lowercase v) and `openai/gpt-5.6-luna` active; it does not list the exact case-sensitive resolver value `mimo/mimo-V2.6-pro`. The operator requested the lowercase value. Explicit approval is needed to override the live resolver's exact requested assignment for this cycle, without changing installation configuration. No model is attested at launch yet; no cross-family claim.
- Operator confirmed prior instruction explicitly authorizes exact lowercase `mimo/mimo-v2.6-pro` despite the live resolver's uppercase mismatch. Per-cycle operator override: `reviewer` requested `mimo/mimo-v2.6-pro`, `reviewer-2` requested `openai/gpt-5.6-luna`; installation configuration unchanged. Both catalog-listed as active; launch metadata does not attest model identity, so no cross-family claim. Original resolver assignments and source retained above for transparency.
- Launched independent `reviewer` session `ses_d7ab6b78bffezeUxDlnr43mB4g` requested `mimo/mimo-v2.6-pro`, and `reviewer-2` session `ses_d7ab6b776ffeQq7RSVSM6E2Twr` requested `openai/gpt-5.6-luna`; harness returned no model attestation, so both unattested. Launched optional `qa-regression-reviewer` (`ses_d7ab6b59dffer7DjBfgpe7VAkY`) and `cli-reviewer` (`ses_d7ab6b567ffeQXzUbMM1RE1IjH`) with harness default. Initial reports independent; no review result assumed.
- CLI gate session reports no confirmed findings but did not submit an empty batch; on explicit follow-up it declined to attempt submission citing its role instructions. No participant receipt or MCP error exists; CLI review is session-only and participant submission is missing, not a persisted passed gate.
- QA session reported one Medium evidence-gap observation but its participant MCP submission failed: “Participant submission requires a valid signed current task for the exact local instance.” No participant receipt exists. Requested one same-participant retry and full evidence if it remains unavailable.
- QA retry also failed with the same signed-task error; missing MCP receipt. Session-only observation `QA-009-001` (Medium, test-evidence gap): mode matrix in `tests/test_dev_setup.py:264-287` compares checkout path names for absent metadata/index rather than byte snapshots of existing checkout/native files and existing index across all combinations; not a claim that preview actually writes. Reviewer supplied full finding via session; no submission fabricated.
- `reviewer-2` independent session reports no substantiated contract violation; did not submit empty batch citing rejection behavior. No participant receipt or attempted-call error exists; session-only report, missing participant submission. Requested model `openai/gpt-5.6-luna`, unattested.
- Participant submission recovery: reviewer diagnosed that the task body heading `Acceptance and risks` was not recognized by the review context extractor. Architect corrected only the body heading to `Acceptance criteria`, preserving the signed header and acceptance text; no application/test edits. Reviewer and QA are requested to retry their previously prepared batches independently; prior failed submissions remain recorded.
- `resume_findings` returned persisted participants `reviewer` (4) and `qa-regression-reviewer` (1). CLI and reviewer-2 session-only with no receipt as recorded above. Reviewer and QA retries succeeded after heading correction; receipt hashes reviewer `809a6a4920228139c26b173ae2c208e49a657f5ad1c8556e057828181a42b60d`, QA `9985d2ce07ec6519fe1a683b077ece8aabdfeb6958c4b73784a776c289299253`.
- Advisory `harpia_review_findings`: first architect call mistakenly sent `summary` instead of advisory `content`; all 5 positions `human_review_required` / `finding_malformed`, no alerts, no useful analysis. Corrected advisory call with `content`: all 5 (`REV-001`, `QA-009-001`, `REV-002`, `REV-003`, `REV-004`) status `human_review_required`, diagnostic `review_context_unavailable`, no alerts; dimension assessments are advisory and do not change severity or disposition. No automatic corrections/promotion. Participant front matter: REV-001 human_review_required/finding_too_long; REV-002 and REV-003 human_review_required/review_context_unavailable; QA-009-001 human_review_required/no diagnostic; REV-004 consistent/no_suspicion_detected; all triage tags empty. Awaiting operator disposition.
## Operator disposition

- 2026-12-17: operator explicitly authorized promotion. `REV-001` rejected as disproportionate concurrency protection for a local project; the described concurrent-change risk is not fixed. `QA-009-001` is non-blocking and the test-evidence gap remains. `REV-002` is acknowledged as the only real deviation and accepted unresolved rather than starting a corrective cycle. Informational `REV-003` and `REV-004` remain observations, not corrected. No correction is implied by approval. Bypassed specialized gates and missing reviewer-2/CLI participant receipts remain limitations.
- Final context-reviewer handoff completed: updated `.harpia/context/current_state.md`, `architecture.md`, `decisions.md`, `modules.md`; no application/test edits. Architect independently reviewed the context diff and ran `git diff --check -- .harpia/context` (exit 0). Context records approved scope and unresolved risks, bypassed gates and missing receipts. No suite rerun by context reviewer.

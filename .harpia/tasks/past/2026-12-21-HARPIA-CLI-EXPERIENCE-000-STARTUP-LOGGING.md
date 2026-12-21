---
signature_version: 2
task_id: HARPIA-CLI-EXPERIENCE-000-STARTUP-LOGGING
kind: standard
status: promoted
date: '2026-12-21'
module: logging, cli, mcp
objective: Move CLI/MCP startup provenance logging from INFO to DEBUG so routine invocations
  are quiet on stderr while provenance remains in the managed log.
scope_summary: Change only the startup provenance record level, keep file-log behavior
  unchanged, update focused tests and the observability contract.
keywords:
- debug
- logging
- provenance
- startup
- stderr
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Changed shared CLI/MCP startup provenance logging from INFO to DEBUG,
  added isolated regression coverage, and updated the observability contract. The
  operator approved promotion after an independent reviewer reported no findings.
verification_summary: 'RED: focused process-start test failed as expected before the
  change. GREEN: uv run pytest -q tests/test_logging.py tests/test_mcp_server.py ->
  20 passed. Ruff focused check passed. git diff --check passed. Manual uv run harpia
  version showed empty stderr at INFO and startup provenance at DEBUG. Full pytest
  and mypy were not run in express mode.'
source_path: null
---

## Plan objectives

- Move the shared CLI/MCP startup provenance record from INFO to DEBUG.
- Preserve managed-file logging and process provenance fields.
- Add regression evidence for default-quiet stderr and DEBUG-visible stderr.

## Exact permitted files

- `src/harpia/logging.py`
- `tests/test_logging.py`
- `tests/test_mcp_server.py` (startup logging assertions only)
- `.harpia/context/observability.md`

## Acceptance criteria

- Default CLI startup emits no startup provenance line on stderr.
- `HARPIA_LOG_LEVEL=DEBUG` emits the startup provenance line on stderr.
- Managed-file logging still contains the startup record with PID, PPID, and parent.
- CLI and MCP share the same corrected logging behavior.
- Existing log configuration, rotation, sanitization, command behavior, and exit codes remain unchanged.

## Proportional verification

- `uv run pytest -q tests/test_logging.py tests/test_mcp_server.py`
- `uv run ruff check src/harpia/logging.py tests/test_logging.py tests/test_mcp_server.py`
- `git diff --check`
- Manual CLI smoke check with and without `HARPIA_LOG_LEVEL=DEBUG` if the installed command resolves to this checkout.
- Complete repository suite and mypy are not part of the default express verification unless required by a reviewer or a shared-logic failure.

## Non-goals

- No new debug flag or environment variable.
- No change to the stderr default level, managed file-handler level, rotation, or sanitizer.
- No change to MCP tool lifecycle records, OpenCode mutation records, CLI presentation, status/doctor output, or non-interactive prompts.

## Known limitations

- The focused checks prove the shared logging boundary and MCP startup path; they do not prove every installed-package deployment environment.
- Manual CLI verification may be limited if the shell command resolves to a different installed Harpia package.

## Operator decision

The operator approved implementation on 2026-12-21 in express/vibe-code mode, requested TDD, and accepted the Class B low-risk classification. No independent review decision has been made yet; it must be asked after implementation and recorded before closing.

## Verification evidence

- RED: `uv run pytest -q tests/test_logging.py -k process_start` exited 1 with the expected default-INFO stderr failure (1 failed, 1 passed, 11 deselected).
- GREEN/focused: `uv run pytest -q tests/test_logging.py tests/test_mcp_server.py` exited 0 (`20 passed in 9.42s`).
- Static check: `uv run ruff check src/harpia/logging.py tests/test_logging.py tests/test_mcp_server.py` exited 0 (`All checks passed!`).
- Whitespace check: `git diff --check` exited 0.
- Manual CLI: `HARPIA_LOG_LEVEL=INFO uv run harpia version` exited 0, stdout `0.1.2`, stderr empty; `HARPIA_LOG_LEVEL=DEBUG uv run harpia version` exited 0, stdout `0.1.2`, stderr contained `DEBUG: Starting Harpia CLI command=version pid=351139 ppid=351136 parent=uv`.
- Not run: complete `uv run pytest` and `uv run mypy`, because this is the bounded express card and the focused perimeter passed; no reviewer has required escalation.

## Review correction disposition

- On 2026-12-21, the independent reviewer using `mimo/mimo-v2.6-pro` found a Low test-isolation issue: the default-quiet startup test did not clear ambient `HARPIA_LOG_LEVEL`. The reviewer could not persist its batch because the task body heading was non-canonical (`## Observable acceptance criteria`); no participant receipt exists for that attempt.
- Operator authorized correction and resubmission. The task body heading was corrected to the canonical `## Acceptance criteria`, and the test now deletes `HARPIA_LOG_LEVEL` before asserting default behavior.
- Focused verification was rerun after the correction: `uv run pytest -q tests/test_logging.py tests/test_mcp_server.py` exited 0 (`20 passed in 4.98s`); Ruff and `git diff --check` exited 0.
- The reviewer was asked to re-review and persist the corrected finding batch if any findings remain.

## Final review outcome

- Final independent review completed on 2026-12-21 by `reviewer` using the requested `mimo/mimo-v2.6-pro` model. The reviewer reported no findings after checking the corrected task, diff, acceptance criteria, and mutation evidence.
- The reviewer confirmed the canonical acceptance heading and the load-bearing environment isolation fix. No participant batch was submitted because empty batches are rejected; therefore no participant receipt exists. This is recorded as `reviewer reported no findings; no participant receipt exists`, not as a passed gate.
- The reviewer confirmed the diff is limited to the three whitelisted implementation/context/test files; `tests/test_mcp_server.py` remained unchanged within its permitted assertion scope. No model-family diversity is claimed.
- Reviewer limitations: it did not rerun repository commands, mypy, Ruff, or the manual CLI smoke; it relied on the recorded post-correction evidence. Installer/uninstaller INFO records remain outside this task's whitelist and were not treated as findings.

## Operator closing disposition

The operator authorized promotion on 2026-12-21 with the recorded express-mode limitation that no separate context-reviewer was launched; the durable observability fact was updated directly in the whitelisted context document. The reviewer reported no findings and no participant receipt exists.

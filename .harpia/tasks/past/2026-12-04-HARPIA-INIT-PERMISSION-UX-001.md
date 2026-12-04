---
signature_version: 2
task_id: HARPIA-INIT-PERMISSION-UX-001
kind: standard
status: deprecated
date: '2026-12-04'
module: adapters/cli
objective: Clarify harpia init permission prompts and handle invalid answers without
  aborting.
scope_summary: Add English permission descriptions, spaced prompts, full-name/letter
  choices, retry invalid answers, and focused CLI tests.
keywords:
- cli
- init
- permissions
- prompts
- tests
- validation
origin_task: null
replacement_task: HARPIA-INIT-PERMISSION-UX-001-CORR-001
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-04 and selected `qa-engineer` and `mcp-specialist` as optional gates.
- Origin task: none
- Replacement task: `.harpia/tasks/current.md` (`HARPIA-INIT-PERMISSION-UX-001-CORR-001`)

## Objective

Make `harpia init` permission prompts understandable, visually separated, and resilient to invalid user input while preserving current permission semantics and defaults.

## Context and approved decisions

- `AGENTS.md`, `.harpia/context/index.md`, `current_state.md`, `architecture.md`, `modules.md`, and `decisions.md` were read before task creation.
- `harpia init` currently prompts for `allow`/`approve`/`deny` on selected policy groups, but the CLI accepts raw input and Pydantic rejects invalid input after collecting answers. Casting the strings does not convert them.
- Permission meanings: `allow` permits without asking for confirmation; `approve` requires confirmation before allowing; `deny` does not permit the operation.
- The operator approved English descriptions for each permission, explicit choice labels using full values and the shortcuts `a`, `b`, and `c`, retrying invalid input, and visual spacing between prompts.
- Keep current policy semantics, configurable groups, defaults, confirmation boundary, and stored values unchanged.
- Project policy is semantic and does not guarantee complete runtime enforcement by every harness.

## Scope and non-goals

### Included

- Present all permission summary entries in English with a concise explanation of what each entry covers. This includes fixed policy entries shown in the confirmation summary.
- For configurable choices, show the permitted full value and its matching shortcut: `allow (a)`, `approve (b)`, `deny (c)`. Fields currently constrained to one value must show only that permitted choice.
- Explain the meanings of `allow`, `approve`, and `deny` once near the beginning of the policy questions.
- Accept only a case-insensitive full value or its matching shortcut. Preserve the existing default behavior on an empty response.
- On other input, display an English message listing the valid choices for that specific prompt and repeat it without ending `harpia init`.
- Separate descriptions, prompts, validation messages, and successive prompts with readable line breaks.
- Preserve explicit policy confirmation before any project or registry writes.
- Add focused tests for valid full values, shortcuts, invalid-input retry, prompt descriptions/layout, unchanged policy values/defaults, and pre-write confirmation behavior.

### Excluded

- Changing the policy model, permission semantics, fields, defaults, or stored policy.
- Adding permission groups, command-specific policies, or native harness enforcement.
- Modifying initialization writes, project registration, or unrelated CLI commands.
- Editing distributable agent/skill content or project context.

## Permitted files

- `src/harpia/adapters/cli/app.py`
- `tests/test_init.py`
- `tests/test_cli.py`
- `.harpia/tasks/current.md`

## Acceptance criteria

- [ ] The permission interaction and confirmation summary are in English.
- [ ] Each displayed policy permission has a concise, accurate description.
- [ ] Configurable prompts visibly list the allowed full values and their `a`/`b`/`c` shortcuts; fixed-value fields do not suggest unavailable choices.
- [ ] Case-insensitive full-value and shortcut answers map to the existing semantic values.
- [ ] Invalid input produces an English, field-appropriate explanation and repeats the same prompt; it does not abort initialization.
- [ ] Existing defaults remain effective on empty input, and the final policy confirmation remains required before writes.
- [ ] Focused tests cover these behaviors and verify policy values and no-write-on-declined-confirmation behavior.

## Verification

- `pytest tests/test_init.py tests/test_cli.py`
- `ruff check src/harpia/adapters/cli/app.py tests/test_init.py tests/test_cli.py`
- `git diff --check`

## Optional gate selection

- Operator-selected gates: `qa-engineer`, `mcp-specialist`.
- Both are selected explicitly by the operator; no other optional gate is authorized.
- Gate selector result: automatic selection failed with `Unable to select gates for the supplied project`.
- Gate selection disposition: manual operator selection governs; launch only `qa-engineer` and `mcp-specialist`. The selector failure is not evidence that these gates passed or that other gates were selected.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports must remain isolated.
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`, `design-reviewer`.
- Ollaya gate answers: not obtained; selector could not process the supplied project.
- Suggested gates: `qa-engineer`, `mcp-specialist` (operator-selected).
- Operator confirmation for unclear results: not required for the explicitly selected set.
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

Not parallelized. One implementer owns the CLI and focused test files.

## Risks and open decisions

- Prompt wording and whitespace may affect tests that assert terminal output.
- Do not imply that semantic policy values are fully enforced natively by every harness.
- No unresolved scope decisions.

## Completion evidence

- Implementer changed only `src/harpia/adapters/cli/app.py` and `tests/test_cli.py`; no other implementation paths were changed.
- Architect ran the declared `pytest tests/test_init.py tests/test_cli.py`; exit 127 (`pytest: command not found`).
- Architect ran the declared `ruff check src/harpia/adapters/cli/app.py tests/test_init.py tests/test_cli.py`; exit 127 (`ruff: command not found`).
- Architect ran `.venv/bin/pytest tests/test_init.py tests/test_cli.py -q`; exit 0, 36 passed.
- Architect ran `.venv/bin/ruff check src/harpia/adapters/cli/app.py tests/test_init.py tests/test_cli.py`; exit 0, all checks passed.
- Architect ran `git diff --check`; exit 0.
- Reviewer-2 independently ran `.venv/bin/python -m pytest -q -x`; exit 0, 462 passed. This is additional reviewer evidence; the architect did not independently run the full suite.
- Reviewer-2 independently ran `.venv/bin/python -m ruff check src/harpia/adapters/cli/app.py tests/test_init.py tests/test_cli.py`; passed, and `git diff --check`; clean.
- QA independently ran `.venv/bin/python -m pytest tests/test_init.py tests/test_cli.py`; 36 passed, `.venv/bin/ruff check src/harpia/adapters/cli/app.py tests/test_init.py tests/test_cli.py`; passed, and `git diff --check`; clean.
- MCP specialist independently confirmed no MCP protocol or adapter boundary is affected; it inspected the focused verification evidence.
- The automatic gate selector failed with `Unable to select gates for the supplied project`; the operator's explicit `qa-engineer` and `mcp-specialist` selection was followed manually. This selector failure is not review evidence.
- System `pytest`/`ruff` entrypoints were unavailable on PATH; repository virtual-environment entrypoints were used successfully. No live interactive terminal session was run.

## Deviation report and operator disposition

### Critical

None.

### High

None.

### Medium

- **R2-001 — Source:** `reviewer-2`; **file/line:** `tests/test_cli.py:133–203`, `src/harpia/adapters/cli/app.py:47–57, 79–149, 151–208`. **Violated criterion:** Acceptance criteria 1, 2, and 7 require English permission descriptions and focused coverage of descriptions/layout. **Evidence:** Added tests verify choice mapping, retries, fixed options, and defaults, but do not assert the permission-meaning explanation, permission descriptions, summary descriptions, or blank-line separation. Existing summary tests assert field/value output, not descriptions. **Cause:** The new tests cover input handling and values but omit assertions for explanatory text and layout. **Impact:** The approved user-facing descriptions and spacing can regress without the focused suite detecting it. **Potential solution:** Add focused tests for the meanings, each permission description, summary descriptions, and line separation. **Disposition:** Confirmed deviation; pending operator decision. The corresponding QA finding `QA-LOW-001` is a duplicate of this coverage gap and is not counted separately.

### Low

- **R2-002 — Source:** `reviewer-2`; **file/line:** `src/harpia/adapters/cli/app.py:191–193`. **Violated criterion:** Acceptance criterion 2 requires concise, accurate permission descriptions. **Evidence:** `direct_agent_installation_access` is described as “direct Harpia installation access,” while the policy capability concerns direct agent installation access (see `src/harpia/config/project_config.py:55` and `.harpia/context/decisions.md:242–250`). **Cause:** The summary description conflates agent installation with Harpia installation. **Impact:** The fixed `deny` field is misdescribed in the confirmation summary. **Potential solution:** Change the description to “direct agent installation access.” **Disposition:** Confirmed, non-blocking deviation; pending operator decision.

### Informational

- **I1 — Source:** `reviewer-2`; **file/line:** `src/harpia/adapters/cli/app.py:123–126, 61`. **Criterion:** No acceptance criterion is violated. **Evidence:** The network description is also used as the prompt label, producing the prompt stem “Network access covers outbound network operations policy.” **Cause:** Description and prompt label share one string. **Impact:** Cosmetic awkwardness in one prompt. **Potential solution:** Separate the concise prompt label from its explanatory description if the operator chooses to include this refinement. **Disposition:** Informational, outside required corrective scope unless accepted by the operator.

- Reviewer-1 reported no findings.
- QA reported `QA-LOW-001`, consolidated as a duplicate of `R2-001`.
- MCP specialist passed with no MCP boundary findings.

**Operator disposition:** The operator requested correction of R2-002 followed by promotion. R2-002 is assigned to the replacement corrective task. R2-001 remains unresolved and is recorded as an accepted residual in accordance with the explicit promotion request. I1 remains informational and outside the correction scope. This disposition does not claim that R2-001 or I1 was fixed.

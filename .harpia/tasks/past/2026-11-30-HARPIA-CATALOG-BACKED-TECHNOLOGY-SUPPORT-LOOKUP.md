---
signature_version: 2
task_id: HARPIA-CATALOG-BACKED-TECHNOLOGY-SUPPORT-LOOKUP
kind: continuation
status: promoted
date: '2026-11-30'
module: legacy-archive
objective: Implement a small, typed, read-only support lookup exposed through MCP
  as `check_stack_compatibility`.
scope_summary: catalog-backed technology support lookup
keywords:
- a
- as
- backed
- catalog
- check
- compatibility
- exposed
- implement
- lookup
- mcp
- only
- read
- small
- stack
- support
origin_task: .harpia/tasks/future/005-check-stack-compatibility.md
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: catalog-backed technology support lookup

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: `Proceed with the canonical cycle` (2026-11-30)
- Origin task: `.harpia/tasks/future/005-check-stack-compatibility.md`
- Replacement task: none

## Objective

Implement a small, typed, read-only support lookup exposed through MCP as
`check_stack_compatibility`.

Each call checks one named technology in one category and returns whether that
technology is supported by the existing catalog. The operation must not
evaluate complete stack combinations.

## Context and approved decisions

- `decide_stack` already proposes catalog-backed technologies and remains
  unchanged.
- The operator cancelled the former complete-stack catalog task. Harpia will
  not pin technology combinations or add version support in this task.
- One technology is checked per call.
- The accepted categories are `language`, `framework`, `database`, and
  `auxiliary_store`.
- The input contains a category and a technology name or alias. It does not
  require a project directory or project policy.
- Matching is case-insensitive and ignores punctuation and spacing.
- Canonical IDs and curated aliases are accepted. Fuzzy matching is not
  allowed.
- `javascript`, `node`, `nodejs`, `NodeJs`, and `node.js` must report supported
  for the JavaScript language query. The canonical language ID remains
  `javascript`; the existing Node.js runtime relationship must not be
  reclassified as a new language.
- `redis` must report supported for the `auxiliary_store` category.
- Ambiguous aliases must never select a technology silently and require a
  regression test.
- Unknown names return an unsupported result. Invalid categories and malformed
  requests are deterministic adapter errors.
- The MCP adapter is thin; catalog lookup and support behavior belong in the
  shared engine/catalog boundary.
- Maintained repository content remains in English.

Relevant context:

- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `catalog/stacks/questions.yml`
- `catalog/stacks/technologies.yml`
- `src/harpia/catalog/loader.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/engine/dispatcher.py`

## Scope and non-goals

### Included

- Typed shared request and result contracts for one category/name lookup.
- Engine use-case dispatch for `check_stack_compatibility`.
- Catalog namespace and alias resolution for language, framework, database, and
  auxiliary-store names.
- Deterministic normalization of casing, punctuation, and spacing.
- Curated catalog alias additions only when required for approved common
  technology names.
- JavaScript support resolution through the existing Node.js runtime aliases.
- Thin MCP schema, translation, and structured result presentation.
- Planner instructions describing the project-independent support lookup.
- Focused unit, catalog, and MCP regression tests.

### Excluded

- Complete stack definitions or pinned technology combinations.
- Version support or version comparison.
- Project-directory or project-policy resolution.
- Ollaya or any model-based decision.
- New technology support beyond approved aliases and existing catalog entries.
- Fuzzy matching or typo correction.
- Stack implementation, scaffolding, templates, agents, or skills.
- Filesystem, registry, configuration, or database writes.
- Changes to `decide_stack` behavior.
- Dynamic plugin loading or generic command manifests.

## Permitted files

- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/catalog/loader.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/check_stack_compatibility.py`
- `catalog/stacks/technologies.yml` only for approved aliases
- `libraries/agents/planner.md`
- `tests/test_check_stack_compatibility.py`
- `tests/test_mcp_check_stack_compatibility.py`
- existing catalog, MCP, and planner tests only when required to preserve or
  verify their contracts
- affected `.harpia/context/**`

No other application files may be changed without an explicit scope decision.

## Acceptance criteria

- [ ] The shared request accepts exactly one category and one non-blank name.
- [ ] The accepted categories are `language`, `framework`, `database`, and
      `auxiliary_store`.
- [ ] Canonical IDs are accepted in their declared category.
- [ ] Curated aliases are normalized case-insensitively and without
      punctuation or spacing differences.
- [ ] Language lookup reports `supported` for `javascript`, `node`, `nodejs`,
      `NodeJs`, and `node.js`, with `javascript` as the canonical language ID.
- [ ] Auxiliary-store lookup reports `supported` for `redis`.
- [ ] Framework and primary-database lookup resolve existing catalog IDs and
      aliases without adding unsupported technologies.
- [ ] Unknown names return a deterministic `supported: false` result.
- [ ] Ambiguous aliases never select an arbitrary catalog entry and are covered
      by a focused regression test.
- [ ] Invalid categories and malformed MCP arguments produce sanitized,
      deterministic adapter errors.
- [ ] The operation does not require or accept project identity, directory, or
      project policy as authority.
- [ ] The operation performs no filesystem, registry, configuration, or Ollaya
      writes/calls.
- [ ] The operation does not evaluate, enumerate, or infer complete technology
      combinations or versions.
- [ ] The planner describes this operation without requiring a `directory`
      field for this project-independent lookup.
- [ ] Existing `decide_stack` and `harpia_status` behavior remains unchanged.
- [ ] Focused and full regression tests pass.

## Verification

- `uv run pytest tests/test_check_stack_compatibility.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_decide_stack.py tests/test_catalog_loader.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

The architect must record exact commands, exit codes, warnings, and
environmental limitations. No live Ollaya call or real harness operation is
required for this task.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated
- Optional gates selected by the operator: `mcp-specialist`
- Gate selections not selected by the operator: `qa-engineer`,
  `catalog-curator`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion

## Worktree plan

Not parallelized. The task has shared request, catalog-resolution, MCP adapter,
planner-contract, and regression-test ownership.

## Risks and open decisions

- The catalog currently models Node.js as a runtime under JavaScript. The
  implementation must expose the approved aliases without falsely adding a new
  backend language.
- An alias may be valid in more than one catalog entry. Ambiguity must remain
  visible and must not be resolved by ordering.
- The simple `supported` result must retain enough structured information for
  the MCP adapter to report the canonical ID or a safe failure reason.
- Existing canonical planner instructions require every Harpia MCP call to
  include `directory`; the planner contract must be narrowed for this
  project-independent operation without weakening directory requirements for
  project-scoped operations.

## Completion evidence

Implementation was completed within the task whitelist. The implementer added
the typed support-lookup request/result, catalog resolution, MCP adapter,
planner-contract update, and focused regression tests. No stack combinations,
versions, project-origin resolution, Ollaya calls, or writes were added.

Fresh architect verification:

- `uv run pytest tests/test_check_stack_compatibility.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_decide_stack.py tests/test_catalog_loader.py` — exit code 0; 26 passed in 3.66 seconds.
- `uv run pytest` — exit code 0; 151 passed in 10.98 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 51 source files.
- `git diff --check` — exit code 0; no output.

No warnings were emitted by the declared verification commands. No live Ollaya
call or real harness operation was required or performed.

## Deviation report and operator disposition

Independent review and the selected `mcp-specialist` gate completed on
2026-11-30. No reviewer or gate modified files, committed, or pushed. The
implementer and reviewers did not establish distinct model families; reviewer-2
identified its family as OpenAI GPT-5.6/Luna, and cross-family diversity is not
claimed.

No Critical or High findings were reported.

### Medium

#### COMPAT-MEDIUM-001 — Auxiliary selection sentinel is reported as supported

- **Source:** `reviewer`; corroborated by the catalog boundary.
- **File and line:** `src/harpia/catalog/loader.py:321-325,355-358`;
  `catalog/stacks/technologies.yml:187-193`.
- **Violated criterion:** The operation checks technologies, while
  `no-auxiliary-store` is a selection sentinel rather than an auxiliary
  technology.
- **Evidence:** `resolve_technology(catalog, "auxiliary_store",
  "no-auxiliary-store")` resolves successfully and produces `supported: true`.
- **Cause:** The auxiliary namespace passes selection sentinels through the
  ordinary technology resolver without filtering `selection_kind`.
- **Impact:** A client may interpret an explicit absence-of-store selection as
  a supported auxiliary technology.
- **Potential solution:** Reject selection sentinels in this operation or
  restrict support lookup to entries whose `selection_kind` is `technology`,
  with a focused regression test.
- **Disposition:** Confirmed acceptance deviation; pending operator decision.

#### COMPAT-MEDIUM-002 — Runtime aliases broaden the language category

- **Source:** `reviewer` and `reviewer-2`, consolidated.
- **File and line:** `src/harpia/catalog/loader.py:337-345`.
- **Violated criterion:** Only the approved Node.js-to-JavaScript relationship
  may bridge runtime aliases into the language query.
- **Evidence:** `jvm`, `cpython`, `dotnet`, and other runtime aliases resolve as
  supported languages for Java, Python, and C# in addition to the approved
  Node.js aliases.
- **Cause:** Language resolution bridges every catalog runtime ID and alias to
  its parent language.
- **Impact:** Runtime names outside the approved Node.js behavior are reported
  as languages and category boundaries are broadened.
- **Potential solution:** Limit runtime bridging to Node.js/JavaScript, or
  explicitly approve and test parent-language resolution for every runtime.
- **Disposition:** Confirmed acceptance deviation; pending operator decision.

### Low

#### SCOPE-LOW-001 — Unrelated governance artifacts are mixed into the changeset

- **Source:** `reviewer` and `reviewer-2`, consolidated.
- **File and line:** `.harpia/tasks/future/README.md`; untracked
  `.harpia/tasks/past/006-catalog-decider-mcp-cumulative.md`.
- **Violated criterion:** `.harpia/tasks/current.md:88-105` limits the active
  implementation whitelist to the listed application, planner, catalog, test,
  and affected-context files.
- **Evidence:** The governance README change and untracked past task record are
  present in the working tree but are not in the active whitelist.
- **Cause:** The operator-authorized future-task reorganization remained in the
  same working tree as the implementation cycle.
- **Impact:** The implementation changeset cannot be treated as task-whitelist
  clean without a separate scope disposition.
- **Potential solution:** Separate those governance artifacts from this task or
  record explicit operator acceptance of the mixed scope.
- **Disposition:** Confirmed out-of-scope deviation; pending operator decision.

#### DOC-LOW-001 — Maintained context omits the implemented support lookup

- **Source:** `reviewer`, `reviewer-2`, and `mcp-specialist`, consolidated.
- **File and line:** `.harpia/context/current_state.md:106,112,124-125`;
  `.harpia/context/modules.md:9,15`; `.harpia/context/architecture.md:237-242`;
  `.harpia/context/decisions.md:113-116`.
- **Violated criterion:** Affected maintained context must describe the final
  implementation accurately.
- **Evidence:** Context still says that no compatibility tool exists or that
  compatibility use cases are unimplemented, while the current MCP server
  exposes `check_stack_compatibility`.
- **Cause:** Context was updated for `decide_stack` but not consistently for the
  support lookup.
- **Impact:** Future agents may misunderstand the MCP surface and incorrectly
  omit or reject the implemented operation.
- **Potential solution:** Update the context after operator disposition to
  distinguish support lookup from complete compatibility approval.
- **Disposition:** Confirmed documentation deviation; correction deferred to the
  required context-reviewer handoff.

### Informational

#### MCP-SERIALIZATION-001 — Post-return serialization residual

- **Source:** `mcp-specialist`.
- **File and line:** `src/harpia/adapters/mcp/translator.py:95-106`.
- **Violated criterion:** None newly introduced; this is the existing
  `BACKLOG-MCP-POST-RETURN-SERIALIZATION` boundary.
- **Evidence:** Normal typed support results serialize correctly, while a
  deliberately malformed internal result can still expose FastMCP's
  post-return serialization diagnostic.
- **Cause:** Final framework serialization occurs after the adapter's typed
  presentation boundary.
- **Impact:** Unexpected internal objects could expose framework diagnostics;
  no secret or normal user value was observed.
- **Potential solution:** Add strict scalar validation or a framework-level
  serialization boundary in a separately authorized task.
- **Disposition:** Accepted existing residual; not part of this correction scope.

### Verification and limitations

- Focused tests: 26 passed.
- Full suite: 151 passed.
- Ruff, mypy, and `git diff --check`: passed.
- No live Ollaya call or real harness operation was performed.
- The reports agree that the support lookup, MCP schema, normalization,
  JavaScript aliases, Redis support, ambiguity test, sanitized errors, planner
  contract, and existing `decide_stack` behavior otherwise passed review.

Promotion is blocked pending the operator's disposition of the two Medium
findings and the Low scope finding. The architect will not correct or promote
automatically.

This was the interim state before the operator's final disposition below and is
superseded by the recorded approval and promotion evidence.

## Operator final disposition

On 2026-11-30, the operator approved promotion with accepted residual findings
and explicitly stated that the reported Medium behaviors are conscious design
choices, not real defects:

- `COMPAT-MEDIUM-001` is accepted: the support lookup may report the
  `no-auxiliary-store` sentinel as supported.
- `COMPAT-MEDIUM-002` is accepted: runtime aliases beyond Node.js may resolve
  through their parent language in the language category.
- `SCOPE-LOW-001` is classified as a separate, operator-authorized governance
  scope from the future-task reorganization and is not an implementation
  deviation.
- `DOC-LOW-001` remains a documentation update for the required final
  context-reviewer handoff.
- `MCP-SERIALIZATION-001` remains the accepted pre-existing backlog residual.

No corrective cycle is authorized. Promotion remains pending only on the final
context-reviewer handoff and architect review of its context-only diff.

## Promotion evidence

The operator approved promotion with the Medium findings accepted as conscious
design choices and no corrective cycle authorized.

The final `context-reviewer` handoff completed on 2026-11-30. It modified only:

- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`

`.harpia/context/index.md` was unchanged because no context files were added or
removed. The architect reviewed the context-only diff and found it factual and
aligned with the implemented support lookup, accepted residual behavior,
verification evidence, and remaining absence of complete compatibility approval
or stack implementation.

Final context validation:

- `git diff --check -- .harpia/context` — exit code 0.

The task is promoted. No commit or push was performed.

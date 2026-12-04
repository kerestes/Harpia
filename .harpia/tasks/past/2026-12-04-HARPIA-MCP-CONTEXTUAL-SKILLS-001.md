---
signature_version: 2
task_id: HARPIA-MCP-CONTEXTUAL-SKILLS-001
kind: standard
status: deprecated
date: '2026-12-04'
module: skills/mcp
objective: Expose explicit MCP discovery and loading tools for contextual skills.
scope_summary: Add typed engine requests and use cases plus MCP search_skills and
  load_skill tools; search descriptions, load selected contextual skill content.
keywords:
- contextual-skills
- mcp
- skill-search
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-04-HARPIA-MCP-CONTEXTUAL-SKILLS-001-CORR-001.md
accepted_findings:
- harpia-mcp-skills-low-001
- harpia-mcp-skills-low-002
- harpia-mcp-skills-low-003
- harpia-mcp-skills-low-004
result_summary: null
verification_summary: null
source_path: null
---

# Task: Contextual skill MCP discovery and loading

## Lifecycle events

```yaml
events:
- event: corrective_cycle_started
  date: '2026-12-04'
  replacement_task: .harpia/tasks/past/2026-12-04-HARPIA-MCP-CONTEXTUAL-SKILLS-001-CORR-001.md
  replacement_task_id: HARPIA-MCP-CONTEXTUAL-SKILLS-001-CORR-001
  accepted_findings:
  - HARPIA-MCP-SKILLS-LOW-001
  - HARPIA-MCP-SKILLS-LOW-002
  - HARPIA-MCP-SKILLS-LOW-003
  - HARPIA-MCP-SKILLS-LOW-004
  operator_authorization: "concordo com todas as decisoes pode lancar o ciclo corretivo"
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: Operator authorized launching the canonical development cycle on 2026-12-04: “perfeito, pode lancar o ciclo canonico de dev como gate vamos de mcp spacialist e qa”.
- Origin task: none
- Replacement task: `.harpia/tasks/past/2026-12-04-HARPIA-MCP-CONTEXTUAL-SKILLS-001-CORR-001.md`

## Objective

Add two MCP tools so clients can discover contextual skills without returning every skill body and explicitly load an individual skill by ID.

## Context and approved decisions

- `.harpia/context/current_state.md`: the project has a strict 73-resource skill registry and MCP tools are thin adapters over typed engine requests.
- `.harpia/context/architecture.md`: skill resources are validated through `SkillLoader`; adapter and application boundaries remain separated.
- `.harpia/context/decisions.md`: skill loading is explicit, typed, activation/classification-aware, and must not infer IDs from free-form descriptions.
- `libraries/skills/registry.yml` marks contextual skills; descriptions are in each registered skill's frontmatter, not in the registry.
- The operator approved the proposal: `search_skills` lists all contextual skills with no keywords or filters descriptions when supplied; it returns metadata/header only. Keyword matching is case-insensitive and succeeds when any supplied keyword matches. `load_skill` accepts an ID and returns the selected contextual skill's metadata and full body. Non-contextual skills are not exposed through these tools.
- Search should read the metadata needed to search, not return or require loading skill bodies. Keep using the validated registry/resource-root mechanisms.

## Scope and non-goals

### Included

- Add shared typed requests and engine use cases for contextual-skill search and explicit loading.
- Add `search_skills` and `load_skill` to the FastMCP adapter, with sanitized errors and structured results.
- Search only `classification: contextual` entries; return identifiers and frontmatter metadata, including description, without skill bodies.
- Load by canonical ID, reject unknown and non-contextual IDs, and return metadata plus the selected skill body.
- Add focused unit and MCP integration tests.

### Excluded

- Binding contextual skills to agents or automatically choosing/loading skills.
- Exposing identity/definition skills via these MCP tools.
- Changing skill resource content, registry classifications, or packaging.
- Fuzzy semantic matching, description generation, ranking, pagination, or unapproved search limits.

## Permitted files

Implementer whitelist:

- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/` (new contextual skill use-case module only)
- `src/harpia/skills/loader.py`
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/adapters/mcp/server.py`
- `tests/` (focused tests for contextual skill loading/search and MCP tools)

Final context-reviewer may update only:

- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md` only if a verified decision needs recording

No other application, catalog, distributable resource, or task files are permitted.

## Acceptance criteria

- [ ] `search_skills` with omitted keywords returns every registered contextual skill and no non-contextual skill.
- [ ] Search results include skill ID/name and description/header metadata, never the body.
- [ ] Supplied keywords are matched case-insensitively against descriptions; a skill matches when any supplied keyword occurs.
- [ ] Search reads contextual skill metadata through validated resource/registry boundaries and does not read skill bodies to build the search result.
- [ ] `load_skill` returns full content and metadata for a registered contextual skill ID.
- [ ] `load_skill` rejects unknown IDs and IDs not classified contextual; errors do not reveal internal paths or raw exceptions.
- [ ] MCP tool schemas expose only the approved arguments and responses; both tools use the shared typed engine dispatch path.
- [ ] Tests cover empty/default search, keyword matching, metadata-only responses, contextual filtering, successful loading, invalid IDs/classification, malformed MCP arguments, and sanitized failures as applicable.
- [ ] Relevant project context reflects the implemented tools after final context review.

## Verification

- `uv run pytest tests/test_mcp_skills.py tests/test_skill_loader.py` — focused tests.
- `uv run pytest` — full test suite.
- `uv run ruff check src/harpia tests` — lint.
- `uv run mypy src/harpia` — strict typing.
- `git diff --check` — whitespace/conflict-marker check.

Record exact commands, exit codes, warnings, and environment limitations from fresh execution.

## Optional gate selection

Operator-selected gates: `mcp-specialist` and `qa-engineer`. The architect called MCP `select_gates` with only these gate IDs and the repository directory; the tool failed with the sanitized error `Unable to select gates for the supplied project`. Manual handling applies: the operator explicitly selected these two gates, so launch only them without further gate inference. The independent reviewer pair and final context-reviewer remain separate.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports are isolated.
- Optional gates available to the selector: `mcp-specialist`, `qa-engineer`
- Ollaya gate answers: unavailable; `select_gates` returned an error
- Suggested gates: manual operator selection — `mcp-specialist`, `qa-engineer`
- Operator confirmation for unclear results: not applicable; operator explicitly selected the gates
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

Not parallelized; implementation and shared tests have overlapping ownership.

## Risks and open decisions

- The registry stores classification/source but not descriptions. Search must parse validated frontmatter for contextual resources while avoiding skill-body exposure and preserving resource-root handling.
- The operator approved case-insensitive matching by any supplied keyword. Do not add ranking, fuzzy matching, thresholds, or keyword-count/length limits without an approved requirement.
- Tool implementations must preserve the engine/MCP boundary and avoid exposing non-contextual skills through either tool.

## Completion evidence

Implemented by `python-implementer`. Architect reran the declared verification:

- `uv run pytest tests/test_mcp_skills.py tests/test_skill_loader.py` — exit 0; 17 passed.
- `uv run pytest` — exit 0; 408 passed.
- `uv run ruff check src/harpia tests` — exit 0; “All checks passed!”
- `uv run mypy src/harpia` — exit 0; success, 80 source files checked.
- `git diff --check` — exit 0.

The `mcp-specialist` and `qa-engineer` gates independently confirmed the MCP response-schema finding below; QA reran all five checks with matching results. `reviewer` reported no confirmed deviations and independently reran all five checks. `reviewer-2` independently inspected the changeset and verified `git diff --check`; it accepted the other verification results as reported because its read-only mandate prohibited rerunning checks. The untracked files were manually scanned for whitespace/conflict markers and were clean.

The MCP `select_gates` tool returned the sanitized error `Unable to select gates for the supplied project`; the operator had explicitly selected `mcp-specialist` and `qa-engineer`, so those exact gates were launched manually. No additional gate was inferred.

## Deviation report and operator disposition

Findings are ordered by severity. No Critical, High, or Medium deviations were reported. Independent initial reviews remained isolated.

### Low findings

#### HARPIA-MCP-SKILLS-LOW-001 — MCP outputs have open, undeclared response schemas

- **Source:** `mcp-specialist` and `qa-engineer` (duplicate confirmation); `src/harpia/adapters/mcp/server.py:205-221`; serializers in `src/harpia/adapters/mcp/translator.py:196-229`.
- **Violated criterion:** Acceptance criterion requiring MCP schemas to expose only approved arguments and responses.
- **Evidence:** Both tools use `dict[str, Any]` return annotations. FastMCP input schemas are closed and precise, but inspected output schemas are generic objects with `additionalProperties: true` and no declared fields. Runtime serializers presently return fixed allowlisted payload fields.
- **Cause:** No closed typed return models/output schema are declared for the tools.
- **Impact:** MCP clients cannot discover or validate the approved response shape, and the schema permits undeclared response fields.
- **Potential solution:** Add closed typed response models or equivalent explicit output schemas and assert the resulting MCP schemas in tests.
- **Disposition:** Pending operator decision; not corrected.

#### HARPIA-MCP-SKILLS-LOW-002 — No test crosses the typed dispatcher into the new use cases

- **Source:** `reviewer-2`; `src/harpia/engine/dispatcher.py:25-31`, `src/harpia/engine/use_cases/contextual_skills.py:36-71`, `tests/test_mcp_skills.py:16-109`.
- **Violated criterion:** Acceptance criteria for shared typed dispatch and behavioral test coverage.
- **Evidence:** MCP tests replace `server.dispatcher.dispatch` with a stub; loader tests exercise loader methods, but no test invokes the new request types through the real dispatcher or calls both use cases directly.
- **Cause:** Tests isolate the MCP boundary and loader but do not cover the intervening routing/use-case path.
- **Impact:** A missing/miswired dispatch branch or use-case integration could escape the current tests.
- **Potential solution:** Add a focused test that dispatches each new typed request with an isolated skill resource root, or exercise the full adapter with the real dispatcher.
- **Disposition:** Pending operator decision; not corrected.

#### HARPIA-MCP-SKILLS-LOW-003 — Multi-keyword OR behavior lacks a regression test

- **Source:** `reviewer-2`; `src/harpia/skills/loader.py:171-173`; `tests/test_skill_loader.py:167-213`.
- **Violated criterion:** Acceptance criterion that a skill matches when any supplied keyword occurs.
- **Evidence:** The implementation uses `any(...)`, but the keyword test supplies only one keyword; no test distinguishes OR from AND behavior using multiple keywords.
- **Cause:** Test coverage exercises case-insensitivity with a single keyword, not the approved multi-keyword semantics.
- **Impact:** A future change from any-match to all-match could pass current tests.
- **Potential solution:** Test a multi-keyword query where exactly one term matches, plus a query where none match.
- **Disposition:** Pending operator decision; not corrected.

#### HARPIA-MCP-SKILLS-LOW-004 — Search returns registry fields beyond frontmatter metadata

- **Source:** `reviewer-2`; `src/harpia/adapters/mcp/translator.py:202-210`; values originate in `src/harpia/engine/use_cases/contextual_skills.py:43-51`.
- **Violated criterion:** Task scope says search returns identifiers and frontmatter/header metadata.
- **Evidence:** Search results include `classification` and `activations`, which come from `SkillEntry` registry metadata, not the skill frontmatter (`name` and `description`). `classification` is always contextual for this tool.
- **Cause:** The result model includes registry activation/classification fields as well as frontmatter fields.
- **Impact:** Search payload is broader than a strict header-only interpretation; no skill body or sensitive data is exposed. The independent reviewer considered this a possible acceptable reading of “metadata/header only.”
- **Potential solution:** Remove registry-only fields from search results, or explicitly approve them as part of the metadata contract.
- **Disposition:** Pending operator decision; not corrected. The finding is limited to search results; `load_skill` is expressly approved to return metadata plus the full selected body.

### Other observations and dispositions

- **Pending by design:** Context documentation has not yet been updated. `context-reviewer` is the required final review after operator approval and is not launched before that decision.
- **Informational, not acceptance deviations:** Reviewer-2 noted that payload-presentation failures share dispatch-failure wording, whitespace-padded IDs fail as unknown, translator result imports are lazy, discovery fails closed if any contextual resource is malformed/missing, and `git diff --check` does not inspect untracked files. These remain observations; no changes were made.
- **Rejected/no finding:** `reviewer` found no confirmed deviations. The MCP specialist confirmed no other MCP-boundary issue. QA found no additional deviation beyond LOW-001.
- **Environment/process limitation:** MCP `select_gates` could not classify gates for this repository. Manual gate execution followed only the operator’s explicit selection; this is not treated as evidence of selector success.

### Operator disposition

The operator authorized a corrective cycle on 2026-12-04 and accepted all four findings above for correction. The replacement task is `.harpia/tasks/past/2026-12-04-HARPIA-MCP-CONTEXTUAL-SKILLS-001-CORR-001.md`. This original review record and its implementation/review evidence are preserved; the findings are accepted for correction, not described as fixed.

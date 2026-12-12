---
signature_version: 2
task_id: HARPIA-SEARCH-PAST-TASKS-010
kind: standard
status: promoted
date: '2026-12-11'
module: task-search
objective: Add instance-bound search_past_tasks MCP over strict v2 past archives with
  required keywords, tiered ranking, and pagination
scope_summary: Pure-Python non-recursive past grep, header-only decider lots of 20,
  evaluated window 200, limit/offset pages, architectmd conditional use; no family
  scope, retrocompat, database, or bodies to decider
keywords:
- decider-ranking
- full-text-grep
- mcp
- pagination
- past-tasks
- search_past_tasks
- task-archive
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implemented instance-bound search_past_tasks MCP with required keywords,
  strict-v2 non-recursive past scan, tiers, decider lots of 20 over a 200 window,
  limit/offset pagination, and conditional architect guidance; operator approved as-is
  with TOCTOU Medium, prompt-injection Low, out-of-range-probability Low, and test-evidence
  Informational as accepted residuals and reviewer initial report skipped by operator
  direction
verification_summary: Perimeter 153 passed; architect full suite once 1376 passed
  exit 0 in 412.61s; ruff, mypy, and git diff --check clean; reviewer-2 and qa-engineer
  submitted findings, mcp-specialist none, reviewer skipped; advisory System One human_review_required
  as recorded; final context-reviewer handoff diff reviewed by architect before promotion;
  promotion executed via repository engine dispatcher under recorded operator bypass
  because harness MCP lacks promote_task
source_path: .harpia/tasks/future/mcp_functions/010-search-past-tasks.md
---

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-11"
    authorized_by: operator
    scope: "Initial independent review by the reviewer slot for HARPIA-SEARCH-PAST-TASKS-010"
    skipped_stages:
      - reviewer
    reason: "Registry model mimo/mimo-v2.6-pro was unavailable in this harness (two failed launches, no report produced); operator corrected that substitute launches must not be invented, then directed the architect to present findings without waiting for the slow substitute attempt, which was interrupted. Reviewer initial report is therefore incomplete/skipped, not passed evidence."
  - type: operator-bypass
    authorized_at: "2026-12-11"
    authorized_by: operator
    scope: "Promotion of HARPIA-SEARCH-PAST-TASKS-010 (MCP promote_task call only)"
    skipped_stages:
      - mcp-promote-task-call
    reason: "The registered Harpia MCP in this harness session predates card 009 and does not expose promote_task, although the repository engine implements it. Operator chose manual promotion as done before the tool existed; the architect therefore invokes the same promote_task use case through the repository engine dispatcher and records this as a bypass, never claiming an MCP receipt. No files are hand-moved."
```

## Status and authorization

- Status: active
- Type: standard
- Authorization: Operator approved the final corrected proposal on 2026-12-11 and explicitly authorized starting this cycle ("pode iniciar o ciclo"). This supersedes parts of the future card 010: keywords are required, retrieval is full-text over task bodies (metadata only is sent to the decider), there is no retrocompatibility with legacy/non-v2 archives, scope is only the resolved instance (no family/sibling expansion), and pagination replaces `return_all`.
- Origin task: none
- Replacement task: none
- Source card: `.harpia/tasks/future/mcp_functions/010-search-past-tasks.md`

## Objective

Add the read-only, instance-bound MCP operation `search_past_tasks(directory, question, keywords, limit=10, offset=0)` that finds eligible strict-v2 archived tasks in the resolved instance's `.harpia/tasks/past/` top level by required keywords, ranks them in bounded decider lots against the caller's specific standalone question, and returns one bounded, tier-ordered page with per-keyword match counts.

## Context and approved decisions

- Governing record: `.harpia/context/architectural_migration.md` (card 010 row); source card above, as superseded by the operator corrections recorded in Status.
- Operator decisions (2026-12-11, final proposal approved): keywords required and never optional; textual search in pure Python (portable, no shell/grep command), non-recursive over direct `.md` children of `past/` only, so `past/findings/` is excluded by construction; no retrocompatibility (only strict version-2 headers are eligible; legacy/BOM/malformed files are skipped with a disclosed count); default page 10 with `limit`/`offset` pagination instead of returning everything; ordering by match tier first (header `keywords` field, then other header fields, then body only), then decider relevance precision; only the current resolved instance is searched (local merge workflow makes distant multi-instance search unnecessary in v1); architect guidance is conditional and deliberate, never automatic per cycle and never discouraged when a concrete need exists.
- Decider evidence (architect-run experiment, Jev via the configured kernel provider, synthetic candidate metadata built in `/tmp/opencode/search-past-tasks-exp/` from Backend_Java tasks; not production evidence): one `answer_many` lot of 20 relevant/unclear/irrelevant questions took 0.37s (4267 prompt tokens), lots of 5 took 1.14s with the same relevant set, a single-choice-over-candidates ranking was unreliable beyond the winner, and repeating the 20-question lot reproduced 20/20 choices and the same top-5. Therefore lots of 20 are pinned below.
- Pinned activation numbers (approved with the final proposal): decider lot size 20, evaluated window 200 candidates per call, page `limit` maximum 50.

## Scope and non-goals

### Included

- Typed `SearchPastTasksRequest(directory, question, keywords, limit=10, offset=0)` in `engine/requests.py`, dispatched with an optional `DecisionService` in `engine/dispatcher.py`.
- New read owner `src/harpia/tasks/past_search.py`: non-recursive scan of the resolved instance's `.harpia/tasks/past/` direct `.md` children in name order; symlinked/non-regular/unreadable files and files whose strict version-2 header does not parse (BOM included) are skipped and counted; absent `past/` yields an explicit empty result; an existing but unsafe `past` chain (symlinked or non-directory component) fails closed with a sanitized `SearchPastTasksError`. Header parsing reuses `TaskHeader` (`harpia.tasks.gate_selection`) and `validate_task_header_metadata` (`harpia.tasks.signing`) through imports only; do not edit those modules in this task.
- Keyword retrieval over eligible files: presence phase on lowered bytes (`keyword.casefold()` encoded UTF-8, lowered) for speed, then exact casefolded-text counting of occurrences per keyword on matched files only. `keyword_match_counts` reports eligible files matched per normalized keyword. Tiers: `header_keywords` (keyword occurs in a header `keywords` entry), `header` (keyword occurs in the raw header text), `body` (keyword occurs only in the body).
- Deterministic evaluation order: tier asc, distinct matched keywords desc, total occurrences desc, header date desc, task_id asc, archive path asc. Evaluated window is the first 200 in that order (`truncated_evaluated` disclosed when matched exceeds it).
- Decider ranking reusing only the existing provider-neutral boundary (`DecisionService.answer_many`): lots of 20 in evaluation order, one keyed relevance question per candidate (`relevant`/`unclear`/`irrelevant`), shared state is the stripped question, each prompt carries compact candidate header metadata as untrusted data (never body text). Answers are strictly validated (exact key set, valid choices, finite probabilities containing `relevant`); any service-creation failure, decider failure, malformed or incomplete answer falls back for the whole window to deterministic keyword order labeled with diagnostic `decider_unavailable` and null relevance fields. Only `relevant` candidates are rankable in decider mode.
- Final ordering and pagination: decider mode sorts by tier asc, relevance probability desc, then the deterministic tie-breaks; fallback mode keeps deterministic evaluation order. Slice `[offset:offset+limit]`. Result carries `family_id`, `instance_id`, `resolved_root`, `scope_applied: "instance"`, `diagnostics`, `keyword_match_counts`, `scanned_count`, `skipped_count`, `matched_count`, `evaluated_count`, `relevant_count` (0 in fallback), `returned_count`, `truncated_evaluated`, `has_more`, `next_offset` (null when no further page within the evaluated set), and per result: `rank`, `task_id`, `date`, `status`, `module`, `objective`, `scope_summary`, `keywords`, `result_summary`, `verification_summary`, `family_id`, `instance_id`, `archive_path`, `match_tier`, `matched_keywords`, `total_occurrences`, `rank_mode` (`decider`|`keyword`), `relevance_choice`, `relevance_probability`.
- Validation: `question` stripped non-blank; `keywords` a non-empty sequence of non-blank strings, normalized by strip+casefold with order-preserving dedupe; `limit` a true int in 1..50; `offset` a true int >= 0. No signed current task is required. The operation writes nothing and reads no coordination index.
- Thin MCP adapter: `SearchPastTasksInput` in `contracts.py`; `to_search_past_tasks_request` and `search_past_tasks_payload` in `translator.py`; `search_past_tasks` tool with a closed output schema in `server.py` (including the middleware tool-name whitelist); dispatch through the decision-service path so provider absence degrades to the labeled fallback instead of a tool error.
- `libraries/agents/architect.md`: one conditional "Past-task search" section (outside the numbered canonical cycle) instructing deliberate, non-routine use when a concrete question about prior work exists, preference for this tool over manually searching `past/`, required keywords, a specific standalone question about the past corpus (never "related to the current task", never naming an expected file/result), using per-keyword counts to narrow (retry with fewer/distinctive keywords), bounded default pages, on-demand reading of returned paths, and that an empty result is not proof the work was never done.

### Excluded

- Family/sibling-instance search and any coordination-index read or write.
- Legacy, BOM-tolerant, or otherwise retrocompatible corpus handling; `search_past_findings` over findings bundles.
- Sending task bodies or body excerpts to the decider; full-text semantic ranking of bodies.
- A database, persisted index, cache, cursor/snapshot state, or shelling out to grep/rg.
- Caller-supplied corpus paths, task ids, or whitelists; editing archived records; new decider clients or protocol shapes.
- Materialized `.opencode/` output and context-document edits (final context-reviewer handoff owns context after review).

## Permitted files

- `src/harpia/engine/requests.py`, `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/search_past_tasks.py` (new)
- `src/harpia/tasks/past_search.py` (new)
- `src/harpia/adapters/mcp/contracts.py`, `src/harpia/adapters/mcp/translator.py`, `src/harpia/adapters/mcp/server.py`
- `libraries/agents/architect.md`
- `tests/test_search_past_tasks.py`, `tests/test_mcp_search_past_tasks.py` (new)

## Acceptance criteria

- [ ] Missing/empty/blank keywords, blank question, non-int or out-of-range `limit`/`offset` are rejected sanitized before any scan or decider call (engine and MCP translator).
- [ ] Only the resolved instance's direct `past/*.md` children are considered; `past/findings/` and nested files are never scanned, and no shell command is used.
- [ ] Only strict version-2 parseable archives are eligible; legacy/BOM/malformed/symlink/unreadable `.md` files are skipped with a disclosed `skipped_count`; bodies are used for grep tiers/counts but never appear in decider prompts (proven by a body sentinel absent from captured prompts).
- [ ] Per-keyword counts, matched/evaluated/relevant/returned/skipped totals, truncation, `has_more`/`next_offset` are exact on controlled temporary trees, including absent `past/` and no-match queries returning explicit empty pages (never an invented task, never a wholesale failure from one bad archive).
- [ ] With a fake configured decider, candidates are evaluated in lots of 20 in deterministic order; only `relevant` results are returned, ordered tier-first then relevance probability, and successive `limit`/`offset` pages are disjoint and together cover the relevant set.
- [ ] Provider-unavailable, failing, malformed, or incomplete decider answers degrade the whole window to deterministic keyword order with diagnostic `decider_unavailable` and null relevance fields; nothing claims semantic relevance.
- [ ] The evaluated window never exceeds 200 and a page never returns more than `limit` results; `truncated_evaluated` is disclosed when matches exceed the window.
- [ ] Searching modifies no file (tree-hash equality in tests) and reads no coordination index.
- [ ] `libraries/agents/architect.md` contains the conditional past-task search guidance described above and the canonical cycle steps are unchanged.
- [ ] MCP output is a closed schema with exactly the documented fields; errors are sanitized `ToolError`s.

## Verification

### Implementer task-perimeter tests

- `.venv/bin/python -m pytest -q tests/test_search_past_tasks.py tests/test_mcp_search_past_tasks.py tests/test_task_archive.py tests/test_mcp_decide_stack.py tests/test_mcp_promote_task.py tests/test_mcp_resume_findings.py tests/test_architect_cycle_contract.py` — expected: all pass; the implementer does not run the complete repository suite.

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — expected: all pass. The architect runs this exactly once after perimeter evidence and before launching reviewers/gates, recording command, exit code, warnings, and limitations in this task.

### Other checks

- `.venv/bin/python -m ruff check src/harpia/engine src/harpia/tasks src/harpia/adapters/mcp tests/test_search_past_tasks.py tests/test_mcp_search_past_tasks.py` (implementer; architect records result)
- `.venv/bin/python -m mypy src/harpia/engine src/harpia/tasks src/harpia/adapters/mcp` (implementer; architect records result)
- `git diff --check` (implementer; architect records result)

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not rerun repository test suites unless the architect explicitly authorizes the exact command in this task.
- Reviewers/gates may run supplemental task-specific custom tests only in isolated `/tmp/opencode/<task-id>/` workspaces without modifying the repository.
- Application/test changes after the architect's passing suite invalidate that evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

- Architect called Harpia MCP `select_gates` after this body was appended, with available_gate_ids `[qa-engineer, security-reviewer, mcp-specialist, database-reviewer, design-reviewer]` and the repository directory. Result: `status: selected`; answers `qa-engineer: yes`, `security-reviewer: no`, `mcp-specialist: yes`, `database-reviewer: no`, `design-reviewer: no`; suggested gates `[qa-engineer, mcp-specialist]`; no unclear answers, so no operator confirmation was required and launch proceeds with only the `yes` gates.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: Architect consolidated via `resume_findings`, then called advisory `harpia_review_findings` (no participant_id, write-free). Advisory aggregate status `human_review_required`; all four findings returned status `human_review_required`, alerts `[]`, diagnostics `[review_context_unavailable]`, model `jev-1.14.0`. Participant submissions likewise carried compact `human_review_required`/`review_context_unavailable`. System One triage is advisory metadata only and changed no severity or disposition.
- Finding-analysis limitations: `reviewer` initial report skipped/incomplete by operator direction (see Lifecycle events; not evidence of a pass). `mcp-specialist` submitted no findings, so no report is present for it. `review_context_unavailable` on every analysis means System One dimensions are not relied upon; consolidation rests on the participants' cited code/test evidence.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: backend-developer
- Independent reviewers: reviewer and reviewer-2 (isolated initial reports via one-batch `harpia_review_findings` participant submissions). Materialized models resolved by the architect: reviewer=`mimo/mimo-V2.6-pro`, reviewer-2=`openai/gpt-5.6-luna` (distinct families in `.opencode/agents/` definitions). Limitation recorded 2026-12-11: the first reviewer launch failed immediately with "Model unavailable: mimo/mimo-V2.6-pro" (no report produced, no peer read); the slot was relaunched with the explicit model `openrouter/xiaomi/mimo-v2.6-pro` (same MiMo family, verified in the harness model catalog), which also failed before producing any report (OpenRouter insufficient-credits error for the requested max tokens); the slot was then relaunched with `opencode/mimo-v2.6-flash-free` (free MiMo-family variant, active in the catalog). Reviewer/reviewer-2 family distinctness is preserved across these attempts; no failed attempt read or submitted anything. Operator correction (2026-12-11): launching via OpenRouter was not authorized — the registry model is exactly `mimo/mimo-v2.6-pro` and substitutes must not be invented. Post-failure substitute attempts are therefore recorded as harness-availability deviations for operator disposition, not as registry-compliant launches; no further substitute will be launched. Implementer model family is not exposed, so distinctness from the implementer is not claimed.
- Optional gates available to the selector: qa-engineer, security-reviewer, mcp-specialist, database-reviewer, design-reviewer
- Gate answers: qa-engineer: yes; security-reviewer: no; mcp-specialist: yes; database-reviewer: no; design-reviewer: no
- Suggested gates: qa-engineer, mcp-specialist
- Operator confirmation for unclear results: not required (no unclear answers)
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

Not parallelized; one bounded task in the current checkout.

## Risks and open decisions

- Stateless pagination re-evaluates the window on every call; determinism was measured once on Jev with synthetic metadata (20/20 repeat agreement) and Ollaya is covered only through the same boundary with fakes.
- The 200-candidate evaluated window makes matches beyond it unreachable by pagination in v1; this is disclosed via counts/`truncated_evaluated`, not hidden.
- The bytes presence phase folds case for ASCII only; exact Unicode counting applies to matched files, so rare all-caps accented terms can be missed in phase 1.
- Question specificity is architect guidance and cannot be enforced in code beyond non-blank validation.
- No open operator decisions remain for this cycle.

## Completion evidence

- Implementer (backend-developer) perimeter evidence: RED first (collection ModuleNotFoundError for the new use case), then GREEN. `pytest -q tests/test_search_past_tasks.py tests/test_mcp_search_past_tasks.py` -> 93 passed. Declared perimeter command `pytest -q tests/test_search_past_tasks.py tests/test_mcp_search_past_tasks.py tests/test_task_archive.py tests/test_mcp_decide_stack.py tests/test_mcp_promote_task.py tests/test_mcp_resume_findings.py tests/test_architect_cycle_contract.py` -> 153 passed. `ruff check` on the declared paths -> All checks passed (after fixing initial E501 findings). `mypy src/harpia/engine src/harpia/tasks src/harpia/adapters/mcp` -> Success, no issues in 30 source files (after fixing one redundant cast). `git diff --check` -> exit 0. No live provider calls; fake deciders/injected provider-none only.
- Architect full-suite hard gate (run exactly once, after perimeter evidence, before review launch): command `.venv/bin/python -m pytest -q` -> exit code 0, **1376 passed in 412.61s**, no warnings summary reported. Log: `/tmp/opencode/HARPIA-SEARCH-PAST-TASKS-010/full-suite.log`.
- Architect inspection: `git status --short` showed only the 10 permitted paths (6 modified, 4 new); signed header SHA-256 re-verified unchanged (`16cc32fa12529bac7e962f5001f9893766a869fb096d214749ed32cdec226397`).
- Application/test files frozen after the passing architect suite; any later authorized change invalidates this evidence and requires a new architect full-suite run before promotion.
- Limitations carried into review: matches beyond the 200-candidate evaluated window are unreachable by pagination in v1 (disclosed); bytes presence phase folds ASCII case only; stateless pagination re-evaluates per call; decider repeatability was measured once on Jev with synthetic metadata, Ollaya covered via fakes.
- Final context-reviewer handoff completed (edited only `.harpia/context/**`: current_state, architecture, decisions, modules, architectural_migration); architect reviewed the context diff before promotion and found it consistent with code, tests, and the accepted-residual record.
- Promotion attempt 2026-12-11: Harpia MCP `promote_task` is absent from this harness session catalog (12 tools: sign_task/resume_findings present, promote absent), while the repository engine/MCP code does implement it. No hand-move was performed. The operator then explicitly chose manual promotion as done before the tool existed (see the operator-bypass lifecycle event above); promotion proceeds through the same engine use case and is recorded as a bypass, not as MCP evidence.

## Deviation report and operator disposition

Consolidated by the architect from `resume_findings` front matter plus report bodies (`reviewer-2`, `qa-engineer` present; `mcp-specialist` no findings/no submission; `reviewer` skipped by operator direction). Ordered Critical > High > Medium > Low > Informational; no Critical or High findings.

1. **Medium — HARPIA-SEARCH-PAST-TASKS-010-TOCTOU-001** (reviewer-2; `src/harpia/tasks/past_search.py:254-264,181-183`): scan does `lstat()` then `read_bytes()` by pathname and `resolve()` after reading, so a concurrent symlink replacement can make search read an out-of-instance file, send its metadata to the decider, and return an external `archive_path`, violating the direct-instance read-only corpus boundary. Potential solution: descriptor-relative no-follow open rooted at the validated `past` directory, or explicitly document/enforce a stable-tree precondition instead of claiming symlink-safe scanning. System One (advisory): `human_review_required`, diagnostics `review_context_unavailable`.
2. **Low — HARPIA-SEARCH-PAST-TASKS-010-PROMPT-INJECTION-002** (reviewer-2; `src/harpia/engine/use_cases/search_past_tasks.py:138-151,167-177`): archived header free-form metadata is JSON-serialized into the decider prompt with only an "untrusted data" disclaimer; a crafted header can steer relevance choices/ranking (supplemental check confirmed instruction-like objective text reaches the prompt verbatim). Potential solution: strongly delimited data section classifying fixed fields only, plus an adversarial fixture. System One (advisory): `human_review_required`, diagnostics `review_context_unavailable`.
3. **Low — QA-010-001** (qa-engineer; `src/harpia/engine/use_cases/search_past_tasks.py:198-203`): relevance probabilities are validated numeric/non-bool/finite but never range-checked to 0..1, so a non-conforming decider returning 5.0/-0.5 drives ordering and is returned instead of the promised `decider_unavailable` fallback; shipped Ollaya/Jev clients enforce 0..1 upstream, bounding exposure. Potential solution: require `0 <= value <= 1` and add >1/<0 degradation tests. System One (advisory): `human_review_required`, diagnostics `review_context_unavailable`.
4. **Informational — QA-010-002** (qa-engineer; `tests/test_search_past_tasks.py:772,888`): shipped tests do not distinguish whole-window multi-lot fallback (single-lot two-candidate failures) or window-external keyword counts (205-candidate test never asserts `keyword_match_counts`); supplemental probes verified current behavior correct, so this is regression-blindness evidence gap only. Potential solution: multi-lot failure test (21-25 candidates, second lot fails) and count assertion in the window test. System One (advisory): `human_review_required`, diagnostics `review_context_unavailable`.

- Operator disposition: **approved as-is on 2026-12-11** by the operator after the consolidated deviation report. No corrective cycle was requested. The Medium TOCTOU finding, both Low findings, and the Informational evidence-gap finding are accepted residual findings (recorded here and preserved in the archived participant reports), not resolved findings; the skipped `reviewer` initial report (operator-bypass event above) is likewise accepted as a recorded limitation. Promotion proceeds only after the final context-reviewer handoff and architect review of its context diff.

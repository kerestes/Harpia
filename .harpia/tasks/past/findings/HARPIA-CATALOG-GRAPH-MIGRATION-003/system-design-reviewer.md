---
participant_id: system-design-reviewer
task_id: HARPIA-CATALOG-GRAPH-MIGRATION-003
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 4eb3f1b349d6e2d339383b8cf5b29282675f6666cbb8c7fd5529b84aad874128
findings:
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-001
  level: Low
  position: 0
  summary: Rendering-mode vocabulary duplicated in three places with no cross-validation between discovery choices and the plan enum
  cause: The fixed enum exists only as a typing Literal in skills/models, as static choice ids in questions.yml, and as a hand-written if/elif chain in the MCP translator; no runtime tuple or loader/test equality ties the three copies together.
  impact: A future edit to only one copy lets decide_stack propose a frontend mode (from questions.yml choices) that implement_stack later rejects, or forces a shotgun change across catalog data, plan model, and adapter to add/rename one mode. Current values agree, so this is latent drift risk, not a current behavior defect.
  potential_solution: Define a runtime tuple (e.g. RENDERING_MODES) beside the Literal in skills/models.py; have the translator membership-check that tuple (or rely on ApprovedStackPlan validation and translate its ValidationError) instead of the hand-written chain; and add one loader-level or test-level equality check that questions.yml frontend_rendering_mode choice ids equal that tuple. No catalog->skills import is needed if the check lives in a test or in the engine/decider layer that already spans both.
  references:
  - src/harpia/skills/models.py:14
  - catalog/stacks/questions.yml:73-81
  - src/harpia/adapters/mcp/translator.py:135-144
  - src/harpia/engine/use_cases/decide_stack.py:186-191
  - tests/test_catalog_loader.py:348-353
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-002
  level: Low
  position: 1
  summary: MCP server output schemas and loader facade map handRestate the five facade categories instead of deriving them from the single-source tuple
  cause: COMPATIBILITY_CATEGORIES is the declared single source, and engine/requests plus the translator consume it, but adapters/mcp/server.py hardcodes the five values in four separate literals and catalog/loader.py hand-maintains a parallel facade->entity dict whose keys must manually match the tuple.
  impact: Adding or renaming a facade category requires coordinated edits in models tuple, loader map, two server schema literals (properties and required are separate tuples), the check enum, and the server error message; missing the server copy makes the closed MCP output schema reject valid engine results (or accept a stale category set) at runtime. All five values are currently consistent, so this is a maintenance-consistency seam, not a current mismatch.
  potential_solution: Build the list/check server schemas and the validation error message from COMPATIBILITY_CATEGORIES (imported tuple) at module load, and derive _FACADE_TO_ENTITY_CATEGORY keys from the same tuple with only the database->primary_database rename spelled out. A single focused test asserting server schema categories == COMPATIBILITY_CATEGORIES would also close the seam cheaply.
  references:
  - src/harpia/catalog/models.py:41-47
  - src/harpia/adapters/mcp/server.py:127-131
  - src/harpia/adapters/mcp/server.py:198-212
  - src/harpia/adapters/mcp/server.py:225-231
  - src/harpia/catalog/loader.py:54-60
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-003
  level: Low
  position: 2
  summary: Dead category/relation constant aliases retained after the migration's duplicate-constant cut
  cause: The migration defined ENTITY_CATEGORIES and RELATION_TYPES tuples and kept TechnologyCategory / TechnologySupportCategory aliases, but no src or test consumer uses any of them; loader also re-exports COMPATIBILITY_CATEGORIES through a second import path with no consumer.
  impact: Unused public names widen the surface consumers can depend on and preserve the multi-name vocabulary (CompatibilityCategory vs TechnologyCategory vs TechnologySupportCategory for one facade) that the cut was meant to remove; future code may import a dead alias instead of the canonical constant, re-splitting the single source. No runtime behavior is affected today.
  potential_solution: Delete ENTITY_CATEGORIES, RELATION_TYPES, TechnologyCategory, and TechnologySupportCategory, and drop the loader's re-export of COMPATIBILITY_CATEGORIES from __all__/imports; if a runtime tuple is needed later for entity categories or relation types, reintroduce it with its first real consumer. If any alias is intentionally public API, name the consumer in the task instead of keeping it speculative.
  references:
  - src/harpia/catalog/models.py:19-26
  - src/harpia/catalog/models.py:31
  - src/harpia/catalog/models.py:48
  - src/harpia/engine/requests.py:130
  - src/harpia/catalog/loader.py:12
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-004
  level: Low
  position: 3
  summary: Validated adjacency is discarded after load; public helpers rebuild it per call and silently drop unknown endpoints on unvalidated catalogs
  cause: _validate_references builds adjacency only to check cardinality, Catalog carries no adjacency, and outgoing_entities/incoming_entities rebuild both maps on every call; _adjacency skips relations whose endpoints are missing instead of failing, so the validated-graph guarantee exists only on the load_catalog path.
  impact: 'At the declared catalog scale (20 entities / 7 relations; design trigger for revisiting storage is beyond dozens) the repeated rebuild is negligible and load_catalog-path results are identical, so there is no current correctness or performance defect. The risks are invariant ownership: resolve_technology(''language'') rebuilt adjacency 5 times for one lookup in measurement, and a hand-built Catalog passed via the catalog= parameters of decide_stack/planning silently yields partial neighbors instead of failing closed.'
  potential_solution: Either retain the built adjacency on Catalog as a private/non-serialized attribute populated by load_catalog and have the helpers read it, or keep rebuild-by-design but make _adjacency fail closed (raise CatalogValidationError on unknown endpoints instead of continue; the validation path already checked endpoints before calling, so raising there is safe) and document that helpers require a load_catalog-validated catalog. The fail-closed builder is the smaller change and removes the silent-partial-neighbors mode.
  references:
  - src/harpia/catalog/models.py:126-130
  - src/harpia/catalog/loader.py:143-162
  - src/harpia/catalog/loader.py:165-178
  - src/harpia/catalog/loader.py:233
  - src/harpia/catalog/loader.py:358-364
  - src/harpia/skills/planning.py:99-103
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): system-design-reviewer
- Task: HARPIA-CATALOG-GRAPH-MIGRATION-003
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 4eb3f1b349d6e2d339383b8cf5b29282675f6666cbb8c7fd5529b84aad874128

## Finding Low — HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-001

- Level: Low
- Position: 0
- Summary: Rendering-mode vocabulary duplicated in three places with no cross-validation between discovery choices and the plan enum
- Cause: The fixed enum exists only as a typing Literal in skills/models, as static choice ids in questions.yml, and as a hand-written if/elif chain in the MCP translator; no runtime tuple or loader/test equality ties the three copies together.
- Impact: A future edit to only one copy lets decide_stack propose a frontend mode (from questions.yml choices) that implement_stack later rejects, or forces a shotgun change across catalog data, plan model, and adapter to add/rename one mode. Current values agree, so this is latent drift risk, not a current behavior defect.
- Evidence: skills/models.py:14 defines RenderingMode Literal; catalog/stacks/questions.yml:73-81 restates the same three ids as choices; adapters/mcp/translator.py:135-144 restates them a third time in an if/elif chain. Supplemental check (/tmp/opencode/HARPIA-CATALOG-GRAPH-MIGRATION-003/check.py): mutating the YAML choice id to 'static-rendered' passed loader _validate_references (no exception) while the translator rejected the same value with 'frontend_rendering_mode is invalid', proving the loader has no seam tying choices to the enum and discovery can emit a mode the plan boundary refuses.
- References:
  - src/harpia/skills/models.py:14
  - catalog/stacks/questions.yml:73-81
  - src/harpia/adapters/mcp/translator.py:135-144
  - src/harpia/engine/use_cases/decide_stack.py:186-191
  - tests/test_catalog_loader.py:348-353
- Violated criterion: Task Included: 'rendering mode becomes static choices of the fixed enum' and 'frontend_rendering_mode accepts only server-rendered|client-rendered|hybrid' (.harpia/tasks/current.md:107-110,154-156) — the enum is the single truth; both copies currently restate it without any equality check.
- Detail: Rendering mode is deliberately plan context, not a graph entity (design record), so catalog data cannot own it. But the migration created three independent representations: (1) the pydantic Literal in skills/models.py (plan truth, also enforced by ApprovedStackPlan strict validation), (2) decider-facing static choices in questions.yml consumed via resolve_question_options in decide_stack (decide_stack.py:188-191) and SequentialExecutor, and (3) the translator if/elif added in correction round 2 purely to satisfy mypy, which duplicates pydantic's own Literal validation. There is no runtime RENDERING_MODES tuple next to the Literal (unlike COMPATIBILITY_CATEGORIES for categories), no loader validation that frontend_rendering_mode choice ids equal the enum, and tests pin the YAML ids and the plan literals separately (test_catalog_loader.py:348-353) without asserting equality. Failure mode is fail-late and fail-safe (translator rejects), hence Low: discovery output and implementation input can diverge silently until a caller hits the translator.
- Potential solution: Define a runtime tuple (e.g. RENDERING_MODES) beside the Literal in skills/models.py; have the translator membership-check that tuple (or rely on ApprovedStackPlan validation and translate its ValidationError) instead of the hand-written chain; and add one loader-level or test-level equality check that questions.yml frontend_rendering_mode choice ids equal that tuple. No catalog->skills import is needed if the check lives in a test or in the engine/decider layer that already spans both.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 283.69878699595574
- Token usage: input: 2218; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.04, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.85; margin=0.75; probabilities: conflict=0.05, outside=0.1, unclear=0.0, within=0.85
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.7; probabilities: evidence_missing=0.11, reachable=0.81, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.92; margin=0.88; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.92, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.51; margin=0.2; probabilities: aligned=0.51, mismatch=0.31, missing=0.14, unclear=0.04

## Finding Low — HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-002

- Level: Low
- Position: 1
- Summary: MCP server output schemas and loader facade map handRestate the five facade categories instead of deriving them from the single-source tuple
- Cause: COMPATIBILITY_CATEGORIES is the declared single source, and engine/requests plus the translator consume it, but adapters/mcp/server.py hardcodes the five values in four separate literals and catalog/loader.py hand-maintains a parallel facade->entity dict whose keys must manually match the tuple.
- Impact: Adding or renaming a facade category requires coordinated edits in models tuple, loader map, two server schema literals (properties and required are separate tuples), the check enum, and the server error message; missing the server copy makes the closed MCP output schema reject valid engine results (or accept a stale category set) at runtime. All five values are currently consistent, so this is a maintenance-consistency seam, not a current mismatch.
- Evidence: catalog/models.py:41-47 defines the tuple once; engine/requests.py:148 and translator.py:69 consume it. But adapters/mcp/server.py:198-204 (properties generator tuple) and :206-212 (required list) are two independent literals for the same schema, :225-231 restates the enum for check output, and :127-131 restates the values again inside the error-message string. catalog/loader.py:54-60 duplicates the key set as _FACADE_TO_ENTITY_CATEGORY instead of deriving keys from COMPATIBILITY_CATEGORIES.
- References:
  - src/harpia/catalog/models.py:41-47
  - src/harpia/adapters/mcp/server.py:127-131
  - src/harpia/adapters/mcp/server.py:198-212
  - src/harpia/adapters/mcp/server.py:225-231
  - src/harpia/catalog/loader.py:54-60
- Violated criterion: Task Included: 'Category constants live once in catalog/models.py (entity categories and the five-value public facade); engine/requests.py imports/re-exports. Removed: duplicate constants' (.harpia/tasks/current.md:126-129). The server schemas and facade map are remaining duplicate definitions outside that single source.
- Detail: The migration correctly moved engine requests and the translator onto COMPATIBILITY_CATEGORIES, but the actual MCP wire contract (server.py closed output schemas) still restates the vocabulary, including twice within the list_stack_catalog schema itself (properties keys and required are separate hand-written tuples, so they can drift from each other as well as from the tuple). The loader facade map is a third hand-maintained copy of the key set. Because FastMCP validates results against these closed schemas, a missed server update fails closed at runtime rather than silently, which is why this is Low; the cost is shotgun change and a runtime-only discovery of inconsistency instead of a load-time one.
- Potential solution: Build the list/check server schemas and the validation error message from COMPATIBILITY_CATEGORIES (imported tuple) at module load, and derive _FACADE_TO_ENTITY_CATEGORY keys from the same tuple with only the database->primary_database rename spelled out. A single focused test asserting server schema categories == COMPATIBILITY_CATEGORIES would also close the seam cheaply.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 253.78726101189386
- Token usage: input: 2026; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.83; probabilities: aligned=0.9, inconsistent=0.02, insufficient=0.07, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.89; probabilities: conflict=0.01, outside=0.05, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.74; margin=0.55; probabilities: evidence_missing=0.19, reachable=0.74, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.78; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.88, scope_expansion=0.1, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.46; margin=0.18; probabilities: aligned=0.46, mismatch=0.22, missing=0.28, unclear=0.04

## Finding Low — HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-003

- Level: Low
- Position: 2
- Summary: Dead category/relation constant aliases retained after the migration's duplicate-constant cut
- Cause: The migration defined ENTITY_CATEGORIES and RELATION_TYPES tuples and kept TechnologyCategory / TechnologySupportCategory aliases, but no src or test consumer uses any of them; loader also re-exports COMPATIBILITY_CATEGORIES through a second import path with no consumer.
- Impact: Unused public names widen the surface consumers can depend on and preserve the multi-name vocabulary (CompatibilityCategory vs TechnologyCategory vs TechnologySupportCategory for one facade) that the cut was meant to remove; future code may import a dead alias instead of the canonical constant, re-splitting the single source. No runtime behavior is affected today.
- Evidence: Repo-wide grep for ENTITY_CATEGORIES|RELATION_TYPES|TechnologyCategory|TechnologySupportCategory over src/, tests/, catalog/, libraries/ returns only the four definitions: catalog/models.py:19-26, :31, :48 and engine/requests.py:130. catalog/loader.py:12 imports COMPATIBILITY_CATEGORIES solely to re-export it in __all__ (:27); no module imports it from harpia.catalog.loader (list_stack_catalog and translator import it from engine.requests).
- References:
  - src/harpia/catalog/models.py:19-26
  - src/harpia/catalog/models.py:31
  - src/harpia/catalog/models.py:48
  - src/harpia/engine/requests.py:130
  - src/harpia/catalog/loader.py:12
- Violated criterion: Task cuts: 'one source for category constants; no public graph type' and 'Removed: duplicate constants, namespace mapping/entries layer, public namespace-based resolve_alias surface' (.harpia/tasks/current.md:76-82,126-129). Retaining unconsumed alias constants is the speculative/dead structure that cut promised to remove.
- Detail: ENTITY_CATEGORIES and RELATION_TYPES look like completeness mirrors of the EntityCategory/RelationType Literals, but nothing iterates them (validation uses literal category strings and the _RELATION_ENDPOINTS dict in the loader). TechnologyCategory (models.py:48) is a second name for CompatibilityCategory and TechnologySupportCategory (requests.py:130) a third name in the engine layer; the old loader-level TechnologyCategory was deleted, but aliases survived in two layers. catalog/__init__.py does not export any of them, underlining that they are not a deliberate facade. This is dead surface only, hence Low.
- Potential solution: Delete ENTITY_CATEGORIES, RELATION_TYPES, TechnologyCategory, and TechnologySupportCategory, and drop the loader's re-export of COMPATIBILITY_CATEGORIES from __all__/imports; if a runtime tuple is needed later for entity categories or relation types, reintroduce it with its first real consumer. If any alias is intentionally public API, name the consumer in the task instead of keeping it speculative.
- position: 2

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 248.54501300433185
- Token usage: input: 2011; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.01, outside=0.03, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.72; probabilities: evidence_missing=0.07, reachable=0.81, unclear=0.03, unreachable=0.09
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.93; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.96, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.5; margin=0.27; probabilities: aligned=0.5, mismatch=0.23, missing=0.23, unclear=0.04

## Finding Low — HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-004

- Level: Low
- Position: 3
- Summary: Validated adjacency is discarded after load; public helpers rebuild it per call and silently drop unknown endpoints on unvalidated catalogs
- Cause: _validate_references builds adjacency only to check cardinality, Catalog carries no adjacency, and outgoing_entities/incoming_entities rebuild both maps on every call; _adjacency skips relations whose endpoints are missing instead of failing, so the validated-graph guarantee exists only on the load_catalog path.
- Impact: At the declared catalog scale (20 entities / 7 relations; design trigger for revisiting storage is beyond dozens) the repeated rebuild is negligible and load_catalog-path results are identical, so there is no current correctness or performance defect. The risks are invariant ownership: resolve_technology('language') rebuilt adjacency 5 times for one lookup in measurement, and a hand-built Catalog passed via the catalog= parameters of decide_stack/planning silently yields partial neighbors instead of failing closed.
- Evidence: catalog/models.py:126-130 Catalog has only questions+technologies (no adjacency field). loader.py:233 builds adjacency inside _validate_references and discards it; loader.py:165-178 outgoing/incoming_entities each call _adjacency anew; loader.py:156-157 silently continues on missing endpoints; loader.py:358-364 resolve_technology calls outgoing_entities once per language. Supplemental check: one resolve_technology(catalog,'language','node') performed 5 adjacency builds; appending a runs_on relation to a missing target on an unvalidated catalog returned only ['nodejs'] with no error.
- References:
  - src/harpia/catalog/models.py:126-130
  - src/harpia/catalog/loader.py:143-162
  - src/harpia/catalog/loader.py:165-178
  - src/harpia/catalog/loader.py:233
  - src/harpia/catalog/loader.py:358-364
  - src/harpia/skills/planning.py:99-103
- Violated criterion: Task objective 'loaded into validated adjacency' and Included 'Loader-private adjacency built during validation; public helpers only...' (.harpia/tasks/current.md:51-56,123-125): the design keeps adjacency loader-private, but the implementation does not retain the validated adjacency the helpers were meant to read.
- Detail: Behavior on the load_catalog path is correct and deterministic (rebuild produces the same validated adjacency), and keeping Catalog a plain pydantic pair avoids a public graph type as the task required. The deviation is structural: 'validated adjacency' is a load-time transient, not a property of the object consumers receive, so every consumer path that accepts an injected catalog (decide_stack catalog=, resolve_approved_stack_plan catalog=, resolve_technology/helpers directly, as tests do) re-derives neighbors with a silently-tolerant builder. That converts a fail-closed load invariant into best-effort lookup for non-load paths, and makes language resolution quadratic in catalog size (build per language). At dozens of entities this is acceptable cost, hence Low; it becomes real if card 006+ content or a future database-backed loader grows the catalog.
- Potential solution: Either retain the built adjacency on Catalog as a private/non-serialized attribute populated by load_catalog and have the helpers read it, or keep rebuild-by-design but make _adjacency fail closed (raise CatalogValidationError on unknown endpoints instead of continue; the validation path already checked endpoints before calling, so raising there is safe) and document that helpers require a load_catalog-validated catalog. The fail-closed builder is the smaller change and removes the silent-partial-neighbors mode.
- position: 3

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 281.86735000053886
- Token usage: input: 2151; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.94; probabilities: conflict=0.02, outside=0.02, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.86; margin=0.79; probabilities: evidence_missing=0.07, reachable=0.86, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.93; margin=0.89; probabilities: defensive_only=0.04, overengineering=0.01, proportionate=0.93, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=mismatch; dominant_probability=0.57; margin=0.25; probabilities: aligned=0.32, mismatch=0.57, missing=0.09, unclear=0.02

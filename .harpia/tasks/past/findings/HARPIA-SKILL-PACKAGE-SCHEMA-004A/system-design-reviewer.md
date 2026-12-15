---
participant_id: system-design-reviewer
task_id: HARPIA-SKILL-PACKAGE-SCHEMA-004A
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: d557cb7538c95b21312918e2bd2ac3f9bdd3ebd05771b27408774b84b34e3b6b
findings:
- id: HARPIA-SKILL-PACKAGE-SCHEMA-004A-SYS-001
  level: Informational
  position: 0
  summary: 'No system-design deviation: the applies_to flip, selector/anchor resolution, package model, and 004B-frozen interface are coherent, and plural storage stays coherently deferred to card 005'
  cause: No defect found. The diff moves canonical technology-to-skill ownership from catalog entity skill_references to skill-side applies_to in the v2 registry, keeps models.py free of catalog imports, confines the catalog join and fail-closed cross-validation to skills/planning.py, and freezes a body-less projection plus contained package-file model for card 004B.
  impact: No adverse architectural impact. Catalog becomes stack-only, skills own applicability as data, dependencies point acyclically skills->catalog only at the planning/application layer, and no MCP/engine/planner contract was widened in this card. The singular primary_database plan field and its two-relational-primary limitation are unchanged in kind and explicitly deferred, not silently worsened.
  potential_solution: No correction required for card 004A. Card 004B should consume the frozen loader-level interface (SkillSummary via list_all_metadata, SkillPackageFile/package_files, dependencies/conflicts tuples) and perform its own bind-time existence, classification/activation/compatible-role fit, and co-selection/conflict validation without changing these shapes; the first nested references/ file in a future card must extend the pyproject references globs (the packaging test will fail closed until then), and plural primaries remain card 005 solver work on the singular ApprovedStackPlan field.
  references:
  - src/harpia/catalog/models.py:45
  - src/harpia/skills/models.py:25
  - src/harpia/skills/models.py:124
  - src/harpia/skills/planning.py:48
  - src/harpia/skills/planning.py:264
  - src/harpia/skills/loader.py:242
  - src/harpia/skills/loader.py:313
  - src/harpia/skills/materialization.py:97
  - tests/test_approved_stack_planning.py:334
  - tests/test_skill_packaging.py:18
  - .harpia/tasks/current.md:83
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
---
# Participant review findings

- Participant (declared): system-design-reviewer
- Task: HARPIA-SKILL-PACKAGE-SCHEMA-004A
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: d557cb7538c95b21312918e2bd2ac3f9bdd3ebd05771b27408774b84b34e3b6b

## Finding Informational — HARPIA-SKILL-PACKAGE-SCHEMA-004A-SYS-001

- Level: Informational
- Position: 0
- Summary: No system-design deviation: the applies_to flip, selector/anchor resolution, package model, and 004B-frozen interface are coherent, and plural storage stays coherently deferred to card 005
- Cause: No defect found. The diff moves canonical technology-to-skill ownership from catalog entity skill_references to skill-side applies_to in the v2 registry, keeps models.py free of catalog imports, confines the catalog join and fail-closed cross-validation to skills/planning.py, and freezes a body-less projection plus contained package-file model for card 004B.
- Impact: No adverse architectural impact. Catalog becomes stack-only, skills own applicability as data, dependencies point acyclically skills->catalog only at the planning/application layer, and no MCP/engine/planner contract was widened in this card. The singular primary_database plan field and its two-relational-primary limitation are unchanged in kind and explicitly deferred, not silently worsened.
- Evidence: Supplemental read-only check (/tmp/opencode/HARPIA-SKILL-PACKAGE-SCHEMA-004A/system-design-reviewer/check_boundaries.py): catalog->skills import edges [] ; skills.models catalog deps [] ; skills.planning depends only on harpia.catalog.loader/models among harpia packages; registry schema_version int 2 with 75 skills, 21 non-empty applies_to (19 entity + 2 category), all entity selectors present in catalog entities, nodejs/runtime not selected; no catalog entity carries skill_references; 0 production references/ dirs; list_all_metadata returns 75 registry-ordered summaries with fields activations/applies_to/classification/compatible_roles/conflicts/dependencies/description/id/name and no body attribute; ApprovedStackPlan primary_database and auxiliary_store remain str|None (singular). Architect gate recorded in task (not rerun by this gate): 1525 passed, ruff/mypy clean, wheel built. Grep: skill_references survives only in .harpia context/past records, not src/, catalog/, or tests/.
- References:
  - src/harpia/catalog/models.py:45
  - src/harpia/skills/models.py:25
  - src/harpia/skills/models.py:124
  - src/harpia/skills/planning.py:48
  - src/harpia/skills/planning.py:264
  - src/harpia/skills/loader.py:242
  - src/harpia/skills/loader.py:313
  - src/harpia/skills/materialization.py:97
  - tests/test_approved_stack_planning.py:334
  - tests/test_skill_packaging.py:18
  - .harpia/tasks/current.md:83
- Violated criterion: None: no acceptance criterion in .harpia/tasks/current.md:160-179 is violated by the inspected diff (informational clean-gate record).
- Detail: Applicability: this diff is genuinely cross-component (catalog graph, skill registry, planning join, loader packaging, materialization, wheel data-files), so the system-design gate applies; it was not treated as a localized change. Ownership after the flip: TechnologyEntity (catalog/models.py:45-52) now carries only id/category/label/aliases/data_category, and catalog code has no skills import; SkillEntry.applies_to (skills/models.py:122-124, mandatory in v2) is the canonical link, with [] explicitly meaning not stack-derived and distinct from bindability. Selector/anchor design: SkillApplicabilitySelector (models.py:25-62) enforces exactly one of entity/category and data_category only with category primary_database structurally at registry load, while planning._validate_applies_to_against_catalog (planning.py:48-111) fail-closed cross-validates unknown entity/category/tag, forbids runtime entity/category, and requires definition+approved-plan activation for any non-empty applies_to; resolution then walks the declared anchors language, framework, frontend_technology, primary_database category (+data_category tag), primary_database entity, auxiliary_store (planning.py:264-283), with rendering mode selecting nothing. The sole intentional delta vs card 003 sets (data-modeling entered via the category/tag selector when a matching primary is selected) is pinned by the parity matrix (test_approved_stack_planning.py:334) and per-mode tests (line 397). Coupling: skills/models.py duplicates catalog vocabulary only as validated plain strings (category/data_category as str, hardcoded primary_database shape rule) with no catalog import, so the registry loads without the catalog and drift fails closed at the planning join rather than silently mis-selecting; this trades compile-time Literal sharing for a data-open selector vocabulary that card 005 can extend by graph/anchor changes without a skills-model rewrite of the matching rule. I did not flag the three small matcher helpers (_selector_matches_entity, _skills_for_primary_database_category/entity) as a system finding: the split is local to planning.py and encodes the declared category-before-entity anchor. Package model: loader derives package_root from the registered SKILL.md source, enumerates contained references/ regular files deterministically with symlink/non-regular rejection (loader.py:190-277), and Skill carries package_files as a snapshot tuple whose contents materialization does not blindly trust: _validated_package_files (materialization.py:97-164) revalidates canonical provenance, per-component symlink safety, containment, and registered-source match, then plan_skill_materialization preserves existing targets per file (materialization.py:191-202). The empty-package_files fallback to a single SKILL.md preserves the pre-package hand-built Skill contract and is test-pinned; loader-produced skills always carry at least SKILL.md, so whole-package copying holds on the production path. Frozen interface for 004B: SkillSummary (loader.py:53-65) projects exactly id/name/description/classification/activations/compatible_roles/applies_to/dependencies/conflicts with no bodies (frontmatter-only read, loader.py:313-342; body-absence pinned at test_skill_loader.py:567-580 and completeness at 583-599), SkillPackageFile (loader.py:44-50) freezes relative_path/source/content, and both are exported in loader.__all__ (loader.py:394-408) following the established engine/agents pattern of importing from harpia.skills.loader submodules. Dependencies/conflicts semantics are unchanged and already enforced at composition (composition.py:131-155), contextual selection, and materialization (materialization.py:70-93): dependencies must already be co-selected (never auto-added) and conflicts are symmetric; production registry declares none, synthetic enforcement is tested, so 004B bind validation can consume the projection tuples without inventing new semantics. Plural storage: ApprovedStackPlan keeps singular primary_database/auxiliary_store (models.py:259-260) and planning keeps a single primary anchor, exactly the limitation recorded at current.md:83-88; the selector model itself is list-valued and generic (entity or category+optional tag), so a future plural solver can iterate multiple primary entities through the same category/entity matching without a registry-schema break, and Redis-only-as-auxiliary behavior is parity-tested. No silent worsening found: nothing in the registry v2 shape, anchor code, or projection assumes a second primary exists or forbids representing one later beyond the already-recorded singular plan field owned by card 005. Wheel packaging declares per-skill references/* globs (pyproject.toml:44 and following) while loader/materializer accept nested references (loader tests use references/sub/c.md); today there are zero production references files, and the dynamic rglob expected-set packaging test (test_skill_packaging.py:18-40,94-103) fails closed if a nested file is added before its glob is extended, so this is a guarded extension point rather than a current repo/wheel divergence and not a deviation from this card's acceptance criteria. Limitations: I did not rerun the repository suite (per instructions and task verification ownership); suite evidence is the architect's recorded rerun at current.md:258-277 (1525 passed, ruff/mypy clean, wheel built) for the frozen tree. First submission wins; participant_id is declared, not authentication.
- Potential solution: No correction required for card 004A. Card 004B should consume the frozen loader-level interface (SkillSummary via list_all_metadata, SkillPackageFile/package_files, dependencies/conflicts tuples) and perform its own bind-time existence, classification/activation/compatible-role fit, and co-selection/conflict validation without changing these shapes; the first nested references/ file in a future card must extend the pyproject references globs (the packaging test will fail closed until then), and plural primaries remain card 005 solver work on the singular ApprovedStackPlan field.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_too_long
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

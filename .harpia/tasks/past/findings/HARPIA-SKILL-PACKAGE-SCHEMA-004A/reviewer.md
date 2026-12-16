---
participant_id: reviewer
task_id: HARPIA-SKILL-PACKAGE-SCHEMA-004A
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: f091b7f9a0c384d04069acdd29887b5dd5c2862420568751570798990f2aabf2
findings:
- id: R1-symlinked-registered-source-escapes-package-root
  level: Low
  position: 0
  summary: A registered SKILL.md that is itself a symlink is resolved instead of rejected, so the loader derives the package root from the link target and adopts a foreign package's files.
  cause: '`_load_package_files` derives the package root as `source.parent.resolve()` from the already-resolved source (loader.py:247), and `_resolved_source` (loader.py:109-117) only confines resolution to the skills library root, never to the registered source''s own package directory; neither the loader nor `plan_skill_materialization` rejects a registered source that is a symlink when its resolution stays inside the library root and the target''s frontmatter name equals the registry id.'
  impact: 'Package containment is not enforced for the package''s primary file: a symlinked body silently makes another directory the package root, that directory''s references/ files are enumerated as this skill''s package files, and materialization emits them under the registered skill''s name. Preconditions are narrow (a symlink inside the centrally owned skills library whose target frontmatter name matches the referencing id, e.g. a convenience symlink in a contributed package), escapes beyond the library root are rejected, and production data contains no symlinks, so practical severity is low; the behavior nevertheless contradicts the acceptance criterion''s explicit ''including via symlinks'' rejection requirement for package files.'
  potential_solution: In `SkillLoader.load`/`_resolved_source`, reject a registered source that is a symlink (lstat check) or require the resolved path to equal `skills_root / entry.source` so the package root stays the registered source's parent (`alpha/`), and mirror the same rule in `_validated_package_files`. Add a loader test for a body SKILL.md symlinked to a sibling package (matching frontmatter name) asserting `SkillResourceError`, alongside the existing reference-escape tests.
  references:
  - src/harpia/skills/loader.py:247
  - src/harpia/skills/loader.py:109-117
  - src/harpia/skills/materialization.py:113
  - src/harpia/skills/materialization.py:123
  - tests/test_skill_loader.py:494
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: R2-nested-references-not-packagable-by-flat-wheel-globs
  level: Informational
  position: 1
  summary: Wheel data-files use non-recursive references/* globs while the loader and materialization support nested references/ subtrees; the dynamic expected-set packaging test guards the mismatch.
  cause: 'pyproject.toml ships each package''s references with the flat glob `libraries/skills/<id>/references/*` (e.g. pyproject.toml:44), but `SkillLoader` enumerates nested reference files recursively (tests exercise `references/sub/c.md` at tests/test_skill_loader.py:464-472) and materialization writes nested targets (tests/test_skill_materialization.py:257-286). A flat glob matches the nested directory entry itself, not its files (verified with Python glob semantics on a synthetic fixture: `references/*` -> `[''references/flat.md'', ''references/sub'']`).'
  impact: 'No current impact: production packages ship no references/ files (asserted by tests/test_skill_content_contract.py), and if a nested reference file were added, `tests/test_skill_packaging.py`''s dynamic expected set (rglob-based, tests/test_skill_packaging.py:18-39) would fail either the wheel build or the file-set equality assertion, blocking the addition until packaging is fixed rather than silently shipping an incomplete wheel. The inconsistency becomes real only for a future card that ships nested reference files (e.g. 004B/006 content).'
  potential_solution: When the first real references/ content lands (card 004B/006), change the per-package data-files globs to a recursive pattern supported by the packaging backend (or add an explicit nested-file listing) and extend `tests/test_skill_packaging.py` with a synthetic nested-reference case built in a temporary project, so wheel contents, loader enumeration, and materialization targets agree. No change is required for this card's current tree.
  references:
  - pyproject.toml:44
  - tests/test_skill_packaging.py:36
  - tests/test_skill_loader.py:464
  - tests/test_skill_materialization.py:259
  - src/harpia/skills/loader.py:190
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-SKILL-PACKAGE-SCHEMA-004A
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: f091b7f9a0c384d04069acdd29887b5dd5c2862420568751570798990f2aabf2

## Finding Low — R1-symlinked-registered-source-escapes-package-root

- Level: Low
- Position: 0
- Summary: A registered SKILL.md that is itself a symlink is resolved instead of rejected, so the loader derives the package root from the link target and adopts a foreign package's files.
- Cause: `_load_package_files` derives the package root as `source.parent.resolve()` from the already-resolved source (loader.py:247), and `_resolved_source` (loader.py:109-117) only confines resolution to the skills library root, never to the registered source's own package directory; neither the loader nor `plan_skill_materialization` rejects a registered source that is a symlink when its resolution stays inside the library root and the target's frontmatter name equals the registry id.
- Impact: Package containment is not enforced for the package's primary file: a symlinked body silently makes another directory the package root, that directory's references/ files are enumerated as this skill's package files, and materialization emits them under the registered skill's name. Preconditions are narrow (a symlink inside the centrally owned skills library whose target frontmatter name matches the referencing id, e.g. a convenience symlink in a contributed package), escapes beyond the library root are rejected, and production data contains no symlinks, so practical severity is low; the behavior nevertheless contradicts the acceptance criterion's explicit 'including via symlinks' rejection requirement for package files.
- Evidence: Supplemental probe in the isolated workspace /tmp/opencode/HARPIA-SKILL-PACKAGE-SCHEMA-004A/reviewer/probeA3 (synthetic fixture, repository code imported read-only): registry entry `alpha` with `source: alpha/SKILL.md` symlinked to `beta/SKILL.md` whose frontmatter `name` is `alpha`, plus `beta/references/stolen.md`. `load_skill('alpha', ...)` succeeded with `package_root=.../libraries/skills/beta` and `package_files=['SKILL.md', 'references/stolen.md']` (not rejected), and `plan_skill_materialization(..., 'OpenCode', plan)` planned `.opencode/skills/alpha/SKILL.md` and `.opencode/skills/alpha/references/stolen.md` — the foreign package's files under alpha's identity. Adjacent rejection cases verified working: reference-file symlinks and the symlinked references/ directory (tests/test_skill_loader.py:494,519), and a registered source resolving outside the library root (rejected at registry load). The repository suite exercises only reference-file escapes and post-load source swaps (tests/test_skill_loader.py:494-537; tests/test_skill_materialization.py:240), never a registered source that is a symlink at load time.
- References:
  - src/harpia/skills/loader.py:247
  - src/harpia/skills/loader.py:109-117
  - src/harpia/skills/materialization.py:113
  - src/harpia/skills/materialization.py:123
  - tests/test_skill_loader.py:494
- Violated criterion: Acceptance criterion: 'Package containment: files escaping the package root (including via symlinks) are rejected; single-file packages load unchanged.' — the 'including via symlinks' rejection is not applied to the registered source file itself.
- Detail: The task's included section states 'package root derived from the registered source', and the acceptance criterion requires files escaping the package root — including via symlinks — to be rejected. The implementation derives the root from the resolved source instead: `_resolved_source` (src/harpia/skills/loader.py:109-117) calls `.resolve()` on `skills_root / entry.source` and checks containment only against the skills root, so a symlinked `alpha/SKILL.md` becomes `beta/SKILL.md` before any package logic runs. `_load_package_files` (src/harpia/skills/loader.py:242-275) then sets `package_root = source.parent.resolve()` (line 247), i.e. `beta/`, enumerates `beta/references/` as the package's reference files, and records the body under `Path(entry.source).name`. The load-time metadata check (`metadata.name == entry.id`) is the only obstacle and is satisfied whenever the target's frontmatter name equals the referencing registry id. Materialization does not catch it either: `_validated_package_files` (src/harpia/skills/materialization.py:97-164) computes `expected = (source_root / skill.entry.source).resolve(strict=True)` (line 113), which follows the same symlink, so `source == expected`, `skill.source.is_symlink()` is false on the resolved path, and the per-file symlink walk (lines 143-149) sees only regular components under the adopted root. The demonstrated end-to-end effect is the plan of `.opencode/skills/alpha/SKILL.md` plus `.opencode/skills/alpha/references/stolen.md` from beta's directory. Mitigating facts recorded above keep this Low: the escape cannot leave the skills library root, production packages contain no symlinks, and an actor able to add the symlink could usually edit skill content directly. Still, it is a confirmed gap against an explicit acceptance criterion and would also weaken the frozen loader metadata projection's provenance guarantee for card 004B (a summary's package identity could silently point at another package's content). The fix direction is small: reject a registered source whose `lstat` shows a symlink (or whose resolved path is not `skills_root / entry.source` exactly) at load time, and derive the package root from the registered source's parent before resolution; `plan_skill_materialization`'s provenance check would then also catch it because `skill.source` would stay canonical.
- Potential solution: In `SkillLoader.load`/`_resolved_source`, reject a registered source that is a symlink (lstat check) or require the resolved path to equal `skills_root / entry.source` so the package root stays the registered source's parent (`alpha/`), and mirror the same rule in `_validated_package_files`. Add a loader test for a body SKILL.md symlinked to a sibling package (matching frontmatter name) asserting `SkillResourceError`, alongside the existing reference-escape tests.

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

## Finding Informational — R2-nested-references-not-packagable-by-flat-wheel-globs

- Level: Informational
- Position: 1
- Summary: Wheel data-files use non-recursive references/* globs while the loader and materialization support nested references/ subtrees; the dynamic expected-set packaging test guards the mismatch.
- Cause: pyproject.toml ships each package's references with the flat glob `libraries/skills/<id>/references/*` (e.g. pyproject.toml:44), but `SkillLoader` enumerates nested reference files recursively (tests exercise `references/sub/c.md` at tests/test_skill_loader.py:464-472) and materialization writes nested targets (tests/test_skill_materialization.py:257-286). A flat glob matches the nested directory entry itself, not its files (verified with Python glob semantics on a synthetic fixture: `references/*` -> `['references/flat.md', 'references/sub']`).
- Impact: No current impact: production packages ship no references/ files (asserted by tests/test_skill_content_contract.py), and if a nested reference file were added, `tests/test_skill_packaging.py`'s dynamic expected set (rglob-based, tests/test_skill_packaging.py:18-39) would fail either the wheel build or the file-set equality assertion, blocking the addition until packaging is fixed rather than silently shipping an incomplete wheel. The inconsistency becomes real only for a future card that ships nested reference files (e.g. 004B/006 content).
- Evidence: Supplemental glob probe in /tmp/opencode/HARPIA-SKILL-PACKAGE-SCHEMA-004A/reviewer/globtest: with `pkg/skill-a/references/flat.md` and `pkg/skill-a/references/sub/deep.md`, `glob.glob('pkg/skill-a/references/*')` returns `['pkg/skill-a/references/flat.md', 'pkg/skill-a/references/sub']` — the nested file is not matched and the directory entry is. Cross-checked against the delivered code and tests: loader enumerates nested files deterministically (src/harpia/skills/loader.py:190-239), packaging expectation is recursive (tests/test_skill_packaging.py:36), packaging globs are flat (pyproject.toml:44 and the 74 sibling entries).
- References:
  - pyproject.toml:44
  - tests/test_skill_packaging.py:36
  - tests/test_skill_loader.py:464
  - tests/test_skill_materialization.py:259
  - src/harpia/skills/loader.py:190
- Violated criterion: None violated today (informational). At-risk criterion if nested references appear: 'All 75 ids preserved ... repository and installed/wheel roots load the same schema-v2 registry and every package file' — the wheel could not contain nested package files the loader accepts. The stated task risk ('the dynamic expected-set packaging test is the guard') is satisfied by the delivered guard.
- Detail: The task's Included section requires the wheel to 'contain every package file' and names the dynamic expected-set packaging test as the guard for references/ glob problems. That guard is present and would fail loudly if a nested reference file appeared (expected set is built with `references_dir.rglob('*')`), so the promised guard behavior holds. However, the packaging mechanism itself and the loader/materialization surface disagree on whether nested reference files are part of a package: loader tests and materialization tests both create and handle `references/sub/...` files, while the 75 pyproject data-files entries can only match one flat level. This is a latent packaging gap, not a current deviation: no production package has a references/ directory at all, and the wheel gate (`uv build --wheel`) plus the packaging test passed on the current tree. Recording it here so the follow-up cards that introduce reference files know the globs need a recursive pattern (e.g. `references/**/*` with setuptools' glob support, or a flattening policy) and possibly a synthetic wheel test that ships a nested reference file.
- Potential solution: When the first real references/ content lands (card 004B/006), change the per-package data-files globs to a recursive pattern supported by the packaging backend (or add an explicit nested-file listing) and extend `tests/test_skill_packaging.py` with a synthetic nested-reference case built in a temporary project, so wheel contents, loader enumeration, and materialization targets agree. No change is required for this card's current tree.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 317.422277003061
- Token usage: input: 2422; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.82; probabilities: aligned=0.9, inconsistent=0.08, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.55; margin=0.13; probabilities: conflict=0.02, outside=0.42, unclear=0.01, within=0.55
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.71; probabilities: evidence_missing=0.1, reachable=0.81, unclear=0.03, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.52; margin=0.22; probabilities: defensive_only=0.3, overengineering=0.01, proportionate=0.52, scope_expansion=0.17, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.9; margin=0.83; probabilities: aligned=0.9, mismatch=0.07, missing=0.02, unclear=0.01

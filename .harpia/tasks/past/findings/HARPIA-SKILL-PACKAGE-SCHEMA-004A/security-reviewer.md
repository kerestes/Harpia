---
participant_id: security-reviewer
task_id: HARPIA-SKILL-PACKAGE-SCHEMA-004A
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: c133e021d292cfb0cd102e813f3d8619bd59180cff143ccc688aa939091f81a9
findings:
- id: SEC-004A-001
  level: Low
  position: 0
  summary: Symlinked SKILL.md or package directory inside the skills library escapes package-root containment and is loaded and materialized
  cause: Loader resolves the registered source before any containment check and checks only the skills-library root, then derives the package root from the resolved target parent; materializer likewise resolves the expected path and checks is_symlink on the already-resolved path, so a lexical symlink component is invisible to both.
  impact: A crafted skill package placed in the library whose SKILL.md (or package directory) symlinks to another in-library file with matching frontmatter name causes that other package's body and references/ files to be loaded and copied into user projects under the victim skill name (cross-package content substitution). Targets outside the skills library are rejected, so impact is confined to in-library substitution and requires write access to the library tree.
  potential_solution: 'Derive the lexical package root from skills_root/entry.source parent without resolving the final components; lstat every component of the lexical source path (package directory and SKILL.md) and reject any symlink, mirroring the references-dir check at loader.py:258-270; then verify the resolved source parent equals the lexical package root. Apply the same lexical-component check in materialization.py before resolving. Add tests: SKILL.md symlink to sibling in-library package, package-dir symlink to in-library directory, both rejected at load and materialization.'
  references:
  - src/harpia/skills/loader.py:109
  - src/harpia/skills/loader.py:247
  - src/harpia/skills/loader.py:365
  - src/harpia/skills/materialization.py:111
  - src/harpia/skills/materialization.py:119
  - src/harpia/skills/materialization.py:123
  - .harpia/tasks/current.md:172
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: SEC-004A-002
  level: Low
  position: 1
  summary: Hardlinked reference files escape package-content containment because checks are path-based only
  cause: Both loader and materializer validate references by lexical/resolved path and regular-file type only; a hardlink has a resolved path inside the package and is a regular file, so no inode/link-count check distinguishes it from genuine package content.
  impact: A crafted package carrying a hardlink to a same-filesystem file outside the package (for example preserved by tar extraction into the library) has that external file's content read by the loader and copied into project skill targets by the materializer, disclosing out-of-package content to anyone receiving the materialized project.
  potential_solution: If crafted-package extraction into the library is ever supported, reject reference (and body) files with st_nlink > 1 or verify inode ownership against the source tree; otherwise explicitly document hardlinks as accepted residual consistent with the existing non-atomic read limitation. Add a regression probe/test pinning whichever behavior is chosen.
  references:
  - src/harpia/skills/loader.py:223
  - src/harpia/skills/loader.py:271
  - src/harpia/skills/materialization.py:145
  - src/harpia/skills/materialization.py:154
  - .harpia/tasks/current.md:172
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: SEC-004A-003
  level: Low
  position: 2
  summary: Deeply nested references/ tree crashes the loader with uncaught RecursionError instead of typed fail-closed error
  cause: Reference enumeration is implemented as unbounded recursion (walk calls itself per directory level) and RecursionError is not wrapped into SkillResourceError, unlike OSError paths which are wrapped.
  impact: A crafted package with ~1200-deep references nesting makes any load of that skill (contextual load, approved-plan resolution, composition) raise an unhandled RecursionError that escapes typed error handling in callers, crashing the tool call instead of failing closed with SkillResourceError. Nothing is written or materialized; impact is local availability/robustness of the load operation.
  potential_solution: Rewrite _collect_reference_files iteratively with an explicit stack and a documented maximum depth (and optionally total file count/size budget), and/or wrap RecursionError alongside OSError into SkillResourceError at the walk boundary. Add a test with a deep (fixed-depth, e.g. 200+) references tree asserting SkillResourceError rather than RecursionError.
  references:
  - src/harpia/skills/loader.py:201
  - src/harpia/skills/loader.py:222
  - src/harpia/skills/loader.py:203
  - src/harpia/skills/loader.py:375
  - src/harpia/skills/planning.py:189
  - .harpia/tasks/current.md:170
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: SEC-004A-004
  level: Informational
  position: 3
  summary: Provenance fields are unauthenticated free text with no length bound and no verifying consumer
  cause: SkillProvenance requires all three fields non-blank but imposes no max_length, URL/license format, or documented-derivation check; nothing in src/ consumes provenance for any trust or execution decision.
  impact: 'No exploitable path in this diff: production registry carries zero provenance entries and no code path trusts the values. Residual risk is integrity of the audit record - a future or crafted registry entry could assert false source/license claims, or carry oversized strings retained in memory, and a downstream reader could mistake the declarative record for verified provenance.'
  potential_solution: Add explicit max_length bounds to the three provenance fields for parity with other registry strings, and document in the model/module that provenance is unauthenticated declarative audit text, never a trust signal. If a future card surfaces provenance to users, present it as unverified registry claims.
  references:
  - src/harpia/skills/models.py:65
  - src/harpia/skills/models.py:74
  - src/harpia/skills/models.py:38
  - src/harpia/skills/loader.py:54
  - .harpia/tasks/current.md:79
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-SKILL-PACKAGE-SCHEMA-004A
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: c133e021d292cfb0cd102e813f3d8619bd59180cff143ccc688aa939091f81a9

## Finding Low — SEC-004A-001

- Level: Low
- Position: 0
- Summary: Symlinked SKILL.md or package directory inside the skills library escapes package-root containment and is loaded and materialized
- Cause: Loader resolves the registered source before any containment check and checks only the skills-library root, then derives the package root from the resolved target parent; materializer likewise resolves the expected path and checks is_symlink on the already-resolved path, so a lexical symlink component is invisible to both.
- Impact: A crafted skill package placed in the library whose SKILL.md (or package directory) symlinks to another in-library file with matching frontmatter name causes that other package's body and references/ files to be loaded and copied into user projects under the victim skill name (cross-package content substitution). Targets outside the skills library are rejected, so impact is confined to in-library substitution and requires write access to the library tree.
- Evidence: Isolated probe P1: packed/SKILL.md -> ../evil/SKILL.md (frontmatter name=packed) loaded with evil body and evil references/leak.md; P1b materializer copied both under .opencode/skills/packed/. P11: packed -> ../evil directory symlink loaded evil body and references. P2 control: symlink target outside skills root was rejected. Reference-file and references-dir symlinks were correctly rejected (P3a/P3b/P3c/P12).
- References:
  - src/harpia/skills/loader.py:109
  - src/harpia/skills/loader.py:247
  - src/harpia/skills/loader.py:365
  - src/harpia/skills/materialization.py:111
  - src/harpia/skills/materialization.py:119
  - src/harpia/skills/materialization.py:123
  - .harpia/tasks/current.md:172
- Violated criterion: Acceptance criterion: Package containment - files escaping the package root (including via symlinks) are rejected (.harpia/tasks/current.md:172-173); loader package support requires contained references with symlink escapes rejected (.harpia/tasks/current.md:110-113).
- Detail: src/harpia/skills/loader.py:109-117 resolves (skills_root/entry.source) and only asserts relative_to(skills_root); loader.py:247-253 then sets package_root = source.parent.resolve() from that resolved target and only asserts relative_to(skills_root), so the package root silently becomes the symlink target's directory. src/harpia/skills/materialization.py:111-123 repeats the pattern: expected is resolve()d, package_root = expected.parent, and the is_symlink() check at line 119 runs on skill.source which the loader already stored resolved (loader.py:358-376), so it cannot observe the lexical symlink; it only catches post-load swaps to outside the library (covered by tests/test_skill_materialization.py:229-242). By contrast references/ handling is strict: loader.py:215-219, 258-270 and materialization.py:144-149 lstat and reject every symlink component. Preconditions limiting severity to Low: attacker must place a symlink and target file inside the trusted skills library, the target frontmatter name must equal the entry id (loader.py:365-368), and targets outside the library root fail (probe P2). No production package uses symlinks; this is a containment-criterion deviation and hardening gap for crafted-package placement, not an outside-library disclosure.
- Potential solution: Derive the lexical package root from skills_root/entry.source parent without resolving the final components; lstat every component of the lexical source path (package directory and SKILL.md) and reject any symlink, mirroring the references-dir check at loader.py:258-270; then verify the resolved source parent equals the lexical package root. Apply the same lexical-component check in materialization.py before resolving. Add tests: SKILL.md symlink to sibling in-library package, package-dir symlink to in-library directory, both rejected at load and materialization.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 244.35056300717406
- Token usage: input: 2473; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.9; margin=0.83; probabilities: evidence_missing=0.07, reachable=0.9, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.87; margin=0.79; probabilities: defensive_only=0.08, overengineering=0.0, proportionate=0.87, scope_expansion=0.05, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

## Finding Low — SEC-004A-002

- Level: Low
- Position: 1
- Summary: Hardlinked reference files escape package-content containment because checks are path-based only
- Cause: Both loader and materializer validate references by lexical/resolved path and regular-file type only; a hardlink has a resolved path inside the package and is a regular file, so no inode/link-count check distinguishes it from genuine package content.
- Impact: A crafted package carrying a hardlink to a same-filesystem file outside the package (for example preserved by tar extraction into the library) has that external file's content read by the loader and copied into project skill targets by the materializer, disclosing out-of-package content to anyone receiving the materialized project.
- Evidence: Isolated probe P4: references/hard.md created with os.link() to secret.txt outside the package was ALLOWED; loader returned ('references/hard.md', 'TOP-SECRET-OUTSIDE-PKG'). Symlink equivalents were rejected (P3a/P12), showing the gap is specific to hardlinks/path-only validation.
- References:
  - src/harpia/skills/loader.py:223
  - src/harpia/skills/loader.py:271
  - src/harpia/skills/materialization.py:145
  - src/harpia/skills/materialization.py:154
  - .harpia/tasks/current.md:172
- Violated criterion: Acceptance criterion: Package containment - files escaping the package root (including via symlinks) are rejected (.harpia/tasks/current.md:172-173); included loader support enumerates only contained regular references/ files (.harpia/tasks/current.md:110-113).
- Detail: src/harpia/skills/loader.py:223-231 accepts any S_ISREG entry whose resolve() is relative to package_root - true for a hardlink, whose path is the in-package name; loader.py:271-276 then reads its content. src/harpia/skills/materialization.py:145-156 repeats lstat/resolve/source-match checks that a hardlink passes identically, then copies the bytes. Severity is Low and precondition-bound: creating the hardlink requires same-filesystem link creation privileges inside the trusted library tree (directly, or via an extracting tool that preserves tar hardlink entries pointing outside the package); Harpia itself performs no package extraction and wheel zip entries cannot represent hardlinks, so there is no delivery path in this diff itself. Recorded as a hardening observation: path-based containment cannot establish that bytes originated in the package.
- Potential solution: If crafted-package extraction into the library is ever supported, reject reference (and body) files with st_nlink > 1 or verify inode ownership against the source tree; otherwise explicitly document hardlinks as accepted residual consistent with the existing non-atomic read limitation. Add a regression probe/test pinning whichever behavior is chosen.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 284.95079299318604
- Token usage: input: 2022; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.91; probabilities: conflict=0.01, outside=0.04, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.82; margin=0.7; probabilities: evidence_missing=0.05, reachable=0.82, unclear=0.01, unreachable=0.12
  - solution_proportionality: choice=proportionate; dominant_probability=0.54; margin=0.19; probabilities: defensive_only=0.35, overengineering=0.03, proportionate=0.54, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.83; probabilities: aligned=0.91, mismatch=0.08, missing=0.01, unclear=0.0

## Finding Low — SEC-004A-003

- Level: Low
- Position: 2
- Summary: Deeply nested references/ tree crashes the loader with uncaught RecursionError instead of typed fail-closed error
- Cause: Reference enumeration is implemented as unbounded recursion (walk calls itself per directory level) and RecursionError is not wrapped into SkillResourceError, unlike OSError paths which are wrapped.
- Impact: A crafted package with ~1200-deep references nesting makes any load of that skill (contextual load, approved-plan resolution, composition) raise an unhandled RecursionError that escapes typed error handling in callers, crashing the tool call instead of failing closed with SkillResourceError. Nothing is written or materialized; impact is local availability/robustness of the load operation.
- Evidence: Isolated probe P6/P3: iterative creation of 1200 nested 'a' directories under references/ with a deep.md file; load_skill raised RecursionError (maximum recursion depth exceeded) propagated from loader.py:375 _load_package_files call, not SkillResourceError. Planning only catches SkillResourceError (planning.py:189-194).
- References:
  - src/harpia/skills/loader.py:201
  - src/harpia/skills/loader.py:222
  - src/harpia/skills/loader.py:203
  - src/harpia/skills/loader.py:375
  - src/harpia/skills/planning.py:189
  - .harpia/tasks/current.md:170
- Violated criterion: Acceptance criteria require fail-closed rejection of invalid packages (.harpia/tasks/current.md:170-173) through the loader's typed SkillResourceError contract; an unhandled RecursionError from package enumeration violates that fail-closed error boundary.
- Detail: src/harpia/skills/loader.py:201-237 defines recursive walk(); line 222 recurses into each subdirectory with no depth bound, while lines 203-214 wrap OSError from iterdir/lstat into SkillResourceError - RecursionError is a RuntimeError subclass and escapes. Callers such as src/harpia/skills/planning.py:189-194 (_load_selected) catch only SkillResourceError, so the crash surfaces above the intended boundary. related adjacent surface: loader.py:271-276 eagerly reads every reference file fully into memory on any load, so crafted oversized reference content is also consumed eagerly; the recursion crash is the confirmed deterministic failure. Severity Low: requires placing a deeply nested tree in the library, affects only loads of that package, and fails without writes.
- Potential solution: Rewrite _collect_reference_files iteratively with an explicit stack and a documented maximum depth (and optionally total file count/size budget), and/or wrap RecursionError alongside OSError into SkillResourceError at the walk boundary. Add a test with a deep (fixed-depth, e.g. 200+) references tree asserting SkillResourceError rather than RecursionError.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 260.92298500589095
- Token usage: input: 2111; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.87; probabilities: aligned=0.91, inconsistent=0.04, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.89; margin=0.79; probabilities: conflict=0.01, outside=0.1, unclear=0.0, within=0.89
  - reachability: choice=reachable; dominant_probability=0.85; margin=0.75; probabilities: evidence_missing=0.1, reachable=0.85, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.73; margin=0.54; probabilities: defensive_only=0.19, overengineering=0.01, proportionate=0.73, scope_expansion=0.07, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.84; probabilities: aligned=0.91, mismatch=0.07, missing=0.02, unclear=0.0

## Finding Informational — SEC-004A-004

- Level: Informational
- Position: 3
- Summary: Provenance fields are unauthenticated free text with no length bound and no verifying consumer
- Cause: SkillProvenance requires all three fields non-blank but imposes no max_length, URL/license format, or documented-derivation check; nothing in src/ consumes provenance for any trust or execution decision.
- Impact: No exploitable path in this diff: production registry carries zero provenance entries and no code path trusts the values. Residual risk is integrity of the audit record - a future or crafted registry entry could assert false source/license claims, or carry oversized strings retained in memory, and a downstream reader could mistake the declarative record for verified provenance.
- Evidence: Isolated probe P10: provenance with 5004-character source and license='anything' was accepted. Production check: grep -c 'provenance:' libraries/skills/registry.yml = 0; tests/test_skill_content_contract.py:111-120 asserts absence for all production skills. Search of src/ shows provenance consumed nowhere beyond the model (SkillSummary projection at loader.py:54-65 excludes it).
- References:
  - src/harpia/skills/models.py:65
  - src/harpia/skills/models.py:74
  - src/harpia/skills/models.py:38
  - src/harpia/skills/loader.py:54
  - .harpia/tasks/current.md:79
- Violated criterion: Task decision 5 (provenance only where external derivation is documented; do not invent provenance, .harpia/tasks/current.md:79-82) and included conditional all-or-nothing provenance model (.harpia/tasks/current.md:99) - the model enforces all-or-nothing shape but cannot enforce documented derivation; no production entry deviates.
- Detail: src/harpia/skills/models.py:65-84 defines SkillProvenance with min_length=1 and a non-blank strip validator but, unlike selector/id/source/description fields (models.py:38-40 max_length=64, 92-93 max_length=300, 117-118), no maximum length and no format constraint on source or license. YAML is loaded with safe_load (loader.py:95-99), so deserialization itself is safe; extra=forbid/strict/frozen (models.py:72) prevents field injection and mutation. Because SkillSummary (loader.py:54-65, 313-342) deliberately excludes provenance and no execution path reads it, unverified claims cannot influence loading, planning, or materialization in this diff. Informational hardening for any future consumer (card 004B listing/binding must not present provenance as authenticated).
- Potential solution: Add explicit max_length bounds to the three provenance fields for parity with other registry strings, and document in the model/module that provenance is unauthenticated declarative audit text, never a trust signal. If a future card surfaces provenance to users, present it as unverified registry claims.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 270.1459869858809
- Token usage: input: 2102; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.04, insufficient=0.04, unclear=0.0
  - scope_relation: choice=outside; dominant_probability=0.58; margin=0.19; probabilities: conflict=0.02, outside=0.58, unclear=0.01, within=0.39
  - reachability: choice=reachable; dominant_probability=0.7; margin=0.56; probabilities: evidence_missing=0.11, reachable=0.7, unclear=0.05, unreachable=0.14
  - solution_proportionality: choice=proportionate; dominant_probability=0.45; margin=0.07; probabilities: defensive_only=0.38, overengineering=0.02, proportionate=0.45, scope_expansion=0.15, unclear=0.0
  - criterion_relation: choice=mismatch; dominant_probability=0.43; margin=0.04; probabilities: aligned=0.16, mismatch=0.43, missing=0.39, unclear=0.02

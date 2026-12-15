---
participant_id: filesystem-reviewer
task_id: HARPIA-SKILL-PACKAGE-SCHEMA-004A
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: c0521a76c76697d53460d5b22a3a120a125293251fa55632f09557b91d173b7f
findings:
- id: FS-001
  level: Low
  position: 0
  summary: Package root derived from resolved source lets an in-library symlink escape the registered lexical package root
  cause: Loader resolves entry.source before deriving package_root and materializer derives expected/package_root from the resolved path, so a SKILL.md or package-directory symlink to another directory inside libraries/skills redefines the package root to the target instead of rejecting escape from the registered package directory.
  impact: A symlinked package in the library silently loads and materializes the target directory's SKILL.md and references/ under the registered skill id. Containment to the library root still holds and a registered sibling is partly mitigated by the metadata name==id check, but an unregistered in-library target directory with a matching frontmatter name is accepted as the package.
  potential_solution: Derive package_root lexically from the registered source (skills_root/entry.source).parent and require the resolved source to equal that lexical path, lstat-ing every component from skills_root down to SKILL.md and rejecting symlinks, mirroring the references/ treatment. Alternatively, if in-library symlinks are intended to be allowed, document that policy explicitly, narrow the acceptance wording, and add tests pinning sibling-symlink acceptance. Add loader and materializer tests for SKILL.md -> sibling inside library and package-dir -> sibling inside library.
  references:
  - src/harpia/skills/loader.py:109
  - src/harpia/skills/loader.py:247
  - src/harpia/skills/loader.py:79
  - src/harpia/skills/materialization.py:111
  - src/harpia/skills/materialization.py:144
  - tests/test_skill_loader.py:183
  - .harpia/tasks/current.md:172
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: FS-002
  level: Low
  position: 1
  summary: Materializer revalidation accepts any in-package relative path, not only SKILL.md and references/**
  cause: _validated_package_files checks that relative paths are non-empty, non-absolute and free of '..' components and that the candidate resolves inside package_root with matching provenance, but it never restricts the path to the loader's package contract (exactly SKILL.md plus references/...).
  impact: A hand-built or forged Skill object (the materializer tests themselves treat forged Skill objects as the adversarial input via dataclasses.replace) can cause the materializer to copy any regular file stored under the package directory into the destination skill directory, e.g. extra.txt or scripts/run.sh at the package root, expanding the materialized set beyond what the loader enumerated. Writes remain confined to the destination skill directory and project root by the POSIX path checks and the bounded writer, so this is a set-expansion/provenance deviation, not an outside-root write.
  potential_solution: Restrict accepted relative paths to exactly 'SKILL.md' or paths whose first component is 'references' (using the normalized form for both validation and appending), and reject backslashes/empty components uniformly (append normalized, not the raw relative). Add materializer tests rejecting forged package_files entries such as 'extra.txt' and 'scripts/run.sh' while keeping nested references/sub/deep.md valid.
  references:
  - src/harpia/skills/materialization.py:129
  - src/harpia/skills/materialization.py:142
  - src/harpia/skills/materialization.py:176
  - src/harpia/skills/materialization.py:193
  - src/harpia/skills/loader.py:245
  - src/harpia/skills/loader.py:257
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: FS-003
  level: Low
  position: 2
  summary: Wheel flat references/* globs cannot ship loader-valid nested or hidden reference files; packaging test guards current tree but is vacuous today
  cause: pyproject declares only flat 'references/*' data-files per skill, while the loader recursively enumerates references/ including subdirectories and dotfiles. Setuptools glob '*' matches a subdirectory entry (build error) and simply does not match dotfiles, so the distributable package contract is narrower than the loader/materializer contract.
  impact: Today no production references files exist, so no shipped content is lost. For any future loader-valid package with references/sub/deep.md the wheel build fails loudly, and with references/.hidden.md the wheel silently omits the file (build succeeds with a partial package). The dynamic packaging test does catch both cases for files present in the repo at test time, so the failure is loud in CI rather than a silent release — but the delivered packaging still does not satisfy 'wheel contains every package file' for the full loader-supported set, and the guard currently passes vacuously because the production tree has zero references files.
  potential_solution: 'Align the contracts one way or the other: either restrict the loader/materializer to flat, visible reference files (reject subdirectories and dotfiles under references/ with a clear error) matching the wheel globs, or implement recursive wheel packaging that preserves subpaths (e.g. generated per-file data-files entries for nested destinations) and add a packaging fixture/assertion proving a nested and a hidden reference file survive the wheel and installed load equals repository load. Until then, record the flat-only limitation next to the loader''s recursive enumeration so future package authors do not assume nested references ship.'
  references:
  - pyproject.toml:44
  - src/harpia/skills/loader.py:201
  - src/harpia/skills/loader.py:221
  - tests/test_skill_loader.py:460
  - tests/test_skill_packaging.py:18
  - tests/test_skill_packaging.py:98
  - tests/test_skill_packaging.py:126
  - .harpia/tasks/current.md:161
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: FS-004
  level: Low
  position: 3
  summary: Deeply nested references/ crashes loader with uncaught RecursionError instead of SkillResourceError
  cause: _collect_reference_files implements directory walking recursively and only converts OSError around iterdir/lstat into SkillResourceError; exceeding Python's recursion limit on a deep references/ tree propagates RecursionError to callers that expect the fail-closed SkillResourceError contract.
  impact: 'A hostile or accidental references/ tree deeper than roughly 1000 single-character directories breaks the loader''s error contract: callers handling SkillResourceError/SkillRegistryError do not catch RecursionError, so loading fails with an unhandled crash rather than a clean resource error. Requires write access to the library to create such a tree (or a future committed package with extreme nesting, which path-length limits make cumbersome), hence Low.'
  potential_solution: Rewrite walk iteratively with an explicit stack (preserving the final collected.sort at loader.py:238 for determinism) and/or impose an explicit maximum references depth, wrapping RecursionError and OSError into SkillResourceError. Add a regression test with a deep references tree asserting SkillResourceError (or successful bounded load) rather than RecursionError.
  references:
  - src/harpia/skills/loader.py:1
  - src/harpia/skills/loader.py:201
  - src/harpia/skills/loader.py:222
  - src/harpia/skills/materialization.py:145
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: FS-005
  level: Informational
  position: 4
  summary: 'Per-file revalidation is snapshot-based: post-load additions are silently omitted and check-to-read remains path-based (TOCTOU)'
  cause: Materializer revalidates only the files recorded at load time and reads them by resolved path after lstat/resolve checks; it does not re-enumerate references/ at materialization time and does not use descriptor-relative no-follow reads, so the directory contents at check time and at read time can differ.
  impact: 'Informational residual, largely inherited from the pre-existing single-file design and already noted in project context: a reference file added between load and materialization is silently absent from the materialized package (partial package with no error), a file replaced by a symlink between check and read could be followed, and a file replaced by different regular content is read fresh rather than the loaded snapshot. Exploitation requires concurrent write access to the trusted library between load, check and read; listed-file symlink swaps at materialization time ARE rejected (probe D), and the bounded writer revalidates destination containment at write time.'
  potential_solution: Either document snapshot semantics explicitly ('materialization copies exactly the files recorded at load; concurrent library changes are not re-enumerated') or re-enumerate references/ during materialization and fail closed if the on-disk set differs from the loaded set. If the threat model ever treats the library directory as attacker-writable concurrently, switch reads to descriptor-relative no-follow opens (os.open with dir_fd/O_NOFOLLOW per component) in both loader and materializer; otherwise keep the accepted residual recorded alongside the new references code paths.
  references:
  - src/harpia/skills/materialization.py:129
  - src/harpia/skills/materialization.py:147
  - src/harpia/skills/materialization.py:156
  - src/harpia/skills/loader.py:183
  - .harpia/context/current_state.md:500
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-SKILL-PACKAGE-SCHEMA-004A
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: c0521a76c76697d53460d5b22a3a120a125293251fa55632f09557b91d173b7f

## Finding Low — FS-001

- Level: Low
- Position: 0
- Summary: Package root derived from resolved source lets an in-library symlink escape the registered lexical package root
- Cause: Loader resolves entry.source before deriving package_root and materializer derives expected/package_root from the resolved path, so a SKILL.md or package-directory symlink to another directory inside libraries/skills redefines the package root to the target instead of rejecting escape from the registered package directory.
- Impact: A symlinked package in the library silently loads and materializes the target directory's SKILL.md and references/ under the registered skill id. Containment to the library root still holds and a registered sibling is partly mitigated by the metadata name==id check, but an unregistered in-library target directory with a matching frontmatter name is accepted as the package.
- Evidence: Supplemental probe A in /tmp/opencode/HARPIA-SKILL-PACKAGE-SCHEMA-004A/filesystem-reviewer/probe_fs_gate.py: linked/SKILL.md -> victim/SKILL.md (victim body named 'linked') LOADED with source and package_root under victim/ and files [SKILL.md, references/v.md], and MATERIALIZE planned .opencode/skills/linked/SKILL.md plus references/v.md. Probe B: dirlinked as symlink to realpkg/ likewise LOADED and planned realpkg references under dirlinked. Contrast probe D: the same kind of symlink created AFTER load is rejected by the materializer, so pre-load and post-load symlinks are treated inconsistently. Probe I confirmed a symlink to a sibling-prefix directory outside the library (skills-evil) IS rejected, so component-wise library containment works; the gap is only package-level containment.
- References:
  - src/harpia/skills/loader.py:109
  - src/harpia/skills/loader.py:247
  - src/harpia/skills/loader.py:79
  - src/harpia/skills/materialization.py:111
  - src/harpia/skills/materialization.py:144
  - tests/test_skill_loader.py:183
  - .harpia/tasks/current.md:172
- Violated criterion: Task acceptance: 'Package containment: files escaping the package root (including via symlinks) are rejected' and Included: 'package root derived from the registered source; optional contained references/ files ... symlink escapes rejected'.
- Detail: _resolved_source (loader.py:109-117) returns (skills_root/entry.source).resolve() checked only with relative_to(skills_root). _load_package_files (loader.py:247-256) then sets package_root = source.parent.resolve(), so the containment check at 248-253 is tautological with respect to the lexical package directory in entry.source. Skill.package_root (loader.py:79-83) likewise returns the resolved source's parent. In materialization.py:111-123 expected is also resolved, package_root = expected.parent, and the is_symlink check at 119-120 runs on skill.source, which for loader-produced skills is already the resolved target path, so it cannot detect the original symlink. The per-file lstat walk (materialization.py:144-149) starts at the resolved package_root and only inspects components below it, so neither the SKILL.md symlink nor a symlinked package directory above references/ is seen. Existing test test_symlinked_selected_skill_cannot_escape_root (tests/test_skill_loader.py:183-195) only covers a symlink to outside the library, not to a sibling/unregistered directory inside it. Threat is bounded: the target must be inside the library, a truly registered sibling skill would normally fail the metadata name==id check in load() (loader.py:365-368), and placing a symlink requires write access to the trusted library; hence Low rather than higher.
- Potential solution: Derive package_root lexically from the registered source (skills_root/entry.source).parent and require the resolved source to equal that lexical path, lstat-ing every component from skills_root down to SKILL.md and rejecting symlinks, mirroring the references/ treatment. Alternatively, if in-library symlinks are intended to be allowed, document that policy explicitly, narrow the acceptance wording, and add tests pinning sibling-symlink acceptance. Add loader and materializer tests for SKILL.md -> sibling inside library and package-dir -> sibling inside library.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 333.9755210035946
- Token usage: input: 2536; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.92; margin=0.86; probabilities: evidence_missing=0.06, reachable=0.92, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.89; margin=0.84; probabilities: defensive_only=0.04, overengineering=0.02, proportionate=0.89, scope_expansion=0.05, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

## Finding Low — FS-002

- Level: Low
- Position: 1
- Summary: Materializer revalidation accepts any in-package relative path, not only SKILL.md and references/**
- Cause: _validated_package_files checks that relative paths are non-empty, non-absolute and free of '..' components and that the candidate resolves inside package_root with matching provenance, but it never restricts the path to the loader's package contract (exactly SKILL.md plus references/...).
- Impact: A hand-built or forged Skill object (the materializer tests themselves treat forged Skill objects as the adversarial input via dataclasses.replace) can cause the materializer to copy any regular file stored under the package directory into the destination skill directory, e.g. extra.txt or scripts/run.sh at the package root, expanding the materialized set beyond what the loader enumerated. Writes remain confined to the destination skill directory and project root by the POSIX path checks and the bounded writer, so this is a set-expansion/provenance deviation, not an outside-root write.
- Evidence: Probe C: loader files were only [SKILL.md] for a package containing extra.txt and scripts/run.sh at its root, but after adding SkillPackageFile entries for those two paths the materializer ACCEPTED and planned [.opencode/skills/packed/SKILL.md, .opencode/skills/packed/extra.txt, .opencode/skills/packed/scripts/run.sh]. Probe C2 confirmed the existing traversal defenses do work on POSIX for the checked forms: 'references/../../evil.txt', '../evil.txt' and '/etc/passwd' were all REJECTED; 'references\\..\\evil.txt' was accepted as a literal backslash filename on Linux, illustrating that validation is PurePosixPath-based while target construction at materialization.py:193 uses platform Path().
- References:
  - src/harpia/skills/materialization.py:129
  - src/harpia/skills/materialization.py:142
  - src/harpia/skills/materialization.py:176
  - src/harpia/skills/materialization.py:193
  - src/harpia/skills/loader.py:245
  - src/harpia/skills/loader.py:257
- Violated criterion: Task Included/acceptance: loader loads SKILL.md plus contained references/ files, and 'Materialization copies whole packages' — the whole package as enumerated by the loader, not arbitrary in-package files added to a Skill object afterwards.
- Detail: Loader contract is explicit: _load_package_files docstring (loader.py:245) 'Load the SKILL.md body file plus any contained references/ files' and only references/ is walked (loader.py:257-276). Materializer docstring (materialization.py:176-179) repeats 'SKILL.md plus any contained references/ files'. But _validated_package_files (materialization.py:129-156) only validates candidate_parts for emptiness/absolute/'..' (132-137), de-duplicates the normalized path (138-141), rejects symlink components below package_root (144-149), containment (150-151) and provenance equality with the resolved candidate (152-153). Any relative path whose file exists under package_root therefore passes, including paths outside references/. The separate check at 157 only ensures some entry normalizes to exactly 'SKILL.md'; additional arbitrary entries are unchecked. Secondary note: validation parses PurePosixPath (131) while the destination is built with platform Path(relative_path) (193) and candidate with package_root.joinpath (142); on a platform where backslash is a separator the single POSIX part 'references\\..\\evil.txt' would be reinterpreted, although the bounded writer still confines the final target to the project root. Loader-generated relative paths join names with '/' (loader.py:231) and cannot contain backslash on such a platform, so this separator asymmetry only matters for forged objects, same reachability as the main issue.
- Potential solution: Restrict accepted relative paths to exactly 'SKILL.md' or paths whose first component is 'references' (using the normalized form for both validation and appending), and reject backslashes/empty components uniformly (append normalized, not the raw relative). Add materializer tests rejecting forged package_files entries such as 'extra.txt' and 'scripts/run.sh' while keeping nested references/sub/deep.md valid.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 248.51396400481462
- Token usage: input: 2577; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.92; probabilities: conflict=0.02, outside=0.03, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.95; margin=0.92; probabilities: evidence_missing=0.03, reachable=0.95, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.94; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.96, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.83; probabilities: aligned=0.91, mismatch=0.08, missing=0.01, unclear=0.0

## Finding Low — FS-003

- Level: Low
- Position: 2
- Summary: Wheel flat references/* globs cannot ship loader-valid nested or hidden reference files; packaging test guards current tree but is vacuous today
- Cause: pyproject declares only flat 'references/*' data-files per skill, while the loader recursively enumerates references/ including subdirectories and dotfiles. Setuptools glob '*' matches a subdirectory entry (build error) and simply does not match dotfiles, so the distributable package contract is narrower than the loader/materializer contract.
- Impact: Today no production references files exist, so no shipped content is lost. For any future loader-valid package with references/sub/deep.md the wheel build fails loudly, and with references/.hidden.md the wheel silently omits the file (build succeeds with a partial package). The dynamic packaging test does catch both cases for files present in the repo at test time, so the failure is loud in CI rather than a silent release — but the delivered packaging still does not satisfy 'wheel contains every package file' for the full loader-supported set, and the guard currently passes vacuously because the production tree has zero references files.
- Evidence: Repository check: find libraries/skills -path '*/references/*' returns nothing and there are no references directories. Probe F: loader enumerated [SKILL.md, references/.hdir/h.md, references/.hidden.md, references/sub/deep.md, references/top.md] while glob('.../references/*') returned only top.md plus the 'sub' directory entry, and Path.rglob('*') returned all regular files including hidden ones. Mini-wheel probe in the isolated workspace using the identical data-files pattern: with references/sub/deep.md present uv build failed with "error: can't copy 'libraries/skills/packed/references/sub': doesn't exist or not a regular file"; with only top.md and .hidden.md present the build succeeded and the wheel contained only top.md (hidden file silently omitted). Packaging test assessment: _expected_package_files uses references_dir.rglob('*') keeping regular non-symlink files (tests/test_skill_packaging.py:36-39), which per probe F includes nested and hidden files, and test_wheel_contains_and_loads_every_registered_skill asserts exact set equality wheel_skill_files == expected_files (lines 98-103), so a nested or hidden file present in the repo WILL fail this test (nested at build, hidden at the set assertion). The guard is therefore real for the current tree, but vacuous today (no references files to guard) and the installed-load loop (lines 126-134) never compares repo-loaded vs installed-loaded package_files sets.
- References:
  - pyproject.toml:44
  - src/harpia/skills/loader.py:201
  - src/harpia/skills/loader.py:221
  - tests/test_skill_loader.py:460
  - tests/test_skill_packaging.py:18
  - tests/test_skill_packaging.py:98
  - tests/test_skill_packaging.py:126
  - .harpia/tasks/current.md:161
- Violated criterion: Task acceptance: 'repository and installed/wheel roots load the same schema-v2 registry and every package file' and Included: 'Packaging: pyproject.toml data-files so the wheel contains every package file'.
- Detail: Loader support is explicitly recursive: _collect_reference_files walks subdirectories (loader.py:221-222 walk on S_ISDIR) and iterdir includes dotfiles (loader.py:203, 208-231); tests pin this with references/sub/c.md (tests/test_skill_loader.py:460-478) and materialization copies references/sub/deep.md (tests/test_skill_materialization.py:257-287). Against that, every pyproject entry is flat, e.g. pyproject.toml:44 'libraries/skills/api-contract-change/references/*' mapped to a single references destination dir, repeated for all 75 skills. Setuptools data-files cannot preserve nested subpaths through that single flat destination, and '*' matches the subdirectory name itself, producing the build error observed in the mini-wheel probe rather than a recursive copy. The packaging test is the only thing aligning the two contracts: its docstring (tests/test_skill_packaging.py:19-23) states a future references file breaks the test until packaging covers it, and the exact-equality assertion (98-103) plus rglob-based expected set (36-39) do enforce that for repo-present files, including dotfiles which rglob('*') includes (probe F) even though glob('*') excludes them. Residual gaps: (1) with zero references files in production the assertion compares only SKILL.md/README/registry and proves nothing about references handling; (2) the test exercises only the production tree, so an author adding a nested file must first hit a red build/test and then solve recursive data-files packaging, which the current single-destination-per-skill layout cannot express for arbitrary depth; (3) lines 126-134 assert installed skills' package files exist on the installed disk but never compare against the repository-loaded sets, relying entirely on the earlier name-set equality.
- Potential solution: Align the contracts one way or the other: either restrict the loader/materializer to flat, visible reference files (reject subdirectories and dotfiles under references/ with a clear error) matching the wheel globs, or implement recursive wheel packaging that preserves subpaths (e.g. generated per-file data-files entries for nested destinations) and add a packaging fixture/assertion proving a nested and a hidden reference file survive the wheel and installed load equals repository load. Until then, record the flat-only limitation next to the loader's recursive enumeration so future package authors do not assume nested references ship.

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

## Finding Low — FS-004

- Level: Low
- Position: 3
- Summary: Deeply nested references/ crashes loader with uncaught RecursionError instead of SkillResourceError
- Cause: _collect_reference_files implements directory walking recursively and only converts OSError around iterdir/lstat into SkillResourceError; exceeding Python's recursion limit on a deep references/ tree propagates RecursionError to callers that expect the fail-closed SkillResourceError contract.
- Impact: A hostile or accidental references/ tree deeper than roughly 1000 single-character directories breaks the loader's error contract: callers handling SkillResourceError/SkillRegistryError do not catch RecursionError, so loading fails with an unhandled crash rather than a clean resource error. Requires write access to the library to create such a tree (or a future committed package with extreme nesting, which path-length limits make cumbersome), hence Low.
- Evidence: Probe J with depth 1100 one-character directories under references/ (total path well under PATH_MAX): 'deep RecursionError uncaught: maximum recursion depth exceeded' from load_skill, not SkillResourceError. Code: walk() recurses at loader.py:222 (walk(entry_path, relative_parts)) with no depth bound, and the only handlers are except OSError around iterdir (202-207) and lstat (209-214).
- References:
  - src/harpia/skills/loader.py:1
  - src/harpia/skills/loader.py:201
  - src/harpia/skills/loader.py:222
  - src/harpia/skills/materialization.py:145
- Violated criterion: Loader module contract 'Fail-closed repository and installed-resource skill loader' (loader.py:1) and task acceptance that package containment problems are rejected — rejection should surface as the typed SkillResourceError used throughout the loader, not an escaping RecursionError.
- Detail: The walk is recursive in _collect_reference_files (loader.py:201-239): each subdirectory level adds a Python frame via walk(entry_path, relative_parts) at line 222, and collected results are sorted at line 238 only after the walk completes. There is no maximum depth, no iterative stack, and no RecursionError handling; iterdir/lstat failures are wrapped (204-214) but recursion exhaustion is not an OSError. A 1100-deep tree of one-character names needs only ~2200 path characters, comfortably within filesystem limits, as demonstrated by the probe. The materializer side is iterative per path component (materialization.py:145-149) and would not hit this, so the crash is loader-specific. Symlink loops are not the vector here — symlinked directories are rejected at loader.py:215-219 before recursing — this is plain deep nesting.
- Potential solution: Rewrite walk iteratively with an explicit stack (preserving the final collected.sort at loader.py:238 for determinism) and/or impose an explicit maximum references depth, wrapping RecursionError and OSError into SkillResourceError. Add a regression test with a deep references tree asserting SkillResourceError (or successful bounded load) rather than RecursionError.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 250.75736598228104
- Token usage: input: 2167; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.87; probabilities: aligned=0.91, inconsistent=0.04, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.79; margin=0.6; probabilities: conflict=0.01, outside=0.19, unclear=0.01, within=0.79
  - reachability: choice=reachable; dominant_probability=0.69; margin=0.5; probabilities: evidence_missing=0.19, reachable=0.69, unclear=0.03, unreachable=0.09
  - solution_proportionality: choice=proportionate; dominant_probability=0.62; margin=0.34; probabilities: defensive_only=0.28, overengineering=0.01, proportionate=0.62, scope_expansion=0.08, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.76; margin=0.58; probabilities: aligned=0.76, mismatch=0.18, missing=0.05, unclear=0.01

## Finding Informational — FS-005

- Level: Informational
- Position: 4
- Summary: Per-file revalidation is snapshot-based: post-load additions are silently omitted and check-to-read remains path-based (TOCTOU)
- Cause: Materializer revalidates only the files recorded at load time and reads them by resolved path after lstat/resolve checks; it does not re-enumerate references/ at materialization time and does not use descriptor-relative no-follow reads, so the directory contents at check time and at read time can differ.
- Impact: Informational residual, largely inherited from the pre-existing single-file design and already noted in project context: a reference file added between load and materialization is silently absent from the materialized package (partial package with no error), a file replaced by a symlink between check and read could be followed, and a file replaced by different regular content is read fresh rather than the loaded snapshot. Exploitation requires concurrent write access to the trusted library between load, check and read; listed-file symlink swaps at materialization time ARE rejected (probe D), and the bounded writer revalidates destination containment at write time.
- Evidence: Probe E: after loading a package with references/a.md, adding references/new-after-load.md and planning materialization produced only [SKILL.md, references/a.md] with no error — the addition is silently omitted. Probe D: replacing references/a.md with a symlink to an outside file AFTER load was REJECTED by the materializer, confirming listed-file revalidation works. Code: _validated_package_files loops only over skill.package_files (materialization.py:129), lstats components (147-149), resolves (150), compares provenance (152), re-lstats (154), then read_bytes on the resolved path (156) — a fresh path traversal at read time, not a held file descriptor. Loader similarly reads by path (_read_package_text loader.py:183-187, called at 255 and 275). Context already accepts this class of residual for the single-file path: current_state records the materializer 'does not provide independent provenance authentication or an atomic descriptor-relative read guarantee'.
- References:
  - src/harpia/skills/materialization.py:129
  - src/harpia/skills/materialization.py:147
  - src/harpia/skills/materialization.py:156
  - src/harpia/skills/loader.py:183
  - .harpia/context/current_state.md:500
- Violated criterion: Task acceptance 'Materialization copies whole packages' is met for the loaded snapshot; this finding records that 'whole' is snapshot-relative (post-load additions excluded, post-load replacements read fresh) and that the check/use race window from the pathsafety focus remains unmitigated for the new references files, proportional to a trusted-library threat model.
- Detail: Positive behavior verified by probes and tests: post-load symlink substitution of a listed reference is rejected (probe D; materialization.py:147-155 component lstat walk before read), deletions fail loudly via lstat OSError wrapped at materialization.py:160-164, and content is re-read fresh rather than trusting package_file.content (156 vs loader snapshot at loader.py:275), which is the intended revalidation philosophy. The gaps are the complement: (1) no re-enumeration — the loop at materialization.py:127-159 iterates the recorded tuple only, so new files under references/ are invisible and the resulting on-disk package can be silently partial, distinct from the declared per-file preservation of existing destination targets; (2) TOCTOU — between the lstat walk (147), resolve (150) and read_bytes(resolved) (156) an actor with write access to the library could swap a component for a symlink, and read_bytes re-traverses the path; the same pattern exists in the loader (iterdir/lstat at 203-214 then read at 275). Hard links inside the package pointing at in-filesystem files outside it are likewise indistinguishable by path-based checks (both loader and materializer treat the in-package path as authoritative). Given the library is trusted installed content and project context already accepts the descriptor-relative residual for the pre-existing single-file flow, this is Informational rather than a blocking defect.
- Potential solution: Either document snapshot semantics explicitly ('materialization copies exactly the files recorded at load; concurrent library changes are not re-enumerated') or re-enumerate references/ during materialization and fail closed if the on-disk set differs from the loaded set. If the threat model ever treats the library directory as attacker-writable concurrently, switch reads to descriptor-relative no-follow opens (os.open with dir_fd/O_NOFOLLOW per component) in both loader and materializer; otherwise keep the accepted residual recorded alongside the new references code paths.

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

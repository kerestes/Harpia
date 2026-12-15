---
participant_id: reviewer-2
task_id: HARPIA-SKILL-PACKAGE-SCHEMA-004A
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: f3741b27422f662476283316e64666628d2b6730004a48934b0ef705ad399cf7
findings:
- id: R2-SKILL-001
  level: Medium
  position: 0
  summary: A registered SKILL.md symlink can silently change the package root
  cause: The loader resolves the registered source path before deriving the package root. `_resolved_source` calls `resolve()` and `_load_package_files` then uses `source.parent`, so a source declared as `foo/SKILL.md` that symlinks to `bar/SKILL.md` is treated as the bar package rather than rejected as escaping the foo package root.
  impact: A registry entry can load and materialize another package's body and references under the entry's skill ID. This violates package containment and makes package identity depend on mutable symlink targets; a package can therefore acquire content that was not contained by the registered package directory while remaining inside the library root.
  potential_solution: Preserve the lexical registered source path and derive the package root from its registered parent before resolving. Reject a symlink at the registered SKILL.md path (and any symlinked package-parent component), or otherwise require the resolved body and every package file to remain under that original package root; apply the same invariant immediately before materialization.
  references:
  - src/harpia/skills/loader.py:109
  - src/harpia/skills/loader.py:242
  - src/harpia/skills/materialization.py:111
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-SKILL-PACKAGE-SCHEMA-004A
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: f3741b27422f662476283316e64666628d2b6730004a48934b0ef705ad399cf7

## Finding Medium — R2-SKILL-001

- Level: Medium
- Position: 0
- Summary: A registered SKILL.md symlink can silently change the package root
- Cause: The loader resolves the registered source path before deriving the package root. `_resolved_source` calls `resolve()` and `_load_package_files` then uses `source.parent`, so a source declared as `foo/SKILL.md` that symlinks to `bar/SKILL.md` is treated as the bar package rather than rejected as escaping the foo package root.
- Impact: A registry entry can load and materialize another package's body and references under the entry's skill ID. This violates package containment and makes package identity depend on mutable symlink targets; a package can therefore acquire content that was not contained by the registered package directory while remaining inside the library root.
- Evidence: Supplemental isolated fixture: with registry source `foo/SKILL.md` and `foo/SKILL.md -> ../bar/SKILL.md`, `load_skill('foo', fixture)` returned source `.../libraries/skills/bar/SKILL.md`, package_root `.../libraries/skills/bar`, and the bar body, without raising. The implementation explicitly resolves the source at src/harpia/skills/loader.py:109-117 and derives package_root from that resolved source at src/harpia/skills/loader.py:242-253. The materialization recheck compares against the same resolved provenance and therefore does not restore the registered-directory boundary.
- References:
  - src/harpia/skills/loader.py:109
  - src/harpia/skills/loader.py:242
  - src/harpia/skills/materialization.py:111
- Violated criterion: Package containment: files escaping the package root (including via symlinks) are rejected; the package root is derived from the registered source.
- Detail: The acceptance boundary is not only library-root containment: package files must remain within the package directory represented by the registered source. The current sequence first canonicalizes `foo/SKILL.md` to `bar/SKILL.md`, then defines the package root as `bar`, so both the loader and materializer lose knowledge that the registry declared `foo`. This is directly observable on a synthetic fixture and does not depend on production data containing symlinks. It also means adding references under bar changes what foo loads. The existing reference walker rejects symlinks inside references, but that protection is bypassed for the registered body path itself because the body symlink is resolved before package enumeration.
- Potential solution: Preserve the lexical registered source path and derive the package root from its registered parent before resolving. Reject a symlink at the registered SKILL.md path (and any symlinked package-parent component), or otherwise require the resolved body and every package file to remain under that original package root; apply the same invariant immediately before materialization.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 320.03392197657377
- Token usage: input: 1940; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.63; probabilities: evidence_missing=0.16, reachable=0.79, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.91; probabilities: defensive_only=0.04, overengineering=0.0, proportionate=0.95, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

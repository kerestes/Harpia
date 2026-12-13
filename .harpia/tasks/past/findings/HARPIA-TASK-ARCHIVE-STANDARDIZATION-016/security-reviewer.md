---
participant_id: security-reviewer
task_id: HARPIA-TASK-ARCHIVE-STANDARDIZATION-016
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 23e43b320a10021733265638556e64a8a4d9ad41e5ed8a7f8516810d467e9a92
findings:
- id: SSEC-001
  level: Low
  position: 0
  summary: Hostile legacy YAML can crash or exhaust the migration before its structured zero-write abort
  cause: parse_yaml_mapping catches only yaml.YAMLError, the loose scalar parser converts arbitrary digit strings with int(), load_records applies no pre-parse size, nesting, alias, or duplicate-key bound, and the top-header UTF-8 decode at line 630 is uncontained per record.
  impact: A legacy past file crafted with an oversized integer, deep nesting, non-UTF-8 header bytes, or anchor expansion can abort the operator run with a traceback or consume disproportionate CPU/memory instead of producing the designed unresolved-file list. Crashes during load/build occur before writes, so integrity is preserved and no code execution was observed, but migration availability is lost.
  potential_solution: 'Contain parsing per record: enforce a generous legacy header byte cap before parsing (output stays capped at 4096 bytes), count YAML compose nodes plus anchors/aliases/depth and reject duplicate keys over set limits as unresolved, avoid int() on unbounded digit strings, catch ValueError, RecursionError, UnicodeDecodeError, and OSError from header decode/parse per file and record them as unresolved, then re-run preflight in a disposable copy with hostile fixtures.'
  references:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:183-184
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:249-257
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:604-642
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1228-1245
  - .harpia/tasks/current.md:82-91
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: SSEC-002
  level: Low
  position: 1
  summary: Migration script follows symlinks for the past chain, source files, and predictable staging files
  cause: load_records uses glob and read_bytes without lstat/is_symlink/is-regular checks, main accepts a symlinked past directory through is_dir, and apply_plan writes staging content with write_bytes to predictable .standardize-<pid>-<index>.tmp names, all of which follow symlinks; this departs from the fail-closed past_search handling for the same directory.
  impact: If a checkout contains a planted symlink, the script can read an outside target file as a task body and copy that content into a repository past file, operate through a symlinked past directory, or follow a preplanted staging symlink and overwrite an operator-writable file outside past with staged task content. Destination os.replace itself replaces a symlink rather than following it, and the actual HEAD/current corpus contains zero symlinks, so no exploitation occurred in this run.
  potential_solution: 'Mirror past_search before any read or write: lstat every .harpia/tasks/past chain component and each *.md entry and mark symlink, non-regular, directory, or unreadable entries unresolved with zero writes; create staging files with tempfile.mkstemp-style O_EXCL/no-follow semantics inside past instead of predictable write_bytes paths; revalidate source and destination lstat state immediately before replace and unlink.'
  references:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:602-631
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1103-1128
  - src/harpia/tasks/past_search.py:71-85
  - src/harpia/tasks/past_search.py:249-266
  - .harpia/context/architecture.md:476-480
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: SSEC-003
  level: Informational
  position: 2
  summary: Apply replace loop has no rollback if a mid-apply filesystem failure occurs after earlier replacements
  cause: apply_plan gates only on the precomputed plan, then os.replace operates sequentially with cleanup limited to remaining staging temp files; already-replaced destinations are not journaled or restored on OSError, and departing-source overlaps rely on every staged file being replaced successfully.
  impact: A mid-apply failure can leave a mixed pre- and post-migration tree requiring manual or git recovery, and a rerun can then see both a source and its new destination as inputs. In a hypothetical overlapping plan, failure after overwriting a departing source but before replacing its staged content could lose that original outside git. The actual run reported zero collisions and zero departing-source overlaps, bodies remain in git HEAD, so this is informational for the completed corpus.
  potential_solution: For any reuse, preflight lstat every destination as absent or a departing regular source, keep a rollback journal from Record.raw or staged originals, and on replace failure restore already-replaced paths, remove newly created destinations that were absent before apply, clean only self-created staging files, and report the resumable state explicitly.
  references:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1103-1133
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1029-1045
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1228-1245
  - .harpia/tasks/current.md:132-135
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
- Task: HARPIA-TASK-ARCHIVE-STANDARDIZATION-016
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 23e43b320a10021733265638556e64a8a4d9ad41e5ed8a7f8516810d467e9a92

## Finding Low — SSEC-001

- Level: Low
- Position: 0
- Summary: Hostile legacy YAML can crash or exhaust the migration before its structured zero-write abort
- Cause: parse_yaml_mapping catches only yaml.YAMLError, the loose scalar parser converts arbitrary digit strings with int(), load_records applies no pre-parse size, nesting, alias, or duplicate-key bound, and the top-header UTF-8 decode at line 630 is uncontained per record.
- Impact: A legacy past file crafted with an oversized integer, deep nesting, non-UTF-8 header bytes, or anchor expansion can abort the operator run with a traceback or consume disproportionate CPU/memory instead of producing the designed unresolved-file list. Crashes during load/build occur before writes, so integrity is preserved and no code execution was observed, but migration availability is lost.
- Evidence: Isolated probe probe_hostile.py: a 5000-digit integer raised uncaught ValueError in both parse_yaml_mapping and parse_loose_header; 2000-deep nesting raised uncaught RecursionError after about 2.0s; a bounded 7-level anchor input expanded to 2097152 leaves in 0.488s; duplicate keys silently kept the last value. The actual HEAD corpus was clean: 152 files, maximum header 2418 bytes, 0 anchor-like, 0 duplicate-key, 0 large-integer, and 0 non-UTF-8 headers. yaml.safe_load plus loose fallback safely treated a python/object tag as text, so no code execution is claimed.
- References:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:183-184
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:249-257
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:604-642
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1228-1245
  - .harpia/tasks/current.md:82-91
- Violated criterion: Task Included/Acceptance: preflight aborts with zero writes if any file is unresolved or any destination collides, with an abort list instead of guessing on unsafe shapes; a hostile header should become a per-file unresolved entry, not an unhandled exception or resource exhaustion.
- Detail: Threat model is local and preconditioned: an attacker who can commit or plant a legacy file under .harpia/tasks/past in a checkout the operator chooses to migrate, then trigger the operator-run one-off script. There is no network input and safe_load prevents arbitrary object construction, which the probe confirmed. The defect is robustness of the parser boundary: Python int conversion limits and recursion limits surface as ValueError/RecursionError outside the YAMLError handler; PyYAML alias expansion is unbounded; duplicate keys resolve last-wins without detection. Because load_records and build_plan complete before apply_plan is called, these failures fail closed with respect to repository writes in the observed paths, which is why this is Low rather than higher. The applied corpus has none of these shapes, verified against git HEAD, so this does not invalidate the completed migration.
- Potential solution: Contain parsing per record: enforce a generous legacy header byte cap before parsing (output stays capped at 4096 bytes), count YAML compose nodes plus anchors/aliases/depth and reject duplicate keys over set limits as unresolved, avoid int() on unbounded digit strings, catch ValueError, RecursionError, UnicodeDecodeError, and OSError from header decode/parse per file and record them as unresolved, then re-run preflight in a disposable copy with hostile fixtures.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 245.55896400124766
- Token usage: input: 2203; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.85; probabilities: aligned=0.9, inconsistent=0.04, insufficient=0.05, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.82; margin=0.69; probabilities: conflict=0.04, outside=0.13, unclear=0.01, within=0.82
  - reachability: choice=reachable; dominant_probability=0.72; margin=0.55; probabilities: evidence_missing=0.17, reachable=0.72, unclear=0.05, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.36; margin=0.06; probabilities: defensive_only=0.28, overengineering=0.05, proportionate=0.36, scope_expansion=0.3, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.76; margin=0.55; probabilities: aligned=0.76, mismatch=0.21, missing=0.02, unclear=0.01

## Finding Low — SSEC-002

- Level: Low
- Position: 1
- Summary: Migration script follows symlinks for the past chain, source files, and predictable staging files
- Cause: load_records uses glob and read_bytes without lstat/is_symlink/is-regular checks, main accepts a symlinked past directory through is_dir, and apply_plan writes staging content with write_bytes to predictable .standardize-<pid>-<index>.tmp names, all of which follow symlinks; this departs from the fail-closed past_search handling for the same directory.
- Impact: If a checkout contains a planted symlink, the script can read an outside target file as a task body and copy that content into a repository past file, operate through a symlinked past directory, or follow a preplanted staging symlink and overwrite an operator-writable file outside past with staged task content. Destination os.replace itself replaces a symlink rather than following it, and the actual HEAD/current corpus contains zero symlinks, so no exploitation occurred in this run.
- Evidence: Isolated probe probe_symlink.py: a .md symlink to an outside text file was loaded with the outside content as its body; a symlinked past directory loaded successfully through Planner; a preplanted .standardize-<pid>-0.tmp symlink to a victim file was overwritten by apply_plan staging, changing the victim outside past; a directory named *.md raised uncaught IsADirectoryError in load_records. Controls: os.replace to a pre-existing destination symlink left the symlink target unchanged. Repository checks found 0 symlinks in HEAD and in the current past tree, including findings/.
- References:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:602-631
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1103-1128
  - src/harpia/tasks/past_search.py:71-85
  - src/harpia/tasks/past_search.py:249-266
  - .harpia/context/architecture.md:476-480
- Violated criterion: Task scope limits the migration to .harpia/tasks/past/*.md header/rename operations, while the established past-task boundary skips symlinked/non-regular files and fails closed on a symlinked or non-directory past chain; the more privileged write/unlink migration should not be weaker than the read-only search.
- Detail: Exploit preconditions are concrete but local: the attacker must plant a symlink in the checkout or past directory, or win a predictable staging-name race, and the operator must run the one-off migration on that tree. A committed symlink survives clone, and staging names are predictable by pid and index, with leftover staging symlinks persisting in the directory. Severity is Low because the script is a one-off operator tool, actual corpus checks found no symlinks, destination rename does not write through a destination symlink, and source unlink removes a symlink rather than its target. Residual risk is read/copy disclosure into the repo and overwrite through the staging path if the pattern is reused on an untrusted tree.
- Potential solution: Mirror past_search before any read or write: lstat every .harpia/tasks/past chain component and each *.md entry and mark symlink, non-regular, directory, or unreadable entries unresolved with zero writes; create staging files with tempfile.mkstemp-style O_EXCL/no-follow semantics inside past instead of predictable write_bytes paths; revalidate source and destination lstat state immediately before replace and unlink.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 248.21139199775644
- Token usage: input: 2102; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.03, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.64; margin=0.46; probabilities: conflict=0.17, outside=0.18, unclear=0.01, within=0.64
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.71; probabilities: evidence_missing=0.1, reachable=0.81, unclear=0.05, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.62; margin=0.35; probabilities: defensive_only=0.27, overengineering=0.01, proportionate=0.62, scope_expansion=0.1, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.49; margin=0.15; probabilities: aligned=0.49, mismatch=0.34, missing=0.14, unclear=0.03

## Finding Informational — SSEC-003

- Level: Informational
- Position: 2
- Summary: Apply replace loop has no rollback if a mid-apply filesystem failure occurs after earlier replacements
- Cause: apply_plan gates only on the precomputed plan, then os.replace operates sequentially with cleanup limited to remaining staging temp files; already-replaced destinations are not journaled or restored on OSError, and departing-source overlaps rely on every staged file being replaced successfully.
- Impact: A mid-apply failure can leave a mixed pre- and post-migration tree requiring manual or git recovery, and a rerun can then see both a source and its new destination as inputs. In a hypothetical overlapping plan, failure after overwriting a departing source but before replacing its staged content could lose that original outside git. The actual run reported zero collisions and zero departing-source overlaps, bodies remain in git HEAD, so this is informational for the completed corpus.
- Evidence: Isolated probe probe_partial.py: with the second destination pre-created as a directory, apply_plan replaced the first destination, raised IsADirectoryError on the second, left both original sources plus the first new destination, cleaned staging temps, and performed no rollback. Apply report evidence for the real run shows collisions [] and destination_overlaps_departing_source [], and the independent body probe confirmed 152/152 bodies match git HEAD.
- References:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1103-1133
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1029-1045
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1228-1245
  - .harpia/tasks/current.md:132-135
- Violated criterion: Task Acceptance: no destination collisions and the script aborts cleanly rather than partially applying; the known-unresolved preflight gate satisfies the planned case, but mid-apply replacement failures are not returned to a clean pre-apply state.
- Detail: This is a failure-atomicity gap in a one-off script rather than a demonstrated flaw in the executed migration. Planned collisions and unresolved records abort before writes in main, and staged body hashes are verified before replacement. The remaining window is filesystem failure or state change during the replace loop itself. Because the real past corpus is git-tracked and the completed run had no overlaps or failures, recovery here is by git inspection rather than by script rollback, and no body loss occurred.
- Potential solution: For any reuse, preflight lstat every destination as absent or a departing regular source, keep a rollback journal from Record.raw or staged originals, and on replace failure restore already-replaced paths, remove newly created destinations that were absent before apply, clean only self-created staging files, and report the resumable state explicitly.
- position: 2

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 238.62323199864477
- Token usage: input: 1890; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.87; probabilities: aligned=0.92, inconsistent=0.05, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.78; margin=0.67; probabilities: conflict=0.1, outside=0.11, unclear=0.01, within=0.78
  - reachability: choice=reachable; dominant_probability=0.82; margin=0.71; probabilities: evidence_missing=0.11, reachable=0.82, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.45; margin=0.22; probabilities: defensive_only=0.17, overengineering=0.23, proportionate=0.14, scope_expansion=0.45, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.78; margin=0.58; probabilities: aligned=0.78, mismatch=0.2, missing=0.01, unclear=0.01

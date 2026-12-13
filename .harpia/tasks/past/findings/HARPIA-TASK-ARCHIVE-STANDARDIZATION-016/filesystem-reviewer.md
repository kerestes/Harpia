---
participant_id: filesystem-reviewer
task_id: HARPIA-TASK-ARCHIVE-STANDARDIZATION-016
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: d5897b6a24db65874c2cb6990e1f5878a5c72d1857e4f21897c4975a0bd3b76e
findings:
- id: SFS-001
  level: Medium
  position: 0
  summary: Staging temp path is predictable and write_bytes follows a pre-planted symlink outside .harpia/tasks/past
  cause: apply_plan builds tmp as past_dir/f'.standardize-{os.getpid()}-{index}.tmp' and calls tmp.write_bytes(new_bytes) with no O_EXCL creation, no existence/symlink check, and no mkstemp; Path.write_bytes truncates/follows an existing symlink at that path
  impact: A local actor/process able to write into past/ and predict or bracket the script PID can pre-plant .standardize-<pid>-<n>.tmp as a symlink to a file outside past/; the migration then overwrites that outside file with staged task content and os.replace moves the symlink itself onto the destination, escaping the permitted .harpia/tasks/past/*.md containment boundary. No such symlink/temp existed in the delivered tree (probe found 0 symlinks), so this is a script write-boundary defect, not observed damage.
  potential_solution: Create staging files with tempfile.mkstemp(dir=past_dir) (O_EXCL, random name) or open with O_CREAT|O_EXCL|O_NOFOLLOW, lstat-reject any pre-existing temp/symlink, and fsync the staged file before os.replace. Proportional fix belongs in the frozen one-off script only if it is ever rerun/reused; no repository code change is needed.
  references:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1108
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1109
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1117
  - .harpia/tasks/current.md:119
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: SFS-002
  level: Low
  position: 1
  summary: 'Planner/verify glob *.md without regular-file or symlink checks: directories crash preflight and symlinked sources are read from outside past/'
  cause: load_records iterates past_dir.glob('*.md') and immediately path.read_bytes() (line 604-607) with no is_file/is_symlink/lstat filter; verify_tree does the same at line 1144-1146. A directory, dangling symlink, fifo, or symlink-to-outside named *.md is therefore opened blindly instead of being classified unresolved
  impact: A directory named *.md makes preflight/plan abort with an unhandled IsADirectoryError traceback (exit via exception, no unresolved report) rather than the script's clean zero-write abort-report path; a symlink *.md pointing outside past/ has its target content read as the record body and migrated into the tracked archive, i.e. read-escape/copy-in across the containment boundary. The delivered tree contains no symlinks or non-regular files under past/, so the delivered 152 files are unaffected.
  potential_solution: 'In load_records (and verify_tree/findings hash), lstat each glob entry: accept only regular non-symlink files, and record symlink/directory/other types as unresolved entries that trigger the existing clean abort (exit 2, zero writes, named in the report). Deliberate symlink support, if ever wanted, should resolve and require the target inside the resolved past root.'
  references:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:604
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:607
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1144
  - .harpia/tasks/current.md:82
  - .harpia/tasks/current.md:134
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: SFS-003
  level: Low
  position: 2
  summary: 'Apply replace/delete phases are per-file atomic but not transactional: a mid-apply failure leaves a mixed old/new tree with duplicate sources, and sources are not revalidated at the write boundary'
  cause: apply_plan stages and hash-verifies all temps, then os.replace loop (1116-1120), then source-unlink loop (1122-1128) with no rollback/journal and no re-read of current source bytes; on replace OSError it only deletes remaining temps and re-raises (1121-1123), leaving already-replaced destinations in place alongside their not-yet-unlinked sources. Staged-body hash check (1111-1114) compares temp to plan-time hash, not to the source as it exists at apply time (TOCTOU window between build_plan and apply_plan). No fsync of staged files/directory before replace is performed.
  impact: Within a single file os.replace prevents a torn destination (old or complete new), and the delivered run completed cleanly; but a failure, kill, or concurrent edit between staging and the end of replace/unlink leaves some records migrated and others not, duplicate old+new files for renames, and potentially overwrites a source that changed after planning. Recovery is manual/git-based rather than script-reported partial progress. Given the clean committed tree and one-off operator run, likelihood and blast radius are low.
  potential_solution: 'If the script is reused: re-hash each source immediately before staging/replace and abort on change; preflight-check destination types; record completed replaces and on failure either roll back from staged temps/copies or emit an explicit partial-progress report (completed vs remaining records) instead of a bare traceback; fsync staged files and the directory after replaces. For this frozen, already-verified one-off run, documenting the limitation is proportional; git checkout/clean is the recovery path.'
  references:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1111
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1117
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1128
  - .harpia/tasks/current.md:134
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-TASK-ARCHIVE-STANDARDIZATION-016
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: d5897b6a24db65874c2cb6990e1f5878a5c72d1857e4f21897c4975a0bd3b76e

## Finding Medium — SFS-001

- Level: Medium
- Position: 0
- Summary: Staging temp path is predictable and write_bytes follows a pre-planted symlink outside .harpia/tasks/past
- Cause: apply_plan builds tmp as past_dir/f'.standardize-{os.getpid()}-{index}.tmp' and calls tmp.write_bytes(new_bytes) with no O_EXCL creation, no existence/symlink check, and no mkstemp; Path.write_bytes truncates/follows an existing symlink at that path
- Impact: A local actor/process able to write into past/ and predict or bracket the script PID can pre-plant .standardize-<pid>-<n>.tmp as a symlink to a file outside past/; the migration then overwrites that outside file with staged task content and os.replace moves the symlink itself onto the destination, escaping the permitted .harpia/tasks/past/*.md containment boundary. No such symlink/temp existed in the delivered tree (probe found 0 symlinks), so this is a script write-boundary defect, not observed damage.
- Evidence: Code standardize_past_tasks.py:1108-1109 (tmp path + write_bytes), :1117 (os.replace). Supplemental probe importing the actual apply_plan on a synthetic tree under /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/filesystem-reviewer/synth1: outside victim.txt 'VICTIM-ORIGINAL' became '---\nnew: 1\n---\nBODY-A\n' after apply_plan, and the destination 2026-01-01-X.md was a symlink resolving to the outside victim. Prerequisites (write access to past/ plus PID prediction) bound severity; delivered-tree probe found no symlinks/non-regular files in past/.
- References:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1108
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1109
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1117
  - .harpia/tasks/current.md:119
- Violated criterion: .harpia/tasks/current.md:119 permitted files limited to .harpia/tasks/past/*.md (README excluded) plus the /tmp script/reports; a staging write that follows a symlink escapes that containment root
- Detail: Destination names themselves are contained (safe task_id check plus validated ISO date at lines 114-126 and f'{date}-{task_id}.md'), and in the real run staging temp names did not collide. The escape is only through the predictable temp component: write_bytes opens with truncation and follows symlinks, so containment of dest_name does not protect the intermediate write. Severity is Medium rather than High because exploitation needs prior write access to past/ and a guessed PID, and the content written is archive markdown; impact is arbitrary-file overwrite/dest-symlink substitution outside the archive root, recoverable from git for tracked targets but not for untracked outside files.
- Potential solution: Create staging files with tempfile.mkstemp(dir=past_dir) (O_EXCL, random name) or open with O_CREAT|O_EXCL|O_NOFOLLOW, lstat-reject any pre-existing temp/symlink, and fsync the staged file before os.replace. Proportional fix belongs in the frozen one-off script only if it is ever rerun/reused; no repository code change is needed.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 406.7600510024931
- Token usage: input: 2102; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.57; margin=0.23; probabilities: conflict=0.08, outside=0.34, unclear=0.01, within=0.57
  - reachability: choice=reachable; dominant_probability=0.82; margin=0.7; probabilities: evidence_missing=0.12, reachable=0.82, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.92; margin=0.87; probabilities: defensive_only=0.05, overengineering=0.01, proportionate=0.92, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=mismatch; dominant_probability=0.41; margin=0.11; probabilities: aligned=0.3, mismatch=0.41, missing=0.26, unclear=0.03

## Finding Low — SFS-002

- Level: Low
- Position: 1
- Summary: Planner/verify glob *.md without regular-file or symlink checks: directories crash preflight and symlinked sources are read from outside past/
- Cause: load_records iterates past_dir.glob('*.md') and immediately path.read_bytes() (line 604-607) with no is_file/is_symlink/lstat filter; verify_tree does the same at line 1144-1146. A directory, dangling symlink, fifo, or symlink-to-outside named *.md is therefore opened blindly instead of being classified unresolved
- Impact: A directory named *.md makes preflight/plan abort with an unhandled IsADirectoryError traceback (exit via exception, no unresolved report) rather than the script's clean zero-write abort-report path; a symlink *.md pointing outside past/ has its target content read as the record body and migrated into the tracked archive, i.e. read-escape/copy-in across the containment boundary. The delivered tree contains no symlinks or non-regular files under past/, so the delivered 152 files are unaffected.
- Evidence: Code lines 602-607 and 1144-1146 above; grep found no is_symlink/O_EXCL/fsync/mkstemp handling in the script. Probes importing the actual module under /tmp/.../filesystem-reviewer/: synth3 with directory weird.md -> Planner.load_records raised IsADirectoryError instead of returning an unresolved record; synth4 with past/2026-01-01-LINKED.md symlink -> outside-secret.md -> load_records returned the outside file's body text ('Outside title...') as a normal record. Real-tree probe: symlinks_in_past [] and nonregular_in_past [].
- References:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:604
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:607
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1144
  - .harpia/tasks/current.md:82
  - .harpia/tasks/current.md:134
- Violated criterion: .harpia/tasks/current.md:82-83,134-135 require preflight to abort cleanly with zero writes and report unresolved files rather than partially applying; unclassified non-regular/symlink entries bypass that unresolved-report path (crash or silent follow)
- Detail: Zero writes still held in the directory case because the crash occurs during planning before apply_plan, so data safety for the actual run was not breached; the defect is type-safety and error hygiene at the input boundary plus symlink-target reading. findings_tree_hash (lines 1005-1010) likewise uses is_dir/is_file which follow symlinks when hashing, though it only reads. A fifo/device named *.md would additionally block or misbehave on read_bytes (not separately probed; not claimed as observed).
- Potential solution: In load_records (and verify_tree/findings hash), lstat each glob entry: accept only regular non-symlink files, and record symlink/directory/other types as unresolved entries that trigger the existing clean abort (exit 2, zero writes, named in the report). Deliberate symlink support, if ever wanted, should resolve and require the target inside the resolved past root.
- position: 1

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 265.33377399027813
- Token usage: input: 2061; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.87; margin=0.77; probabilities: conflict=0.03, outside=0.1, unclear=0.0, within=0.87
  - reachability: choice=reachable; dominant_probability=0.86; margin=0.78; probabilities: evidence_missing=0.08, reachable=0.86, unclear=0.02, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.81; margin=0.64; probabilities: defensive_only=0.17, overengineering=0.0, proportionate=0.81, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.81; margin=0.67; probabilities: aligned=0.81, mismatch=0.14, missing=0.04, unclear=0.01

## Finding Low — SFS-003

- Level: Low
- Position: 2
- Summary: Apply replace/delete phases are per-file atomic but not transactional: a mid-apply failure leaves a mixed old/new tree with duplicate sources, and sources are not revalidated at the write boundary
- Cause: apply_plan stages and hash-verifies all temps, then os.replace loop (1116-1120), then source-unlink loop (1122-1128) with no rollback/journal and no re-read of current source bytes; on replace OSError it only deletes remaining temps and re-raises (1121-1123), leaving already-replaced destinations in place alongside their not-yet-unlinked sources. Staged-body hash check (1111-1114) compares temp to plan-time hash, not to the source as it exists at apply time (TOCTOU window between build_plan and apply_plan). No fsync of staged files/directory before replace is performed.
- Impact: Within a single file os.replace prevents a torn destination (old or complete new), and the delivered run completed cleanly; but a failure, kill, or concurrent edit between staging and the end of replace/unlink leaves some records migrated and others not, duplicate old+new files for renames, and potentially overwrites a source that changed after planning. Recovery is manual/git-based rather than script-reported partial progress. Given the clean committed tree and one-off operator run, likelihood and blast radius are low.
- Evidence: Code lines 1103-1133 (apply_plan staging/verify/replace/delete, temp-only cleanup on error). Probe importing actual apply_plan on synthetic synth2: two records, second destination replaced by a directory to fault-inject replace failure -> IsADirectoryError raised, first record's destination 2026-01-01-A.md already created AND its source a-old.md still present (duplicate), no temps left, no rollback. Real delivered tree verified clean by independent probe: 152 md files excl. README, body-hash multiset equal to git HEAD, filename<->header agreement 152/152.
- References:
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1111
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1117
  - /tmp/opencode/HARPIA-TASK-ARCHIVE-STANDARDIZATION-016/standardize_past_tasks.py:1128
  - .harpia/tasks/current.md:134
- Violated criterion: .harpia/tasks/current.md:134-135 'script preflight aborted cleanly rather than partially applying if any file was unresolved' — preflight-phase behaviour satisfies this (main returns 2 before apply at lines 1230-1244), but apply-phase faults can still partially apply with no rollback/reporting of which records completed
- Detail: Positive design to retain: all files are staged and body-hash-verified before any replace, destinations colliding with departing sources are handled by that staging plus the dest_names guard on unlink (lines 1021-1033, 1122-1128), and temp cleanup on handled exceptions worked in probes. The residual gap is cross-file atomicity and durability: without fsync before rename a power loss can also lose staged data despite rename; without a journal/rollback list a mid-loop fault cannot restore replaced files. No body loss occurs in this failure mode because old sources remain until the delete phase, so impact is inconsistency/duplication, not corruption.
- Potential solution: If the script is reused: re-hash each source immediately before staging/replace and abort on change; preflight-check destination types; record completed replaces and on failure either roll back from staged temps/copies or emit an explicit partial-progress report (completed vs remaining records) instead of a bare traceback; fsync staged files and the directory after replaces. For this frozen, already-verified one-off run, documenting the limitation is proportional; git checkout/clean is the recovery path.
- position: 2

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 274.26833601202816
- Token usage: input: 2214; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.04, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.77; margin=0.64; probabilities: conflict=0.13, outside=0.1, unclear=0.0, within=0.77
  - reachability: choice=reachable; dominant_probability=0.82; margin=0.75; probabilities: evidence_missing=0.07, reachable=0.82, unclear=0.05, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.6; margin=0.37; probabilities: defensive_only=0.02, overengineering=0.15, proportionate=0.6, scope_expansion=0.23, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.67; margin=0.39; probabilities: aligned=0.67, mismatch=0.28, missing=0.04, unclear=0.01

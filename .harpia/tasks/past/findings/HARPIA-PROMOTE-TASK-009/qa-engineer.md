---
participant_id: qa-engineer
task_id: HARPIA-PROMOTE-TASK-009
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_dc037e2ed67d43fbb84b26efea080402
submission_sha256: d4f83f1e55507b811ebfb2fc1fd5d3dc3a6021622f4b65b3161f261508901986
findings:
- id: HARPIA-PROMOTE-TASK-009-QA-001
  level: Medium
  position: 0
  summary: Post-success task_id lookup returns the existing receipt even when the supplied finalization differs or the archived promoted header has null summaries
  cause: _lookup_receipt verifies only filename/header task_id, date, and promoted/deprecated status; archive_current_task validates finalization format but never compares supplied status/result_summary/verification_summary/replacement_task with the archived header, and signing validation allows promoted headers with both summaries null
  impact: A lost-receipt retry with wrong summaries (same status) or even a deprecated call after a promoted promotion returns an identical promoted receipt with the original hashes and no indication of divergence; the caller can believe a different operator disposition was recovered/recorded when the archive is unchanged. A fabricated past/ header with status promoted and null summaries is likewise accepted as a promotion receipt
  potential_solution: In the lookup path, compare the supplied finalized fields (status, normalized result_summary, normalized verification_summary, replacement_task) with the archived signature and reject mismatches as a divergent/non-retryable typed failure with zero writes; also require promoted/deprecated archived headers to carry non-blank paired summaries (and replacement_task for deprecated, already enforced) before issuing a receipt. Add tests for mismatched-summaries lookup, deprecated-after-promoted lookup, and null-summary fabricated archive, each asserting zero writes.
  references:
  - src/harpia/tasks/promotion.py:444
  - src/harpia/tasks/promotion.py:496
  - src/harpia/tasks/signing.py:280
  - libraries/agents/architect.md:278
  - .harpia/tasks/current.md:194
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: HARPIA-PROMOTE-TASK-009-QA-002
  level: Medium
  position: 1
  summary: Destination-bundle collision classification ignores dest-only files, so a legitimate partial-move resume receipt omits already-copied participants and disagrees with post-success lookup
  cause: When the source bundle is present, pre-write classification checks only that each source file is absent/identical in the destination and the receipt participants are derived from source filenames only; _bundle_participants (used for lookup and already-copied adoption) silently skips non-regular/symlinked/unreadable dest entries instead of failing closed like _inventory_source_bundle does for the source
  impact: In the designed partial-move state (some bundle files already copied and their sources removed, others remaining), the successful resume receipt under-reports participants actually present in the archived bundle, and the same archive yields a different participant list on later lookup. Foreign dest-only files are silently retained and adopted into the archive without classification reporting; unsafe dest entries (symlink/subdirectory) are silently skipped by lookup instead of failing closed
  potential_solution: 'Inventory the destination bundle during classification: allow dest-only files only when provenance is established (e.g. identical archived task) and otherwise reject as divergent with conflicting_paths; derive the final receipt participants from the verified destination inventory (fail-closed on unsafe entries, consistent with source inventory) in all paths (created, identical resume, already-copied, lookup). Add tests: partial-remove resume receipt lists all archived participants, dest-superset with source present is classified/reported deterministically, and lookup with symlinked/subdirectory dest entries fails closed with zero writes.'
  references:
  - src/harpia/tasks/promotion.py:552
  - src/harpia/tasks/promotion.py:577
  - src/harpia/tasks/promotion.py:305
  - tests/test_task_archive.py:375
  - .harpia/tasks/current.md:189
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: HARPIA-PROMOTE-TASK-009-QA-003
  level: Low
  position: 2
  summary: 'Repository tests do not distinguish verify-before-remove ordering: no test injects a copy-verification failure, only a source-removal failure'
  cause: The partial-move test monkeypatches Path.unlink for one source bundle file, exercising failure during removal after successful writes/verifications; no test makes _verify_file or a destination read-back fail after an exclusive write
  impact: A regression that removed sources before verifying destination copies (or verified only the task file but not bundle files) would pass the frozen suite on the normal success path and on the removal-failure path, because verification succeeds whenever it is attempted; evidence for the criterion that sources are removed only after verified copies rests on code reading and supplemental probing rather than a pinned regression test
  potential_solution: Add deterministic tests that fail verification after exclusive writes (e.g. monkeypatch the verify helper or corrupt a written destination read-back for the task file and separately for a bundle file), asserting PromotionError resumable=True, all source files and current.md intact, surviving paths reported, and a subsequent unpatched retry completing identically. Keep these as behavior-level assertions on source preservation rather than private call order.
  references:
  - src/harpia/tasks/promotion.py:596
  - src/harpia/tasks/promotion.py:614
  - tests/test_task_archive.py:375
  - .harpia/tasks/current.md:189
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-PROMOTE-TASK-009-QA-004
  level: Low
  position: 3
  summary: Fail-closed lookup branches and index-untouched confinement are not pinned by tests that could catch plausible regressions (malformed archives untested; index sentinel seeded at an unrelated path)
  cause: Repository lookup tests cover unknown task_id, invalid task_id formats, absent source without task_id, and supplied-vs-present-source mismatch, but no archived-header task/date mismatch, ambiguous candidates, active-status archive, or null-summary promoted archive; the coordination-index sentinel is written to tmp_path/coordination/index.yml rather than the real coordination index location
  impact: The risk section requires strict header validation to fail closed on malformed archives, yet regressions accepting ambiguous/mismatched/non-finalized archives would pass the suite (one such acceptance, null summaries, is reported separately in QA-001). Likewise a regression that touched the real central coordination index would not be caught by byte-comparing an arbitrary sentinel file, even though the current code correctly never imports or calls coordination-index code
  potential_solution: Add lookup fail-closed tests seeding past/ archives with header task_id mismatch, filename-date mismatch, active (non-finalized) status, duplicate/ambiguous candidates for one task_id, and promoted-with-null-summaries, each asserting typed failure and a byte-identical tree. For index confinement, seed the actual coordination index at the isolated user-data path used by other coordination tests (via the existing path monkeypatch/fixture pattern) and byte-compare it before/after promotion, promotion failure, and lookup.
  references:
  - src/harpia/tasks/promotion.py:436
  - tests/test_task_archive.py:442
  - tests/test_task_archive.py:119
  - .harpia/context/current_state.md:258
  - .harpia/tasks/current.md:231
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-PROMOTE-TASK-009-QA-005
  level: Informational
  position: 4
  summary: Participant echo accepts any .md filename stem in the bundle as a participant, including non-participant stems and malformed stems such as 'a.'
  cause: _participants_from_names derives participants purely from *.md filename stems with no participant-id shape or canonical-participant filtering, while report bodies are intentionally never parsed
  impact: A stray markdown file in the findings bundle (or a name like a..md) is echoed on the receipt as if it were a submitted participant; the echo is informational and never blocks promotion, and filename derivation is documented in architect.md, so impact is limited to receipt-label accuracy for non-standard bundle contents
  potential_solution: Either filter the echo (never promotion itself) to canonical participant ids or a participant-id shape so stray stems are archived but not labelled participants, with tests for notes.md/a..md/uppercase-extension cases; or amend the criterion/architect documentation to state expressly that any .md stem present is echoed as a participant label. No change to archiving-as-present or body-parsing behavior is needed.
  references:
  - src/harpia/tasks/promotion.py:279
  - tests/test_task_archive.py:118
  - libraries/agents/architect.md:257
  - .harpia/tasks/current.md:177
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-engineer
- Task: HARPIA-PROMOTE-TASK-009
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_dc037e2ed67d43fbb84b26efea080402
- Submission SHA-256: d4f83f1e55507b811ebfb2fc1fd5d3dc3a6021622f4b65b3161f261508901986

## Finding HARPIA-PROMOTE-TASK-009-QA-001

- Level: Medium
- Position: 0
- Summary: Post-success task_id lookup returns the existing receipt even when the supplied finalization differs or the archived promoted header has null summaries
- Cause: _lookup_receipt verifies only filename/header task_id, date, and promoted/deprecated status; archive_current_task validates finalization format but never compares supplied status/result_summary/verification_summary/replacement_task with the archived header, and signing validation allows promoted headers with both summaries null
- Impact: A lost-receipt retry with wrong summaries (same status) or even a deprecated call after a promoted promotion returns an identical promoted receipt with the original hashes and no indication of divergence; the caller can believe a different operator disposition was recovered/recorded when the archive is unchanged. A fabricated past/ header with status promoted and null summaries is likewise accepted as a promotion receipt
- Evidence: Supplemental isolated probe P1/P9 in /tmp/opencode/HARPIA-PROMOTE-TASK-009/work: after a promoted promotion, lookup with different result/verification summaries returned outcome identical with hash_same=True, and a deprecated+replacement retry also returned identical/promoted/hash_same=True. Contrast P9: the same different summaries with the source still present were rejected as a divergent destination with nothing moved. Probe P2: a fabricated past/2026-12-05-TASK-1.md with status promoted and null summaries was ACCEPTED as identical/promoted. Code checks task_id/date/status only at src/harpia/tasks/promotion.py:444-448; lookup dispatch at src/harpia/tasks/promotion.py:496-501 returns immediately without finalization equality; promoted-with-null-summaries passes because src/harpia/tasks/signing.py:280-285 only requires summaries to be supplied together
- References:
  - src/harpia/tasks/promotion.py:444
  - src/harpia/tasks/promotion.py:496
  - src/harpia/tasks/signing.py:280
  - libraries/agents/architect.md:278
  - .harpia/tasks/current.md:194
- Violated criterion: Post-success retry with the optional validated task_id returns the existing receipt after strict verification (operator decision 5); architect playbook requires re-calling with the same declared finalization
- Detail: Decision 5 in the active task states the lookup must locate the archived header under past/, verify it strictly, and return the existing receipt. The implementation verifies identity, filename-date agreement, and finalized status, and correctly fails closed for task-id mismatch, date mismatch, ambiguous candidates, and active-status archives (supplemental probe P2b). It does not verify the declared finalization against the archived header: _validate_finalization only checks well-formedness, and _lookup_receipt returns signature.status and archived hashes regardless of the supplied summaries or status. This makes identical-retry semantics depend on whether source removal already happened: divergent finalization is a collision rejection before removal (derived finalized bytes differ from destination) but an identical success after removal. Because the receipt does not echo result_summary/verification_summary/replacement_task, the same-status different-summaries case is indistinguishable from a correct recovery. Separately, a promoted archived header with null summaries cannot be produced by promote_task (finalize_task requires both summaries) yet _parse_signed_header/validate_task_header_metadata accept it (both summaries null together), so _lookup_receipt accepts it as a completed promotion. No writes occur in these paths, which limits the impact to receipt integrity rather than archive corruption.
- Potential solution: In the lookup path, compare the supplied finalized fields (status, normalized result_summary, normalized verification_summary, replacement_task) with the archived signature and reject mismatches as a divergent/non-retryable typed failure with zero writes; also require promoted/deprecated archived headers to carry non-blank paired summaries (and replacement_task for deprecated, already enforced) before issuing a receipt. Add tests for mismatched-summaries lookup, deprecated-after-promoted lookup, and null-summary fabricated archive, each asserting zero writes.
- System One status: no_suspicion_detected
- System One disposition: consistent
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: none
- Model: jev-1.14.0
- Latency ms: 353.1425870023668
- Token usage: {"input": 2502, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.85, "margin": 0.75, "probabilities": {"aligned": 0.85, "inconsistent": 0.04, "insufficient": 0.1, "unclear": 0.01}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.97, "margin": 0.95, "probabilities": {"conflict": 0.01, "outside": 0.02, "unclear": 0.0, "within": 0.97}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.77, "margin": 0.68, "probabilities": {"evidence_missing": 0.09, "reachable": 0.77, "unclear": 0.05, "unreachable": 0.09}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.97, "margin": 0.95, "probabilities": {"defensive_only": 0.01, "overengineering": 0.0, "proportionate": 0.97, "scope_expansion": 0.02, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.77, "margin": 0.58, "probabilities": {"aligned": 0.77, "mismatch": 0.19, "missing": 0.03, "unclear": 0.01}}

## Finding HARPIA-PROMOTE-TASK-009-QA-002

- Level: Medium
- Position: 1
- Summary: Destination-bundle collision classification ignores dest-only files, so a legitimate partial-move resume receipt omits already-copied participants and disagrees with post-success lookup
- Cause: When the source bundle is present, pre-write classification checks only that each source file is absent/identical in the destination and the receipt participants are derived from source filenames only; _bundle_participants (used for lookup and already-copied adoption) silently skips non-regular/symlinked/unreadable dest entries instead of failing closed like _inventory_source_bundle does for the source
- Impact: In the designed partial-move state (some bundle files already copied and their sources removed, others remaining), the successful resume receipt under-reports participants actually present in the archived bundle, and the same archive yields a different participant list on later lookup. Foreign dest-only files are silently retained and adopted into the archive without classification reporting; unsafe dest entries (symlink/subdirectory) are silently skipped by lookup instead of failing closed
- Evidence: Supplemental probe P11 reproducing the repository partial test scenario (qa-engineer.md source removed, reviewer.md removal blocked): first attempt resumable=True with dest qa-engineer.md present; resume outcome identical but participants=('reviewer',) while dest files were ['qa-engineer.md','reviewer.md']; subsequent task_id lookup returned participants=('qa-engineer','reviewer'). Probe P10/P5: dest-only extra.md retained, source-present retry participants=('reviewer',), lookup participants=('extra','reviewer'). Probe P6: lookup ACCEPTED a dest bundle containing symlink evil.md and subdir, participants=('reviewer',). Code: source-only classification at src/harpia/tasks/promotion.py:552-563, source-derived participants at src/harpia/tasks/promotion.py:577-582, silent skip in _bundle_participants at src/harpia/tasks/promotion.py:311-318 versus fail-closed source inventory at src/harpia/tasks/promotion.py:292-301
- References:
  - src/harpia/tasks/promotion.py:552
  - src/harpia/tasks/promotion.py:577
  - src/harpia/tasks/promotion.py:305
  - tests/test_task_archive.py:375
  - .harpia/tasks/current.md:189
- Violated criterion: Destination collision with identical content is an idempotent identical outcome and divergent content is rejected; partial-move retry completes/verifies idempotently and the receipt echo lists participants actually present
- Detail: The move order removes verified source bundle files before current.md, so an interruption during bundle-source removal legitimately leaves the destination bundle as a superset of the remaining source bundle. The repository partial-move test creates exactly this state (sorted removal deletes qa-engineer.md first, then blocks reviewer.md) but asserts only resumability, surviving paths, and final file bytes on retry, not the resume receipt participants. On retry, classification compares each remaining source file to its destination counterpart and never inventories dest-only files; participants are then taken from the remaining source filenames, omitting qa-engineer even though its verified report is in the archive. A later decision-5 lookup derives participants from the destination bundle and reports both, so two receipts for the same archive disagree. The same subset logic silently retains any dest-only file (foreign or leftover) without reporting it, and the lookup/already-copied adoption path skips symlinked or non-regular dest entries via continue/regular-only filtering instead of the fail-closed treatment applied to source bundles. No report bytes are lost or overwritten in these probes (dest files preserved, source files verified before removal), so the defect is receipt/classification integrity in the designed resume flow rather than data loss.
- Potential solution: Inventory the destination bundle during classification: allow dest-only files only when provenance is established (e.g. identical archived task) and otherwise reject as divergent with conflicting_paths; derive the final receipt participants from the verified destination inventory (fail-closed on unsafe entries, consistent with source inventory) in all paths (created, identical resume, already-copied, lookup). Add tests: partial-remove resume receipt lists all archived participants, dest-superset with source present is classified/reported deterministically, and lookup with symlinked/subdirectory dest entries fails closed with zero writes.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: finding_too_long
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

## Finding HARPIA-PROMOTE-TASK-009-QA-003

- Level: Low
- Position: 2
- Summary: Repository tests do not distinguish verify-before-remove ordering: no test injects a copy-verification failure, only a source-removal failure
- Cause: The partial-move test monkeypatches Path.unlink for one source bundle file, exercising failure during removal after successful writes/verifications; no test makes _verify_file or a destination read-back fail after an exclusive write
- Impact: A regression that removed sources before verifying destination copies (or verified only the task file but not bundle files) would pass the frozen suite on the normal success path and on the removal-failure path, because verification succeeds whenever it is attempted; evidence for the criterion that sources are removed only after verified copies rests on code reading and supplemental probing rather than a pinned regression test
- Evidence: tests/test_task_archive.py:375-414 injects only a blocked Path.unlink for bundle/reviewer.md and asserts resumable/surviving paths and eventual identical resume. Supplemental probe P3 (isolated, monkeypatching promotion._verify_file in memory) showed the current product is correct: failing the archived-task verification preserved current.md and source reviewer.md with resumable=True and no dest bundle; failing bundle-file verification preserved current.md and source reviewer.md with resumable=True while dest copies existed. Product order is write/verify task (src/harpia/tasks/promotion.py:596-599), copy/verify bundle files (src/harpia/tasks/promotion.py:600-613), then remove bundle sources and current last (src/harpia/tasks/promotion.py:614-618), but no repository test pins the verification-failure branch
- References:
  - src/harpia/tasks/promotion.py:596
  - src/harpia/tasks/promotion.py:614
  - tests/test_task_archive.py:375
  - .harpia/tasks/current.md:189
- Violated criterion: Sources are removed only after verified copies (evidence strength for the stated acceptance criterion)
- Detail: This is a test-evidence finding, not an observed product failure: supplemental verification-failure injection confirms current behavior preserves all sources and reports resumable partial state for both task-file and bundle-file verification failures, and a retry path exists. However, the frozen repository tests would not detect swapping removal before verification, because under their fixtures verification always succeeds and the only injected failure occurs inside removal itself (after verification in either ordering, the blocked unlink for reviewer.md still leaves current.md surviving and the archived task present). The acceptance criterion explicitly conditions source removal on verified copies, and the risk section requires retries to converge without deleting evidence; a deterministic verification-failure test is the only way the suite can distinguish that ordering from a plausible defective variant.
- Potential solution: Add deterministic tests that fail verification after exclusive writes (e.g. monkeypatch the verify helper or corrupt a written destination read-back for the task file and separately for a bundle file), asserting PromotionError resumable=True, all source files and current.md intact, surviving paths reported, and a subsequent unpatched retry completing identically. Keep these as behavior-level assertions on source preservation rather than private call order.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 619.5383179947385
- Token usage: {"input": 2173, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.77, "margin": 0.6, "probabilities": {"aligned": 0.77, "inconsistent": 0.04, "insufficient": 0.17, "unclear": 0.02}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.94, "margin": 0.89, "probabilities": {"conflict": 0.01, "outside": 0.05, "unclear": 0.0, "within": 0.94}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.64, "margin": 0.4, "probabilities": {"evidence_missing": 0.24, "reachable": 0.64, "unclear": 0.05, "unreachable": 0.07}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.93, "margin": 0.89, "probabilities": {"defensive_only": 0.03, "overengineering": 0.0, "proportionate": 0.93, "scope_expansion": 0.04, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.95, "margin": 0.92, "probabilities": {"aligned": 0.95, "mismatch": 0.03, "missing": 0.02, "unclear": 0.0}}

## Finding HARPIA-PROMOTE-TASK-009-QA-004

- Level: Low
- Position: 3
- Summary: Fail-closed lookup branches and index-untouched confinement are not pinned by tests that could catch plausible regressions (malformed archives untested; index sentinel seeded at an unrelated path)
- Cause: Repository lookup tests cover unknown task_id, invalid task_id formats, absent source without task_id, and supplied-vs-present-source mismatch, but no archived-header task/date mismatch, ambiguous candidates, active-status archive, or null-summary promoted archive; the coordination-index sentinel is written to tmp_path/coordination/index.yml rather than the real coordination index location
- Impact: The risk section requires strict header validation to fail closed on malformed archives, yet regressions accepting ambiguous/mismatched/non-finalized archives would pass the suite (one such acceptance, null summaries, is reported separately in QA-001). Likewise a regression that touched the real central coordination index would not be caught by byte-comparing an arbitrary sentinel file, even though the current code correctly never imports or calls coordination-index code
- Evidence: tests/test_task_archive.py:442-493 covers absent-without-task_id, unknown task_id, present-source mismatch, and invalid lookup formats only. Supplemental probe P2b confirmed current code fails closed for header task mismatch, filename-date mismatch, ambiguous two-candidate lookup, and active-status archive, but these branches at src/harpia/tasks/promotion.py:436-448 have no repository tests. Index sentinel: tests/test_task_archive.py:119-121 writes tmp_path/coordination/index.yml and asserts it byte-identical at line 158, while the documented durable index is user_data_path()/coordination-index.yml (.harpia/context/current_state.md:258-259); grep of src/harpia/tasks/promotion.py and src/harpia/engine/use_cases/promote_task.py shows no coordination_index import/call today, so the product is confined but the test cannot prove it
- References:
  - src/harpia/tasks/promotion.py:436
  - tests/test_task_archive.py:442
  - tests/test_task_archive.py:119
  - .harpia/context/current_state.md:258
  - .harpia/tasks/current.md:231
- Violated criterion: Strict malformed-archive handling must fail closed; a pre-seeded coordination index is byte-identical after promotion and nothing outside the task/findings boundary changes (evidence strength)
- Detail: Two evidence gaps share the same shape: the observable claim is confinement/fail-closed behavior, but the fixture does not exercise the boundary a plausible defect would cross. For lookup, the code branches for multiple candidates, header task/date disagreement, and non-finalized archived status are reachable only with hand-seeded past/ archives, which the suite never constructs; the null-summary acceptance in QA-001 demonstrates this class of defect can escape. For the index, byte-comparing a sentinel at an arbitrary tmp path proves only that the tool does not write that invented path; promotion code that (hypothetically) called the coordination registry would write the real user-data index path (or error) and the sentinel assertion would still pass. Current product behavior is correct in both areas per code inspection and supplemental probes, so this is filed as Low evidence weakness rather than a behavior defect.
- Potential solution: Add lookup fail-closed tests seeding past/ archives with header task_id mismatch, filename-date mismatch, active (non-finalized) status, duplicate/ambiguous candidates for one task_id, and promoted-with-null-summaries, each asserting typed failure and a byte-identical tree. For index confinement, seed the actual coordination index at the isolated user-data path used by other coordination tests (via the existing path monkeypatch/fixture pattern) and byte-compare it before/after promotion, promotion failure, and lookup.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 454.55005099938717
- Token usage: {"input": 2345, "output": 272}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.74, "margin": 0.52, "probabilities": {"aligned": 0.74, "inconsistent": 0.03, "insufficient": 0.22, "unclear": 0.01}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.93, "margin": 0.87, "probabilities": {"conflict": 0.01, "outside": 0.06, "unclear": 0.0, "within": 0.93}}
  - reachability: {"choice": "evidence_missing", "dominant_probability": 0.58, "margin": 0.24, "probabilities": {"evidence_missing": 0.58, "reachable": 0.34, "unclear": 0.03, "unreachable": 0.05}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.86, "margin": 0.77, "probabilities": {"defensive_only": 0.04, "overengineering": 0.01, "proportionate": 0.86, "scope_expansion": 0.09, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.94, "margin": 0.9, "probabilities": {"aligned": 0.94, "mismatch": 0.04, "missing": 0.02, "unclear": 0.0}}

## Finding HARPIA-PROMOTE-TASK-009-QA-005

- Level: Informational
- Position: 4
- Summary: Participant echo accepts any .md filename stem in the bundle as a participant, including non-participant stems and malformed stems such as 'a.'
- Cause: _participants_from_names derives participants purely from *.md filename stems with no participant-id shape or canonical-participant filtering, while report bodies are intentionally never parsed
- Impact: A stray markdown file in the findings bundle (or a name like a..md) is echoed on the receipt as if it were a submitted participant; the echo is informational and never blocks promotion, and filename derivation is documented in architect.md, so impact is limited to receipt-label accuracy for non-standard bundle contents
- Evidence: Supplemental probe P4: bundle containing reviewer.md, notes.md, random-note.md, REVIEWER.MD, x.md.bak, .md, a..md produced participants=('a.', 'notes', 'random-note', 'reviewer') with all files archived. Code at src/harpia/tasks/promotion.py:279-283 strips a trailing .md from any name longer than 3 chars. Repository test tests/test_task_archive.py:118,141 covers only that notes.txt is excluded and reviewer/qa-engineer stems are included; architect.md:257-258 documents filename-derived echo
- References:
  - src/harpia/tasks/promotion.py:279
  - tests/test_task_archive.py:118
  - libraries/agents/architect.md:257
  - .harpia/tasks/current.md:177
- Violated criterion: The receipt echo lists only participants actually present
- Detail: Normal bundle contents are Harpia-written participant reports named <participant_id>.md, for which filename derivation is accurate and avoids parsing report bodies (a deliberate, tested property: malformed/binary reviewer.md is archived verbatim and echoed). The gap is only at the edges: any other .md stem in the bundle is promoted to a participant label, including 'a.' derived from a..md, which cannot be a canonical participant id. Because the echo never blocks promotion and architect.md explicitly describes it as derived from bundle filenames, this is Informational rather than a behavioral failure of the no-participant-validation decision; it is recorded so the echo contract is either tightened or explicitly documented as stem-derived.
- Potential solution: Either filter the echo (never promotion itself) to canonical participant ids or a participant-id shape so stray stems are archived but not labelled participants, with tests for notes.md/a..md/uppercase-extension cases; or amend the criterion/architect documentation to state expressly that any .md stem present is echoed as a participant label. No change to archiving-as-present or body-parsing behavior is needed.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 824.7659310000017
- Token usage: {"input": 2063, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.82, "margin": 0.73, "probabilities": {"aligned": 0.82, "inconsistent": 0.08, "insufficient": 0.09, "unclear": 0.01}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.95, "margin": 0.92, "probabilities": {"conflict": 0.02, "outside": 0.03, "unclear": 0.0, "within": 0.95}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.83, "margin": 0.76, "probabilities": {"evidence_missing": 0.07, "reachable": 0.83, "unclear": 0.05, "unreachable": 0.05}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.8, "margin": 0.7, "probabilities": {"defensive_only": 0.08, "overengineering": 0.01, "proportionate": 0.8, "scope_expansion": 0.1, "unclear": 0.01}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.72, "margin": 0.46, "probabilities": {"aligned": 0.72, "mismatch": 0.26, "missing": 0.01, "unclear": 0.01}}

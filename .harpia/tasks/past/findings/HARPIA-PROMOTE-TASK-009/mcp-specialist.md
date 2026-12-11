---
participant_id: mcp-specialist
task_id: HARPIA-PROMOTE-TASK-009
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_dc037e2ed67d43fbb84b26efea080402
submission_sha256: 0a243816e2e8c045491d64abb004401436222c7543c5f85c28b36d442dd4b291
findings:
- id: MCP-PROMOTE-LOOKUP-001
  level: Low
  position: 0
  summary: Post-success task_id lookup returns identical receipt while ignoring supplied finalization content
  cause: archive_current_task validates finalization shape, then on absent source calls _lookup_receipt which checks only task_id, filename date and archived status membership; supplied status, summaries and replacement_task are never compared with the archived header
  impact: A recovery call with different summaries or even status=deprecated against a promoted archive succeeds with outcome identical and no error, although the same fields with a present source would derive different bytes and be rejected as divergent; identical no longer has one coherent meaning across branches
  potential_solution: 'Either enforce coherence on lookup: derive the expected finalized header from the archived identity plus supplied finalization (finalize_task normalization applies) and reject sanitized when its bytes/hash differ from the archived header; or explicitly declare in the tool docstring, translator/response contract and architect.md that finalization fields are ignored for task_id recovery (and then the same-arguments instruction should be removed). Enforcement matches sign_task/submission precedents; documenting ignored fields matches a pure receipt-recovery design but must be stated so callers do not believe a deprecated retry changed anything.'
  references:
  - src/harpia/tasks/promotion.py:488
  - src/harpia/tasks/promotion.py:496
  - src/harpia/tasks/promotion.py:445
  - src/harpia/tasks/promotion.py:459
  - src/harpia/adapters/mcp/server.py:901
  - libraries/agents/architect.md:279
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: MCP-PROMOTE-ERROR-TEXT-002
  level: Low
  position: 1
  summary: MCP ToolError text drops typed surviving_paths for PromotionErrors raised inside the write block
  cause: The write-block wrapper attaches surviving_paths to the typed PromotionError but leaves the message unchanged, and the MCP adapter forwards only str(exc), so surviving and resumable fields survive only where the original message already embeds them
  impact: In the narrow race where a destination appears or changes between pre-check and copy, an MCP caller following the architect playbook cannot report the surviving paths exactly as returned because the text contains only the conflicting path, even though a destination task may already have been written
  potential_solution: 'Make the adapter deterministic: when catching PromoteTaskError, append surviving_paths, conflicting_paths and resumable state to the ToolError text in a fixed format (mirroring the OSError branch wording), or include surviving paths in those PromotionError messages in promotion.py. Add an MCP-level test that forces an in-try collision/divergence and asserts the surviving paths appear in the client-visible error.'
  references:
  - src/harpia/tasks/promotion.py:351
  - src/harpia/tasks/promotion.py:606
  - src/harpia/tasks/promotion.py:619
  - src/harpia/tasks/promotion.py:632
  - src/harpia/engine/use_cases/promote_task.py:92
  - src/harpia/adapters/mcp/server.py:941
  - libraries/agents/architect.md:264
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: MCP-PROMOTE-STATUS-SCHEMA-003
  level: Informational
  position: 2
  summary: Advertised promote_task input schema leaves status unconstrained
  cause: Server parameter and MCP input contract type status as plain str, so FastMCP generates type string with no enum; the promoted/deprecated constraint exists only in the docstring and the translator runtime check
  impact: Schema-driven clients and agents receive no machine-readable constraint on a required field and learn of invalid values only from a runtime rejection; no writes occur on rejection, so impact is discoverability only
  potential_solution: Annotate the server status parameter as Literal[promoted, deprecated] (narrowing PromoteTaskInput.status consistently if desired) so FastMCP advertises the enum, keeping the translator check as defense in depth; assert the input enum in tests/test_mcp_promote_task.py alongside the existing properties assertions.
  references:
  - src/harpia/adapters/mcp/server.py:904
  - src/harpia/adapters/mcp/contracts.py:103
  - src/harpia/adapters/mcp/translator.py:724
  - src/harpia/adapters/mcp/server.py:703
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: MCP-PROMOTE-TEST-CONSUMPTION-004
  level: Informational
  position: 3
  summary: Repository MCP tests consume text content only and do not assert structured receipt or full schema constraints
  cause: test payload helper parses result.content[0].text JSON and schema assertions cover only property-name sets plus output additionalProperties, leaving required lists, enums, nullability, structured_content and MCP-level absent/empty bundle branches unasserted
  impact: 'Regression evidence gap only: current product behavior is correct under supplemental probing (structured_content, client data model and text agree), but a future weakening of required/enum/nullable declarations or a structured-content divergence would not be caught by the repository tests'
  potential_solution: 'Strengthen tests/test_mcp_promote_task.py: assert result.structured_content equals the expected 12-field receipt (including findings_bundle_path=null for absent bundle and a string path for empty bundle via MCP), assert input required/additionalProperties and output required lists plus outcome/status enums and bundle nullability from list_tools, and add one MCP divergent-collision test asserting the client-visible error names the conflicting path without leaking destination content.'
  references:
  - tests/test_mcp_promote_task.py:79
  - tests/test_mcp_promote_task.py:104
  - tests/test_mcp_promote_task.py:112
  - tests/test_task_archive.py:162
  - src/harpia/adapters/mcp/server.py:502
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): mcp-specialist
- Task: HARPIA-PROMOTE-TASK-009
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_dc037e2ed67d43fbb84b26efea080402
- Submission SHA-256: 0a243816e2e8c045491d64abb004401436222c7543c5f85c28b36d442dd4b291

## Finding MCP-PROMOTE-LOOKUP-001

- Level: Low
- Position: 0
- Summary: Post-success task_id lookup returns identical receipt while ignoring supplied finalization content
- Cause: archive_current_task validates finalization shape, then on absent source calls _lookup_receipt which checks only task_id, filename date and archived status membership; supplied status, summaries and replacement_task are never compared with the archived header
- Impact: A recovery call with different summaries or even status=deprecated against a promoted archive succeeds with outcome identical and no error, although the same fields with a present source would derive different bytes and be rejected as divergent; identical no longer has one coherent meaning across branches
- Evidence: Supplemental isolated MCP probe (not project suite): promoted TASK-1 archive, then call_tool promote_task with task_id=TASK-1, status=deprecated, replacement_task=TASK-OTHER and different summaries returned structured outcome=identical, status=promoted, unchanged hashes, zero writes. Second probe: lookup with blank result_summary was rejected as Declared finalization is invalid, proving fields are shape-validated yet their content is ignored when non-blank. Source-present identical retry with same arguments returned identical via byte comparison, confirming the asymmetry is lookup-branch only.
- References:
  - src/harpia/tasks/promotion.py:488
  - src/harpia/tasks/promotion.py:496
  - src/harpia/tasks/promotion.py:445
  - src/harpia/tasks/promotion.py:459
  - src/harpia/adapters/mcp/server.py:901
  - libraries/agents/architect.md:279
- Violated criterion: Acceptance: post-success retry with optional validated task_id returns the existing receipt with identical outcome; identical semantics must match source-present byte-identity and sign_task/submission precedents, and the architect playbook requires re-calling with the same declared finalization
- Detail: The single-mode MCP schema requires status, result_summary and verification_summary on every call (server.py:901-908), and the tool docstring does not state that they are ignored on the lookup branch. In archive_current_task, _validate_finalization runs first (promotion.py:488-490), so blank summaries fail recovery, but when current.md is absent the branch returns _lookup_receipt(root, lookup_id) (promotion.py:496-501) which verifies only that the archived signature task_id and date match the filename/key and that archived status is promoted or deprecated (promotion.py:445-448), then builds the receipt from archived bytes (promotion.py:459-469). By contrast the source-present branch derives finalized_header from the supplied fields and classifies the destination identical only when archived bytes match exactly, rejecting divergent content (promotion.py:510-548). sign_task identical likewise requires byte-identical generated header (src/harpia/engine/use_cases/sign_task.py:243-245) and participant identical requires the canonical submission hash to match. The lookup receipt fields themselves (archived status, hashes, paths, participants) are truthful about the archive and no writes occur, which limits severity; the defect is silent ignoring of declared caller intent on a required-field contract.
- Potential solution: Either enforce coherence on lookup: derive the expected finalized header from the archived identity plus supplied finalization (finalize_task normalization applies) and reject sanitized when its bytes/hash differ from the archived header; or explicitly declare in the tool docstring, translator/response contract and architect.md that finalization fields are ignored for task_id recovery (and then the same-arguments instruction should be removed). Enforcement matches sign_task/submission precedents; documenting ignored fields matches a pure receipt-recovery design but must be stated so callers do not believe a deprecated retry changed anything.
- System One status: no_suspicion_detected
- System One disposition: consistent
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: none
- Model: jev-1.14.0
- Latency ms: 553.887713002041
- Token usage: {"input": 2456, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.85, "margin": 0.76, "probabilities": {"aligned": 0.85, "inconsistent": 0.05, "insufficient": 0.09, "unclear": 0.01}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.94, "margin": 0.9, "probabilities": {"conflict": 0.02, "outside": 0.04, "unclear": 0.0, "within": 0.94}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.81, "margin": 0.73, "probabilities": {"evidence_missing": 0.08, "reachable": 0.81, "unclear": 0.03, "unreachable": 0.08}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.92, "margin": 0.86, "probabilities": {"defensive_only": 0.01, "overengineering": 0.01, "proportionate": 0.92, "scope_expansion": 0.06, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.78, "margin": 0.6, "probabilities": {"aligned": 0.78, "mismatch": 0.18, "missing": 0.03, "unclear": 0.01}}

## Finding MCP-PROMOTE-ERROR-TEXT-002

- Level: Low
- Position: 1
- Summary: MCP ToolError text drops typed surviving_paths for PromotionErrors raised inside the write block
- Cause: The write-block wrapper attaches surviving_paths to the typed PromotionError but leaves the message unchanged, and the MCP adapter forwards only str(exc), so surviving and resumable fields survive only where the original message already embeds them
- Impact: In the narrow race where a destination appears or changes between pre-check and copy, an MCP caller following the architect playbook cannot report the surviving paths exactly as returned because the text contains only the conflicting path, even though a destination task may already have been written
- Evidence: Code path: PromotionError raises inside the try at src/harpia/tasks/promotion.py:351 (exclusive-write collision) and src/harpia/tasks/promotion.py:606 (in-loop divergent recheck) carry only conflicting_paths in their messages; the wrapper at promotion.py:619-628 adds surviving_paths to the typed exception without changing str(exc); engine wrapper copies fields at src/harpia/engine/use_cases/promote_task.py:92-98; server sends only ToolError(str(exc)) at src/harpia/adapters/mcp/server.py:941-942. Contrast the OSError partial branch at promotion.py:629-637 which embeds Surviving paths and resumable wording in the message, confirmed by supplemental MCP partial-removal probe: error text listed all surviving paths, contained resumable, and leaked neither the simulated OSError marker nor the body sentinel. Pre-check divergent probes likewise embedded the conflicting path plus Nothing was moved.
- References:
  - src/harpia/tasks/promotion.py:351
  - src/harpia/tasks/promotion.py:606
  - src/harpia/tasks/promotion.py:619
  - src/harpia/tasks/promotion.py:632
  - src/harpia/engine/use_cases/promote_task.py:92
  - src/harpia/adapters/mcp/server.py:941
  - libraries/agents/architect.md:264
- Violated criterion: Acceptance: partial-move failure reports surviving paths and resumable state, and divergent collision means stop and report the conflicting paths exactly as returned; the MCP adapter is the documented caller interface for that playbook
- Detail: Engine-level typed PromoteTaskError does carry surviving_paths, conflicting_paths and resumable correctly, and the main partial-failure path (OSError during writes/removal) embeds the surviving list in its message, as the supplemental probe verified end to end through FastMCP Client. The gap is limited to PromotionError instances raised inside the write try (exclusive-create collision from a racing writer, in-loop divergent recheck, or unsafe chain creation), where wrapper-attached surviving_paths never reach the MCP text. The conflicting path is present and sources remain intact, so the safe operator action (stop, do not overwrite or hand-move) is still available; severity is Low because this requires a concurrent change between pre-check classification and the copy loop, and no content, secret or stack detail leaks in any probed branch.
- Potential solution: Make the adapter deterministic: when catching PromoteTaskError, append surviving_paths, conflicting_paths and resumable state to the ToolError text in a fixed format (mirroring the OSError branch wording), or include surviving paths in those PromotionError messages in promotion.py. Add an MCP-level test that forces an in-try collision/divergence and asserts the surviving paths appear in the client-visible error.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 484.6594480040949
- Token usage: {"input": 2300, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.73, "margin": 0.54, "probabilities": {"aligned": 0.73, "inconsistent": 0.05, "insufficient": 0.19, "unclear": 0.03}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.95, "margin": 0.92, "probabilities": {"conflict": 0.02, "outside": 0.03, "unclear": 0.0, "within": 0.95}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.65, "margin": 0.46, "probabilities": {"evidence_missing": 0.19, "reachable": 0.65, "unclear": 0.06, "unreachable": 0.1}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.91, "margin": 0.83, "probabilities": {"defensive_only": 0.01, "overengineering": 0.0, "proportionate": 0.91, "scope_expansion": 0.08, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.93, "margin": 0.87, "probabilities": {"aligned": 0.93, "mismatch": 0.06, "missing": 0.01, "unclear": 0.0}}

## Finding MCP-PROMOTE-STATUS-SCHEMA-003

- Level: Informational
- Position: 2
- Summary: Advertised promote_task input schema leaves status unconstrained
- Cause: Server parameter and MCP input contract type status as plain str, so FastMCP generates type string with no enum; the promoted/deprecated constraint exists only in the docstring and the translator runtime check
- Impact: Schema-driven clients and agents receive no machine-readable constraint on a required field and learn of invalid values only from a runtime rejection; no writes occur on rejection, so impact is discoverability only
- Evidence: Supplemental list_tools probe: input_schema properties.status is {type: string} with required=[directory,status,result_summary,verification_summary], additionalProperties=false, while output_schema status has enum [promoted,deprecated] (src/harpia/adapters/mcp/server.py:514). Repo test confirms status=active is rejected at runtime with Invalid promote_task arguments (tests/test_mcp_promote_task.py:197-198). Precedent for enum inputs exists in the same server: create_worktree branch_mode and preparation are Literal-typed and advertised as enums (src/harpia/adapters/mcp/server.py:704-706).
- References:
  - src/harpia/adapters/mcp/server.py:904
  - src/harpia/adapters/mcp/contracts.py:103
  - src/harpia/adapters/mcp/translator.py:724
  - src/harpia/adapters/mcp/server.py:703
- Violated criterion: MCP schema fidelity: declared tool inputs should machine-describe the values the translator accepts, consistently with the closed output schema enum for the same field
- Detail: Input closure itself is correct: supplemental probes showed extra fields, missing required fields and wrong JSON types are rejected sanitized as Invalid promote_task arguments via the middleware allowlist (promote_task present at server.py:102), and the translator re-checks status membership after stripping nothing (translator.py:724-728). The only gap is advertisement: a client building calls solely from list_tools sees status as an unconstrained string. Output-side coherence is otherwise complete: all 12 fields required, additionalProperties=false, findings_bundle_path nullable, participants string array (server.py:502-533), and supplemental structured_content matched the text payload and the client Root model.
- Potential solution: Annotate the server status parameter as Literal[promoted, deprecated] (narrowing PromoteTaskInput.status consistently if desired) so FastMCP advertises the enum, keeping the translator check as defense in depth; assert the input enum in tests/test_mcp_promote_task.py alongside the existing properties assertions.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 515.9440520001226
- Token usage: {"input": 2075, "output": 275}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.92, "margin": 0.88, "probabilities": {"aligned": 0.92, "inconsistent": 0.04, "insufficient": 0.04, "unclear": 0.0}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.64, "margin": 0.33, "probabilities": {"conflict": 0.04, "outside": 0.31, "unclear": 0.01, "within": 0.64}}
  - reachability: {"choice": "evidence_missing", "dominant_probability": 0.45, "margin": 0.09, "probabilities": {"evidence_missing": 0.45, "reachable": 0.36, "unclear": 0.08, "unreachable": 0.11}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.68, "margin": 0.42, "probabilities": {"defensive_only": 0.03, "overengineering": 0.02, "proportionate": 0.68, "scope_expansion": 0.26, "unclear": 0.01}}
  - criterion_relation: {"choice": "mismatch", "dominant_probability": 0.43, "margin": 0.07, "probabilities": {"aligned": 0.19, "mismatch": 0.43, "missing": 0.36, "unclear": 0.02}}

## Finding MCP-PROMOTE-TEST-CONSUMPTION-004

- Level: Informational
- Position: 3
- Summary: Repository MCP tests consume text content only and do not assert structured receipt or full schema constraints
- Cause: test payload helper parses result.content[0].text JSON and schema assertions cover only property-name sets plus output additionalProperties, leaving required lists, enums, nullability, structured_content and MCP-level absent/empty bundle branches unasserted
- Impact: Regression evidence gap only: current product behavior is correct under supplemental probing (structured_content, client data model and text agree), but a future weakening of required/enum/nullable declarations or a structured-content divergence would not be caught by the repository tests
- Evidence: tests/test_mcp_promote_task.py:79-80 defines _payload via json.loads(result.content[0].text); lines 104-127 assert input/output property sets and output additionalProperties is False, but not input required/additionalProperties, output required, outcome/status enums, or findings_bundle_path nullability. Absent-bundle and empty-bundle semantics are covered only at engine level (tests/test_task_archive.py:162-191) and divergent collision only via typed engine fields (tests/test_task_archive.py:333-372), not through the MCP wire. Supplemental isolated probes via FastMCP Client verified: valid/absent/empty calls return structured_content equal to the text JSON with findings_bundle_path null only when no bundle existed and a path string for an empty bundle; extra, missing and mistyped arguments are rejected sanitized; divergent and deprecated-without-replacement errors contain paths or guidance but no body, sentinel or tmp content markers beyond intended paths.
- References:
  - tests/test_mcp_promote_task.py:79
  - tests/test_mcp_promote_task.py:104
  - tests/test_mcp_promote_task.py:112
  - tests/test_task_archive.py:162
  - src/harpia/adapters/mcp/server.py:502
- Violated criterion: Deterministic MCP evidence standard: schema-bearing responses must be consumed as structured content by tests/clients and declared required, enum and nullable behavior must be covered at the protocol boundary, not only at engine level
- Detail: Other schema-bearing tools in this repository follow the same content-text test style (for example resume and review findings tests), and the FastMCP in-memory Client used here does exercise server output validation and client Root-model construction on every call, so the gap is narrow: the tests would still fail if the payload dropped a field (server validation) or renamed one, but they would not fail if the required list lost an entry, an enum widened, the bundle path became non-nullable, or structured_content diverged from the text block in a future framework/payload change. The architect-recorded complete suite (1283 passed, exit 0) was relied upon and not rerun; supplemental probes are reported as supplemental evidence only and do not replace repository tests.
- Potential solution: Strengthen tests/test_mcp_promote_task.py: assert result.structured_content equals the expected 12-field receipt (including findings_bundle_path=null for absent bundle and a string path for empty bundle via MCP), assert input required/additionalProperties and output required lists plus outcome/status enums and bundle nullability from list_tools, and add one MCP divergent-collision test asserting the client-visible error names the conflicting path without leaking destination content.
- System One status: human_review_required
- System One disposition: human_review_required
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 498.73956000374164
- Token usage: {"input": 2235, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.71, "margin": 0.48, "probabilities": {"aligned": 0.71, "inconsistent": 0.04, "insufficient": 0.23, "unclear": 0.02}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.81, "margin": 0.64, "probabilities": {"conflict": 0.02, "outside": 0.17, "unclear": 0.0, "within": 0.81}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.45, "margin": 0.04, "probabilities": {"evidence_missing": 0.41, "reachable": 0.45, "unclear": 0.08, "unreachable": 0.06}}
  - solution_proportionality: {"choice": "scope_expansion", "dominant_probability": 0.57, "margin": 0.22, "probabilities": {"defensive_only": 0.05, "overengineering": 0.03, "proportionate": 0.35, "scope_expansion": 0.57, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.49, "margin": 0.24, "probabilities": {"aligned": 0.49, "mismatch": 0.25, "missing": 0.23, "unclear": 0.03}}

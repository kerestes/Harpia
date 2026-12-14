---
participant_id: mcp-protocol-reviewer
task_id: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: a8a72f7add3faa85b0adb6f9f9f326ac4c50b6e690dd0af41fa7290642c9f4d0
findings:
- id: mcp-bind-receipt-preserved-path-001
  level: Low
  position: 0
  summary: bind_skills receipt mislabels the rewritten project config as preserved
  cause: bind_skills adds config_path to the preserved set after the transaction has replaced that same path with the new binding and completion marker.
  impact: MCP clients consuming preserved_files cannot distinguish an unchanged path from the project configuration that was modified by the operation, so the side-effect receipt is materially inaccurate for audit and follow-up decisions.
  potential_solution: Do not classify the rewritten project.yml as preserved; either omit it from preserved_files (if those arrays are intended only for native materialization) or add a closed updated_files field and populate it consistently for config and replaced native targets, with focused protocol assertions.
  references:
  - src/harpia/engine/use_cases/bind_skills.py:252-275
  - src/harpia/adapters/mcp/translator.py:331-345
  - docs/mcp-interface.md:61-69
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): mcp-protocol-reviewer
- Task: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: a8a72f7add3faa85b0adb6f9f9f326ac4c50b6e690dd0af41fa7290642c9f4d0

## Finding Low — mcp-bind-receipt-preserved-path-001

- Level: Low
- Position: 0
- Summary: bind_skills receipt mislabels the rewritten project config as preserved
- Cause: bind_skills adds config_path to the preserved set after the transaction has replaced that same path with the new binding and completion marker.
- Impact: MCP clients consuming preserved_files cannot distinguish an unchanged path from the project configuration that was modified by the operation, so the side-effect receipt is materially inaccurate for audit and follow-up decisions.
- Evidence: The binding builds the replacement config and passes it as a replace_existing ProjectFile, then unconditionally executes preserved.add(config_path) before returning BindSkillsResult. In an isolated fixture, a successful bind returned preserved_files containing .harpia/project.yml while the bytes changed and skill_binding_completed became true.
- References:
  - src/harpia/engine/use_cases/bind_skills.py:252-275
  - src/harpia/adapters/mcp/translator.py:331-345
  - docs/mcp-interface.md:61-69
- Violated criterion: MCP side-effect receipt contract: the serialized result must accurately describe the actual write/preserve outcome of the tool.
- Detail: The output schema declares created_files and preserved_files as the materialization receipt, but the use case initializes preserved from materialization.preserved, applies the project-config replacement through _replace_config_if_unchanged, and then appends config_path to preserved. The resulting MCP payload therefore reports a file as preserved even though it was atomically replaced. This is observable without relying on internal objects: the successful operation changes .harpia/project.yml and the returned payload still lists that path under preserved_files. The lifecycle and binding state are correct, but the receipt's write classification is not.
- Potential solution: Do not classify the rewritten project.yml as preserved; either omit it from preserved_files (if those arrays are intended only for native materialization) or add a closed updated_files field and populate it consistently for config and replaced native targets, with focused protocol assertions.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 1047.8420019999248
- Token usage: input: 1606; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.64; margin=0.33; probabilities: evidence_missing=0.31, reachable=0.64, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.91; probabilities: defensive_only=0.0, overengineering=0.01, proportionate=0.95, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, mismatch=0.03, missing=0.05, unclear=0.01

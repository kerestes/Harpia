---
participant_id: reviewer-2
task_id: HARPIA-SPECIFIC-GATE-PALETTE-013
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_31a1b67613a24b6189b97a27b7a169eb
submission_sha256: 96c09c86a0eea9538b1b46cc46438174a7def9503f9cca333ae0537d33085eb1
findings:
- id: R2-013-OLD-DOC-GATE-IDS
  level: Medium
  position: 0
  summary: Maintained gate-selection documentation still directs callers to retired gate IDs
  cause: The specific-13 registry migration updated runtime registry and selector IDs but left docs/ollaya-gate-selection.md using the retired mcp-specialist and design-reviewer IDs.
  impact: A contributor following the maintained mapping can submit IDs that select_gates now filters out, producing a pending/no-candidate result instead of the intended MCP or screen-design gate; the documented gate mapping therefore no longer describes an executable contract.
  potential_solution: Update the mapping to the canonical specific-13 IDs (mcp-protocol-reviewer and screen-design-reviewer), reconcile the remaining legacy aliases in that document with the registry, and add a grep/contract check covering maintained docs as well as source and tests.
  references:
  - docs/ollaya-gate-selection.md:101-110
  - src/harpia/engine/use_cases/select_gates.py:188-195
  - libraries/agents/registry.yml:117-226
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-SPECIFIC-GATE-PALETTE-013
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_31a1b67613a24b6189b97a27b7a169eb
- Submission SHA-256: 96c09c86a0eea9538b1b46cc46438174a7def9503f9cca333ae0537d33085eb1

## Finding R2-013-OLD-DOC-GATE-IDS

- Level: Medium
- Position: 0
- Summary: Maintained gate-selection documentation still directs callers to retired gate IDs
- Cause: The specific-13 registry migration updated runtime registry and selector IDs but left docs/ollaya-gate-selection.md using the retired mcp-specialist and design-reviewer IDs.
- Impact: A contributor following the maintained mapping can submit IDs that select_gates now filters out, producing a pending/no-candidate result instead of the intended MCP or screen-design gate; the documented gate mapping therefore no longer describes an executable contract.
- Evidence: The current registry exposes mcp-protocol-reviewer and screen-design-reviewer while the documentation table names mcp-specialist at line 105 and design-reviewer at line 108. The selector only accepts IDs present as exposure=gate in the canonical registry (src/harpia/engine/use_cases/select_gates.py:188-195).
- References:
  - docs/ollaya-gate-selection.md:101-110
  - src/harpia/engine/use_cases/select_gates.py:188-195
  - libraries/agents/registry.yml:117-226
- Violated criterion: Acceptance criterion: migrate every old-ID reference in context-facing code/documentation except historical past/**; no retired gate ID should remain as an executable selection instruction.
- Detail: This is not the known stale core-context handoff: it is a repository-maintained gate-selection document outside .harpia/context. Its mapping still names mcp-specialist and design-reviewer, both deleted from libraries/agents and no longer accepted by select_gates. The selector's filtering makes the failure deterministic: callers using the documented IDs get no eligible candidate and a pending result when the supplied list is non-empty. The same document also contains other legacy labels, but the two cited names directly contradict the new canonical palette and are enough to break the documented consumer path.
- Potential solution: Update the mapping to the canonical specific-13 IDs (mcp-protocol-reviewer and screen-design-reviewer), reconcile the remaining legacy aliases in that document with the registry, and add a grep/contract check covering maintained docs as well as source and tests.
- System One status: no_suspicion_detected
- System One disposition: consistent
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: none
- Model: jev-1.14.0
- Latency ms: 290.2722110011382
- Token usage: {"input": 1767, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.87, "margin": 0.78, "probabilities": {"aligned": 0.87, "inconsistent": 0.03, "insufficient": 0.09, "unclear": 0.01}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.99, "margin": 0.98, "probabilities": {"conflict": 0.0, "outside": 0.01, "unclear": 0.0, "within": 0.99}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.82, "margin": 0.71, "probabilities": {"evidence_missing": 0.11, "reachable": 0.82, "unclear": 0.03, "unreachable": 0.04}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.87, "margin": 0.75, "probabilities": {"defensive_only": 0.0, "overengineering": 0.01, "proportionate": 0.87, "scope_expansion": 0.12, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.99, "margin": 0.98, "probabilities": {"aligned": 0.99, "mismatch": 0.01, "missing": 0.0, "unclear": 0.0}}

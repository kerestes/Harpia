---
participant_id: security-reviewer
task_id: HARPIA-CATALOG-GRAPH-MIGRATION-003
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 9caa15613d690febcb3ce078861f795257bc65c20a1bc6af7fc08f4ffcce8840
findings:
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-SEC-001
  level: Informational
  position: 0
  summary: Catalog schema_version 2.0 (float) loads despite strict v2-only validation
  cause: CatalogModel relies on strict Literal[2] without an exact-integer validator, so pydantic Literal equality accepts the float 2.0 as version 2 while other non-integer forms are rejected.
  impact: 'Informational only: the catalog is trusted installation data, full structural validation still applies, and v1 shapes still fail; a hand-edited 2.0 catalog loads instead of failing closed, inconsistent with the repository exact-integer version policy.'
  potential_solution: If exact-integer parity with project_config.py is desired, add a mode="before" field validator to both catalog schema_version fields requiring type(value) is int and value == 2, with synthetic 2.0, "2", and true cases; otherwise record this as an accepted Informational residual. No other correction is obvious or required for the security boundary.
  references:
  - src/harpia/catalog/models.py:54
  - src/harpia/catalog/models.py:116
  - src/harpia/catalog/models.py:121
  - src/harpia/config/project_config.py:301
  - .harpia/tasks/current.md:117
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
- Task: HARPIA-CATALOG-GRAPH-MIGRATION-003
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 9caa15613d690febcb3ce078861f795257bc65c20a1bc6af7fc08f4ffcce8840

## Finding Informational — HARPIA-CATALOG-GRAPH-MIGRATION-003-SEC-001

- Level: Informational
- Position: 0
- Summary: Catalog schema_version 2.0 (float) loads despite strict v2-only validation
- Cause: CatalogModel relies on strict Literal[2] without an exact-integer validator, so pydantic Literal equality accepts the float 2.0 as version 2 while other non-integer forms are rejected.
- Impact: Informational only: the catalog is trusted installation data, full structural validation still applies, and v1 shapes still fail; a hand-edited 2.0 catalog loads instead of failing closed, inconsistent with the repository exact-integer version policy.
- Evidence: Supplemental probes in /tmp/opencode/HARPIA-CATALOG-GRAPH-MIGRATION-003/security-reviewer/security_probe.py and security_probe2.py: temporary catalog copies with schema_version: 2.0 in technologies.yml and in questions.yml both loaded successfully, while schema_version values "2", true, 1, 3, and 1.0 raised CatalogValidationError; the real catalog loads 20 entities and 7 relations.
- References:
  - src/harpia/catalog/models.py:54
  - src/harpia/catalog/models.py:116
  - src/harpia/catalog/models.py:121
  - src/harpia/config/project_config.py:301
  - .harpia/tasks/current.md:117
- Violated criterion: Task Models and loader: load_catalog fails closed on non-2 schema versions under strict models (.harpia/tasks/current.md:114-122); acceptance requires the real catalog to load under schema v2 with no compatibility shim.
- Detail: CatalogModel sets ConfigDict(extra="forbid", strict=True) at src/harpia/catalog/models.py:54 and both catalog roots declare schema_version: Literal[2] at lines 116 and 121. Under pydantic, strict Literal checking uses equality, so the YAML float 2.0 (which equals integer 2) is accepted, whereas the string "2", boolean true, and integers 1 and 3, and the float 1.0, are rejected; this was reproduced against temporary catalog copies loaded through load_catalog, for each file separately. The neighboring ProjectConfig contract handles the same field differently: src/harpia/config/project_config.py:301-309 adds a mode="before" validator requiring type(value) is int and value == 2, with a comment explicitly rejecting 2.0. No reachable security boundary is crossed here: catalog files are trusted installation data loaded from the fixed resource root (src/harpia/catalog/loader.py:289-295), MCP callers cannot set schema_version, accepting 2.0 does not admit any v1 structure (extra fields remain forbidden and 1/1.0 still fail), and every other synthetic fail-closed case in the task list was verified to reject. The same Literal-plus-strict pattern existed at HEAD with Literal[1], so this is inherited strictness semantics newly exposed by the v2 bump rather than a reshape regression. It is reported as a strictness-consistency residual for explicit operator/architect disposition.
- Potential solution: If exact-integer parity with project_config.py is desired, add a mode="before" field validator to both catalog schema_version fields requiring type(value) is int and value == 2, with synthetic 2.0, "2", and true cases; otherwise record this as an accepted Informational residual. No other correction is obvious or required for the security boundary.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 271.33252201019786
- Token usage: input: 2252; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.04, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.88; margin=0.8; probabilities: conflict=0.04, outside=0.08, unclear=0.0, within=0.88
  - reachability: choice=reachable; dominant_probability=0.63; margin=0.44; probabilities: evidence_missing=0.19, reachable=0.63, unclear=0.03, unreachable=0.15
  - solution_proportionality: choice=proportionate; dominant_probability=0.79; margin=0.71; probabilities: defensive_only=0.07, overengineering=0.06, proportionate=0.79, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.51; margin=0.11; probabilities: aligned=0.51, mismatch=0.4, missing=0.05, unclear=0.04

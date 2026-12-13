---
participant_id: mcp-protocol-reviewer
task_id: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: ab5a72cd82e23d0b92fb7e98523dd968b8c0703d2f1d51d6edea5f9dffcd3092
findings:
- id: MCP-002
  level: Medium
  position: 1
  summary: Relative directory arguments bind through the MCP server cwd
  cause: Every instance-bound MCP translator accepts any non-blank directory string and converts it with Path(directory).expanduser() without requiring an absolute path; resolve_local_instance then calls supplied.resolve(), which anchors a relative path at the server process working directory rather than at any caller-known base.
  impact: The identical relative argument resolves to different instances depending on the directory the harness launched harpia-mcp from. Read-only tools fail sanitized or disclose the resolved root, but the mutating tools (sign_task creation, implement_stack writes, participant report persistence, promote_task moves) can write or move files inside an unintended instance before the caller sees resolved_root on the receipt. Normal absolute-path callers are unaffected, which is why this is seam fragility rather than an observed operational break.
  potential_solution: Require an absolute directory in the MCP translators for every instance-bound tool (mirroring the create_worktree target_path check at translator.py:971), rejecting relative values with the existing sanitized 'Invalid <tool> arguments' ToolError before dispatch, and add protocol tests pinning relative-directory rejection for one read-only and one mutating tool. CLI invocation-directory semantics remain unchanged because CLI adapters do not use these translators.
  references:
  - src/harpia/adapters/mcp/translator.py:131
  - src/harpia/adapters/mcp/translator.py:171
  - src/harpia/adapters/mcp/translator.py:971
  - src/harpia/config/project_origin.py:61
  - src/harpia/adapters/mcp/server.py:920
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: MCP-001
  level: Low
  position: 0
  summary: Five MCP tools publish no closed output schema
  cause: decide_stack, harpia_status, implement_stack, sign_task and select_gates are registered as bare @mcp.tool() with dict[str, Any] returns and no explicit output_schema, so FastMCP infers an open object schema with no properties, unlike the other ten tools which register explicit closed schemas.
  impact: 'Current payloads are built field-by-field and do not leak today, but the declared contract does not pin the receipt shape: a future translator change adding, dropping or nulling a field would pass protocol validation unchecked, and clients cannot rely on the declared shape for sign_task, select_gates, implement_stack or decide_stack results.'
  potential_solution: Register explicit closed output_schema values for harpia_status, decide_stack, implement_stack, sign_task and select_gates following the existing _PROMOTE_TASK_OUTPUT_SCHEMA / _RESOLVE_REVIEWER_MODELS_OUTPUT_SCHEMA pattern (additionalProperties false at every object level, required receipt fields, nullable fields declared explicitly, answers as a string-enum map for select_gates), keep the field-by-field payload builders, and add list_tools shape assertions so schema and payload cannot drift silently.
  references:
  - src/harpia/adapters/mcp/server.py:736
  - src/harpia/adapters/mcp/server.py:743
  - src/harpia/adapters/mcp/server.py:817
  - src/harpia/adapters/mcp/server.py:920
  - src/harpia/adapters/mcp/server.py:978
  - src/harpia/adapters/mcp/translator.py:96
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: MCP-003
  level: Low
  position: 2
  summary: sign_task overwrite consent flag accepts coerced non-boolean wire values
  cause: The sign_task tool declares overwrite as a plain bool parameter; FastMCP/pydantic lax bool coercion converts JSON strings such as 'yes' to True before the translator's isinstance(overwrite, bool) guard runs, so wrongly-typed wire values are honored instead of rejected. search_past_tasks already demonstrates the strict pattern in this codebase by declaring limit/offset as StrictInt.
  impact: A caller sending a non-boolean overwrite value (for example a form-encoded or hand-built JSON string) receives consent semantics and the resulting file creation proceeds, contrary to strict input typing at the protocol boundary. Practical risk is low because overwrite is declared operator consent relayed by the architect rather than authentication, but a mistyped flag should fail closed rather than take effect.
  potential_solution: Declare overwrite with a strict boolean type (pydantic StrictBool, mirroring the StrictInt usage for search_past_tasks limit/offset) so string or numeric wire values fail framework validation and surface through the existing sanitized 'Invalid sign_task arguments' ToolError, and add a protocol regression test sending overwrite as a string.
  references:
  - src/harpia/adapters/mcp/server.py:932
  - src/harpia/adapters/mcp/server.py:1177
  - src/harpia/adapters/mcp/translator.py:173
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
- Task: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: ab5a72cd82e23d0b92fb7e98523dd968b8c0703d2f1d51d6edea5f9dffcd3092

## Finding Medium — MCP-002

- Level: Medium
- Position: 1
- Summary: Relative directory arguments bind through the MCP server cwd
- Cause: Every instance-bound MCP translator accepts any non-blank directory string and converts it with Path(directory).expanduser() without requiring an absolute path; resolve_local_instance then calls supplied.resolve(), which anchors a relative path at the server process working directory rather than at any caller-known base.
- Impact: The identical relative argument resolves to different instances depending on the directory the harness launched harpia-mcp from. Read-only tools fail sanitized or disclose the resolved root, but the mutating tools (sign_task creation, implement_stack writes, participant report persistence, promote_task moves) can write or move files inside an unintended instance before the caller sees resolved_root on the receipt. Normal absolute-path callers are unaffected, which is why this is seam fragility rather than an observed operational break.
- Evidence: Supplemental probe relative_directory_from_parent_cwd: search_past_tasks with directory='instB' succeeded binding /tmp/.../instB when the process cwd was the parent containing instB; relative_directory_from_other_cwd: the same argument from cwd=instA failed sanitized with 'Unable to search past tasks for the supplied directory', proving cwd-dependent binding of one argument. Code: translators accept relative strings at translator.py:131 (implement_stack), 171 (sign_task), 223 (select_gates), 506 (harpia_review_findings), 663 (resolve_reviewer_models), 705 (resume_findings), 767 (search_past_tasks) and 869 (promote_task); project_origin.py:61-66 resolves via supplied.resolve(). Contrast create_worktree target_path, which explicitly requires an absolute path at translator.py:971-972.
- References:
  - src/harpia/adapters/mcp/translator.py:131
  - src/harpia/adapters/mcp/translator.py:171
  - src/harpia/adapters/mcp/translator.py:971
  - src/harpia/config/project_origin.py:61
  - src/harpia/adapters/mcp/server.py:920
- Violated criterion: Exact-instance binding: operations must resolve to the exact supplied local instance, refuse invalid or ambiguous targets fail-closed, and never silently substitute the caller's (here the server process's) working directory.
- Detail: Category: seam-fragility. The MCP protocol has no client-cwd concept, so a relative directory is an ambiguous target whose meaning is currently defined by server launch cwd, an input the caller does not control or see. Absolute-path probes confirmed correct exact binding with no sibling substitution (sign_task from a subdirectory wrote only instance B; resume/search on sibling A returned no B data; implement_stack from a subdirectory created all 46 files inside instance E), so the defect is limited to relative inputs. Receipts disclose resolved_root, but for sign_task/implement_stack/promote_task that disclosure arrives after the side effect.
- Potential solution: Require an absolute directory in the MCP translators for every instance-bound tool (mirroring the create_worktree target_path check at translator.py:971), rejecting relative values with the existing sanitized 'Invalid <tool> arguments' ToolError before dispatch, and add protocol tests pinning relative-directory rejection for one read-only and one mutating tool. CLI invocation-directory semantics remain unchanged because CLI adapters do not use these translators.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 266.1931269976776
- Token usage: input: 2062; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.81; margin=0.66; probabilities: aligned=0.81, inconsistent=0.15, insufficient=0.03, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.6; margin=0.28; probabilities: evidence_missing=0.32, reachable=0.6, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.68; margin=0.43; probabilities: defensive_only=0.04, overengineering=0.03, proportionate=0.25, scope_expansion=0.68, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.86; margin=0.79; probabilities: aligned=0.86, mismatch=0.06, missing=0.07, unclear=0.01

## Finding Low — MCP-001

- Level: Low
- Position: 0
- Summary: Five MCP tools publish no closed output schema
- Cause: decide_stack, harpia_status, implement_stack, sign_task and select_gates are registered as bare @mcp.tool() with dict[str, Any] returns and no explicit output_schema, so FastMCP infers an open object schema with no properties, unlike the other ten tools which register explicit closed schemas.
- Impact: Current payloads are built field-by-field and do not leak today, but the declared contract does not pin the receipt shape: a future translator change adding, dropping or nulling a field would pass protocol validation unchecked, and clients cannot rely on the declared shape for sign_task, select_gates, implement_stack or decide_stack results.
- Evidence: Supplemental in-memory FastMCP probe (tool_schemas): decide_stack, harpia_status, implement_stack, select_gates and sign_task report output_top_closed=false with output keys only [additionalProperties, type] and no properties, while check_stack_compatibility, create_worktree, harpia_review_findings, list_stack_catalog, load_skill, promote_task, resolve_reviewer_models, resume_findings, search_past_tasks and search_skills report closed schemas. Code: server.py registers the five tools without output_schema at lines 736-740, 743-774, 817-858, 920-975 and 978-1003; decide_stack additionally serializes through the generic recursive _jsonable helper (translator.py:82-111) rather than a field-by-field payload.
- References:
  - src/harpia/adapters/mcp/server.py:736
  - src/harpia/adapters/mcp/server.py:743
  - src/harpia/adapters/mcp/server.py:817
  - src/harpia/adapters/mcp/server.py:920
  - src/harpia/adapters/mcp/server.py:978
  - src/harpia/adapters/mcp/translator.py:96
- Violated criterion: Task scope: tool schemas and closed output payloads; MCP gate criterion that the declared output shape match the actual payload exactly, including nested objects, with no undeclared fields able to leak internal objects unchecked.
- Detail: Category: seam-fragility. No operational break was observed: probe calls returned the documented receipt fields for sign_task and implement_stack, and translation is field-by-field for sign_task/select_gates; the fragility is that this correctness is enforced only by construction in translator dict literals, not by the published output schema, so the protocol contract cannot catch drift. This is distinct from the accepted implement_stack getattr-null tolerance residual, which concerns payload values, whereas this finding concerns the absence of any declared closed shape for five tools at the MCP boundary.
- Potential solution: Register explicit closed output_schema values for harpia_status, decide_stack, implement_stack, sign_task and select_gates following the existing _PROMOTE_TASK_OUTPUT_SCHEMA / _RESOLVE_REVIEWER_MODELS_OUTPUT_SCHEMA pattern (additionalProperties false at every object level, required receipt fields, nullable fields declared explicitly, answers as a string-enum map for select_gates), keep the field-by-field payload builders, and add list_tools shape assertions so schema and payload cannot drift silently.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 244.69762099033687
- Token usage: input: 2016; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.04, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.89; margin=0.81; probabilities: conflict=0.02, outside=0.08, unclear=0.01, within=0.89
  - reachability: choice=evidence_missing; dominant_probability=0.46; margin=0.0; probabilities: evidence_missing=0.46, reachable=0.46, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.51; margin=0.17; probabilities: defensive_only=0.1, overengineering=0.05, proportionate=0.34, scope_expansion=0.51, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.55; margin=0.32; probabilities: aligned=0.55, mismatch=0.23, missing=0.18, unclear=0.04

## Finding Low — MCP-003

- Level: Low
- Position: 2
- Summary: sign_task overwrite consent flag accepts coerced non-boolean wire values
- Cause: The sign_task tool declares overwrite as a plain bool parameter; FastMCP/pydantic lax bool coercion converts JSON strings such as 'yes' to True before the translator's isinstance(overwrite, bool) guard runs, so wrongly-typed wire values are honored instead of rejected. search_past_tasks already demonstrates the strict pattern in this codebase by declaring limit/offset as StrictInt.
- Impact: A caller sending a non-boolean overwrite value (for example a form-encoded or hand-built JSON string) receives consent semantics and the resulting file creation proceeds, contrary to strict input typing at the protocol boundary. Practical risk is low because overwrite is declared operator consent relayed by the architect rather than authentication, but a mistyped flag should fail closed rather than take effect.
- Evidence: Supplemental probe sign_overwrite_string_yes: sign_task called over the in-memory FastMCP client with overwrite='yes' (string) returned ok=true and created PROBE2-T2 current.md on the probe instance. Code: server.py:932 declares 'overwrite: bool = False'; translator.py:173-174 checks isinstance(arguments.overwrite, bool) only after framework coercion; contrast server.py:1177-1178 where search limit/offset use StrictInt and the probe showed limit=true, limit=1.5 and directory=123 all rejected with sanitized ToolErrors.
- References:
  - src/harpia/adapters/mcp/server.py:932
  - src/harpia/adapters/mcp/server.py:1177
  - src/harpia/adapters/mcp/translator.py:173
- Violated criterion: Input schemas: strict types with rejection of wrongly-typed values before any side effect, applied consistently across tools at the MCP boundary.
- Detail: Category: seam-fragility. The coercion was confirmed end-to-end through the real FastMCP in-memory transport with a file-creation side effect on dispatch, so this is not a translator-only observation. Other probed wrong-type inputs (integer directory, float/bool limit, extra arguments) were correctly rejected with generic sanitized ToolErrors, isolating the laxness to boolean coercion. No authentication claim attaches to overwrite either way, limiting severity.
- Potential solution: Declare overwrite with a strict boolean type (pydantic StrictBool, mirroring the StrictInt usage for search_past_tasks limit/offset) so string or numeric wire values fail framework validation and surface through the existing sanitized 'Invalid sign_task arguments' ToolError, and add a protocol regression test sending overwrite as a string.
- position: 2

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 366.0784209932899
- Token usage: input: 1876; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.84; margin=0.74; probabilities: aligned=0.84, inconsistent=0.1, insufficient=0.05, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.85; margin=0.77; probabilities: conflict=0.06, outside=0.08, unclear=0.01, within=0.85
  - reachability: choice=evidence_missing; dominant_probability=0.5; margin=0.1; probabilities: evidence_missing=0.5, reachable=0.4, unclear=0.05, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.45; margin=0.03; probabilities: defensive_only=0.09, overengineering=0.03, proportionate=0.45, scope_expansion=0.42, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.7; margin=0.54; probabilities: aligned=0.7, mismatch=0.1, missing=0.16, unclear=0.04

---
participant_id: reviewer
task_id: HARPIA-PERMISSIVE-STACK-FOUNDATION-005-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 35efac3c75b3e9e121a7d614f69f3d59a6d3e28d761b94d107e9b4fde0e1b60e
findings:
- id: reviewer-dependency-alternatives-all-or-nothing-suppression
  level: Low
  position: 0
  summary: One non-canonical graph-declared ID suppresses the whole MCP dependency diagnostic, erasing validated alternatives and the validated selected dependency ID.
  cause: The implement_stack ToolError handler gates the sanitized diagnostic on a single all(...) predicate spanning the selected dependency ID and every graph-declared alternative; a single alternative ID that fails the canonical-ID regex makes the whole tuple fail and falls back to the generic 'Unable to implement the supplied stack' error (src/harpia/adapters/mcp/server.py:1058-1073).
  impact: For a loadable catalog mixing canonical and non-canonical language alternative IDs on one framework/runtime, the caller loses the validated graph-declared alternatives and the selected dependency ID precisely in the case this correction exists to report, leaving only the generic failure; pre-write failure and safety are preserved, so the impact is diagnostic only.
  potential_solution: 'Expose the validated subset instead of an all-or-nothing gate: the selected dependency ID can always be shown (it is plan-validated), and alternatives can be filtered per item so only non-conforming IDs are omitted. Alternatively, validate catalog entity ID shape at catalog load (mirroring _CATALOG_IDENTIFIER) so a mixed set cannot exist; that option is a broader contract change to the catalog resource. Either choice adjusts the docs/mcp-interface.md wording (''when their identifiers are canonical'') and the operator may need to decide whether partial exposure or load-time rejection is the intended product contract; if that decision is out of scope, the current behavior should at least be recorded as an accepted limitation.'
  references:
  - src/harpia/adapters/mcp/server.py:1058-1073
  - src/harpia/adapters/mcp/server.py:1063-1067
  - src/harpia/skills/planning.py:225-238
  - src/harpia/skills/models.py:253-256
  - src/harpia/catalog/models.py:42-49
  - tests/test_mcp_implement_stack.py:395-445
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-PERMISSIVE-STACK-FOUNDATION-005-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 35efac3c75b3e9e121a7d614f69f3d59a6d3e28d761b94d107e9b4fde0e1b60e

## Finding Low — reviewer-dependency-alternatives-all-or-nothing-suppression

- Level: Low
- Position: 0
- Summary: One non-canonical graph-declared ID suppresses the whole MCP dependency diagnostic, erasing validated alternatives and the validated selected dependency ID.
- Cause: The implement_stack ToolError handler gates the sanitized diagnostic on a single all(...) predicate spanning the selected dependency ID and every graph-declared alternative; a single alternative ID that fails the canonical-ID regex makes the whole tuple fail and falls back to the generic 'Unable to implement the supplied stack' error (src/harpia/adapters/mcp/server.py:1058-1073).
- Impact: For a loadable catalog mixing canonical and non-canonical language alternative IDs on one framework/runtime, the caller loses the validated graph-declared alternatives and the selected dependency ID precisely in the case this correction exists to report, leaving only the generic failure; pre-write failure and safety are preserved, so the impact is diagnostic only.
- Evidence: Supplemental reproduction in the isolated workspace (/tmp/opencode/HARPIA-PERMISSIVE-STACK-FOUNDATION-005-CORR-001/supplemental_boundary_checks.py, run with PYTHONDONTWRITEBYTECODE=1 .venv/bin/python; it monkeypatches server.dispatcher.dispatch to raise the typed StackDependencyError and calls the implement_stack MCP tool through a FastMCP client). Observed: alternatives ('java','kotlin') -> 'Unable to implement the supplied stack: selected framework spring-boot requires a selected language; available alternatives: java, kotlin'; alternatives ('java','weird.id') -> 'Unable to implement the supplied stack'; engine side, resolve_approved_stack_plan on a loadable synthetic catalog (framework sample-framework with implemented_under edges to java-like and weird.id) raised StackDependencyError(kind='framework', identifier='sample-framework', alternatives=('java-like','weird.id')), and the same tuple at the MCP boundary returned only the generic error; a 79-character validator-accepted alternative was exposed in full (no truncation), and the 32/64 limits flagged by the architect are confirmed gone. The repository tests test_mcp_rejects_malformed_typed_dependency_diagnostics and test_mcp_does_not_expose_unsafe_dependency_ids cover only fully malformed sets, never a mixed validated/unvalidated set.
- References:
  - src/harpia/adapters/mcp/server.py:1058-1073
  - src/harpia/adapters/mcp/server.py:1063-1067
  - src/harpia/skills/planning.py:225-238
  - src/harpia/skills/models.py:253-256
  - src/harpia/catalog/models.py:42-49
  - tests/test_mcp_implement_stack.py:395-445
- Violated criterion: Acceptance criterion 1: 'MCP invocation with an unsatisfied framework/language or runtime/language dependency returns validated graph-declared alternative language IDs and selected dependency ID without choosing automatically or leaking unrelated raw exception data.' In the reproduced mixed case the invocation returns neither the validated alternative IDs nor the selected dependency ID.
- Detail: The corrected boundary exposes the typed StackDependencyError as a sanitized ToolError only when every identifier in (exc.identifier, *exc.alternatives) matches [a-z0-9]+(?:[-_][a-z0-9]+)* and at least one alternative exists. Two facts make the all-or-nothing predicate lose validated information. First, exc.identifier is always a member of ApprovedStackPlan.technology_ids and therefore already validated by the identical _CATALOG_IDENTIFIER pattern (src/harpia/skills/models.py:253-256), yet it is suppressed together with the alternatives when a sibling fails the regex. Second, catalog entity IDs are plain strings with no shape validator (TechnologyEntity in src/harpia/catalog/models.py:42-49 validates only category/data_category), so a catalog declaring one conforming and one non-conforming language alternative loads and resolves (my supplemental case C proves _validate_references accepts it), and the conforming, validated alternative disappears too. This is the same defect class the architect's inspection rejected for the earlier numeric cutoffs: 'arbitrary unapproved thresholds must not silently erase validated graph information' (current.md, architect inspection section); here a per-item regex applied collectively erases validated graph information wholesale. Honest counter-reading: the criterion's clause 'Preserve generic/sanitized handling for unrelated errors and malformed/untrusted inputs' could be read as sanctioning the generic fallback once any identifier is unvalidated, and no production path is currently affected (the shipped catalog is fully canonical; non-canonical IDs cannot be selected because ApprovedStackPlan rejects them; the guard is otherwise grounded and no secret/path/exception text leaks). That is why severity is Low: the pre-write rejection, no-auto-selection, sanitization and no-write guarantees all hold; only the diagnostic degrades. A test gap accompanies it: existing repo tests assert either full exposure (all canonical) or full suppression (all malformed) and never the mixed set, so this behavior is unobserved by the suite.
- Potential solution: Expose the validated subset instead of an all-or-nothing gate: the selected dependency ID can always be shown (it is plan-validated), and alternatives can be filtered per item so only non-conforming IDs are omitted. Alternatively, validate catalog entity ID shape at catalog load (mirroring _CATALOG_IDENTIFIER) so a mixed set cannot exist; that option is a broader contract change to the catalog resource. Either choice adjusts the docs/mcp-interface.md wording ('when their identifiers are canonical') and the operator may need to decide whether partial exposure or load-time rejection is the intended product contract; if that decision is out of scope, the current behavior should at least be recorded as an accepted limitation.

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

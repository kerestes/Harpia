# MCP interface

Harpia exposes a local `stdio` MCP server. The MCP adapter translates tool
arguments into the same typed requests used by the CLI and presents shared
engine results. The installer registers the server globally for the selected
harness (OpenCode, Codex, or Claude Code); the `harpia-mcp` entrypoint can
also be launched manually for debugging and communicates over `stdio`.

| Tool | Purpose | Writes |
|---|---|---|
| `harpia_status` | Return installed version and service status | No |
| `decide_stack` | Produce read-only catalog-backed technology proposals from a project description (project-independent; no directory or registration required) | No |
| `list_stack_catalog` | List the four catalog categories with canonical id/label entries | No |
| `check_stack_compatibility` | Look up one technology in the declarative catalog | No |
| `implement_stack` | Materialize agents and skills for an explicit approved plan | Bounded project writes |
| `sign_task` | Create the exact instance's signed current-task header; a consented overwrite archives the predecessor first | Bounded project writes |
| `select_gates` | Classify available optional gates using the current task header and configured decision support | No |
| `harpia_review_findings` | Analyze supplied findings (advisory mode), or persist one complete participant review batch (participant mode) | Advisory: no; participant: bounded writes |
| `resume_findings` | Return front-matter summaries of participant reports actually present | No |
| `promote_task` | Archive the signed current task and its findings bundle under `past/` | Bounded project writes |
| `search_past_tasks` | Instance-bound keyword search over strict version-2 past task archives | No |
| `resolve_reviewer_models` | Resolve the live reviewer-pair model assignment with per-slot source and drift disclosure | No |
| `create_worktree` | Create a generic Git worktree with optional Harpia preparation | Git side effects; bounded writes when prepared |
| `search_skills` | Search contextual skill descriptions and return metadata | No |
| `load_skill` | Load metadata and the full body of one contextual skill | No |
| `list_skills` | List all registered skill metadata without skill bodies; project-independent | No |
| `bind_skills` | Persist one confirmed definition/contextual skill binding for the exact local instance and materialize it | Bounded project writes |

Important boundaries:

- `decide_stack` proposes; it does not approve compatibility or generate
  application source;
- `check_stack_compatibility` checks one catalog technology and does not
  evaluate complete combinations;
- `implement_stack` applies an explicit plan and does not scaffold the
  application;
- `sign_task` creates only the signed header in the resolved instance
  (never accepts a task body) and does not authorize implementation; with
  declared overwrite consent it archives a written predecessor verbatim
  first;
- `select_gates` returns a pending/manual result when decision support is
  unavailable rather than silently selecting all or no gates;
- `harpia_review_findings` advisory mode is write-free; participant mode is
  the controlled submission boundary that persists exactly one report per
  declared participant under `.harpia/tasks/findings/<task_id>/`. It never
  corrects findings, changes severity, or replaces architect/operator
  disposition;
- `resume_findings` reports only participants actually present; report
  files present are the evidence of submission;
- `promote_task` never decides: it archives caller-declared finalization
  (`promoted` or `deprecated`) and validates no participants;
- `search_past_tasks` is instance-bound, requires keywords, and evaluates
  a bounded window of candidates;
- `resolve_reviewer_models` writes nothing and launches no reviewer;
  materialized model fields are generated evidence, and drift is reported;
- skill search and loading are contextual resource operations, not
  permission grants.
- `list_skills` is a body-free, project-independent discovery operation. It
  returns classification, activation, applicability, advisory role metadata,
  dependencies, and conflicts without requiring a project instance.
- `bind_skills` accepts explicit non-identity skill IDs for one target agent
  after planner/adopter confirmation. It preserves the phase-one approved-stack
  composition, writes the project-owned binding and derived inventory, and
  materializes through the bounded writer without broadening permissions.
  Identical retries retain the binding; divergent reconfiguration and unsafe or
  user-modified generated targets fail closed. A successful bind completes the
   second phase, so later `implement_stack` calls refuse rather than rebuilding
   stale state. The receipt requires a harness restart and selection of
   `architect`; the current session is not assumed to hot-reload. Its
   `created_files` and `preserved_files` lists describe only newly created and
   unchanged materialized paths respectively; the rewritten
   `.harpia/project.yml` is intentionally not reported as preserved.

## Findings and review-of-reviews

A **finding** is an observation produced during review that may represent a
confirmed bug, a deviation from an acceptance criterion, a scope violation,
a test or evidence gap, or a possible structural, security, or
architectural problem. A finding is not automatically a confirmed defect
merely because a reviewer reported it.

The `harpia_review_findings` tool receives supplied findings and compares
them with the local current task and project context. It can help analyze:

- whether the evidence supports the finding claim;
- whether the claim is inside or outside the task scope;
- whether the claimed behavior is reachable under the current contracts;
- whether the proposed solution is proportionate;
- whether the claim matches the acceptance criteria.

The tool returns structured signals such as `alert_detected`,
`human_review_required`, or `no_suspicion_detected`, while preserving the
original findings. It is a System One classifier for reviewing review
output, not an authority for truth, severity, correction, residual-risk
acceptance, or promotion. Uncertain or conflicting results remain visible
for architect or operator disposition.

## Stack catalog tools

The stack MCP tools share canonical IDs from the validated catalog:

- `list_stack_catalog` is a no-argument, read-only discovery operation. It
  lists `language`, `framework`, `storage`, and
  `frontend_technology` entries as canonical `id`/`label` pairs. Optional
  axes are represented by absence; sentinel entries are not part of the
  catalog.
- `check_stack_compatibility` performs one project-independent lookup in
  one of those four categories. It accepts canonical IDs and existing
  aliases and reports unsupported names with deterministic
  `available_ids`; it does not evaluate versions or complete combinations.
- `decide_stack` uses the catalog to propose technologies and identify
  missing information for a supplied project description. It is
  project-independent: it takes no `directory` and requires no local
  instance or registration. `storage_technologies` contains scored storage
  proposals; rendering usage is not a stack decision. It does not approve a
  stack or write files.
- `implement_stack` takes an absolute `directory`, a nonempty `technology_ids`
  array, and an explicit `component_agent_ids` array. The user must confirm both
  selections before the call. Selectable component IDs are `backend-developer`,
  `frontend-developer`, `database-specialist`, and `design-specialist`; the
  canonical base and gates are separate. Framework and runtime selections must
  satisfy declared graph dependencies. An unsatisfied dependency reports the
  selected framework or runtime and its graph-declared language alternatives
  when their identifiers are canonical; no language is selected automatically.
  Malformed diagnostics remain generic. An automatically selected
  skill without a recipient among the selected components and canonical base
  fails before writes, identifying the skill; no agent is added automatically.
  Other implementation errors remain sanitized. The bounded writer materializes agents
  and skills; it does not generate application source or approve compatibility.
  Later contextual skill binding is optional and requires separate confirmation:
  `bind_skills` is one-time, permits an identical retry only, and precludes
  subsequent `implement_stack` calls.

These tools intentionally form separate discovery, decision, and
application boundaries. A catalog ID may be passed between them, but one
tool does not silently invoke or replace another.

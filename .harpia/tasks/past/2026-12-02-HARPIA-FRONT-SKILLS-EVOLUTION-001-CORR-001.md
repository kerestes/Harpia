---
signature_version: 2
task_id: HARPIA-FRONT-SKILLS-EVOLUTION-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-02'
module: libraries/skills
objective: Correct the stale human-readable index descriptions for the five revised
  frontend skills identified by HARPIA-FRONT-SKILLS-MED-001.
scope_summary: Update only five frontend skill rows in libraries/skills/README.md;
  preserve the six skill resources and registry; verify, then promote under the operator's
  explicit review bypass.
keywords:
- corrective
- frontend-skills
- readme-index
- skill-library
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-FRONT-SKILLS-20261202.md
replacement_task: null
accepted_findings:
- harpia-front-skills-med-001
result_summary: Updated the five stale frontend-skill summaries in libraries/skills/README.md.
  The six skills, registry, and agent bindings were unchanged.
verification_summary: uv run pytest tests/test_skill_loader.py (9 passed); uv run
  pytest tests/test_skill_packaging.py (1 passed); git diff --check (passed). No review
  or context handoff was run by explicit operator override.
source_path: operator-correction-2026-12-02
---

## Lifecycle events

```yaml
events:
  - type: corrective_cycle
    date: '2026-12-02'
    scope: "Correct only the stale skill-index descriptions accepted by the operator."
    origin_task: .harpia/tasks/past/2026-12-02-HARPIA-FRONT-SKILLS-EVOLUTION-001.md
    accepted_findings:
      - HARPIA-FRONT-SKILLS-MED-001
  - type: operator_override
    date: '2026-12-02'
    scope: "The architect edits directly; no delegated implementer or new review cycle is required. Promote after the bounded correction and verification."
    skipped_stages:
      - delegated implementation agent
      - reviewer
      - reviewer-2
      - optional gates, including qa-engineer
      - context-reviewer handoff
    deferred_stages: []
    reason: "The operator explicitly directed the architect to correct the Medium finding, not call an implementer, and promote the task without another review cycle."
```

## Status and authorization

- Status: promoted by explicit operator review-bypass override after the bounded README correction and verification.
- Type: corrective
- Authorization: `pode corrigir o achado medio, vc mesmo o arquiteto, nao chame o implementador, depois promova a task nao precisa de outro ciclo de revisao` (2026-12-02)
- Origin task: `.harpia/tasks/past/2026-12-02-HARPIA-FRONT-SKILLS-EVOLUTION-001.md`
- Replacement task: none
- Accepted finding: `HARPIA-FRONT-SKILLS-MED-001` only.
- Operator review override: no delegated implementer, new reviewer pair, optional gate, or context-reviewer handoff; promote after this bounded correction and verification.
- Task-signing limitation: the Harpia `sign_task` tool is unavailable in this session. This metadata header was composed manually from the task template; no MCP signing call or signed-header evidence is claimed.

## Objective

Update the five stale frontend-skill summaries in `libraries/skills/README.md` to reflect their current scopes and ownership. Do not edit the skills themselves. After the declared verification passes, promote this corrective task as explicitly requested.

## Context and approved decisions

- Origin task and independent review reports are archived at `.harpia/tasks/past/2026-12-02-HARPIA-FRONT-SKILLS-EVOLUTION-001.md`.
- Confirmed finding: `HARPIA-FRONT-SKILLS-MED-001` — five README summaries are stale after the six skills were revised.
- The current `SKILL.md` frontmatter descriptions are the source for concise README summaries.
- The skill IDs and registry metadata remain unchanged. The agent models own task-file reading, authority, and skill selection; this correction must not alter those bindings.
- `HARPIA-FRONT-SKILLS-LOW-001` is an accepted, uncorrected Low observation because the operator authorized correction of the Medium finding only. `HARPIA-FRONT-SKILLS-INFO-001` remains informational with no action. Neither is represented as resolved.
- Relevant project context: `AGENTS.md`, `.harpia/context/index.md`, and the origin task's recorded decisions/evidence.

## Scope and non-goals

### Included

- Update only the README descriptions for `frontend-development`, `frontend-accessibility`, `frontend-api-integration`, `frontend-architecture`, and `frontend-ssr-csr-hybrid`.
- Keep descriptions concise, factual, in English, and aligned with each current skill's frontmatter and unique responsibility.
- Preserve the `frontend-testing` row and all unrelated README entries.
- Verify only this documentation correction and promote after passing checks.

### Excluded

- Any changes to the six frontend `SKILL.md` resources, `libraries/skills/registry.yml`, agent definitions/bindings, tests, application code, or context documents.
- Correcting the accepted Low redundancy observation or the Informational editorial observation.
- New review agents, optional gates, context-reviewer, or another corrective cycle. These stages are explicitly bypassed by the operator for this correction; the bypass is not evidence that they passed.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/past/2026-12-02-HARPIA-FRONT-SKILLS-EVOLUTION-001.md` (append the deprecation record only)
- `libraries/skills/README.md` (the five listed rows only)

No other files may be changed.

## Acceptance criteria

- [x] The five README rows accurately describe their corresponding current `SKILL.md` frontmatter and unique domain ownership.
- [x] The `frontend-testing` row and unrelated skill-index rows remain unchanged.
- [x] No skill resources, registry metadata, agent bindings, application code, or context files were changed in this correction.
- [x] `uv run pytest tests/test_skill_loader.py`, `uv run pytest tests/test_skill_packaging.py`, and `git diff --check` all pass.
- [x] Record the explicit review bypass and verification evidence; promote the corrective task after these checks, without claiming review or context handoff occurred.

## Verification

- `uv run pytest tests/test_skill_loader.py` — registered skill resources and metadata still load.
- `uv run pytest tests/test_skill_packaging.py` — package still contains and loads all registered skills.
- `git diff --check` — no whitespace errors.
- Inspect `git diff --name-only` and the five README rows; confirm no prohibited path changed.

## Agents, reviewers, and context

- Implementer: Architect, by explicit operator override; no agent is delegated.
- Independent reviewers: explicitly bypassed for this corrective change.
- Optional gates selected: none for this corrective task; explicitly bypassed at the operator's direction.
- Context reviewer: explicitly bypassed; no context-owned fact is changed.
- Severity vocabulary: Informational, Low, Medium, High, Critical.

## Worktree plan

Not parallelized. The architect edits the five README rows directly in the current worktree.

## Risks and open decisions

- The descriptions must match the current skills without reintroducing task-governance or skill-selection instructions.
- The original Low observation remains accepted but uncorrected; it must not be reported as fixed.
- Reviewer, gate, and context-reviewer evidence is intentionally skipped for this correction by operator override.

## Completion evidence

- Updated only the five permitted README descriptions to match each skill's
  current frontmatter and revised scope.
- The six skill resources and registry/agent bindings were not changed during
  this corrective task. The six skill changes remain staged from the origin
  task; the corrective README change is in the worktree.
- `uv run pytest tests/test_skill_loader.py` — exit 0; 9 passed.
- `uv run pytest tests/test_skill_packaging.py` — exit 0; 1 passed.
- `git diff --check` — exit 0.
- `git diff --name-only` showed the README plus the six inherited origin-task
  skill changes; no other tracked paths changed. `git diff --cached --name-only`
  showed only those six inherited skill changes.
- The origin task was copied to `past/` and appended with a deprecation record;
  its prior task/report contents were preserved.
- No delegated implementer, reviewer pair, optional gate, or context-reviewer
  was used for this corrective change, per explicit operator override. These
  skipped stages are not represented as passed.
- The Harpia `sign_task` tool was unavailable, so this task's metadata header
  was composed manually from the task template; no signing call is claimed.

## Deviation report and operator disposition

- Origin finding `HARPIA-FRONT-SKILLS-MED-001`: accepted for correction and limited to the five README descriptions.
- `HARPIA-FRONT-SKILLS-LOW-001`: accepted residual, not corrected.
- `HARPIA-FRONT-SKILLS-INFO-001`: informational, no action required.
- Promotion was explicitly authorized after correction and verification; no
  new review cycle was required. The Medium finding is resolved by the README
  update. The Low observation remains accepted and uncorrected; the
  Informational observation remains without action.

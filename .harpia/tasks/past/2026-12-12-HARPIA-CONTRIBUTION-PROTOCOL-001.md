---
signature_version: 2
task_id: HARPIA-CONTRIBUTION-PROTOCOL-001
kind: standard
status: promoted
date: '2026-12-12'
module: contribution-protocol
objective: Establish the external contribution protocol with CONTRIBUTING.md, a pull
  request template, and a README contribution section
scope_summary: Documentation-only governance change creating the contributor workflow
  files; no application or test code changes
keywords:
- contributing
- contribution
- documentation
- governance
- protocol
- pull-request
- template
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Established the external contribution protocol (CONTRIBUTING.md in
  EN/PT-BR/FR and a lean .github/PULL_REQUEST_TEMPLATE.md that references the promoted
  task instead of duplicating its signature). Restructured the 816-line README into
  a lean orientation document (English base with language flags) and moved deep dives
  to seven docs/ pages; renamed the operator's docs/Reports/ to docs/reports/ as historical
  test reports. Added natural PT-BR and FR translations of the README, CONTRIBUTING,
  and all seven docs pages (HARPIA acronym tagline and proper names kept in English),
  and removed the recycled limitations list from all three READMEs. Documentation-only
  change; no application or test code modified; no commits made by any agent.
verification_summary: 'Operator-approved docs-only override: complete suite not run
  (an interrupted attempt produced no evidence), independent reviewer pair skipped,
  operator reviewed all files personally in EN/PT-BR/FR and explicitly instructed
  promotion. Recorded evidence: implementer perimeter checks passed (files present,
  diff limited to permitted files); architect link check over 19 files found no broken
  relative links; residual literal-calque grep clean after fluency rewrite; git status
  shows only documentation changes, nothing staged or committed.'
source_path: .harpia/tasks/current.md
---

# Task: Establish the external contribution protocol

## Lifecycle events

```yaml
events:
  - type: operator-authorized-stale-task-removal
    date: '2026-12-12'
    authorized_by: operator
    summary: >-
      The previous .harpia/tasks/current.md held a 759-line stale local
      record of the already-promoted task
      HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-001 that diverged from its
      archived version under .harpia/tasks/past/ and was not tracked by Git.
      sign_task with overwrite was refused because the predecessor archive
      path already exists (zero writes). The operator explicitly authorized
      deleting the stale file without backup; the canonical promoted record
      remains in past/. sign_task then created this header cleanly on the
      absent file.
  - type: task-signature-created
    date: '2026-12-12'
    summary: >-
      Harpia sign_task created the version-2 signed header for this task
      (outcome created, coordination registered).
  - type: canonical-cycle-authorized
    date: '2026-12-12'
    summary: >-
      The operator authorized materializing the approved contribution
      protocol: CONTRIBUTING.md, .github/PULL_REQUEST_TEMPLATE.md, and a
      README.md contribution section, on branch
      task/harpia-contribution-protocol-001.
  - type: operator-commit-policy
    date: '2026-12-12'
    authorized_by: operator
    summary: >-
      Commits and pushes by the architect and by every delegated agent are
      prohibited. All file changes remain uncommitted in the working tree;
      the operator owns commit, push, and pull-request creation. Branch
      task/harpia-contribution-protocol-001 was created by the architect as
      an authorized local mutation (branch creation is not a commit).
```

## Status and authorization

- Status: active.
- Type: standard governance/documentation task; no corrective findings.
- Operator authorization: explicit, 2026-12-12, in session.
- Operator constraints in force: no commits or pushes by any agent; branch
  protection on main is already configured by the operator.

## Objective

Establish the external contribution protocol for the Harpia repository so
that every pull request references a promoted Harpia task, contributors run
the canonical cycle through the materialized agent profile, and the
maintainer verification duties are explicit.

## Approved design

Three artifacts, all in English, with content approved by the operator in
session:

1. `CONTRIBUTING.md` (new, repository root) with sections: opening stating
   that a working Harpia installation is required because pull requests are
   accepted only when they reference a signed and promoted task; Setup with
   the inline command sequence (`./install.sh --dry-run`,
   `./install.sh --apply`, `harpia dev setup`) and the warning that local
   instance identity is gitignored and must never enter a pull request;
   Ground rules (English-only, one task per change, no silent confirmed
   decision changes, no secrets or live provider calls); The cycle
   attributing cycle execution to the materialized architect agent while
   the contributor acts as operator (authorize, choose gates, dispose of
   findings); The pull request (branch naming `task/<task-id>`, required
   and forbidden content); What the maintainer verifies before merge
   (imported-evidence framing, full-suite re-run); Questions (GitHub
   issue).
2. `.github/PULL_REQUEST_TEMPLATE.md` (new) — lean template containing only
   what is not already recorded in the task signature: task reference
   (task id, archived task path, findings bundle path), a short summary, an
   optional proposed-decision-changes section, and a maintainer-only review
   checklist (archive validation, scope/diff coherence, no force-added
   ignored files, decisions and context review, full-suite re-run fields,
   disposition).
3. `README.md` (edit) — one short Contributing section linking to
   CONTRIBUTING.md and AGENTS.md.

The template intentionally does not duplicate task-signature fields (status,
scope, permitted files, verification, disposition): the maintainer reads
them from the archived task.

## Scope and non-goals

### Included

- Creating `CONTRIBUTING.md` and `.github/PULL_REQUEST_TEMPLATE.md`.
- Adding one short Contributing section to `README.md`.
- Recording lifecycle events in this task file.

### Excluded

- CI workflows, issue templates, or CODEOWNERS.
- README restructuring or optimization (separate future task).
- Changes to `.gitignore`, application code, tests, catalog, libraries, or
  context documents (context updates belong to the final context-reviewer
  handoff).
- Any Git commit or push.

## Permitted files

- `CONTRIBUTING.md`
- `.github/PULL_REQUEST_TEMPLATE.md`
- `README.md`
- `.harpia/tasks/current.md`

## Acceptance criteria

- [ ] `CONTRIBUTING.md` exists with the approved sections and states that
      a working Harpia installation is required for contributing.
- [ ] The Setup section documents the inline three-command sequence and
      the gitignored local-identity warning.
- [ ] The cycle section states that the materialized architect agent
      executes the cycle and the contributor acts as operator at the
      decision points.
- [ ] The pull-request section requires `task/<task-id>` branches, the
      archived promoted task, the findings bundle, and context updates,
      and forbids local instance state in the diff.
- [ ] `.github/PULL_REQUEST_TEMPLATE.md` exists with only the task
      reference, summary, optional proposed-decision-changes section, and
      the maintainer-only checklist; it duplicates no task-signature
      fields.
- [ ] `README.md` gains one short Contributing section linking to
      CONTRIBUTING.md and AGENTS.md.
- [ ] All new content is in English.
- [ ] No application, test, catalog, library, or context file changes.
- [ ] No Git commit or push is made by any agent.

## Verification

### Implementer task-perimeter checks

```text
test -f CONTRIBUTING.md && test -f .github/PULL_REQUEST_TEMPLATE.md
grep -c "Contributing" README.md
git status --short
git diff --stat
```

The implementer verifies file presence, section markers, that the diff
touches only permitted files, and that no ignored file was added.

### Architect hard gate

```text
.venv/bin/python -m pytest
```

Documentation-only change: the complete suite must pass with no application
or test modifications. The architect also records ruff, mypy, and
`git diff --check`.

## Agents, reviewers, and gates

- Implementer: `backend-developer`.
- Independent reviewers: `reviewer` and `reviewer-2`.
- Optional gates: selected through Harpia `select_gates`.
- Final handoff: `context-reviewer`.
- No commits or pushes by any agent (operator policy).

## Risks and stop conditions

- If the approved content cannot be expressed without touching non-permitted
  files, stop and request a scope decision.
- If any check requires committing to Git, stop; commits are operator-only.
- Any application/test change during this task invalidates the architect
  suite evidence and requires a new full-suite run.

```yaml
  - type: gate-selection
    date: '2026-12-12'
    summary: >-
      Harpia select_gates returned definite answers for all 13 available
      registered gates; none was suggested. No optional gate is launched;
      the independent reviewer pair and the final context review remain
      mandatory.
    answers:
      http-api-reviewer: no
      mcp-protocol-reviewer: no
      dba-reviewer: no
      screen-design-reviewer: no
      system-design-reviewer: no
      qa-regression-reviewer: no
      auth-and-secrets-reviewer: no
      cli-reviewer: no
      performance-reviewer: no
      concurrency-reviewer: no
      observability-reviewer: no
      filesystem-reviewer: no
      security-reviewer: no
    selected_gates: []
    operator_confirmation_required: false
```

```yaml
  - type: architect-full-suite-attempt-interrupted
    date: '2026-12-12'
    summary: >-
      The architect began the declared complete-suite hard gate
      (.venv/bin/python -m pytest). The operator interrupted the run before
      completion. The interrupted run produced no result and is not evidence
      of a passing or failing suite.
    command: ".venv/bin/python -m pytest"
    exit_code: null
    result: "interrupted by the operator before completion"
  - type: operator-bypass
    authorized_at: '2026-12-12'
    authorized_by: operator
    scope: >-
      Architect complete-suite hard gate and static checks for this
      documentation-only task.
    skipped_stages:
      - architect-complete-suite
      - architect-static-checks
    reason: >-
      The operator declared that a new-files documentation change requires
      no test run: running the suite would turn tests into a semantic
      ritual check. No application or test file was modified by this task,
      so the repository suite is unaffected by the change. The implementer's
      perimeter checks remain the recorded verification evidence.
  - type: operator-bypass
    authorized_at: '2026-12-12'
    authorized_by: operator
    scope: "Independent reviewer pair for this task."
    skipped_stages:
      - reviewer
      - reviewer-2
    reason: >-
      The operator will analyze the changed files personally instead of
      launching the independent review. No automated or independent review
      evidence is claimed for this task.
  - type: operator-promotion-policy
    date: '2026-12-12'
    summary: >-
      The operator will analyze the changed files personally and perform the
      promotion decision personally after that analysis. The architect
      executes the promote_task call only on the operator's explicit
      instruction, with verification summaries recorded honestly
      (suite not run per operator override; docs-only change; perimeter
      checks passed).
```

```yaml
  - type: operator-authorized-continuation
    date: '2026-12-12'
    summary: >-
      The operator authorized executing the README restructuring directly
      through the architect (no implementer delegation), with personal
      operator review afterward, before promotion. The scope adds: renaming
      the operator-created docs/Reports/ directory to docs/reports/ (English
      spelling), creating deep-dive documentation pages under docs/, and
      restructuring README.md into a lean orientation document linking to
      them, correcting stale facts against the maintained context.
    scope: >-
      README.md restructure, new docs/ pages, and the reports rename. No
      application, test, catalog, or library changes; no commits.
    added_files:
      - docs/installation.md
      - docs/project-setup.md
      - docs/architecture.md
      - docs/development-cycle.md
      - docs/mcp-interface.md
      - docs/system-one.md
      - docs/governance.md
    renamed:
      from: docs/Reports/
      to: docs/reports/
    skipped_stages: []
```

```yaml
  - type: operator-authorized-continuation
    date: '2026-12-13'
    authorized_by: operator
    summary: >-
      The operator authorized appending documentation internationalization
      to this same task as a continuation, instead of a separate task.
      Scope expands to Portuguese (pt-BR) and French translations of
      README.md, CONTRIBUTING.md, and the seven deep-dive pages under
      docs/, plus language flags at the top of the base English README.
      Test reports under docs/reports/ are excluded as historical evidence.
      Execution is direct by the architect (no implementer delegation);
      the operator reviews personally in all three languages and promotes
      personally. Docs-only: no application, test, catalog, or library
      changes; no commits by any agent.
    added_files:
      - README.pt-BR.md
      - README.fr.md
      - CONTRIBUTING.pt-BR.md
      - CONTRIBUTING.fr.md
      - docs/installation.pt-BR.md
      - docs/installation.fr.md
      - docs/project-setup.pt-BR.md
      - docs/project-setup.fr.md
      - docs/architecture.pt-BR.md
      - docs/architecture.fr.md
      - docs/development-cycle.pt-BR.md
      - docs/development-cycle.fr.md
      - docs/mcp-interface.pt-BR.md
      - docs/mcp-interface.fr.md
      - docs/system-one.pt-BR.md
      - docs/system-one.fr.md
      - docs/governance.pt-BR.md
      - docs/governance.fr.md
    modified_files:
      - README.md
    skipped_stages: []
```

```yaml
  - type: implementation-delegated
    date: '2026-12-13'
    summary: >-
      Internationalization executed directly by the architect under the
      operator-accepted docs-only override (no suite run, no independent
      review pair; operator reviews personally in EN/PT-BR/FR and promotes
      personally). All relative links in the 19 checked files resolve.
      No commits were made.
```

```yaml
  - type: operator-authorized-continuation
    date: '2026-12-13'
    summary: >-
      At the operator's direction, all pt-BR and fr translations were
      rewritten for natural fluency (removing literal calques from the
      English), keeping the HARPIA acronym tagline and proper names in
      English. The operator reviews personally and promotes personally;
      no commits by any agent.
```

```yaml
  - type: operator-disposition
    date: '2026-12-13'
    authorized_by: operator
    summary: >-
      The operator reviewed all changed files personally in English,
      Portuguese, and French, requested and received the corrections
      described in this record (README restructure, docs deep dives,
      reports rename, natural PT-BR/FR translations, removal of the
      limitations list), and explicitly instructed promotion.
    disposition: approved
    correction_started: false
```

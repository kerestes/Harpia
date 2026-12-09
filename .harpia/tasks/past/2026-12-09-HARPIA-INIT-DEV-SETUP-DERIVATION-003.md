---
signature_version: 2
task_id: 2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003
kind: standard
status: deprecated
date: '2026-12-09'
module: src/harpia/engine
objective: Make harpia init and harpia dev setup derivation-aware with best-effort
  central coordination registration and no legacy registry use.
scope_summary: Init/dev-setup identity decisions from the coordination index, derived
  worktree instances, pending coordination without rollback, CLI derivation prompt,
  and focused tests.
keywords:
- coordination-index
- derivation
- dev-setup
- init
- worktree-instance
origin_task: null
replacement_task: 2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003-CORR-001
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/future/mcp_functions/003-init-and-dev-setup-derivation.md
---

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: decision-pending
- Type: standard
- Authorization: Operator approved the implementation proposal for this card
  ("perfeito estou de acordo com a proposta") and then said "pode lancar o ciclo
  canonico" on 2026-12-09. This authorizes only this task's scope below.
- Origin task: `.harpia/tasks/future/mcp_functions/003-init-and-dev-setup-derivation.md`
- Replacement task: none
- Operator decisions closing the card's open points (approved with the proposal):
  - Q1 multiple families sharing one display name: **fail explicitly before
    writes**; no selection UI in this task.
  - Q2 coordination index unavailable at lookup time: **proceed locally** (mint a
    new master in `init` / fresh-or-legacy `dev setup`; preserve existing v2 in
    `dev setup`) and report `coordination: unavailable`; never blocked by, and
    never rewrites, a corrupt index.
  - Q3 known family with `master_instance_id` unknown: `derived_from_instance_id`
    is the master when known, otherwise the family's known instance with the
    smallest `instance_id` (deterministic).
  - Q4 Git common-dir bootstrap hint: **deferred**; not implemented in this task.
    Derivation lookup uses the coordination index only.

## Objective

Make both manual creation flows derivation-aware on top of the implemented
card-001 local identity v2 model and card-002 best-effort coordination index:
the first instance created for a family registers as its master, and later
instances created in other folders register as derived `worktree` instances of
the same family. Local creation commits locally first; central registration is
best-effort and never rolls back a valid local instance.

Observable outcomes:

- `harpia init` in a fresh folder creates version-2 family + master identity and
  registers best-effort; failed registration still succeeds locally as pending.
- `harpia init` with a known family display name asks whether the new folder is
  a derived worktree instance of that family; yes derives, no fails before any
  writes with nothing created.
- First `harpia dev setup` for the Harpia family registers master; a later setup
  in a different checkout registers a derived instance of the same family; both
  share the display name `harpia`. Rerunning in the same checkout is idempotent.
- Legacy integer-version-1 Harpia checkouts migrate into the role decided by the
  family lookup, without name-based registration conflicts.
- Neither flow uses the legacy installation-local registry, nor name/address as
  uniqueness keys, nor Git branch state for any identity or role decision.

## Context and approved decisions

- Governing record: `.harpia/context/architectural_migration.md` (§ "Creation
  and derivation flows" and § "Central coordination index"; principle 4:
  central coordination never blocks a local operation because the index is
  absent, stale, or corrupt).
- Dependencies are implemented in HEAD: card 001 (`a268c7a`, clean schema-v2
  local identity; `create_project_identity` already accepts `family_id`,
  `instance_role`, and `derived_from_instance_id`, so no model change is
  expected) and card 002 (`4a0c5ca`, schema-v2 coordination index with
  `load_coordination_index`, `register_or_reconcile_local_instance`, and
  `coordination_state_for`; no production consumer is wired yet).
- Today `initialize_project.py` always mints a master, scans the legacy
  registry by address/name before writing, and rolls back the transaction when
  legacy registration fails. `dev_setup.py` always mints a master for
  absent/legacy metadata, rejects a second `harpia` checkout by name, and uses
  the same register-with-rollback pattern. These are the only two consumers of
  `src/harpia/config/project_registry.py` in `src/`.
- The exact-integer version-1 replacement peek in `dev_setup.py`
  (`_existing_identity`, only `type(...) is int and == 1` replaces) already
  satisfies the card; preserve its fail-closed behavior unchanged.
- Display-name matching against the index is exact after stripping, reusing the
  normalized snapshots stored by cards 001–002. Case differs → no match.
- Pre-write identity conflicts still fail before writes. Post-write
  registration outcomes never roll back local files (writer rollback remains
  only for write/materialization failures inside the bounded transaction).

## Scope and non-goals

### Included

- `init`: mint family/master or derived identity according to the same-name
  prompt; extend the interaction boundary with the explicit derivation
  question; register best-effort after local commit and report pending
  coordination.
- `dev setup`: look up the Harpia family in the coordination index; first
  checkout becomes master, later checkouts derive; preserve an existing valid
  v2 identity (idempotent reruns); migrate legacy version-1 metadata into the
  role decided by the family lookup instead of crowning the first runner.
- Remove name/address as registry uniqueness keys from both flows; uniqueness
  is `instance_id` (duplicate detection per card 002). Neither flow reads or
  writes the legacy registry after this task.
- Small lookup helpers in the coordination module (exact-by-name families and
  by-`instance_id` lookup) with focused tests.
- Result contracts report coordination outcome/diagnostic (below); CLI output
  is truthful about pending/unavailable coordination.
- Preserve all current collision/confirmation behavior for generated files.

### Excluded

- Automatic derivation in `create_worktree` preparation (card 005).
- MCP contract changes (card 006).
- Branch-based decisions of any kind; Git common-dir bootstrap hints (Q4,
  deferred).
- Family selection UI when several families share a display name (Q1).
- Deleting or migrating the legacy registry module/files (card 011).
- Index locking or any change to card-002 registration semantics.

## Permitted files

- `src/harpia/config/coordination_index.py` (lookup helpers only)
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/engine/use_cases/dev_setup.py`
- `src/harpia/engine/requests.py` (interaction protocol extensions only)
- `src/harpia/adapters/cli/app.py` (prompt plumbing and truthful output only)
- `tests/test_init.py`
- `tests/test_dev_setup.py`
- `tests/test_coordination_index.py`
- `tests/test_cli.py` (only assertions directly affected by init prompt/output)

Prohibited: `project_config.py`, `project_registry.py`, `paths.py`,
`project_origin.py`, all MCP adapters and other engine use cases,
`git_worktree.py`, install/catalog/libraries content, and every context file
(the final context-reviewer may edit only `.harpia/context/**`).

## Approved contracts

### Coordination lookup helpers

In `src/harpia/config/coordination_index.py`, add:

- families-by-display-name lookup over a loaded `CoordinationIndex`: exact
  match on the stripped name, returning all matches (possibly empty).
- by-`instance_id` lookup returning the owning family and instance entry.

### `harpia init` identity decision

Order: existing hard-conflict checks first (before any interaction, as today),
then repository name, then the coordination lookup, then the derivation
question when applicable, then the unchanged policy/agent/materialization flow.

- Index missing → treated as empty. Index unavailable/corrupt → proceed locally
  as “no known family” (Q2); the post-write registration attempt reports
  `unavailable` and the corrupt file is preserved untouched.
- Zero families with that exact name → new family + master identity.
- Exactly one family → ask via the new interaction method
  `confirm_derived_instance(family_name: str, master_locator: str | None,
  known_instances: int) -> bool`:
  - Yes → inherit `family_id`, mint a fresh `instance_id`, role `worktree`,
    `derived_from_instance_id` per Q3, normal init artifacts.
  - No → fail before any writes (nothing created, index untouched).
- More than one family → fail before any writes with an explicit ambiguity
  error; never pick silently (Q1).
- A missing interaction (programmatic callers) must fail before writes when the
  question is required; it must never default silently.
- The legacy registry pre-scan and the managed-root existence check that only
  served it are removed from this flow. Resource location is unchanged.

### `harpia dev setup` identity decision

The checkout identity is decided before any project-file writes, from the
existing local metadata peek plus one coordination-index load:

- Existing valid v2 identity → preserved exactly (`instance_id`, role,
  `family_id`, description, stack, libraries), even if the index is
  unavailable. Pre-write conflicts fail here with no writes:
  - the same `instance_id` is indexed under a different `family_id` or role;
  - this instance claims `master` while the indexed family already has a
    different `master_instance_id`;
  - duplicate copy: the indexed locator differs from this root and still
    resolves (via `resolve_local_instance`) to the same `instance_id`.
- Absent metadata or recognized integer-`1` legacy mapping → family lookup:
  - index unavailable → mint a new master family locally (Q2);
  - no family named `harpia` → new family + master;
  - exactly one → derived instance (inherit `family_id`, fresh `instance_id`,
    role `worktree`, `derived_from_instance_id` per Q3), replacing the legacy
    file wholesale as today;
  - more than one → fail before writes (Q1).
- Non-integer, future, non-mapping, unreadable, or symlinked existing metadata
  keeps failing closed without overwriting (unchanged peek behavior).
- The managed-root existence check that only served the legacy registry is
  removed from this flow, as in `init`.

### Best-effort registration and results

After the local bounded write transaction succeeds, both flows call
`register_or_reconcile_local_instance(index_path, LocalInstance(root, config))`
with the index path from `coordination_index_path()` (imported into each
use-case module so tests can patch it to an isolated temporary root, following
the existing module-patch test style). No registration outcome rolls back local
files. Expected outcomes are the typed results of card 002 (no new exception
paths).

Both result types replace the legacy `registered: bool` with:

- `coordination`: `"registered" | "pending" | "unavailable"`
- `coordination_diagnostic`: the card-002 registration/load diagnostic, or
  `None` on clean registration

Mapping: `registered` / `already_registered` / `locator_healed` → `registered`;
`coordination_unavailable` with `index_corrupt` or
`unsupported_schema_version` → `unavailable`; `index_write_failed`, `conflict`,
and `duplicate_copy` → `pending`. The diagnostic is preserved in every
non-clean case so operators can see why.

### CLI behavior

- `TerminalInitInteraction.confirm_derived_instance` asks with
  `typer.confirm(..., default=False)`, naming the family, the master locator
  when known, and the known instance count.
- `init` and `dev setup` success output must not claim registration when
  coordination is `pending`/`unavailable`; it states the local result and the
  pending coordination with its diagnostic.

## Acceptance criteria

- [ ] `init` in a fresh folder with an empty/missing index creates version-2
      family + master identity, registers it in the coordination index
      (master anchored, locator = folder), and reports `registered`.
- [ ] `init` with a known family name asks the derivation question immediately
      after the name; yes creates a derived `worktree` instance of that family
      (same `family_id`, new `instance_id`, `derived_from_instance_id` per Q3)
      with the normal init artifacts; no fails before writes with nothing
      created and the index unchanged.
- [ ] `init` with several families sharing the display name fails explicitly
      before writes and never picks one silently; a name differing only by case
      creates a new family.
- [ ] `init` without an interaction fails before writes when a derivation
      answer is required.
- [ ] Failed post-write registration (corrupt index, write failure) still
      succeeds locally: valid loadable v2 metadata remains in place, no
      rollback, result reports `pending`/`unavailable` with diagnostic, and a
      corrupt index file is preserved untouched.
- [ ] First `dev setup` for the Harpia family registers master; second setup in
      a different checkout (shared isolated index) registers a derived instance
      of the same family; both share the display name `harpia` and the index
      holds one family with the original master pointer.
- [ ] Rerunning `dev setup` in the same checkout is idempotent (same
      `instance_id`/role, metadata bytes stable, no duplicate index instance).
- [ ] Legacy integer-`1` checkouts migrate into the role decided by the family
      lookup (derived when the family is known, master when it is not) without
      name-based registration conflicts; `1.0`/`2.0`/non-integer forms still
      fail closed without overwriting.
- [ ] Preserved-v2 `dev setup` fails before writes, leaving local files
      unchanged, on: indexed family/role mismatch for the same `instance_id`,
      second-master claim, and duplicate-copy presentation from another locator.
- [ ] Neither flow reads or writes the legacy registry (`projects.yml` in an
      isolated managed root stays absent/untouched), and no flow consults Git
      branch state or invokes Git to decide identity or role. (The pre-existing
      `.git` marker requirement for recognizing a Harpia checkout is unchanged
      and is not an identity decision.)
- [ ] CLI derivation prompt defaults to No; CLI success output reflects the
      actual coordination state.
- [ ] Existing collision/confirmation, policy-confirmation, adoption-mode, and
      materialization behaviors are preserved (focused regressions pass).

## Verification

Use temporary checkout copies and isolated registry/index roots; never the
installed index or real user checkouts.

### Implementer task-perimeter tests

- `.venv/bin/python -m pytest -q tests/test_init.py tests/test_dev_setup.py tests/test_project_registry.py tests/test_coordination_index.py tests/test_cli.py`
  — focused coverage of the contracts above; all must pass.

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — architect runs the complete suite exactly
  once after the implementer's perimeter evidence passes and before reviewers
  or gates are launched. Exact command, exit code, warnings, and duration are
  recorded in this task.

### Other checks

- `.venv/bin/python -m ruff check src/harpia/engine src/harpia/config src/harpia/adapters/cli/app.py tests/test_init.py tests/test_dev_setup.py tests/test_coordination_index.py tests/test_cli.py`
- `.venv/bin/python -m mypy src/harpia/engine src/harpia/config src/harpia/adapters/cli/app.py`
- `git diff --check`

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect explicitly authorizes the
  exact command in the active task.
- Reviewers/gates may run supplemental task-specific custom tests only in
  isolated `/tmp/opencode/2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003/`
  workspaces without modifying the repository.
- Application/test changes after the architect's passing suite invalidate that
  evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

Before delegation, the architect passes only available registered optional gate
IDs and the repository directory to Harpia MCP `select_gates`; the tool reads
this task's signed header locally. If all answers are definite, launch with
`yes` gates only and do not ask for another selection confirmation. Include
each `unclear` gate as `yes` and ask the operator to authorize launch with the
complete proposed set. A pending result requires manual handling and never
means “all gates” or “no gates.” The independent reviewer pair and final
context-reviewer remain separate.

Reviewers and optional gates inspect architect-recorded verification evidence
and do not rerun repository test suites by default. They may perform
supplemental custom tests in isolated `/tmp/opencode/` workspaces. Any suite
run requires explicit architect authorization recorded in this task.

_Agent-registry verification (architect, before `select_gates`): the canonical
registry in `libraries/agents/registry.yml` registers exactly the five optional
gates `qa-engineer`, `security-reviewer`, `mcp-specialist`,
`database-reviewer`, and `design-reviewer`; the harness exposes matching
subagent types (`backend-developer`, `reviewer`, `reviewer-2`, and the five
gates are all available in this environment)._

- Optional gates available to the selector: qa-engineer, security-reviewer,
  mcp-specialist, database-reviewer, design-reviewer
- Ollaya gate answers: qa-engineer: no; security-reviewer: no;
  mcp-specialist: yes; database-reviewer: no; design-reviewer: yes
  (Harpia MCP `select_gates`, status `selected`, no unclear gates)
- Suggested gates: mcp-specialist, design-reviewer
- Operator confirmation for unclear results: not required (all answers
  definite; launch proceeds with the `yes` gates only)

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: advisory Harpia MCP `harpia_review_findings`
  called by the architect after consolidation with the 11 findings
  DEV-003-001…011 (directory = repository root). Overall status
  `human_review_required`; every per-finding status is
  `human_review_required` with no alerts (`alerts: []`) and diagnostic
  `review_context_unavailable`; model `jev-1.14.0`, no automatic correction
  or promotion. Per-finding dimension choices were returned (mostly aligned /
  within scope) but the operation requires human review for all findings.
- Finding-analysis limitations: the advisory result is recorded verbatim as a
  limitation; it is not a successful review, changed no severity, bypassed no
  reviewer/gate, and created no corrective work. Disposition rests solely
  with the operator.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: backend-developer (available in this harness; registered in
  `libraries/agents/registry.yml`)
- Independent reviewers: reviewer and reviewer-2; initial reports are isolated
- Optional gates available to the selector: qa-engineer, security-reviewer,
  mcp-specialist, database-reviewer, design-reviewer
- Ollaya gate answers: qa-engineer: no; security-reviewer: no;
  mcp-specialist: yes; database-reviewer: no; design-reviewer: yes
- Suggested gates: mcp-specialist, design-reviewer (selected; launched after
  the architect full-suite gate passes)
- Operator confirmation for unclear results: not required (all definite)
- Severity vocabulary: Critical, High, Medium, Low, Informational
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. Single serial task; dependencies on cards 001–002 are already
implemented in HEAD. No worktree or branch creation is part of this task.

## Risks and open decisions

Resolved by operator approval of the proposal (2026-12-09): Q1 fail-explicit
for multiple same-name families; Q2 proceed locally when the index is
unavailable; Q3 derived-from fallback to the smallest known `instance_id` when
the master is unknown; Q4 Git common-dir hint deferred.

Residual risks:

- A stale pre-write index snapshot can still produce a post-write `conflict` or
  `duplicate_copy`; contractually these surface as `pending` with diagnostic
  and no rollback (no locking exists, per card 002).
- Proceeding under Q2 with a corrupt index can later yield two families sharing
  a display name; Q1 then fails explicitly instead of guessing, and recovery
  remains the manual delete-and-re-register procedure from card 002.
- External readers of the legacy registry stop receiving new init/dev-setup
  records; within this repository, those two flows were its only consumers.

## Completion evidence

- Implementer (backend-developer, task-perimeter only, TDD RED→GREEN recorded
  in its report): `.venv/bin/python -m pytest -q
  tests/test_init.py tests/test_dev_setup.py tests/test_project_registry.py
  tests/test_coordination_index.py tests/test_cli.py` → 136 passed, exit 0;
  ruff on the touched engine/config/CLI/test scope → all checks passed;
  mypy `src/harpia/engine src/harpia/config src/harpia/adapters/cli/app.py` →
  success, 24 source files; `git diff --check` → exit 0. Changes left
  uncommitted; 9 files, all within the whitelist.
- Architect diff inspection (before the full-suite gate): production diff
  reviewed — legacy registry/managed-root paths removed from both flows,
  derivation decisions made pre-write from the coordination index, post-write
  registration best-effort with no rollback on any outcome, result/CLI
  coordination reporting per contract. Two implementer interpretation notes
  recorded for reviewers to judge: (1) a known family with no master and no
  instances fails explicitly before writes instead of guessing a
  `derived_from` source; (2) duplicate-copy detection requires a different
  resolved root presenting the same `instance_id`, so an indexed locator
  inside the current root heals instead of false-failing.
- Architect full-suite hard gate (exactly once, before review launch):
  `.venv/bin/python -m pytest -q` → **965 passed in 336.51s, exit 0, no
  warnings reported**. Application/test files are frozen from this point; any
  later authorized change invalidates this evidence and requires a rerun.
- Lint/type/diff checks beyond the implementer's perimeter evidence are
  covered by the exact ruff/mypy/`git diff --check` commands above over the
  touched scope; reviewers/gates do not rerun repository suites by default.
- Limitations: no live harness CLI run against a real user coordination index
  or real checkout was performed (isolated temporary roots only, per task);
  model-family identity/diversity of the delegated sessions is not exposed by
  this harness and is therefore not claimed.

## Deviation report and operator disposition

Consolidated by the architect from four isolated initial reports — reviewer
(approve with findings), reviewer-2 (approve with findings), mcp-specialist
(approve), design-reviewer (approve with findings). No Critical, High, or
Medium findings were reported by any source. Model-family diversity across
delegated sessions is not exposed by this harness and is not claimed.

### Low

#### DEV-003-001 — Interpretation/edge branches lack pinning tests

- Source: reviewer (REV-003-01), partially reviewer-2 (R2-L1)
- File/line: `src/harpia/engine/use_cases/initialize_project.py:430-433`,
  `src/harpia/engine/use_cases/dev_setup.py:265-268` (empty-family guards),
  `:181-196,234-240` (duplicate-copy guard); absence-only legacy assertions in
  `tests/test_init.py`, `tests/test_dev_setup.py`, `tests/test_cli.py`; no
  CLI-level `pending` output test (engine-level only); no dev-setup tests for
  master-unknown (Q3 fallback) derivation or post-write `pending` /
  unsupported-schema `unavailable` mapping.
- Violated criterion: acceptance evidence for the two recorded
  interpretations, the "legacy `projects.yml` stays absent/untouched"
  criterion, truthful CLI `pending` output, and Q3/mapping evidence in the
  dev-setup flow (behavior itself probe-confirmed correct by both reviewers).
- Evidence: reviewer and reviewer-2 probes confirmed current behavior of all
  named branches; no test seeds an empty family, a subdir locator, or a
  pre-existing `projects.yml`, and none renders CLI `pending` output.
- Cause: interpretations/edge handling added without regression pinning;
  legacy-era tests rewritten to absent-only assertions.
- Impact: branches can silently drift without a failing test; evidence risk,
  not observed misbehavior. Reachable impact is low (system-written indexes
  do not produce empty families or subdir locators).
- Potential solution: focused tests for empty-family failure-before-writes
  (both flows), subdir/alias locator heal, seeded `projects.yml` untouched,
  CLI `pending` output, dev-setup Q3 fallback, and dev-setup
  pending/unavailable mapping. Adding tests now invalidates the frozen
  architect suite evidence and requires an architect rerun.
- Disposition: pending operator decision (accept as residual, or corrective
  test-only cycle before promotion).

#### DEV-003-002 — Duplicated derivation/outcome helpers in both use cases

- Source: reviewer (REV-003-02), reviewer-2 (R2-L1)
- File/line: `_derived_from_instance_id` and `_coordination_outcome` at
  `initialize_project.py:75-99` and identically at `dev_setup.py:69-93`.
- Violated criterion: none (behavior contract-correct, probe-verified across
  all outcome/diagnostic combinations in both copies); maintainability only.
- Evidence: verbatim copies; reviewer probe exercised all 10
  outcome/diagnostic combinations through both with identical, contract-exact
  results.
- Cause: per-flow private copies; this task's whitelist authorized lookup
  helpers only in the coordination module.
- Impact: a future mapping fix applied to one copy silently diverges the
  other flow's reported coordination state.
- Potential solution: extract one shared helper in a future authorized task,
  or mirror the flow tests (see DEV-003-001).
- Disposition: pending operator decision (accept/defer as debt, or corrective
  cycle).

#### DEV-003-003 — Derivation prompt does not state that No aborts initialization

- Source: design-reviewer (DR-DESIGN-01)
- File/line: `src/harpia/adapters/cli/app.py:158-176`; abort semantics at
  `initialize_project.py:447-451`.
- Violated criterion: pre-commit consequence communication for the
  confirmation control; the prompt names family/master location/count but not
  that declining cancels initialization writing nothing.
- Evidence: gate probe — Enter at `[y/N]` exits 1; "nothing was written"
  appears only in the after-the-fact stderr message.
- Cause: context echo describes known state, not answer consequences.
- Impact: a user reading No as "create a new independent project" is
  surprised by a full abort; recovery is trivial and fail-fast placement
  means no prompt effort is lost.
- Potential solution: one pre-confirm sentence stating No cancels and writes
  nothing / Yes creates a worktree instance; keep `default=False`.
- Disposition: pending operator decision (wording follow-up, or corrective
  cycle with suite rerun).

#### DEV-003-004 — Pending/unavailable output shows raw diagnostic tokens

- Source: design-reviewer (DR-DESIGN-02)
- File/line: `src/harpia/adapters/cli/app.py:296-305`; diagnostic vocabulary
  `src/harpia/config/coordination_index.py:52-59`.
- Violated criterion: actionable success-state communication (truthfulness
  itself passes — registration is never falsely claimed).
- Evidence: probe rendered e.g. `central coordination is pending (diagnostic:
  second_master_for_family)` with no plain-language meaning or next step;
  for `init`, rerunning cannot retry registration (folder already
  initialized).
- Cause: engine machine diagnostic interpolated directly into CLI output.
- Impact: user cannot tell whether action is needed or what the token means;
  local identity remains valid and usable.
- Potential solution: map each diagnostic to a short plain phrase (keeping
  the code) and append the flow-appropriate next step (e.g. later Harpia
  operations re-attempt coordination).
- Disposition: pending operator decision (wording follow-up, or corrective
  cycle with suite rerun).

#### DEV-003-005 — Ambiguity errors omit count, nothing-written assurance, recovery path

- Source: design-reviewer (DR-DESIGN-03)
- File/line: `initialize_project.py:423-433`; `dev_setup.py:258-268`.
- Violated criterion: actionable, consistent error messages.
- Evidence: probe — multiple-families stderr states the refusal but no match
  count, no "nothing was written" assurance (which the decline message
  includes), and no recovery direction (different name for `init`; manual
  duplicate cleanup for fixed-name `dev setup`).
- Cause: refusal worded from safety rationale rather than user next action.
- Impact: rare, fail-safe before writes; user has no in-terminal path forward.
- Potential solution: include count, nothing-written statement, and per-flow
  recovery direction.
- Disposition: pending operator decision (wording follow-up, or corrective
  cycle with suite rerun).

### Informational

#### DEV-003-006 — Interpretation (1): empty known family fails explicitly — conforms

- Source: reviewer (REV-003-03), reviewer-2 (R2-I1)
- File/line: `initialize_project.py:430-433`; `dev_setup.py:265-268`.
- Violated criterion: literal "exactly one family → ask" sequencing only; no
  substantive contract violated. With no master and no instances, Q3's
  `derived_from` source is undefined and any guessed value would dangle.
- Evidence: both reviewers' probes — explicit pre-write failure, prompt never
  asked, target/index untouched; unguarded code would raise `ValueError`
  from `min()` on the empty iterable.
- Cause: contracts do not define the empty-family case; implementer chose
  fail-closed over inventing a source.
- Impact: hand-crafted valid empty families block that name until index
  repair; reachable only outside system-written indexes.
- Potential solution: none required.
- Disposition: proposed accept as conforming interpretation (test pinning
  tracked in DEV-003-001).

#### DEV-003-007 — Interpretation (2): duplicate-copy requires a different resolved root — conforms

- Source: reviewer (REV-003-04), reviewer-2 (R2-I2)
- File/line: `dev_setup.py:181-196,234-240`.
- Violated criterion: literal locator-string reading only; governing intent
  (card-002 `_still_presents_identity`, migration principles 4–5) satisfied.
- Evidence: probes/diagrams in both reviews — subdir locator inside the
  current root heals (identity preserved); true other-root copy presenting
  the same `instance_id` fails pre-write (also flow-tested).
- Cause: resolved-root guard avoids false-failing the same physical instance.
- Impact: negligible in reachable states; avoids false duplicate failures.
- Potential solution: none required.
- Disposition: proposed accept as conforming interpretation (test pinning
  tracked in DEV-003-001).

#### DEV-003-008 — InitInteraction protocol extension note for card 006

- Source: mcp-specialist (F-MCP-003-I1)
- File/line: `src/harpia/engine/requests.py:38-40`;
  `initialize_project.py:444-446`.
- Violated criterion: none — "interaction protocol extensions only" was
  expressly permitted; runtime behavior probe-verified fail-closed before
  writes for legacy/missing interactions, never invoked when no family
  matches.
- Evidence: zero MCP adapter/schema/transport changes in the diff (verified);
  no `coordination` data crosses any protocol boundary; CLI/MCP separation
  preserved.
- Cause: approved explicit-question design.
- Impact: static-conformance break for hypothetical out-of-tree structural
  implementers only; card 006 must not reuse a blocking terminal prompt over
  MCP stdio.
- Potential solution: none for this task; carry the constraint into card 006.
- Disposition: proposed accept; no action for 003.

#### DEV-003-009 — Unreachable defensive second-master branch in dev setup

- Source: reviewer-2 (R2-I3)
- File/line: `dev_setup.py:225-233`.
- Violated criterion: none; code-quality note.
- Evidence: when the instance is found with matching role, the index
  validator forces `master_instance_id` to that entry, so the condition
  cannot fire; the reachable protection is the tested not-found branch
  (`dev_setup.py:242-252`).
- Cause: belt-and-braces mirroring of the contract's conflict bullets.
- Impact: none observable; harmless dead code.
- Potential solution: leave, or remove in a future cleanup.
- Disposition: proposed accept.

#### DEV-003-010 — Test-oracle strength notes

- Source: reviewer-2 (R2-I4)
- File/line: `tests/test_init.py:790,792` (inequality-based replacement
  assertions); managed-root fixtures at `tests/test_init.py:125-137`,
  `tests/test_dev_setup.py:204-216` now unwired from production.
- Violated criterion: none; evidence discriminating power only.
- Evidence: behaviors verified independently by reviewers' probes and
  inspection (no legacy-registry references remain in either use case).
- Cause: oracles adapted from the legacy-registry era.
- Impact: negligible.
- Potential solution: optional exact-content assertions in a follow-up.
- Disposition: proposed accept.

#### DEV-003-011 — Missing-interaction error does not name the required capability

- Source: design-reviewer (DR-DESIGN-04)
- File/line: `initialize_project.py:110-112,444-446,147-152`.
- Violated criterion: partial actionability for programmatic callers only;
  unreachable from the terminal (CLI always passes a full interaction).
- Evidence: single generic "Initialization interaction is required."
  message; fail-before-writes covered by test.
- Cause: one shared failure text for the whole interaction boundary.
- Impact: none for terminal users.
- Potential solution: optionally name the required capability in the guard
  message.
- Disposition: proposed accept/defer.

### Operator disposition

The operator evaluated the consolidated report and judged that the Low
findings, individually non-blocking, collectively justify a corrective cycle
("os lows sozinhos nao justificam um ciclo, mas eles juntos sim"), then
authorized launching the correction cycle ("pode lancar o ciclo de
correçao") on 2026-12-09, with the architect-proposed correction scope.

## Deprecation (corrective cycle)

- Status: deprecated. This task is archived here without rewriting its
  implementation, verification, review reports, or deviation history above.
- Operator disposition (2026-12-09): after receiving the complete consolidated
  report, the operator requested a corrective cycle covering the accepted
  findings below and authorized the canonical cycle for it.
- Replacement task: `2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003-CORR-001`
  (`.harpia/tasks/current.md` at correction launch).
- Accepted findings carried into the corrective task, and only these:
  DEV-003-001 (Low, untested interpretation/edge branches), DEV-003-002
  (Low, duplicated coordination helpers), DEV-003-003 (Low, derivation
  prompt consequence not stated), DEV-003-004 (Low, raw diagnostic tokens in
  pending/unavailable output), DEV-003-005 (Low, ambiguity errors omit
  count/assurance/recovery), DEV-003-009 (Informational, unreachable
  second-master guard removal), DEV-003-011 (Informational,
  missing-interaction message does not name the capability).
  DEV-003-006 and DEV-003-007 (Informational conforming interpretations),
  DEV-003-008 (Informational MCP protocol note for card 006), and
  DEV-003-010 (Informational oracle-strength notes, partially folded into
  DEV-003-001 test pinning) are accepted residuals/interpretations recorded
  above and are explicitly out of the corrective scope except where the
  corrective task states otherwise.
- No promotion of this origin task occurred; promotion, if any, follows the
  corrective cycle's own evidence and operator disposition.

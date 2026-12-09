---
signature_version: 2
task_id: HARPIA-LOCAL-IDENTITY-001
kind: standard
status: deprecated
date: '2026-12-09'
module: config-identity
objective: Introduce clean schema-version-2 local identity and discovery, restructure
  harpia init and harpia dev setup project metadata to emit it, and replace path-bound
  origin resolution with local instance resolution for decide_stack and select_gates.
scope_summary: 'Clean break with no legacy project-config compatibility: identity
  required in v2, invocation_address removed, nearest-ancestor local resolution, dev
  setup replaces a recognized v1 project.yml, legacy template project.yml removed,
  and project-config fixtures updated. Central index, derivation prompts, and MCP
  writing evolution remain in later cards.'
keywords:
- architectural-migration
- dev-setup
- discovery
- harpia-init
- local-identity
- schema-v2
origin_task: null
replacement_task: HARPIA-LOCAL-IDENTITY-001-CORR-001
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---

# Task: Clean local identity v2, creation producers, and local resolution

## Status and authorization

- Status: active.
- Operator authorization (2026-12-09): implement this card clean, with no
  backward compatibility for project configuration; restructure `harpia init`
  in the same card because producers and schema must change together; keep the
  only substitution exception in `harpia dev setup` (recognized non-v2
  `project.yml` is replaced). No other open questions block this card under the
  defaults recorded below.
- Governing records: `.harpia/context/architectural_migration.md` (temporary),
  rewritten future card 001 in `.harpia/tasks/future/mcp_functions/`, and this
  active task if any text conflicts. This active task supersedes the old
  future-card wording about legacy classification/migration helpers and about
  keeping `resolve_project_origin` until card 006.
- Implementer: `backend-developer` (subject to availability check at delegation).
- Reviewers: `reviewer`, `reviewer-2` (independent, isolated initial reports).

## Relevant current facts (verified in repository)

- `ProjectConfig` is `schema_version: Literal[1]`, `extra="forbid"`, with no
  identity field; `ProjectInfo.invocation_address` is the path-bound identity
  (`src/harpia/config/project_config.py`).
- `resolve_project_origin` requires the recorded `invocation_address` to equal
  the supplied directory and exactly one legacy registry record by address
  (`src/harpia/config/project_origin.py`). Its only engine consumers are
  `decide_stack` and `select_gates`, and both use only the resolved directory.
- Only two producers construct `ProjectConfig`: `initialize_project.py` and
  `dev_setup.py`, both emitting schema 1 with `invocation_address`.
  `harpia init` generates `project.yml` from the model; the packaged
  `templates/project/.harpia/project.yml` is never read by `init` and is a
  hand-maintained duplicate of the schema shape.
- `dev_setup.py` already rewrites `project.yml` in its bounded transaction and
  can therefore replace a recognized legacy file without any loader
  compatibility.
- Legacy registry behavior (name/address records, rollback on registration
  failure in creation flows) is unchanged in this card; the central index is
  card 002 and derivation semantics are card 003.

## Objective

Make schema-version-2 local identity the only project-config format, generate
it from both creation producers, resolve instances locally by climbing to the
nearest valid ancestor, and delete the path-bound origin resolver and its
`invocation_address` concept.

## Included

1. **Clean v2 model.** `schema_version: Literal[2]`; required nested
   `identity` (`family_id`, `family_name`, `instance_id`, `instance_role`,
   `derived_from_instance_id`) with opaque `fam_`/`inst_` UUID-hex validation
   and master/worktree cross-field rules. IDs are generated independently of
   name/path (`uuid.uuid4`, stdlib); no branch field exists.
2. **Delete path identity.** Remove `ProjectInfo.invocation_address` and its
   compatibility accessor, and delete `resolve_project_origin`/`ProjectOrigin`
   after switching the two consumers.
3. **Local resolver.** Add `resolve_local_instance(directory)` returning the
   resolved root, metadata, and typed identity. Discovery climbs to the
   nearest ancestor containing `.harpia/project.yml` (nearest valid ancestor
   wins; no ancestor-chain duplicate scan in this card). Typed errors:
   not-found (no ancestor metadata or supplied path does not exist) and
   invalid (nearest metadata unreadable/invalid, shadowing valid ancestors
   above it). The resolver imports/calls no registry and runs no Git.
4. **Producers.**
   - `harpia init`: emit schema 2 with a freshly minted `master` identity;
     remove `invocation_address` from construction. All other init behavior
     (conflict checks, policies, materialization, legacy registration and its
     existing rollback-on-failure semantics) is unchanged in this card.
   - `harpia dev setup`: emit schema 2. An existing valid v2 identity is
     preserved exactly. A missing file mints a fresh identity. A recognized
     schema-version-1 file (mapping with `schema_version == 1`) is treated as
     absent for metadata purposes and replaced by the generated v2 file in the
     existing bounded transaction (fresh fields; no field-level migration).
     Invalid YAML, a non-mapping document, an unrecognized/future
     `schema_version`, or a symlinked `project.yml` fails closed without
     overwriting anything. Rerunning on a v2 file remains idempotent.
5. **Consumers switched.** `decide_stack` and `select_gates` resolve through
   `resolve_local_instance`; neither consults the legacy registry in this
   card. `DecideStackResult` carries the `LocalInstance`; the interim MCP
   payload keeps the `origin` key with `directory`, `family_id`, and
   `instance_id` until card 006 removes project context from `decide_stack`.
6. **Single schema source.** Delete `templates/project/.harpia/project.yml`
   and its sole data-files entry in `pyproject.toml`; the Pydantic model plus
   the producers are the only source of the format.
7. **Fixture sweep.** Update every test fixture that constructs/loads a
   `ProjectConfig` to schema 2 with a synthetic valid identity (fixed
   `fam_…`/`inst_…` master IDs are acceptable in isolated fixtures). Do not
   touch unrelated schema-1 formats (global config, installer manifest).

## Excluded (non-goals)

- Central coordination index, registration semantics, pending coordination,
  and legacy-registry migration reads (card 002).
- Same-name derivation prompt in `init` and first/subsequent derivation lookup
  in `dev setup` (card 003). In this card a fresh `dev setup` mints a new
  identity; real-checkout adoption order is operational and happens in card 011.
- Automatic worktree derivation (card 005).
- Removing `directory` from `decide_stack`, writing `sign_task`, findings
  persistence, `resume_findings`, or `promote_task` (cards 006–009).
- Any backward-compatibility shim for project configuration, including a
  loader-side v1 path and any generalized migration helper.

## Permitted files

- `src/harpia/config/project_config.py`
- `src/harpia/config/project_origin.py`
- `src/harpia/engine/use_cases/initialize_project.py` (schema/identity construction only)
- `src/harpia/engine/use_cases/dev_setup.py` (schema/identity construction and the recognized-v1 replacement rule only)
- `src/harpia/engine/use_cases/decide_stack.py` (resolver switch and result field only)
- `src/harpia/engine/use_cases/select_gates.py` (resolver switch only)
- `src/harpia/adapters/mcp/translator.py` (decide payload fields only)
- `templates/project/.harpia/project.yml` (delete)
- `pyproject.toml` (remove only that file's data-files entry)
- Directly related tests, including fixture updates in the test files that
  build `ProjectConfig` documents (inventory them; do not edit unrelated
  global-config/installer-manifest fixtures)

## Prohibited

- `src/harpia/config/project_registry.py` behavior changes, registry/index work.
- MCP server tool signatures except the decide payload content via translator.
- Any Git subprocess use for identity.
- Editing future/archived task cards (except the single alignment rewrite of
  future card 001 into this clean scope before delegation), application code
  outside the permitted list, or installed/real user state.
- The implementer running the complete repository suite (architect-owned).

## Contracts and error behavior

- Valid v1 project config is rejected by the loader as invalid. The sole
  exception is `harpia dev setup`'s peek at a recognized `schema_version == 1`
  mapping, which discards it and writes a fresh v2 file; this is replacement
  of a Harpia-checkout file by that command's normal rewrite, not loader
  compatibility.
- `resolve_local_instance` never falls back to path/name/registry matching
  and never climbs past an invalid nearest metadata file.
- Creation flows keep their current pre-write conflict behavior and legacy
  registration rollback semantics in this card.
- No caller authentication is claimed from local metadata.

## Acceptance criteria

- [ ] Only schema 2 loads; identity is required and fully validated; malformed
      IDs, blank `family_name`, invalid role combinations, and unknown fields
      are rejected in focused tests.
- [ ] `invocation_address` is gone from model, producers, consumers, and
      resolver (source search is clean outside unrelated formats/history).
- [ ] Resolution succeeds from the root, a deep subfolder, and a file path;
      fails typed for missing roots and for invalid nearest metadata that
      shadows a valid ancestor; no registry file or Git repository is needed.
- [ ] `harpia init` output is loadable v2 with a minted master identity and
      otherwise behaves as before (existing init tests updated only for shape).
- [ ] `harpia dev setup`: fresh checkout gets minted v2 identity; existing v2
      identity is preserved byte-for-byte across reruns; recognized v1 file is
      replaced with fresh v2; invalid YAML/non-mapping/future version/symlink
      fails without overwriting.
- [ ] `decide_stack` and `select_gates` resolve locally with no registry
      present; `resolve_project_origin`/`ProjectOrigin` no longer exist.
- [ ] The duplicated template `project.yml` and its package entry are gone;
      packaging tests pass.
- [ ] All `ProjectConfig` fixtures are schema 2; global-config and installer
      manifest schema-1 fixtures are untouched.
- [ ] No behavior change outside the listed surfaces (existing focused tests
      for init/materialization/implement_stack/review findings still pass with
      only fixture-shape updates).

## Verification

Implementer perimeter (focused; must pass before handoff):

```bash
.venv/bin/python -m pytest -q tests/test_project_config.py tests/test_project_origin.py tests/test_init.py tests/test_dev_setup.py tests/test_decide_stack.py tests/test_mcp_decide_stack.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_mcp_implement_stack.py tests/test_review_findings.py tests/test_mcp_review_findings.py tests/test_skill_packaging.py
.venv/bin/python -m ruff check src/harpia/config src/harpia/engine/use_cases/initialize_project.py src/harpia/engine/use_cases/dev_setup.py src/harpia/engine/use_cases/decide_stack.py src/harpia/engine/use_cases/select_gates.py src/harpia/adapters/mcp/translator.py tests/test_project_config.py tests/test_project_origin.py tests/test_init.py tests/test_dev_setup.py
.venv/bin/python -m mypy src/harpia/config src/harpia/engine/use_cases/initialize_project.py src/harpia/engine/use_cases/dev_setup.py src/harpia/engine/use_cases/decide_stack.py src/harpia/engine/use_cases/select_gates.py
git diff --check
```

Architect-owned hard gate (exactly once, after perimeter evidence, before
review launch; record command/exit/warnings in this task):

```bash
.venv/bin/python -m pytest -q
```

## Gate selection

- Tool: Harpia MCP `select_gates`, called after this signed task was written,
  with all five registered optional gate IDs and this repository directory.
- Definite result: `qa-engineer=no`, `security-reviewer=no`,
  `mcp-specialist=no`, `database-reviewer=no`, `design-reviewer=yes`;
  `unclear_gates=[]`, `operator_confirmation_required=false`.
- Selected gates: `design-reviewer` only. No additional launch confirmation is
  required for a fully definite result. The mandatory independent
  `reviewer`/`reviewer-2` pair is outside optional gate selection.
- **Operator override (2026-12-09):** the operator rejected the selector's
  design-only set and directed `mcp-specialist` + `qa-engineer` instead.
  Selected gates for this cycle are therefore `mcp-specialist` and
  `qa-engineer`; `design-reviewer` will not be launched. This is a recorded
  operator override of the selector result, not selector evidence for the
  substituted set. Skipped validation: the design review the selector
  suggested; no other validation is skipped by this override.
- Gate-selection experiment (2026-12-09, isolated `/tmp` scripts, live Jev
  `jev-latest` and Ollaya `decider:0.8b` at the operator-provided endpoint;
  credential read only from the environment, never recorded): on this task,
  plain questions + header reproduced the selector's design-only answer;
  adding an objectives context flipped only `qa-engineer`; enriched gate
  questions (role scope + guardrails such as "YAML schema change alone is not
  a database change" and "architecture design is not visual design") plus the
  objectives context produced exactly `security-reviewer` + `mcp-specialist`
  + `qa-engineer`. On visual/database control scenarios the enriched questions
  removed false positives the plain questions produced. Ollaya
  `decider:0.8b` answered `no` to every gate in every variant. Decision on
  adopting an objectives context standard and enriched questions is pending
  operator disposition; not part of this card's implementation scope.
- Correction to the experiment (operator-provided, same day): the local
  Ollaya comparison model is `winnow:e4b`, not `decider:0.8b`. With
  `winnow:e4b` the factorial reproduced the Jev result almost exactly across
  plain/objectives/rich variants, including the exact expected set for this
  task under rich questions + objectives. The separate Ollama service
  (`/api/ps` on its own port) reported no loaded models to unload; the Ollaya
  decider models load on CPU. The degenerate all-`no` result is therefore a
  property of the wrong local model, not of Ollaya or of the context variants.
- Architect-owned complete-suite hard gate (run exactly once after the
  implementer perimeter evidence, before review launch):
  `.venv/bin/python -m pytest -q` — **874 passed, exit 0, 225.72s reported by
  pytest (227s wall), no warnings reported**. Implementer perimeter evidence:
  171 passed focused tests, Ruff clean, mypy clean on 11 files,
  `git diff --check` clean; an additional focused
  `tests/test_agent_materialization.py` run passed 37. Code is frozen for
  review; any later app/test change invalidates this suite evidence.

## Risks and authorized overrides

- **Clean-break override (operator, 2026-12-09):** no backward compatibility
  for project configuration. Real v1 files fail to load everywhere except the
  narrow `dev setup` replacement rule; generic projects get no upgrade path in
  this migration.
- Fixture sweep is the largest blast radius (dozens of occurrences); keep it
  mechanical and separate from semantic diffs in review.
- A fresh `dev setup` in this card mints identity without cross-checkout
  family lookup (card 003 adds it); do not run it against the machine's real
  Harpia checkouts as adoption evidence in this card.
- Legacy registry name/address uniqueness still applies to creation flows
  until card 002; do not claim derivation behavior from this card.

## Review consolidation (pre-disposition)

Initial isolated reports received from `reviewer`, `reviewer-2`,
`mcp-specialist`, and `qa-engineer` (operator-selected gates; selector-suggested
`design-reviewer` skipped by recorded override). Consolidated ordered findings
(duplicates merged; severity disputes noted):

- **F-01 Medium** — Resolver climbs past a non-regular nearest
  `.harpia/project.yml` (directory, dangling symlink, symlink-to-directory, or
  `.harpia` itself a regular file) to a valid ancestor instead of failing
  invalid. Sources: reviewer LOW-01 (rated Low), reviewer-2 REV2-M01 (Medium),
  qa-engineer QA-01 (Medium). File: `src/harpia/config/project_origin.py:52-59`.
  Violates the never-climb-past-invalid-nearest contract. Proposed: fix before
  promotion (corrective cycle) or explicit operator acceptance of `is_file()`
  semantics; any fix invalidates the 874-pass evidence and requires a new
  architect full-suite run.
- **F-02 Low** — `schema_version` numeric typing incoherent: loader accepts
  and normalizes `2.0`; `dev setup` peek requires strict `int` and rejects
  `1.0`/`2.0` (fails closed both ways, producers never emit floats).
  Sources: reviewer-2 REV2-L01, reviewer INF-03, qa-engineer observation.
  Files: `project_config.py` (`Literal[2]`), `dev_setup.py:104-110`. Proposed:
  fix-or-explicitly-accept one numeric policy before promotion.
- **F-03 Low** — Legacy unvalidated `find_project_root` remains as a second,
  divergent discovery helper with no production caller. Sources: reviewer-2
  REV2-L02, reviewer INF-01, qa-engineer limitation. File:
  `project_config.py:345-355`. Proposed: remove/delegate before card 006 adds
  consumers, or record a retained-helper decision.
- **F-04 Low** — MCP tool descriptions still say "registered project"
  (`server.py:359,546`), outside this card's permitted files. Source:
  mcp-specialist MCP-001. Proposed: defer to card 006.
- **F-05 Informational** — `create_project_identity` silently mints fresh IDs
  for empty injected `family_id`/`instance_id` (`or` fallback) instead of
  validating (`project_config.py:194-199`). Source: reviewer INF-04.
- **F-06 Informational** — Working-tree attribution: pre-existing card-000
  context changes (modified `.harpia/context/index.md`, untracked
  `.harpia/context/architectural_migration.md`) and this checkout's ignored
  v1 `.harpia/project.yml` sit outside this card's permitted files; separate
  baselines before commit/promotion; adoption deferred to card 011. Sources:
  reviewer-2 REV2-I01, reviewer INF-06, qa-engineer scope note.
- **F-07 Informational** — Permanent context still describes the pre-migration
  surface (e.g. `modules.md` config entrypoints); expected until the final
  context-reviewer pass. Sources: reviewer-2 REV2-I02, reviewer INF-02 (part).
- **F-08 Informational** — `dev setup` identity preservation is semantic after
  loader normalization, not raw-byte for hand-formatted pre-existing files;
  generated-file reruns are byte-stable. Source: reviewer-2 REV2-I03.
  Proposed: accept semantic interpretation.
- **F-09 Informational** — `decide_stack`/`select_gates` have no explicit
  closed MCP output schema (pre-existing). Source: mcp-specialist MCP-002.
  Proposed: defer to card 006.
- **F-10 Informational** — No repo wire-level MCP tests for `select_gates`
  missing/invalid instance or `decide_stack` invalid-nearest (behavior probe-
  verified correct by the gate). Source: mcp-specialist MCP-003.
- **F-11 Informational** — No repo engine test proves decide/select success
  through the real resolver from subfolder/file without a registry
  (composition of unit tests + probes only). Sources: qa-engineer QA-03,
  reviewer INF-05 (part).
- **F-12 Informational** — Durable repo tests miss undecodable/scalar/non-int
  `dev setup` fail-closed cases and a direct loader undecodable case
  (behavior probe-verified correct). Sources: qa-engineer QA-02, reviewer
  INF-05 (part).
- **F-13 Informational** — Historical filenames `project_origin.py` /
  `test_project_origin.py` retained for the new resolver. Source: reviewer
  INF-02 (part). Cosmetic.

No Critical or High findings. Acceptance criteria are otherwise evidenced by
the frozen-code suite record and independent probes. Advisory
`harpia_review_findings` results are recorded below after the call; that call
cannot correct findings, change severity, bypass review, or promote.

Advisory `harpia_review_findings` (called after consolidation, before operator
disposition; advisory only — no correction, severity change, bypass, or
promotion): overall `human_review_required`, originals preserved,
`automatic_correction=false`, `automatic_promotion=false`, model
`jev-1.14.0` (installed server). Per-finding status was
`human_review_required` for all F-01…F-13 with diagnostic
`review_context_unavailable` on every record; alerts only on F-08
(`criterion_relation`) and F-13 (`scope_relation`, `criterion_relation`).
Recorded limitation: the compact task context is within budget (2,158 chars),
but the expanded retry after ambiguous first-pass distributions carries the
full ~19.7k-char body and exceeds the 5,000-char context budget, collapsing
each record to the same diagnostic. This call is therefore **not** treated as
a successful substantive review of the findings; reviewer/gate evidence above
remains the substantive record and operator disposition is still required.

## Lifecycle

- Implementation: `backend-developer` (TDD, perimeter above).
- Architecture hard gate: complete suite run by architect.
- Review: `reviewer` + `reviewer-2`, isolated; optional gates only as selected.
- Final: `context-reviewer` handoff; architect reviews its diff; promotion only
  with operator disposition.

## Operator disposition (2026-12-09)

- The operator accepted findings **F-01, F-02, and F-03** for correction
  before promotion and launched a corrective cycle. All other consolidated
  findings (F-04…F-13) remain recorded residuals/deferrals of this archived
  report and are **not** implemented by the corrective task.
- This task is therefore `deprecated` and replaced by
  `HARPIA-LOCAL-IDENTITY-001-CORR-001`. Its implementation, architect
  full-suite evidence (874 passed), and four initial review reports are
  preserved above as the correction origin record.
- Approval with accepted residual findings was not granted for F-01…F-03;
  they are resolved only if the corrective task passes its own cycle.

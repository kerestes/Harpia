# Objectives

This is Harpia's own objectives document: concise, operator-confirmed project
objectives and risk areas for this repository. It is a Core context document,
created by `harpia init` from template and bootstrapped/maintained by the
`context-reviewer`. A bounded excerpt (at most 4096 characters from this fixed
file) may be appended to the signed task header as `select_gates` decision
state, so do not record secrets, credentials, tokens, or other sensitive
values here.

## Objectives

- Build a project-aware framework for disciplined AI-assisted software
  engineering: harness-neutral agents, composable skills, and engineering
  pipelines with explicit human checkpoints and verifiable evidence.
- Keep probabilistic reasoning inside deterministic boundaries: typed
  requests, catalog and configuration validation, permission boundaries,
  bounded writes, tests, and operator authorization. System One decision
  support informs; it does not authorize changes or promote tasks.
- Separate CLI/MCP adapters from shared engine use cases. The decider
  proposes decisions and plans and never writes project files; the scaffolder
  owns filesystem planning and writes with path validation and overwrite
  protection.
- Keep canonical agents and skills harness-neutral in `libraries/`, distinct
  from Harpia's own `.harpia/` context. Support OpenCode, Codex, and Claude
  Code materialization without claiming native enforcement the harness does
  not provide.
- Prefer independent reviewer model diversity (different families when
  available) to reduce correlated errors, and disclose when diversity cannot
  be achieved or is unknown.
- Use tests-first development for behavior changes, independent review, and a
  final `context-reviewer` handoff before task promotion.
- Keep configuration file-based with no database in the initial design, and
  keep stack data declarative in `catalog/stacks/` validated by typed models.

## Risk areas

- Long sessions can lose original requirements; tests, task contracts, and
  maintained context mitigate drift but do not eliminate it.
- Reviewers sharing the implementer's model family, or unknown launch model
  identity, can reproduce correlated assumptions and blind spots.
- Model identifiers are opaque pass-through strings: stale or
  wrong-namespace IDs can silently drop or fail a reviewer invocation, while
  omitting `model` is the safe fallback on supported harnesses.
- Native permission and path enforcement is incomplete and best-effort where
  a harness lacks per-agent controls; semantic plans are not runtime proof.
- `objectives.md` content is sent verbatim within the bounded excerpt by
  design (fixed single file, no redaction); keep secrets out of this document.
- Accepted path, concurrency, registry, and harness-interoperability
  residuals remain outside current guarantees; see `current_state.md` and
  `decisions.md`.
- Claude Code project snapshot model declarations are constructible
  (`C-01` fixed by CORR-002 via the closed `HarnessName` literal); see
  `decisions.md`. Accepted residual `K-01`: non-canonical hand-edited
  `agent` spellings now fail closed until hand-fixed.

## Unresolved

- No objectives beyond the evidence in `AGENTS.md`, `README.md`, and
  `decisions.md` are confirmed here; do not infer intent not recorded there.
- Opening decisions recorded in `decisions.md` remain unresolved, including
  approval of first concrete stack definitions, broader provider-contract
  validation, per-harness adapter verification, future import/upgrade
  handling of edited harness copies, stronger concurrent filesystem
  guarantees if required.

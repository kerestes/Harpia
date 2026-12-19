# Project setup

Two flows prepare repositories for Harpia: `harpia init` for generic
projects and `harpia dev setup` for the Harpia contributor checkout.
Instance reconciliation keeps the central coordination index aligned with
local identities, and Git worktree creation can mint derived instances.

## Project initialization pipeline

`harpia init` is a typed CLI-to-engine workflow:

```text
harpia init
  -> invocation-directory and conflict validation
  -> registered-harness, System One, and project-model interaction
  -> repository-policy selection
  -> explicit operator confirmation
  -> typed engine request
  -> context and task skeleton
  -> planner/adopter/reviewer materialization
  -> bounded project-file writes
  -> best-effort central coordination registration
```

Initialization:

- targets the current invocation directory;
- stops before interaction or writes when hard conflicts are found;
- selects only a registered harness; detected or compatible but unregistered
  harnesses are informational, and no registered harness fails before writes;
- when System One is `undecided`, asks whether to configure it now; declining
  applies the explicit `none` state and shows the `harpia systemone set` hint;
- always collects project-local model declarations in the interactive flow;
  global model preferences are suggestions or fallback, not a mutation path;
- creates `.harpia/project.yml` and the structured context/task skeleton;
- materializes the mode-selected planner or adopter, context-reviewer and
  reviewer pair for the configured harness, not the full canonical profile, and
  persists the selected harness in the project;
- preserves unrelated native harness files;
- requires confirmation before replacing exact Harpia targets;
- writes through a bounded writer with path validation and rollback;
- does not generate application source or infer a complete technology
  stack.

The supported native harnesses are OpenCode, Codex, and Claude Code. The
selected harness is persisted in the project and is used by later project
materialization and reviewer-model resolution.

## Developer setup pipeline

`harpia dev setup` prepares the Harpia repository for governed development:

```text
harpia dev setup
  -> Harpia checkout validation
  -> installed-core and registered-harness validation
  -> deferred System One and project-local model interaction
  -> local project metadata normalization
  -> curated contributor-agent planning
  -> registered-skill materialization
  -> best-effort central coordination registration
```

Coordination registration failures never roll back local files; the bounded
writer rolls back only its own write/materialization failures.

From the Harpia checkout, use `harpia dev setup --check` to preview without
checkout or index writes; `--check --json` presents JSON. `--json` requires
`--check`. CLI startup may still create the managed root and write a log.
`--repair` explicitly repairs eligible invalid metadata only when its identity
validates independently and its integer schema version is not newer; it creates
a non-overwriting byte-exact `project.yml.bak`. Unsafe paths, invalid identity,
newer or unorderable versions and graph conflicts are refused. Possible retired
orphans are reported, not deleted. `--refresh` preauthorizes replacement of
disclosed changed generated targets; without it, replacement requires
confirmation. Preview these modes with `--check` before applying them. Snapshot
checks are not atomic compare-and-swap and rollback is not durable crash recovery.

## Models and diagnostics

`harpia models show` displays live reviewer assignments and read-only System One
settings; `--global` or `--local` also shows the corresponding raw scope, and
`--json` selects JSON output. Project declarations for the configured harness
take precedence over installation preferences; one model is shared by both
reviewers. To preview changes, use `harpia models set --global --dry-run
provider/model` or `harpia models clear --local --dry-run`. Set accepts one or
two identifiers; set and clear require exactly one of `--global` and `--local`.
Without `--dry-run` they write that scope but do not rematerialize agents.
System One settings are display-only here. URL-shaped model identifiers can be
redacted into indistinguishable displays; do not put credentials in identifiers.

`harpia status --directory . --json` reports installation, project, index and
reviewer evidence; `harpia doctor --directory . --json` also checks health and
reconciliation without applying it. Checks may be unavailable. Status exits 0
for reported findings; doctor exits 1 for error findings. Either can fail, and
CLI startup may write a managed log. Non-HTTP URL-shaped identifiers can expose
credentials in diagnostics, so avoid putting credentials in them.

The developer profile gives implementation work a repository-bounded scope
and gives the architect typed Git inspection and coordination authority.
Native harness limitations are disclosed as best-effort boundaries rather
than claimed as complete runtime enforcement.

## Instance reconciliation

`harpia reconcile [DIRECTORY]` compares the local instance graph with the
central coordination index. It is CLI-only (there is no MCP reconcile
tool), applies by default (`--check` is read-only), and heals only moved
locators and divergent derivation edges for locally presented instances. It
never auto-registers pending instances, deletes stale entries, or rewrites
conflicting ones.

## Git worktrees

`harpia worktree` creates generic Git worktrees with optional Harpia
preparation (`--prepare none|recreate|copy`), minting a derived instance
identity for the prepared destination. The same capability is exposed over
MCP as `create_worktree`.

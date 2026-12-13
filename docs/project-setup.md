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
  -> repository and model interaction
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
- creates `.harpia/project.yml` and the structured context/task skeleton;
- materializes canonical agents for the configured harness;
- preserves unrelated native harness files;
- requires confirmation before replacing exact Harpia targets;
- writes through a bounded writer with path validation and rollback;
- does not generate application source or infer a complete technology
  stack.

The supported native harnesses are OpenCode, Codex, and Claude Code.

## Developer setup pipeline

`harpia dev setup` prepares the Harpia repository for governed development:

```text
harpia dev setup
  -> Harpia checkout validation
  -> installed-core and global-harness validation
  -> local project metadata normalization
  -> curated contributor-agent planning
  -> registered-skill materialization
  -> best-effort central coordination registration
```

Coordination registration failures never roll back local files; the bounded
writer rolls back only its own write/materialization failures.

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

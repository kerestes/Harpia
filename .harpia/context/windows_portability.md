# Windows portability — temporary planning record

Owner: operator/architect. This temporary record belongs to the
`dev/windows-portability` worktree while the trail is active. At closure,
transfer only verified durable facts to the appropriate maintained context,
then remove this record and its index entry under an authorized closure task.
This plan does not establish Windows support or authorize implementation.

## Operator direction and authority

On 2026-12-28 the operator requested full native Windows 11 support, including
the core, installation, update and removal, while retaining Linux. The
original sequence deferred all Windows implementations until Linux
decoupling closed; the later operator-directed revision below supersedes that
sequence for relevant first-eight boundary drafts. Linux retains its Bash remote installation; Windows
uses terminal-based PowerShell bootstrap, with `iex` as the requested user
experience, not a graphical `.exe` installer. The bootstrap trust model is
unresolved; direct downloaded-script execution is not authentication.

The operator explicitly requested this temporary context and future-card
preparation directly in a new Harpia-created worktree. That was planning-only,
not an implementation-cycle authorization or a promotion disposition. No
developer, gate selection, independent review, full suite, or final context
handoff was launched for this preparation; none is represented as passed.
This operator-directed planning outside the normal context-reviewer handoff is
limited to this record, its index routing, and the future drafts. No active
task was signed, replaced, or modified. Future cards are unsigned and do not
authorize execution.

The Harpia `create_worktree` receipt reported target
`/home/kerestes/Documentos/Emporio_Mkt/git/Harpia-windows-portability` and
branch `dev/windows-portability`, without an instance/preparation receipt.
The first local check found neither `.harpia/project.yml` nor
`.harpia/tasks/current.md`; a subsequent check found an ignored
`.harpia/project.yml` with a derived identity and an OpenCode harness, while
`current.md` remained absent. The creation receipt itself did not report
identity or preparation, and the marker was not independently validated by
the instance resolver. Resolve the exact instance through approved workflows
before any future instance-bound canonical task; do not infer successful
preparation or coordination from the worktree receipt or marker alone.

### Operator-directed boundary replan

On 2026-12-28 the operator directed reorganization of the relevant first-eight
future drafts around complete platform boundaries: interfaces and approved
Linux and Windows implementations and consumers. Path work is split into
002A (interface and Linux) and 002B (Windows). Secure filesystem, protected
services, launchers/harnesses, and lifecycle drafts likewise include their
approved Windows counterparts. The operator directed that unrelated drafts
and cards 009 onward remain unchanged; after the first eight, the operator
will reassess the later trail. A platform-boundary result is not proof of
complete Windows product support.

This is a direct planning-only override outside the canonical implementation
and review cycle, limited to this record and relevant future drafts. No
application or test files were changed; no developer implementation, gate
selection, independent review, full suite, or final context-reviewer handoff
was run for this replan. No active task existed in this worktree, so no task
record was created or modified. Structural checks are reported separately
and do not establish implementation or native Windows correctness.
The architect's first structural-check attempt could not start because
`python` was unavailable; the equivalent `python3` check read the nine
planning files, checked required headings and whitespace, and parsed all
eight draft YAML headers successfully. `git diff --check` exited 0 but does
not cover ignored future drafts; the `python3` check read them directly.

## Architecture and preservation boundaries

Keep CLI/MCP adapters, typed engine use cases, decider/planning separation,
bounded project writer, and current Linux behavior. Use small contracts at
demonstrated OS boundaries, with explicit Linux/Windows implementations.
Reuse existing `CommandRunner`, `VenvBuilder`, and `SecretStore` boundaries
where appropriate; do not introduce a general plugin system or an external
process per filesystem operation. A separate lifecycle helper is an unproven
option only. macOS is a possible future consumer, not a supported target or a
deliverable. Platform changes must not silently weaken path, ownership,
credential, recovery, or protocol guarantees.

Preserve existing behavior and its documented limitations, not invented
stronger guarantees: expected-byte checks are not serialized compare-and-swap;
rollback is bounded compensation, not durable transaction recovery. Current
Linux installation is staged, requires authorization and compatible harness
registration, sets fresh System One to `undecided`, and preserves validated
existing configuration. Do not silently restore removed installer onboarding.

## Evidence inventory

The following is source inspection on Linux, not a native Windows test or a
formal exhaustive proof. Revalidate it at each task boundary.

| Area | Evidence and porting concern |
|---|---|
| Startup | `src/harpia/install/installer.py:17` imports `termios` unconditionally; dispatcher consumers reach it via harness reconciliation, suggesting CLI/MCP import may fail on Windows. Verify natively. |
| Secure files | `src/harpia/scaffolding/writer.py:187,310` owns bounded writes and descriptor-relative no-follow reads; `agents/materialization.py:660`, `skills/materialization.py:52`, `config/project_config.py:385`, and `tasks/plan_objectives.py:21` have independent POSIX readers. Other consumers include `global_config.py:165`, `coordination_index.py:561`, and engine diagnostics/models/System One/dev setup. Do not replace unavailable flags with zero. |
| Paths | `config/paths.py:9` has Linux-shaped dependency-light fallbacks; `.venv/bin/python`, `root/bin/harpia-mcp`, and `~/.local/bin` recur in `install/staging.py`, `continuation.py`, `finalization.py`, `registration.py`, `updater.py`, `uninstaller.py`, and `engine/use_cases/harness_reconcile.py`. Bootstrap and installed path resolution must agree. |
| Permissions | `permissions/models.py:126` accepts `/tmp` workspaces; `permissions/resolver.py:902` has POSIX system roots. Distributed agents and `libraries/skills/task-authoring/SKILL.md` refer to `/tmp/opencode/<task-id>/`. Harness permissions are semantic and not proven OS ACLs. |
| Secrets/logs | `secret_store.py:230-273` relies on UID, modes and `O_NOFOLLOW`; `logging.py:35` needs descriptor-relative primitives and falls back to stderr. Windows credentials require an approved protected backend; preserve no unprotected fallback and existing restrictions in `decisions.md`. |
| Processes/Git | `install/installer.py:277` selects `/bin/bash`; `git_worktree.py:36` sets `core.hooksPath=/dev/null`; retained `install/managed_session.py:430` uses `pass_fds` but is not the active installer path. Windows command, encoding, terminal and Git behavior remain unverified. |
| Lifecycle | `install.sh:4`, `install/installer.py:965`, and `install/uninstaller.py:421` refuse non-Linux. Existing POSIX launchers in `install/paths.py` have creation, recognition, migration and removal contracts. Staging and updater rename active runtimes; Windows handles and active MCP processes need native experiments, including reinstall and uninstall. |
| Harnesses | `adapters/harness/base.py:56,224` and the OpenCode/Codex/Claude adapters assume discovery and exact `harpia-mcp` basename; actual Windows config locations and executable forms require live evidence. Preserve detected/compatible/registered distinctions and foreign configuration. |
| Resources | `pyproject.toml:34-46` defines entrypoints and `share/harpia` data; `config/resources.py:10` supports installed resources and checkout fallback. Verify wheel outside the checkout. |
| Release | `remote-install.sh:78` and `install/updater.py:191-208` require exactly the existing two release assets; the updater also requires a single matching checksum entry. Additional assets or checksum entries can break existing Linux clients; solve compatibility before publishing. Same-origin checksums do not independently authenticate origin. Archive extraction in `updater.py:249-305` needs Windows path-alias validation. |
| Tests | `tests/test_remote_installation.py:3-15` imports POSIX modules during collection; FIFO, symlink, mode and `venv/bin` assumptions occur elsewhere. `.github/workflows/release.yml` is an Ubuntu release workflow, not Windows CI. |

`docs/installation.md:53-72` describes checkout-based `harpia update`, whereas
the current updater defaults to stable release and uses a checkout for `--dev`.
Correct documentation when the appropriate future task is authorized.

## Card 001 boundary baseline

The entries below are the card-001 historical **source and test inspection**,
not results from running
those tests in this task. Test references identify examples and their observed
assertions, not comprehensive coverage. The proposed boundaries are handoff
questions for later cards, not approved interfaces, Windows implementations,
or guarantees. References to later-card ownership are the original handoff
and must be read with the revised trail below; cards 009 onward are intentionally
not yet replanned. Linux limitations apply even when a test covers a related case.

### Lifecycle and release

| Consumer and current Linux behavior | Inspected test evidence and limits | Candidate boundary and unresolved handoff |
|---|---|---|
| `install.sh`, `src/harpia/install/installer.py` and `install/staging.py`: authorized apply stages a wheel/runtime, checks provenance, promotes and finalizes; fresh config is undecided and validated existing decider/preferences are retained. Compatible harness registration follows promotion. | `tests/test_install_simplified.py::test_fresh_finalization_uses_undecided`, `test_finalization_preserves_existing_decider_and_preferences`, and `test_invalid_existing_configuration_is_not_replaced` check finalization, not an entire live installation. `staging.py` catches `Exception` during preparation; interruption can leave staging. Recovery is bounded, not a durable transaction. | Card 007: isolate lifecycle mechanisms without changing consent, config preservation or recovery reporting. Runtime acquisition and active-process handling on Windows remain open. |
| `install/updater.py` and CLI update: stable release or explicit dev checkout is validated, candidate verified and promoted with backup/restoration attempts. Archive checks bound compressed and extracted content. | `tests/test_install_update_stable.py::test_release_metadata_binds_assets_and_checksum` uses a mock transport; `test_invalid_release_fails_closed_without_fallback` covers draft rejection. Accepted corrupt-archive and metadata-count limitations remain in `current_state.md`; neither test establishes live distribution, concurrency safety or Windows rename behavior. | Cards 007, 016 and 017: separate acquisition, validation and promotion mechanics; decide active executable/handle lifetime, failure recovery and compatible release assets before implementation. |
| `install/uninstaller.py`, CLI and `uninstall.sh`: confirmation precedes removal; managed root and recognized external registrations/launchers are handled while unsafe or unrelated targets are preserved. Durable credentials outside the root remain. | `tests/test_uninstaller.py::test_uninstall_requires_explicit_authorization`, `test_uninstall_preserves_durable_secret_outside_managed_root`, and `test_uninstall_rejects_symlinked_root_or_parent` exercise isolated paths, not concurrent filesystem mutation or Windows handles. | Cards 007 and 016: isolate removal and launcher recognition; decide how active CLI/MCP processes terminate and what happens on timeout or partial removal. |
| `remote-install.sh` and `.github/workflows/release.yml`: Bash bootstrap consumes exactly the two named release assets and checks the manifest before invoking `install.sh`. | `tests/test_remote_installation.py::test_remote_install_checksum_failure_does_not_invoke_installer` and `test_remote_install_rejects_duplicate_assets_before_download` use synthetic artifacts/commands. Same-origin checksum is not origin authentication; release CI is Ubuntu, not native Windows. | Cards 015 and 017: preserve old Linux clients' strict asset contract; PowerShell bootstrap and its first-script trust remain unresolved. |

### Filesystem, security and paths

| Consumer and current Linux behavior | Inspected test evidence and limits | Candidate boundary and unresolved handoff |
|---|---|---|
| `scaffolding/writer.py` serves project initialization, agent/skill materialization and task writes: it validates bounded paths, rejects unsafe replacements, uses descriptor-relative no-follow reads, and tracks compensation/recovery paths. | `tests/test_project_writer.py::test_writer_rejects_symlinked_parent_without_redirecting_writes`, `test_project_writer_rolls_back_at_each_write_point`, and `test_project_writer_preserves_existing_files_and_reports_rollback_recovery` exercise selected failures. Expected-byte checks are not serialized CAS; rollback is not crash-durable and does not establish safety against every concurrent parent swap. | Card 004: identify minimum read, creation, replace and compensation primitives without weakening existing behavior. Filesystem types, hard links, junctions/reparse points and race guarantees need operator decisions and native tests. |
| Separate safe-read consumers include `agents/materialization.py`, `skills/materialization.py`, `config/project_config.py`, `tasks/plan_objectives.py` and `engine/use_cases/dev_setup.py`; `config/global_config.py`, `coordination_index.py`, `model_configuration.py` and `set_system_one.py` also use POSIX-specific flags or replacement. Their checks are not interchangeable. | `tests/test_project_config.py::test_no_follow_metadata_reader_rejects_fifo_without_waiting` creates a FIFO and checks the no-follow metadata path in a subprocess. Ordinary global config loading can follow a final symlink or block on a FIFO; model saves still permit symlinked ancestors and are vulnerable to parent swaps. | Cards 004–005: inventory each consumer's distinct failure semantics before sharing primitives; do not silently substitute zero for missing safety flags. Required Windows equivalence is unresolved. |
| `secret_store.py` supplies `SecretStore` to System One and deferred credential publication. It checks user ownership, private modes, no-follow paths and separation from managed installation. | `tests/test_secret_store.py::test_secret_store_writes_protected_file_without_disclosing_secret` checks 0700/0600 and absence from captured logs; `test_unsafe_secret_paths_fail_closed` covers selected unsafe entries. These Linux mode/UID checks do not prove ACL protection or eliminate every race. | Card 005 preserves the interface and failure-closed semantics; card 012 needs an approved protected Windows credential backend and ACL/filesystem policy. No unprotected fallback is approved. |
| `logging.py` serves CLI/MCP startup: descriptor-relative directory and log handling rejects unsafe paths, sets private modes, and falls back to stderr if file logging is unavailable. | `tests/test_logging.py::test_logging_file_failure_keeps_stderr_and_warns`, `test_logging_rejects_symlinked_active_file`, and `test_logging_creates_private_directory_and_log_modes` inspect selected failure and mode outcomes. This fallback is for logs, not credentials. | Card 005: separate secure log-file mechanics from logging policy; card 012 must decide native protection and failure semantics. |
| `config/paths.py` supplies managed configuration, durable data, secrets, coordination index and venv paths; `install/paths.py`, staging, finalization, registration, updater, uninstaller and `harness_reconcile.py` consume Linux-shaped launcher/interpreter locations. `permissions/models.py` and `permissions/resolver.py` define workspace and system-root policy. | `tests/test_install_paths.py::test_managed_paths_use_platformdirs_canonical_location` uses a fake platformdirs module; `test_managed_path_fallback_defaults_to_user_config` verifies the Linux-shaped fallback. Neither proves native Windows paths or policy enforcement by an external harness. | Card 002: centralize platform identification and path selection while retaining dependency-light bootstrap and agreement among producers/consumers. Card 006: resolve portable instructions; Windows user roots, temporary workspace, path aliases and system-root policy remain open. |
| `permissions/models.py` and `permissions/resolver.py` provide typed capability and bounded path scopes for agent permission plans; agent planning and harness renderers consume those plans. The temporary workspace validator uses `/tmp`-shaped paths, and the resolver includes POSIX system-root policy. Path restrictions are semantic plans: actual enforcement depends on harness capabilities and is not an OS ACL guarantee. | `tests/test_agent_permissions.py::test_feasibility_tester_can_use_only_bounded_workspace_and_future_tasks` checks selected bounded workspace and task-scope decisions. `test_harness_unsupported_path_enforcement_is_degraded_and_not_claimed` checks degradation reporting when a harness lacks path-scope enforcement. These are inspected examples, not evidence of native Windows enforcement or exhaustive security coverage. | Cards 002 and 006: identify portable workspace and system-root policy boundaries and preserve explicit harness-degradation reporting. Windows path aliases, workspace roots, ACLs and required native enforcement remain unresolved operator decisions. |

### Runtime, processes, terminal and harness

| Consumer and current Linux behavior | Inspected test evidence and limits | Candidate boundary and unresolved handoff |
|---|---|---|
| `install/installer.py` imports `termios` at module import and flushes TTY input; installer and uninstaller explicitly gate Linux. `engine/use_cases/harness_reconcile.py` reaches installer functionality, so startup import portability must be checked end-to-end. | `tests/test_install_terminal_progress.py::test_strict_ascii_activity_and_diagnostic_do_not_raise` uses an in-memory ASCII terminal; it does not exercise a native Windows import or console. Non-TTY default installer progress and strict stdin decoding have known residuals in `current_state.md`. | Cards 003 and 013: isolate terminal capabilities and startup imports, retaining explicit error behavior. Native console encoding, input, and platform detection remain to be established. |
| `install/contracts.py` defines `CommandRunner` and `VenvBuilder`; `installer.py::SubprocessRunner` includes `/bin/bash` shell execution. `git_worktree.py::run_git` clears inherited Git selection, disables hooks with `/dev/null` and does not inherit stdin. Retained `install/managed_session.py` uses a control pipe and `pass_fds`, but is not the active installer path. | `tests/test_worktree_engine.py::test_git_subprocess_does_not_inherit_stdin_or_repository_environment` asserts fake-runner arguments; `test_worktree_creation_does_not_run_repository_checkout_hook` uses a real synthetic Git repository. The inspected `tests/test_install_onboarding.py` fake-process case asserts `pass_fds`, not Windows inheritance. | Card 003: retain argv, environment isolation, hook suppression, output and failure contracts through a platform process boundary; decide shell, process groups, signal handling, child cleanup and retained managed-session scope. |
| `install/terminal_progress.py` and `adapters/cli/shared/presentation.py` use stream/TTY detection and encoding-safe output; the latter clamps `FORCE_COLOR` on non-TTY streams. | `tests/test_install_terminal_progress.py::test_non_terminal_ignores_force_color` and `tests/test_cli_presentation.py::test_force_color_does_not_style_non_tty_stream` use in-memory streams, not a real Windows terminal. | Card 003: preserve non-TTY and encoding behavior without assuming equivalent console capabilities; native shell/terminal coverage remains unresolved. |
| `adapters/harness/base.py`, `opencode.py`, `codex.py`, `claude_code.py`, installation registration and `harness_reconcile.py` discover tools, translate stdio definitions and preserve conflicts; detected, compatible and registered are separate states. Health/config observation is not proof of a live usable session. | `tests/test_harness_adapters.py::test_adapters_translate_one_stdio_definition_and_preserve_other_servers` uses fake discovery and an OpenCode runner; `tests/test_harness_reconcile.py::test_refusal_records_detection_without_registration` checks the three states. Neither establishes native harness interoperability or concurrent registration safety. | Cards 006 and 014: isolate executable and config-location details while preserving per-harness formats and foreign content. Supported Windows harnesses, versions, launcher basename and live verification remain open. |
| `config/resources.py` resolves installed `share/harpia` resources or checkout fallback; `pyproject.toml` packages resources and entrypoints. Runtime staging strips Python path overrides and checks installed provenance. | `tests/test_installed_artifact_provenance.py::test_wheel_source_and_installed_agent_discovery` builds a wheel in an isolated copied source and uses `venv/bin/python`, `uv`, and potentially network-dependent setup. It is not Windows evidence. | Cards 006 and 013: preserve installed resource lookup and neutral-directory provenance, then verify a wheel outside the checkout natively. Windows Python acquisition and executable layout remain undecided. |

### Test boundary and sequencing

`tests/test_remote_installation.py` imports `fcntl`, `pty` and `termios` at
collection and uses POSIX sessions/signals; `tests/test_project_config.py`
uses `os.mkfifo`; mode, symlink, executable and `venv/bin` assumptions appear
in the inspected tests above. These are concrete porting inputs, not evidence
that a platform-neutral subset collects on Windows. Under the revised plan,
each relevant boundary needs native evidence and card 008 reconciles results;
card 009 remains an unchanged draft to reassess later. Native Windows 11
lifecycle, filesystem, console and real harness evidence remains
necessary; fake runners, WSL and Windows Server alone cannot establish it.

## Trail and dependencies

Cards under `.harpia/tasks/future/windows-portability/` are local planning
drafts, not signed tasks. The repository ignores future-card content under
`.harpia/tasks/future/*`; these files are not tracked or automatically
included in commits. Decide preservation/export with the operator before
assuming the drafts will survive worktree removal or transfer.

| Block | Card | Outcome | Depends on |
|---|---|---|---|
| 1 | 001 | Contracts and inventory baseline (promoted) | Operator authorization |
| 1 | 002A | Path interface, Linux implementation and consumers | 001 |
| 1 | 002B | Windows path implementation and consumers | 002A; Windows path and validation decisions |
| 1 | 003 | Processes, terminal and Git: unchanged draft | 001, 002; scope to be reconciled at activation |
| 1 | 004 | Safe filesystem interface, platform implementations and consumers | 001, 002A/002B; safety decisions |
| 1 | 005 | Protected services interfaces, platform implementations and consumers | 004; protected Windows backend decision |
| 1 | 006 | Launchers, harnesses and related platform consumers | 002A/002B, 003, 004; harness and workspace decisions |
| 1 | 007 | Linux and Windows lifecycle boundaries and consumers | 002A/002B, 003–006; lifecycle decisions |
| 1 | 008 | Reconcile platform evidence and prepare later-trail reassessment | 001–007 |
| 2 | 009 | Native Windows test baseline (unchanged draft) | 008 |
| 2 | 010 | Windows paths and processes | 009 |
| 2 | 011 | Windows safe filesystem | 009, 010 |
| 2 | 012 | Windows secrets and logging | 010, 011; security decisions |
| 2 | 013 | Windows core, CLI, MCP and resources | 011, 012 |
| 2 | 014 | Windows harness integration | 013; harness scope decision |
| 2 | 015 | Windows PowerShell installation | 014; runtime and trust decisions |
| 2 | 016 | Windows update, reinstall and uninstall | 015; active-process protocol |
| 2 | 017 | Release compatibility, documentation and final acceptance | 016; distribution decisions |

Cards 009–017 above preserve the original draft descriptions and dependencies
at the operator's direction, not a validated future sequence: they may overlap
with revised work and will be reassessed after card 008. Card 003 remains
unchanged because it was not part of the specified boundary groups; its
Linux-only scope and process prerequisites must be reconciled at activation,
not silently treated as a Windows implementation. The legacy 002 file is an
index for 002A and 002B.

The sequence is serial by default; overlap in files and unfinished decisions
must not be split into concurrent worktrees without a separate approved
ownership plan. All cards require fresh scope, file whitelist and test
commands at activation, because repository state and available Windows
evidence can change. Declared preliminary commands are not proof.

## Open operator decisions

1. Windows 11 architecture(s), Python/runtime acquisition, supported shells,
   automatic user PATH integration and administrator requirements. The 002B
   per-user managed and durable path layout is decided; it does not establish
   installation or integration support.
2. Initial harness set and real harness versions; native Windows versus WSL
   are separate targets. WSL is not native Windows evidence.
3. Supported filesystems, local versus network/removable paths, junctions,
   reparse points, ACLs, hard links and minimum safety/race guarantees.
4. Protected Windows credential backend and whether existing restrictions
   need an explicit operator-approved change; no unprotected fallback.
5. Active CLI/MCP process protocol for update, reinstall and uninstall;
   completion, timeout, rollback and retained-backup semantics.
6. Release/bootstrap trust, `iex` first-script trust, signature/integrity,
   and compatibility with already-released strict two-asset clients.
7. Windows validation availability (CI runner versus operator machine);
   testing on Windows Server is not itself proof of Windows 11 acceptance.
8. Retained managed-session entrypoint and local Ollaya/GPU support scope.
9. Portable temporary workspace and system-root policy, including actual
   harness enforcement limits.

## Verification expectations

For each active task, the implementer runs its approved focused perimeter;
the architect runs the task-declared complete suite once before reviews.
Windows-specific correctness and final acceptance require native Windows
evidence; simulations and WSL cannot prove Windows file locks, ACLs or harness
interoperability. Document skips separately, never as passes. Review and
promotion require the normal operator disposition and context handoff.

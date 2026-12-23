# Observability

Owner: application maintainers.

## Logging contract

`src/harpia/logging.py` configures the shared `harpia` logger at DEBUG level.
DEBUG records go to a rotating `<managed-root>/runtime/logs/harpia.log` file
(5 MiB, three backups) when file logging is enabled. Stderr defaults to INFO
and accepts `HARPIA_LOG_LEVEL`; invalid values warn on stderr and fall back to
INFO. The logger does not propagate. Logging configuration is import-safe and
idempotent for a given stderr level and file path.

File logging traverses path components using descriptor-relative no-follow
directory opens and creates new directories/files as `0700`/`0600`. This provides
the tested symlink protections, not complete containment: an existing hard link
can still redirect writes outside the managed root. If initialization fails,
file logging is omitted and diagnostics remain available on stderr.

MCP tool middleware records start, completion, and failure events using
an allowlisted tool name and process PID. `implementation_triage` is
allowlisted, so its lifecycle events and framework schema-validation
failures are attributed to that tool name (validation failures remain
sanitized). The middleware does not record tool arguments or descriptions.
MCP stdio protocol output remains on stdout; diagnostics use stderr and the
managed log. The installer and continuation configure managed file logging
during staging and after promotion; the handler is reconfigured for the
canonical root after promotion. The uninstaller configures stderr-only logging
so it does not create logs inside the root being removed. Continuation failure
records include the exception type, while its client-facing failure message is
printed to stderr.

Installer package, continuation, and selected-harness health diagnostics use
the shared bounded sanitizer. It removes URL credentials, authorization and
Bearer/Basic values, token-like/API-key/password/secret/prompt assignments, and
control characters before bounded excerpts are presented. Health parsers
combine native stdout and stderr but do not log raw harness configuration or
MCP payloads. Ollaya and Jev provider failures likewise use fixed sanitized
diagnostics; provider credentials, headers, and response bodies are not exposed
through their decision-failure messages.

CLI startup logs the invoked command identity, PID, PPID, and the direct
parent's sanitized Linux `/proc/<ppid>/comm` value when available (`unknown`
otherwise) at DEBUG level, so routine CLI invocations are quiet on stderr by
default. `HARPIA_LOG_LEVEL=DEBUG` makes the record visible on stderr, while
the managed file handler captures it at DEBUG when enabled. The executable
selects stderr-only startup logging when it resolves `project agents update`,
before parsing that command's options. The command does not open managed log
storage, even for help or rejected options; this exception does not apply to
unrelated CLI commands. MCP startup logs the same process fields at DEBUG;
MCP tool lifecycle records include PID for
correlation. These records exclude raw arguments, command lines, environment
variables, and tool inputs/descriptions.

Instrumented Harpia OpenCode adapter writes and registration snapshot restores
emit payload-free INFO start and terminal outcome records. They identify the
operation, target filename basename, and PID, without logging configuration
contents. Covered operation labels include `stale-migration`,
`protocol-persistence`, `delegated-registration`, `removal`, and
`rollback-restoration`. This is not complete attribution for every Harpia-owned
OpenCode mutation: the accepted installer lifecycle rollback gap below remains
unresolved. Harpia logs do not attribute writes by external processes such as
an editor, OpenCode itself, or Herdr; filesystem notifications identify events,
not the writing process, and the available system audit service could not be
used in this environment.

## Accepted limitations

These are accepted residuals, not corrected behavior:

- An existing hard-linked active log can still modify an outside file.
- Opening a FIFO at the active log path can block before the regular-file check.
- Log writes and rotation rely on sequential/single-writer use; there is no
  inter-process coordination.
- The uninstaller regression test does not discriminate whether a log file was
  created under the root before it was removed.
- Coverage does not fully verify continuation success/stdout and every CLI or
  installer entrypoint, subprocess-level MCP stdio, or failed-staging log
  cleanup.
- A file descriptor may leak if handler initialization fails after opening the
  log directory but before opening the active file.
- Continuation failures before logging setup (including state parsing failures)
  are stderr-only.
- Two findings from the origin logging review remain unresolved: repeated
  invalid-level warnings and no retry after file-handler initialization failure.
- `HARPIA-OPENCODE-WRITE-PROVENANCE-001-MED-001` remains unresolved and was
  explicitly accepted by the operator for promotion: installer lifecycle
  rollback in `src/harpia/install/installer.py` restores OpenCode harness files
  through `_restore_harness_files()` without provenance events. This path is
  separate from the instrumented `install.registration._restore_targets()`;
  failures in lifecycle rollback can therefore change `opencode.json` or
  `opencode.jsonc` without a Harpia log event. It was not fixed in this task.

The corrective task's operator-approved disposition and verification record are
in `.harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001-CORR-001.md`; that
archived task is the source for finding IDs and review history.

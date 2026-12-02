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

MCP tool middleware records generic start, completion, and failure events using
the tool name. It does not record tool arguments or descriptions. MCP stdio
protocol output remains on stdout; diagnostics use stderr and the managed log.
The installer and continuation configure managed file logging during staging
and after promotion; the handler is reconfigured for the canonical root after
promotion. The uninstaller configures stderr-only logging so it does not create
logs inside the root being removed. Continuation failure records include the
exception type, while its client-facing failure message is printed to stderr.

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

The corrective task's operator-approved disposition and verification record are
in `.harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001-CORR-001.md`; that
archived task is the source for finding IDs and review history.

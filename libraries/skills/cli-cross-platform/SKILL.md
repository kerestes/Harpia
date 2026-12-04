---
name: cli-cross-platform
description: Designs and verifies CLI behavior across explicitly supported operating systems without assuming a particular shell, filesystem, or platform configuration.
---

# Cross-Platform CLI

A command-line program is cross-platform only to the extent that its supported
invocation, filesystem behavior, process behavior, and user-visible output work
on each claimed platform. Portability is not achieved by replacing slash
characters or testing one operating system and assuming the rest.

This skill covers platform-dependent CLI behavior. `cli-application-development`
covers command design, input/output contracts, and application boundaries.

## Establish the compatibility surface

- Identify the operating systems, architectures, runtime versions, installation
  methods, and shells that the project actually supports.
- Derive support claims from project documentation, packaging, CI, and
  implementation—not from the operating system where development happens.
- Separate required support from best-effort operation and unsupported
  environments. Do not silently expand the support matrix.
- Trace the real launch path: installed entry point, module invocation,
  launcher/wrapper, child process, and any shell command the CLI invokes.
- Keep command definitions explicit. Translate terminal syntax into shared
  typed requests; do not add a generic command manifest or plugin mechanism
  merely to handle platform differences.

## Make filesystem behavior portable

- Use the language's path APIs and platform-aware configuration locations.
  Avoid manual path concatenation, hard-coded separators, shell expansion, or
  assuming that the current directory is the project root.
- Resolve home and application-data directories through supported platform
  conventions. `HOME`, `USERPROFILE`, XDG paths, and system-specific known
  folders are not interchangeable; use the project's established configuration
  owner.
- Account for case-sensitive and case-insensitive filesystems, Unicode names,
  spaces, reserved filenames, trailing dots/spaces, and maximum path behavior
  where these affect the supported matrix.
- Do not assume POSIX permission bits, ownership, symlink availability, or
  executable bits have identical meaning on every target.
- Treat temporary directories and atomic file operations as platform
  capabilities, not universal guarantees. Check the actual filesystem and
  replacement semantics required by the operation.
- Preserve user files and avoid writing generated artifacts outside their
  intended root. The path containment and write guarantees belong to
  `safe-scaffolding`; this skill identifies platform differences that can
  affect those guarantees.

## Avoid shell-dependent execution

- Prefer direct process APIs with an argument vector over constructing a shell
  command string. Shell quoting, variable expansion, globbing, pipelines, and
  redirection differ across shells and operating systems.
- Pass the executable and arguments separately. Validate executable discovery
  through the platform's process lookup behavior rather than appending a
  platform-specific suffix by assumption.
- If shell invocation is genuinely required, define the supported shell,
  quoting rules, and failure semantics explicitly; do not present shell syntax
  as portable.
- Normalize child-process results deliberately: exit status, stdout, stderr,
  launch failure, timeout, and termination are distinct outcomes.
- Account for differences in signal availability and process-tree termination.
  Cleanup must not claim a child was stopped when only its parent process
  exited.
- Avoid relying on shell startup files, interactive aliases, profile scripts,
  or a developer's PATH configuration.

## Handle environment and terminal differences

- Use the platform-aware path separator when reading or writing search paths;
  it differs from the directory separator and from shell syntax.
- Treat environment-variable names and available variables according to the
  target platform. Define precedence among command options, environment, and
  configuration in one consistent way.
- Use explicit text encodings and newline handling for files and subprocess
  protocols. Do not rely on the machine's locale or default encoding.
- Detect whether stdin/stdout/stderr are terminals before prompting, drawing
  progress, or emitting color. Piped output must remain parseable and prompts
  must not hang in non-interactive use.
- Consider terminal width, Unicode display width, color support, and control
  character handling when formatting output. Provide a plain-text fallback.
- Keep stdout for command results and stderr for diagnostics, consistent with
  `cli-application-development`.

## Preserve behavior across platforms

- Keep application rules in shared use cases rather than separate platform
  branches in command callbacks.
- Isolate unavoidable platform-specific behavior behind a small adapter with a
  clear contract.
- Make unsupported operations fail with an explicit, useful diagnostic rather
  than a low-level platform exception.
- Preserve the same command meaning, validation, exit behavior, and safety
  properties across platforms, while allowing documented differences in
  installation paths or host capabilities.
- Do not weaken path validation, overwrite protection, confirmation, or secret
  handling to make one platform implementation easier.

## Verify the supported matrix

For each supported operating system, verify the installed and direct invocation
paths that users are expected to use. Tests should cover the platform-dependent
contracts that exist:

- path resolution, path containment, spaces, Unicode, case behavior, and
  platform-specific filenames;
- configuration and temporary-directory discovery without using a developer's
  real home directory;
- subprocess argument preservation, working directory, output streams,
  nonzero exits, missing executables, timeout, and cleanup;
- stdin/TTY detection, prompts, colors, Unicode output, and piped output;
- file creation, replacement, permissions, symlink behavior, and recovery where
  the operation depends on them;
- package installation and entry-point execution using the supported runtime
  and packaging path.

Use native CI runners or equivalent platform environments for claims about
operating-system semantics. A mocked platform variable can test path-selection
logic, but it does not prove that the filesystem, process model, or launcher
behaves that way on the real operating system.

Keep the matrix proportional to declared support. Do not claim a platform was
verified if its relevant tests were skipped or only simulated.

## Common portability traps

- Hard-coded `/` paths, `~` expansion, POSIX-only commands, or `.sh` wrappers
  assumed to exist everywhere.
- Constructing commands as strings and depending on the user's shell to parse
  them.
- Assuming filenames are case-sensitive, every path has the same maximum
  length, or every target supports symlinks and POSIX modes.
- Relying on locale, terminal color, a fixed terminal width, or interactive
  stdin.
- Testing helper functions under a mocked operating system and treating that
  as full platform evidence.
- Adding a platform-specific workaround without pinning down which supported
  behavior or host capability requires it.

## Related skills

- `cli-application-development` covers command semantics and terminal contracts.
- `safe-scaffolding` covers bounded writes, path containment, conflict handling,
  and rollback.
- `verification` covers the limits of platform and environment evidence.

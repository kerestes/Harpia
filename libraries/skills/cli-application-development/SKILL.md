---
name: cli-application-development
description: Designs command-line applications with coherent command structure, predictable input/output, explicit side effects, and testable application boundaries.
---

# CLI Application Development

A command-line interface is a user-facing protocol. Its users may be people,
shell scripts, CI jobs, or other programs; command names, arguments, output,
exit codes, and side effects therefore form a contract.

Use this skill to create or evolve a CLI application. It focuses on command
semantics and terminal interaction. Use `cli-cross-platform` for operating
system-specific paths and behavior; do not duplicate that skill's platform
guidance here.

## Design the command surface

- Organize commands around user-recognizable capabilities and stable operations.
  Use explicit command and option definitions; add a generic command manifest,
  plugin loader, or dynamic command registry only when the application has a
  demonstrated need.
- Choose names and syntax that make the action and target clear. Keep option
  names, aliases, defaults, and subcommand nesting consistent across commands.
- Provide help at the root and command level. Explain required inputs,
  defaults, destructive effects, examples, and relevant environment or
  configuration sources.
- Define behavior for no arguments, `--help`, and version requests.
- Keep shell parsing and presentation in the CLI adapter. Translate terminal
  syntax into typed application requests; business decisions and reusable
  operations belong to application/use-case code.
- Avoid a CLI command that duplicates the same operation through a second,
  subtly different implementation path.

## Define input and configuration semantics

- Distinguish required arguments, optional arguments, options, environment
  variables, and configuration-file values.
- Document precedence among input sources. Avoid silently combining values
  from sources when the resulting precedence is unclear.
- Validate input before side effects: required values, types, formats, ranges,
  enumerated choices, and incompatible option combinations.
- Give invalid input an actionable diagnostic that names the relevant argument
  or option without dumping internal exceptions.
- Make interactive prompts optional when the command can be used in automation.
  Provide a non-interactive path with explicit inputs and a clear failure if
  required information is absent; never hang waiting for stdin in automation.
- Treat values from environment variables, config files, and stdin as untrusted
  input. Do not echo secrets back into prompts, errors, or debug output.

## Keep output and exit behavior predictable

- Use stdout for command results intended for users or downstream consumers and
  stderr for diagnostics, warnings, and progress that should not corrupt
  machine-readable output.
- If the CLI supports JSON or another structured format, make that output
  deterministic and keep progress text off the structured-output stream.
- Define exit codes by outcome categories such as success, invalid invocation,
  expected operational failure, and unexpected internal failure. Preserve
  existing codes when evolving a published command.
- Do not print stack traces or raw credentials by default. Detailed diagnostics
  should follow the application's safe logging and verbosity conventions.
- Keep output concise for interactive use while providing enough context for a
  script to distinguish success from partial completion.
- Make partial success explicit. A nonzero exit should not be paired with
  output that implies the full operation succeeded.

## Make effects understandable and safe

- Make mutating operations apparent from command names, options, help, and
  confirmation behavior.
- Separate planning/preview from application when an operation can overwrite,
  delete, publish, spend, or otherwise create difficult-to-reverse effects.
- Confirm destructive or broad changes with a summary of the exact targets and
  consequences. A generic “Are you sure?” is not an adequate preview.
- Provide an explicit non-interactive confirmation mechanism when automation
  must apply a change; do not infer consent from piped input, CI detection, or
  a default prompt answer.
- Ensure repeated invocation behavior is defined: idempotent, conflict,
  duplicate, or explicitly repeatable.
- Do not silently overwrite files or state that the CLI does not own.

## Mandatory simulation-only test boundary

Tests are simulations. Tests MUST NOT use real developer/user home, configuration,
installation, or arbitrary repository files or directories as fixtures, targets,
or expected mutable state. Tests MUST use synthetic data, test-owned temporary
roots, isolated `HOME`/XDG paths, or temporary copies. The source checkout MAY
ONLY be read as source/resource under test; it MUST NOT be used as a mutable
fixture or target. Apply this rule to test setup, subprocesses, helpers, and
assertions, including cleanup and rollback paths.

## Test the observable CLI contract

Test through the same invocation boundary users exercise, not only helper
functions:

- command and option parsing, defaults, help, version, and invalid combinations;
- stdin and non-interactive behavior, including missing required inputs;
- stdout, stderr, exit code, and structured-output validity;
- confirmation and cancellation paths;
- paths with spaces and platform-sensitive input (see `cli-cross-platform`);
- success, failure, partial completion, and repeated invocation;
- proof that denied, preview-only, or cancelled operations did not apply effects;
- application behavior through the typed request/use-case boundary separately
  from terminal formatting.

Use temporary directories and controlled dependencies for filesystem or network
effects. Avoid tests that depend on a developer's real home directory,
credentials, external services, or shell startup configuration.

## Common design mistakes

- Making human-readable output the only way to consume command results when
  scripts are a supported audience.
- Mixing progress messages into JSON output.
- Using one exit code for every failure or returning success after a partial
  failure.
- Requiring prompts in commands intended for CI or scripts.
- Hiding a write behind a command that sounds read-only.
- Placing domain logic in a CLI callback so MCP, APIs, or another adapter would
  have to reimplement it.
- Assuming shell syntax, path separators, terminal capabilities, or a specific
  operating system. See `cli-cross-platform`.

## Related skills

- `cli-cross-platform` covers supported operating-system differences.
- `backend-development` covers application behavior behind command adapters.
- `safe-scaffolding` covers bounded file generation and rollback behavior.
- `verification` covers what command and test evidence can establish.

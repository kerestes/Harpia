---
name: php
description: PHP guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# PHP

PHP projects are shaped by both the language version and the execution
environment. Inspect `composer.json`/`composer.lock`, `config.platform`,
required extensions, autoloading, CLI and web SAPI configuration, error
reporting, and the actual deployment runtime. CLI PHP can differ from FPM or a
container image. Follow the project's PSR/style and framework conventions;
do not impose a new framework or extension.

## Types and object design

- Add parameter and return types at boundaries where they clarify the
  contract. Union and nullable types, enums, readonly properties/classes, and
  constructor promotion are useful when they express actual domain constraints,
  not as decoration.
- `declare(strict_types=1)` is per-file and affects scalar argument coercion at
  calls originating from that file; it is not runtime validation of HTTP,
  JSON, or database input. Match existing policy and validate untrusted data
  explicitly.
- Do not conflate `false`, `null`, `0`, `""`, an absent array key, and an empty
  array. Use `array_key_exists` when presence matters, and document whether
  `isset`'s null behavior is intended.
- Prefer value objects and explicit constructors/factories for invariants.
  PHP objects are handles to mutable state; cloning is shallow unless nested
  state is copied deliberately. Avoid broad mutable global state and static
  service locators.
- Follow Composer PSR-4 autoloading and namespace conventions. Avoid manually
  requiring files that Composer already owns; keep class/file casing consistent
  for case-sensitive deployments.

## Errors, resources, and side effects

- Use exceptions for exceptional failure and return types for ordinary domain
  alternatives. Catch a specific exception only where recovery or safe
  translation is possible; catch `Throwable` only at a true process/request
  boundary that logs safely and prevents leakage.
- Close owned streams, temporary files, and extension resources in `finally`
  or a scoped helper. Do not close caller-owned resources accidentally.
- Use prepared statements for values. Parameters generally cannot bind table,
  column, or sort identifiers; whitelist identifiers before assembling a query.
- Escape output for the destination context. HTML text escaping is not
  JavaScript, CSS, URL, or attribute validation. Avoid `unserialize()` on
  untrusted data and avoid logging credentials, session tokens, or request
  bodies by default.
- Configure timezone, encoding, and numeric conversions explicitly at
  boundaries. Do not rely on server defaults for persisted timestamps or
  decimal business values.

## PHP 8.5 developments (checked 2026-12-02)

PHP 8.5 was released on 2025-11-20. The official release announcement lists
the URI extension, pipe operator, `clone()` with property updates, and
`#[NoDiscard]`, among other changes. Check the project's Composer constraint,
PHP runtime, and extension availability before using these features.

- The URI extension distinguishes RFC 3986 URI handling from WHATWG URL
  behavior. Choose the parser contract needed by the protocol; do not replace
  validation with generic string parsing or assume every accepted URL is safe
  to fetch.
- The pipe operator can make left-to-right transformations easier to read, but
  use it only if the project baseline includes PHP 8.5 and the sequence remains
  clearer than named intermediate values.
- `clone($object, [...])` can support immutable “with” operations. It does not
  make nested objects immutable or validate replacement values; preserve
  invariants through the clone operation.
- `#[NoDiscard]` can flag ignored results, but it is not a substitute for
  choosing an API contract or handling failure. Consider whether intentional
  discard should be explicit.
- PHP 8.5 also deprecates some legacy syntax and behaviors; consult the
  migration guide before adopting syntax in code that must support older PHP.

## Verification

Run Composer's project scripts and test against the actual SAPI/container and
required extensions when those affect behavior. Verify autoloading on
case-sensitive paths, request validation, escaping, database parameterization,
error redaction, and cleanup at the relevant boundary. Do not treat successful
CLI tests as proof that FPM configuration or production extensions match.

Version-matched reference starting points:

- [PHP 8.5 release announcement](https://www.php.net/releases/8.5/en.php)
- [PHP migration guides](https://www.php.net/manual/en/appendices.php)
- [Supported PHP versions](https://www.php.net/supported-versions.php)
- [PHP-FIG PSR standards](https://www.php-fig.org/psr/)

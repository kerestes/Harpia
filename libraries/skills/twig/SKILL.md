---
name: twig
description: Twig guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Twig

Twig compiles templates to PHP and exposes a deliberately constrained
presentation language. It should render already-authorized data, not query
persistence or decide access. Inspect the Composer-resolved Twig major,
environment options, autoescape strategy, registered extensions, loaders, and
whether templates are trusted developer-authored files or user-authored input.

## Template design and escaping

- Keep templates focused on presentation: blocks/layouts define page
  composition; macros define reusable rendering; includes should receive
  explicit data. Avoid turning a template into an application service.
- Autoescape depends on the environment and selected strategy; do not assume
  every custom extension or template filename uses HTML escaping.
- `raw` and safe-marking APIs are trust boundaries. HTML text escaping does not
  make a value safe for JavaScript, CSS, URLs, or attributes. Use context-aware
  encoding and avoid inserting untrusted strings into scripts/styles.
- Macros have explicit arguments; imported macros do not automatically inherit
  caller scope. Pass dependencies directly rather than relying on ambient
  context.
- Undefined values can be configured to fail or render quietly. Choose strict
  variable handling deliberately in development/tests so missing data is
  visible, without changing production behavior accidentally.
- Filters and tests should be deterministic and side-effect-free. A filter
  that reaches into a database makes query counts and render behavior opaque.

## Sandboxing and extensions

Twig's sandbox can restrict functions, filters, tags, and methods for
untrusted templates, but it does not replace output escaping, resource limits,
or application authorization. Review the sandbox policy and callable surface;
an allowed method may expose more authority than its name suggests.

When adding an extension, prefer small explicit functions/filters/tests.
Custom token parsers and node visitors alter the language/compiler and require
version-aware tests. Cache compiled templates according to the framework's
deployment lifecycle; clear or rebuild caches during controlled releases.

## Twig 3.21+ migration detail

The Twig 3.x documentation inspected on 2026-12-02 identifies changes in
Twig 3.21: `getExpressionParsers()` replaces deprecated `getOperators()`,
extension attributes are available for filters/functions/tests, and ambiguous
filter precedence without parentheses is deprecated ahead of a Twig 4
precedence change. Add parentheses when mixing `|` with `+`/`-` to make the
intended parse explicit. Confirm the lockfile version before using these APIs
or interpreting deprecation warnings.

## Verification

Test exact rendered output for escaping, inheritance, macro parameters,
undefined/missing values, localization, and conditional states. Use the
application's real Twig environment for integration checks; a unit test of a
custom filter does not prove the production autoescape strategy or sandbox.
Keep user-authored template tests isolated from production data and secrets.

Version-matched reference starting points:

- [Twig template designer guide](https://twig.symfony.com/doc/3.x/templates.html)
- [Twig extension/developer guide](https://twig.symfony.com/doc/3.x/advanced.html)
- [Twig deprecated features](https://twig.symfony.com/doc/3.x/deprecated.html)

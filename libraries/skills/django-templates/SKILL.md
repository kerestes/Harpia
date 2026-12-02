---
name: django-templates
description: Django Templates guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Django Templates

Django templates render presentation from context prepared by a view. Keep
authorization, database access, and business decisions out of template logic.
Inspect the configured template backend, installed libraries, context
processors, autoescape settings, and Django version; custom backends may not
share Django Template Language behavior.

## Context and composition

- Pass named, purpose-specific context values. Context processors are global
  dependencies for every render in their configured scope; use them sparingly
  and avoid hidden database queries or request-sensitive secrets.
- Template inheritance defines stable block override points. Keep the base
  template responsible for shared document structure and let child templates
  override named blocks deliberately.
- Includes receive explicit context where possible. Avoid relying on ambient
  parent variables or using includes as hidden application components.
- Keep loops presentation-only and bounded. A property or template filter can
  execute Python/database work; inspect what a template access actually calls
  to avoid N+1 queries and repeated evaluation.
- Use `{% url %}` and static-file helpers rather than hand-building paths.
  Missing URL names should fail clearly during development/tests rather than
  quietly outputting a broken link.
- Understand missing-variable behavior and filter coercion. Empty string,
  missing, `None`, and `False` can render similarly unless the template
  distinguishes them intentionally.

## Escaping and trust

HTML autoescape is normally enabled, but `{% autoescape off %}`, `safe`, and
`mark_safe` bypass it. Never mark user-provided data safe. HTML text escaping
does not validate JavaScript, CSS, URL, or attribute semantics; use context-
appropriate encoding and allowlists where required.

The `json_script` pattern is safer than interpolating arbitrary data into an
inline script. User-controlled URL schemes can remain dangerous even if HTML-
escaped. Keep secrets and authorization-only fields out of template context
unless the template legitimately needs them.

## Recent Django template notes

Django 6.1 release notes inspected on 2026-12-02 document CSP nonce support
through the `csp_nonce_attr` template tag when the CSP context processor is
configured. This is not a substitute for a reviewed CSP policy; verify
middleware, nonce lifetime, and the project's target version. Django 6.1 also
deprecates double-dot variable lookups such as `{{ book..title }}`; use
ordinary explicit variable paths and review warnings before upgrading.

## Verification

Use rendered-response tests to check inheritance, missing/empty values,
escaping, conditional states, links, and form messages. Test hostile strings
in the exact output context. A test of a filter alone does not prove the
template includes it safely or that the configured backend uses the expected
autoescape policy.

Version-matched reference starting points:

- [Django 6.1 template language](https://docs.djangoproject.com/en/6.1/ref/templates/language/)
- [Django templates topic guide](https://docs.djangoproject.com/en/6.1/topics/templates/)
- [Django 6.1 release notes](https://docs.djangoproject.com/en/6.1/releases/6.1/)
